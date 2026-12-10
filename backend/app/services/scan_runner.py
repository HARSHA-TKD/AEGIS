"""Background scan orchestration with real external scanning engines.

A scan is queued by the API and executed after the response is sent. The
runner owns its own database session because the request-scoped session is
closed once the response returns.
"""

from __future__ import annotations

import logging
import os
import shutil
import tempfile
from pathlib import Path

from app.db import SessionLocal, utcnow
from app.models import FeedEvent, Finding, Repository, Scan
from app.services.crypto import decrypt_token
from app.services.external_scanners import (
    ExternalScannerError,
    combined_findings,
    collect_local_files,
    run_scanners,
    scanners_for_target,
    write_files_to_workspace,
)
from app.services.github import GitHubClient, GitHubError
from app.services.scanner import risk_score

logger = logging.getLogger(__name__)

ZAP_AUTHORIZED = os.getenv("AEGIS_ZAP_AUTHORIZED", "false").lower() == "true"


def _severity_counts(findings: list[dict]) -> dict[str, int]:
    counts = {"critical": 0, "high": 0, "medium": 0, "low": 0, "info": 0}
    for finding in findings:
        counts[finding["severity"]] = counts.get(finding["severity"], 0) + 1
    return counts


def _progress(db, scan: Scan, value: int, stage: str, message: str) -> None:
    scan.progress = value
    scan.stage = stage
    scan.message = message
    db.commit()


def _fail(db, scan: Scan, repository: Repository, message: str) -> None:
    scan.status = "failed"
    scan.progress = 0
    scan.stage = "failed"
    scan.message = message
    scan.error = message
    scan.completed_at = utcnow()
    if repository.status == "scanning":
        repository.status = "at-risk" if repository.risk > 40 else "protected"
    db.commit()


def _target_type_for_provider(provider: str) -> str:
    provider = (provider or "github").lower()
    if provider == "github":
        return "repository"
    if provider == "local":
        return "source"
    if provider in {"web", "api"}:
        return provider
    if provider == "image":
        return "image"
    if provider == "network":
        return "network"
    return "source"


def _collect_files(repository: Repository) -> list[tuple[str, str]]:
    provider = (repository.provider or "github").lower()
    if provider == "github":
        token = decrypt_token(repository.token_encrypted)
        with GitHubClient(token=token) as client:
            bundle = client.collect_source(repository.full_name, repository.branch)
        return bundle.files
    if provider == "local":
        return collect_local_files(repository.full_name)
    if provider in {"web", "api", "image", "network"}:
        return []
    return collect_local_files(repository.full_name)


