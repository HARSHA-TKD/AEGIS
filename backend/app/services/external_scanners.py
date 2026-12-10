"""Real external security scanner integration.

Executes installed scanning engines through safe subprocess calls, captures
stdout/stderr, enforces timeouts, and parses genuine output into AEGIS
findings. No findings are ever invented: if a scanner is missing or fails,
the execution error is recorded and no synthetic findings are emitted.
"""

from __future__ import annotations

import json
import logging
import os
import shutil
import subprocess
import tempfile
import time
from concurrent.futures import ThreadPoolExecutor, as_completed
from dataclasses import dataclass, field, asdict
from pathlib import Path
from typing import Iterable

import requests

from app.core.config import settings
from app.services.scanner import FindingResult, SEVERITY_WEIGHT, SEVERITY_POINTS

logger = logging.getLogger(__name__)

SCANNER_NAMES = ("semgrep", "trivy", "gitleaks", "checkov", "zaproxy")
SOURCE_SCANNERS = ("semgrep", "trivy", "gitleaks", "checkov")
IMAGE_SCANNERS = ("trivy",)
WEB_SCANNERS = ("zaproxy",)

DEFAULT_TIMEOUT_SECONDS = 600
ALLOWED_SCAN_ROOTS = (
    Path("/home/harsha/AEGIS_ORG").resolve(),
    Path("/tmp/aegis-scans").resolve(),
    Path.cwd().resolve(),
)


class ExternalScannerError(Exception):
    def __init__(self, scanner: str, message: str) -> None:
        super().__init__(f"{scanner}: {message}")
        self.scanner = scanner
        self.message = message


@dataclass
class ScannerExecution:
    scanner: str
    target: str
    target_type: str
    command: list[str]
    cwd: str | None = None
    exit_code: int | None = None
    started_at: str = ""
    finished_at: str | None = None
    duration_seconds: float | None = None
    stdout: str = ""
    stderr: str = ""
    error: str | None = None
    findings: list[FindingResult] = field(default_factory=list)
    raw_output: str | None = None

    def to_dict(self) -> dict:
        data = asdict(self)
        data["findings"] = [finding.as_dict() for finding in self.findings]
        return data


def which_scanner(name: str) -> str | None:
    return shutil.which(name)


def _is_under_allowed_root(path: Path) -> bool:
    resolved = path.resolve()
    return any(resolved == root or resolved.is_relative_to(root) for root in ALLOWED_SCAN_ROOTS)


def _safe_file_path(workspace: Path, path: str) -> Path | None:
    if not path or Path(path).is_absolute() or ".." in Path(path).parts:
        return None
    target = (workspace / path).resolve()
    if not _is_under_allowed_root(target) or not target.is_relative_to(workspace.resolve()):
        return None
    return target


def collect_local_files(root: str | Path) -> list[tuple[str, str]]:
    """Collect scannable files from a local path without following symlinks."""
    root_path = Path(root).resolve()
    if not _is_under_allowed_root(root_path):
        raise ExternalScannerError("local", f"Path is outside allowed scan roots: {root_path}")
    if root_path.is_file():
        files = [(root_path.name, root_path.read_text(errors="replace"))] if root_path.stat().st_size <= settings.scan_max_file_bytes else []
        return files
    collected: list[tuple[str, str]] = []
    for dirpath, dirnames, filenames in os.walk(root_path, followlinks=False):
        dirnames[:] = [d for d in dirnames if d not in {
            "node_modules", "vendor", "dist", "build", "out", "coverage", ".git",
            ".next", ".venv", "venv", "__pycache__",
        }]
        for filename in filenames:
            if len(collected) >= settings.scan_max_files:
                break
            if filename in {
                "package-lock.json", "pnpm-lock.yaml", "yarn.lock", "poetry.lock",
                "Cargo.lock", "go.sum",
            } or filename.endswith((".min.js", ".map", ".lock")):
                continue
            file_path = Path(dirpath) / filename
            if file_path.is_symlink() or not file_path.is_file():
                continue
            if file_path.stat().st_size > settings.scan_max_file_bytes:
                continue
            if file_path.suffix.lower() not in {
                ".js", ".jsx", ".mjs", ".cjs", ".ts", ".tsx", ".py", ".go", ".java",
                ".kt", ".kts", ".rb", ".php", ".rs", ".cs", ".c", ".h", ".cpp", ".hpp",
                ".swift", ".scala", ".sh", ".sql", ".tf", ".hcl", ".yaml", ".yml",
                ".html", ".vue", ".svelte", ".json", ".toml", ".ini", ".cfg",
            }:
                continue
            try:
                content = file_path.read_text(errors="replace")
            except OSError:
                continue
            collected.append((str(file_path.relative_to(root_path)), content))
        if len(collected) >= settings.scan_max_files:
            break
    return collected


def write_files_to_workspace(files: Iterable[tuple[str, str]]) -> Path:
    workspace_root = Path("/tmp/aegis-scans")
    workspace_root.mkdir(parents=True, exist_ok=True)
    workspace = Path(tempfile.mkdtemp(prefix="aegis-scan-", dir=str(workspace_root)))
    for path, content in files:
        target = _safe_file_path(workspace, path)
        if target is None:
            continue
        target.parent.mkdir(parents=True, exist_ok=True)
        target.write_text(content, errors="replace")
    return workspace


def run_command(
    cmd: list[str],
    cwd: str | Path | None = None,
    timeout: int = DEFAULT_TIMEOUT_SECONDS,
    env: dict[str, str] | None = None,
) -> ScannerExecution:
    started_at = time.strftime("%Y-%m-%dT%H:%M:%SZ", time.gmtime())
    start = time.monotonic()
    execution = ScannerExecution(
        scanner=cmd[0],
        target=str(cwd or ""),
        target_type="",
        command=cmd,
        cwd=str(cwd) if cwd else None,
        started_at=started_at,
    )
    try:
        proc = subprocess.run(
            cmd,
            cwd=str(cwd) if cwd else None,
            capture_output=True,
            text=True,
            timeout=timeout,
            env=env,
        )
        execution.exit_code = proc.returncode
        execution.stdout = proc.stdout or ""
        execution.stderr = proc.stderr or ""
        execution.finished_at = time.strftime("%Y-%m-%dT%H:%M:%SZ", time.gmtime())
        execution.duration_seconds = round(time.monotonic() - start, 3)
        if proc.returncode != 0 and not execution.stdout and not execution.stderr:
            execution.error = f"scanner exited with code {proc.returncode}"
    except FileNotFoundError as exc:
        execution.exit_code = None
        execution.finished_at = time.strftime("%Y-%m-%dT%H:%M:%SZ", time.gmtime())
        execution.duration_seconds = round(time.monotonic() - start, 3)
        execution.error = f"scanner not installed: {cmd[0]}"
        logger.warning("scanner not installed: %s", cmd[0])
    except subprocess.TimeoutExpired as exc:
        execution.exit_code = -1
        execution.stdout = exc.stdout or ""
        execution.stderr = exc.stderr or ""
        execution.finished_at = time.strftime("%Y-%m-%dT%H:%M:%SZ", time.gmtime())
        execution.duration_seconds = round(time.monotonic() - start, 3)
        execution.error = f"scanner timed out after {timeout}s"
        logger.warning("scanner timed out: %s", cmd[0])
    except Exception as exc:  # pragma: no cover - defensive
        execution.exit_code = -1
        execution.finished_at = time.strftime("%Y-%m-%dT%H:%M:%SZ", time.gmtime())
        execution.duration_seconds = round(time.monotonic() - start, 3)
        execution.error = str(exc)
        logger.exception("scanner %s crashed", cmd[0])
    return execution


def _check_exit_code(execution: ScannerExecution, success_codes: set[int]) -> None:
    if execution.exit_code is None or execution.exit_code in success_codes:
        return
    detail = (execution.stderr or execution.stdout or "").strip()
    suffix = f": {detail[:500]}" if detail else ""
    execution.error = f"scanner exited with code {execution.exit_code}{suffix}"


def _map_severity(value: object) -> str:
    if value is None:
        return "medium"
    text = str(value).strip().lower()
    if text in {"critical", "high", "medium", "low", "info"}:
        return text
    if text in {"warning", "major"}:
        return "high"
    if text in {"minor"}:
        return "low"
    if text in {"none", "informational"}:
        return "info"
    return "medium"