def run_scan(
    scan_id: str,
    engines: list[str] | None = None,
    authorized: bool | None = None,
) -> None:
    db = SessionLocal()
    workspace: Path | None = None
    try:
        scan = db.get(Scan, scan_id)
        if scan is None:
            logger.warning("scan %s no longer exists", scan_id)
            return

        repository = db.get(Repository, scan.repository_id)
        if repository is None:
            scan.status = "failed"
            scan.error = "Repository was removed before the scan started."
            db.commit()
            return

        scan.status = "running"
        scan.started_at = utcnow()
        repository.status = "scanning"
        _progress(db, scan, 10, "preparing", "Preparing the workspace")

        target_type = _target_type_for_provider(repository.provider)
        files = _collect_files(repository)

        if target_type in {"repository", "source"} and files:
            workspace = write_files_to_workspace(files)
        _progress(
            db,
            scan,
            55,
            "collected",
            f"Collected {len(files)} files",
        )

        loc = sum(len((content or "").splitlines()) for _, content in files)
        authorized = ZAP_AUTHORIZED if authorized is None else authorized
        if target_type not in {"web", "api"}:
            authorized = False
        selected_engines = engines or scanners_for_target(target_type, authorized)

        _progress(
            db,
            scan,
            70,
            "analyzing",
            f"Running external scanners: {', '.join(selected_engines) or 'none available'}",
        )

        executions = run_scanners(
            workspace=workspace,
            target_type=target_type,
            target=repository.full_name,
            authorized=authorized,
            engines=selected_engines,
        )
        findings = combined_findings(executions)
        payload = [finding.as_dict() for finding in findings]
        counts = _severity_counts(payload)
        score = risk_score(findings)

        engines_used = [execution.scanner for execution in executions]
        engine_errors = {
            execution.scanner: execution.error
            for execution in executions
            if execution.error
        }
        scanner_outputs = [execution.to_dict() for execution in executions]

        all_failed = bool(executions) and all(
            execution.error and not execution.findings for execution in executions
        )
        no_engines = not executions
        if all_failed or no_engines:
            message = engine_errors.get(list(engine_errors)[0], "No scanning engines available") if engine_errors else "No scanning engines available"
            _fail(db, scan, repository, message)
            return

        _progress(db, scan, 88, "saving", "Saving findings")
        db.query(Finding).filter(Finding.scan_id == scan.id).delete()

        if payload:
            for finding in payload:
                db.add(
                    Finding(
                        scan_id=scan.id,
                        repository_id=repository.id,
                        rule_id=finding["rule_id"],
                        title=finding["title"],
                        severity=finding["severity"],
                        category=finding["category"],
                        cwe=finding["cwe"],
                        file_path=finding["file_path"],
                        line=finding["line"],
                        snippet=finding["snippet"],
                        description=finding["description"],
                        impact=finding["impact"],
                        fix=finding["fix"],
                        confidence=finding["confidence"],
                        tags=finding["tags"],
                        scanner=finding.get("scanner"),
                        status="open",
                    )
                )

        scan.status = "complete"
        scan.progress = 100
        scan.stage = "complete"
        scan.message = "Review complete"
        scan.commit_sha = None
        scan.files_scanned = len(files)
        scan.loc = loc
        scan.risk = score
        scan.findings_total = len(payload)
        scan.critical = counts["critical"]
        scan.high = counts["high"]
        scan.medium = counts["medium"]
        scan.low = counts["low"]
        scan.completed_at = utcnow()
        scan.error = None
        scan.engines_used = engines_used
        scan.engine_errors = engine_errors
        scan.scanner_outputs = scanner_outputs

        repository.language = "Unknown"
        repository.loc = loc
        repository.files = len(files)
        repository.risk = score
        repository.critical = counts["critical"]
        repository.high = counts["high"]
        repository.medium = counts["medium"]
        repository.low = counts["low"]
        repository.status = "at-risk" if score > 40 else "protected"
        repository.last_scan_at = scan.completed_at
        repository.last_scan_id = scan.id

        db.add(
            FeedEvent(
                user_id=repository.user_id,
                repository_id=repository.id,
                kind="scan",
                title="External scan completed" if payload else "Baseline scan completed",
                detail=(
                    f"{repository.full_name} · {loc:,} LOC · "
                    f"{counts['critical']} critical · risk {score}/100 · "
                    f"engines: {', '.join(engines_used) or 'none'}"
                ),
            )
        )

        if counts["critical"]:
            db.add(
                FeedEvent(
                    user_id=repository.user_id,
                    repository_id=repository.id,
                    kind="alert",
                    title="Critical findings require review",
                    detail=(
                        f"{repository.full_name} · {counts['critical']} critical, "
                        f"{counts['high']} high"
                    ),
                )
            )

        db.commit()
    except ExternalScannerError as exc:
        logger.exception("scan %s failed", scan_id)
        db.rollback()
        scan = db.get(Scan, scan_id)
        repository = db.get(Repository, scan.repository_id) if scan else None
        if scan and repository:
            _fail(db, scan, repository, str(exc))
    except Exception as exc:  # pragma: no cover - defensive
        logger.exception("scan %s crashed", scan_id)
        db.rollback()
        scan = db.get(Scan, scan_id)
        repository = db.get(Repository, scan.repository_id) if scan else None
        if scan and repository:
            _fail(db, scan, repository, f"Unexpected scan error: {exc}")
    finally:
        if workspace is not None:
            shutil.rmtree(workspace, ignore_errors=True)
        db.close()