def _confidence_to_int(value: object, default: int = 80) -> int:
    if isinstance(value, bool):
        return default
    if isinstance(value, int):
        return max(0, min(100, value))
    if isinstance(value, float):
        return max(0, min(100, int(value)))
    text = str(value).strip().lower()
    if text in {"high", "critical"}:
        return 90
    if text == "medium":
        return 70
    if text == "low":
        return 40
    if text in {"info", "informational"}:
        return 10
    try:
        return max(0, min(100, int(text)))
    except (TypeError, ValueError):
        return default


def _parse_semgrep(stdout: str, target: str) -> list[FindingResult]:
    findings: list[FindingResult] = []
    try:
        data = json.loads(stdout or "{}")
    except json.JSONDecodeError:
        return findings
    for result in data.get("results", []) or []:
        extra = result.get("extra", {}) or {}
        metadata = extra.get("metadata", {}) or {}
        severity = _map_severity(extra.get("severity"))
        confidence = _confidence_to_int(metadata.get("confidence"), 85)
        snippet = extra.get("lines", "") or ""
        findings.append(
            FindingResult(
                rule_id=str(result.get("rule_id", result.get("check_id", ""))),
                title=str(extra.get("check_id", result.get("rule_id", "Semgrep finding"))),
                severity=severity,
                category="SAST",
                cwe=str(metadata.get("cwe", "")),
                file_path=str(result.get("path", target)),
                line=int((result.get("start") or {}).get("line", 1) or 1),
                snippet=str(snippet)[:200],
                description=str(extra.get("message", "")),
                impact=str(metadata.get("impact", "")),
                fix=str(metadata.get("fix", "")),
                confidence=confidence,
                tags=list(metadata.get("tags", []) or []),
                scanner="semgrep",
            )
        )
    return findings


def _parse_trivy_fs(stdout: str, target: str) -> list[FindingResult]:
    findings: list[FindingResult] = []
    try:
        data = json.loads(stdout or "{}")
    except json.JSONDecodeError:
        return findings
    for result in data.get("Results", []) or []:
        res_target = str(result.get("Target", target))
        for vuln in result.get("Vulnerabilities", []) or []:
            severity = _map_severity(vuln.get("Severity"))
            title = vuln.get("Title") or vuln.get("VulnerabilityID") or "Dependency vulnerability"
            findings.append(
                FindingResult(
                    rule_id=str(vuln.get("VulnerabilityID", "trivy-vuln")),
                    title=str(title),
                    severity=severity,
                    category="Dependency",
                    cwe=str(vuln.get("CweIDs", [""])[0] if vuln.get("CweIDs") else ""),
                    file_path=str(vuln.get("PkgPath", res_target)),
                    line=1,
                    snippet=str(vuln.get("InstalledVersion", ""))[:200],
                    description=str(vuln.get("Description", ""))[:500],
                    impact=str(vuln.get("Title", "")),
                    fix=str(vuln.get("FixedVersion", "")),
                    confidence=85,
                    tags=["trivy", "vulnerability"],
                    scanner="trivy",
                )
            )
        for misconfig in result.get("Misconfigurations", []) or []:
            severity = _map_severity(misconfig.get("Severity"))
            findings.append(
                FindingResult(
                    rule_id=str(misconfig.get("MisconfigurationID", "trivy-config")),
                    title=str(misconfig.get("Title", "Misconfiguration")),
                    severity=severity,
                    category="Configuration",
                    cwe=str(misconfig.get("CweIDs", [""])[0] if misconfig.get("CweIDs") else ""),
                    file_path=str(res_target),
                    line=int(misconfig.get("PrimaryLineNumber", 1) or 1),
                    snippet=str(misconfig.get("Query", ""))[:200],
                    description=str(misconfig.get("Description", ""))[:500],
                    impact=str(misconfig.get("Title", "")),
                    fix=str(misconfig.get("Fix", "")),
                    confidence=85,
                    tags=["trivy", "config"],
                    scanner="trivy",
                )
            )
        for secret in result.get("Secrets", []) or []:
            severity = _map_severity(secret.get("Severity", "high"))
            findings.append(
                FindingResult(
                    rule_id=str(secret.get("RuleID", "trivy-secret")),
                    title=str(secret.get("Title", "Secret exposed")),
                    severity=severity,
                    category="Secrets",
                    cwe="",
                    file_path=str(secret.get("FilePath", res_target)),
                    line=int(secret.get("StartLine", 1) or 1),
                    snippet=str(secret.get("Match", ""))[:200],
                    description=str(secret.get("Description", ""))[:500],
                    impact=str(secret.get("Title", "")),
                    fix="Rotate the exposed credential and remove it from history.",
                    confidence=90,
                    tags=["trivy", "secret"],
                    scanner="trivy",
                )
            )
    return findings


def _parse_gitleaks(stdout: str, target: str) -> list[FindingResult]:
    findings: list[FindingResult] = []
    try:
        data = json.loads(stdout or "[]")
    except json.JSONDecodeError:
        return findings
    if not isinstance(data, list):
        return findings
    for item in data:
        severity = _map_severity(item.get("Severity", "medium"))
        findings.append(
            FindingResult(
                rule_id=str(item.get("RuleID", "gitleaks-secret")),
                title=str(item.get("RuleID", "Secret detected")),
                severity=severity,
                category="Secrets",
                cwe="CWE-798",
                file_path=str(item.get("File", target)),
                line=int(item.get("StartLine", 1) or 1),
                snippet=str(item.get("Match", ""))[:200],
                description=str(item.get("Description", ""))[:500],
                impact="Exposed credentials in source history.",
                fix="Rotate the credential and remove it from git history.",
                confidence=92,
                tags=["gitleaks", "secret"],
                scanner="gitleaks",
            )
        )
    return findings


def _parse_checkov(stdout: str, target: str) -> list[FindingResult]:
    findings: list[FindingResult] = []
    try:
        data = json.loads(stdout or "{}")
    except json.JSONDecodeError:
        return findings
    results = data.get("results", {}) or {}
    for check in results.get("failed_checks", []) or []:
        check_result = check.get("check_result", {}) or {}
        severity = _map_severity(check_result.get("severity", "medium"))
        code_block = check.get("code_block", [])
        if isinstance(code_block, list):
            snippet_parts = []
            for code_line in code_block:
                if isinstance(code_line, (list, tuple)):
                    snippet_parts.append(" ".join(str(part) for part in code_line))
                else:
                    snippet_parts.append(str(code_line))
            snippet = "\n".join(snippet_parts)[:200]
        else:
            snippet = str(code_block)[:200]
        findings.append(
            FindingResult(
                rule_id=str(check.get("check_id", "checkov-check")),
                title=str(check.get("check_name", "Checkov finding")),
                severity=severity,
                category="IaC",
                cwe=str(check.get("cwe", "")),
                file_path=str(check.get("file_path", target)),
                line=int(check.get("file_line", 1) or 1),
                snippet=snippet,
                description=str(check.get("check_name", ""))[:500],
                impact=str(check_result.get("impact", "")),
                fix=str(check_result.get("fix", "")),
                confidence=80,
                tags=["checkov", "iac"],
                scanner="checkov",
            )
        )
    return findings


def _parse_zap(stdout: str, target: str) -> list[FindingResult]:
    findings: list[FindingResult] = []
    try:
        data = json.loads(stdout or "{}")
    except json.JSONDecodeError:
        return findings
    alerts = data.get("alerts", data if isinstance(data, list) else [])
    if not isinstance(alerts, list):
        return findings
    for alert in alerts:
        risk = str(alert.get("risk", alert.get("Risk", "medium"))).lower()
        severity = _map_severity(risk)
        confidence = _confidence_to_int(alert.get("confidence", alert.get("Confidence", 80)), 80)
        findings.append(
            FindingResult(
                rule_id=str(alert.get("pluginId", alert.get("PluginId", "zap-alert"))),
                title=str(alert.get("alert", alert.get("Alert", "ZAP alert"))),
                severity=severity,
                category="Dynamic",
                cwe=str(alert.get("cweid", alert.get("CweId", ""))),
                file_path=str(alert.get("uri", alert.get("Uri", target))),
                line=int(alert.get("line", 1) or 1),
                snippet=str(alert.get("evidence", alert.get("Evidence", ""))[:200]),
                description=str(alert.get("description", alert.get("Description", ""))[:500]),
                impact=str(alert.get("impact", alert.get("Impact", ""))),
                fix=str(alert.get("solution", alert.get("Solution", ""))),
                confidence=confidence,
                tags=["zap", "dynamic"],
                scanner="zaproxy",
            )
        )
    return findings


PARSERS = {
    "semgrep": _parse_semgrep,
    "trivy": _parse_trivy_fs,
    "gitleaks": _parse_gitleaks,
    "checkov": _parse_checkov,
    "zaproxy": _parse_zap,
}


def scanners_for_target(target_type: str, authorized: bool = False) -> list[str]:
    target_type = (target_type or "").lower()
    if target_type in {"source", "repository", "local", "upload"}:
        return list(SOURCE_SCANNERS)
    if target_type == "image":
        return list(IMAGE_SCANNERS)
    if target_type in {"web", "api"}:
        return list(WEB_SCANNERS) if authorized else []
    if target_type == "network":
        return []
    return list(SOURCE_SCANNERS)


def _zap_progress(value: object) -> int:
    try:
        return int(str(value).strip())
    except (TypeError, ValueError):
        return -1


def _wait_for_zap(base_url: str, timeout: int) -> bool:
    deadline = time.monotonic() + timeout
    while time.monotonic() < deadline:
        try:
            response = requests.get(f"{base_url.rstrip('/')}/JSON/core/view/version/", timeout=3)
            if response.ok and response.json().get("version"):
                return True
        except Exception:
            pass
        time.sleep(1)
    return False


def _poll_zap_status(status_fn, scan_id: object, deadline: float) -> bool:
    while time.monotonic() < deadline:
        try:
            progress = _zap_progress(status_fn(scan_id))
        except Exception:
            return False
        if progress >= 100:
            return True
        if progress < 0:
            return False
        time.sleep(2)
    return False


def _run_zap(target: str, authorized: bool, timeout: int) -> ScannerExecution:
    started_at = time.strftime("%Y-%m-%dT%H:%M:%SZ", time.gmtime())
    start = time.monotonic()
    command = ["zaproxy", "-daemon", "-config", "api.disablekey=true"]
    execution = ScannerExecution(
        scanner="zaproxy",
        target=target,
        target_type="web",
        command=command,
        started_at=started_at,
    )

    if not authorized:
        execution.error = "ZAP dynamic scans require explicit authorization"
        execution.exit_code = -1
        execution.finished_at = time.strftime("%Y-%m-%dT%H:%M:%SZ", time.gmtime())
        execution.duration_seconds = round(time.monotonic() - start, 3)
        return execution

    base_url = os.getenv("ZAP_BASE_URL", "http://127.0.0.1:8080").rstrip("/")
    api_key = os.getenv("ZAP_API_KEY", "")
    error: str | None = None

    if not _wait_for_zap(base_url, 5):
        if not which_scanner("zaproxy"):
            error = "scanner not installed: zaproxy"
        else:
            try:
                subprocess.Popen(
                    command,
                    stdout=subprocess.DEVNULL,
                    stderr=subprocess.DEVNULL,
                )
            except Exception as exc:
                error = f"failed to start ZAP daemon: {exc}"

    if error is None and not _wait_for_zap(base_url, min(60, timeout)):
        error = f"ZAP daemon unavailable at {base_url}"

    if error is None:
        try:
            from zapv2 import ZAPv2

            zap = ZAPv2(apikey=api_key, proxies={"http": base_url, "https": base_url})
            zap.core.new_session()
            zap.urlopen(target)
            deadline = time.monotonic() + timeout
            spider_deadline = min(deadline, time.monotonic() + max(30, timeout // 3))
            spider_id = zap.spider.scan(target)
            if not _poll_zap_status(zap.spider.status, spider_id, spider_deadline):
                error = "ZAP spider timed out"
            else:
                active_id = zap.ascan.scan(target)
                if not _poll_zap_status(zap.ascan.status, active_id, deadline):
                    error = "ZAP active scan timed out"
                alerts = zap.core.alerts(baseurl=target) or []
                execution.stdout = json.dumps({"alerts": alerts})
                execution.raw_output = execution.stdout
        except Exception as exc:
            error = str(exc)

    if execution.stdout:
        execution.findings = _parse_zap(execution.stdout, target)
    execution.exit_code = -1 if error else 0
    execution.error = error
    execution.finished_at = time.strftime("%Y-%m-%dT%H:%M:%SZ", time.gmtime())
    execution.duration_seconds = round(time.monotonic() - start, 3)
    return execution


def run_scanner(
    scanner: str,
    target_type: str,
    target: str,
    workspace: str | Path | None = None,
    authorized: bool = False,
    timeout: int = DEFAULT_TIMEOUT_SECONDS,
) -> ScannerExecution:
    path = Path(workspace) if workspace else None
    if scanner == "semgrep":
        cmd = ["semgrep", "--json", "--config", "p/default", "--timeout", "120", "--quiet", str(path or ".")]
        execution = run_command(cmd, cwd=path, timeout=timeout)
        execution.target_type = target_type
        execution.target = target
        _check_exit_code(execution, {0, 1})
        if not execution.error:
            execution.findings = _parse_semgrep(execution.stdout, target)
        execution.raw_output = execution.stdout or execution.stderr or None
        return execution
    if scanner == "trivy":
        if target_type == "image":
            cmd = ["trivy", "image", "--format", "json", "--quiet", target]
            execution = run_command(cmd, timeout=timeout)
            execution.target_type = target_type
            execution.target = target
        else:
            cmd = [
                "trivy", "fs", "--format", "json", "--scanners", "vuln,misconfig,secret",
                str(path or "."),
            ]
            execution = run_command(cmd, cwd=path, timeout=timeout)
            execution.target_type = target_type
            execution.target = target
        _check_exit_code(execution, {0})
        if not execution.error:
            execution.findings = _parse_trivy_fs(execution.stdout, target)
        execution.raw_output = execution.stdout or execution.stderr or None
        return execution
    if scanner == "gitleaks":
        cmd = [
            "gitleaks", "detect", "--source", str(path or "."), "--no-banner", "--no-git",
            "-f", "json", "-r", "/dev/stdout",
        ]
        execution = run_command(cmd, cwd=path, timeout=timeout)
        execution.target_type = target_type
        execution.target = target
        _check_exit_code(execution, {0, 1})
        if not execution.error:
            execution.findings = _parse_gitleaks(execution.stdout, target)
        execution.raw_output = execution.stdout or execution.stderr or None
        return execution
    if scanner == "checkov":
        cmd = ["checkov", "-d", str(path or "."), "--framework", "all", "--output", "json", "--quiet"]
        execution = run_command(cmd, cwd=path, timeout=timeout)
        execution.target_type = target_type
        execution.target = target
        _check_exit_code(execution, {0, 1})
        if not execution.error:
            execution.findings = _parse_checkov(execution.stdout, target)
        execution.raw_output = execution.stdout or execution.stderr or None
        return execution
    if scanner == "zaproxy":
        return _run_zap(target, authorized, timeout)
    raise ExternalScannerError(scanner, f"unknown scanner {scanner}")


def _run_single_scanner(
    scanner: str,
    target_type: str,
    target: str,
    workspace: str | Path | None,
    authorized: bool,
    timeout: int,
) -> ScannerExecution:
    """Helper to run one scanner (used by ThreadPoolExecutor)."""
    if not which_scanner(scanner):
        return ScannerExecution(
            scanner=scanner,
            target=target,
            target_type=target_type,
            command=[],
            error=f"scanner not installed: {scanner}",
            started_at=time.strftime("%Y-%m-%dT%H:%M:%SZ", time.gmtime()),
            finished_at=time.strftime("%Y-%m-%dT%H:%M:%SZ", time.gmtime()),
        )
    return run_scanner(
        scanner,
        target_type,
        target,
        workspace=workspace,
        authorized=authorized,
        timeout=timeout,
    )


def run_scanners(
    workspace: str | Path | None = None,
    target_type: str = "source",
    target: str = "",
    authorized: bool = False,
    engines: list[str] | None = None,
    timeout: int = DEFAULT_TIMEOUT_SECONDS,
) -> list[ScannerExecution]:
    selected = engines or scanners_for_target(target_type, authorized)
    executions: list[ScannerExecution] = []

    # Run scanners in parallel (they are subprocess-based, I/O bound)
    with ThreadPoolExecutor(max_workers=len(selected) or 1) as pool:
        future_to_scanner = {
            pool.submit(
                _run_single_scanner,
                scanner,
                target_type,
                target,
                workspace,
                authorized,
                timeout,
            ): scanner
            for scanner in selected
        }
        for future in as_completed(future_to_scanner):
            executions.append(future.result())

    return executions


def combined_findings(executions: Iterable[ScannerExecution]) -> list[FindingResult]:
    findings: list[FindingResult] = []
    for execution in executions:
        findings.extend(execution.findings)
    findings.sort(key=lambda item: SEVERITY_WEIGHT.get(item.severity, 0), reverse=True)
    return findings
