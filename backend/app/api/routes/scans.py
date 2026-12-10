from pathlib import Path

from fastapi import APIRouter, BackgroundTasks, Depends, HTTPException, Query, Request, status
from sqlalchemy import select
from sqlalchemy.orm import Session

from app.api.deps import get_current_user, require_permission
from app.db import get_db
from app.models import Repository, Scan, User
from app.schemas.finding import FindingOut
from app.schemas.scan import (
    AnalyzeRequest,
    AnalyzeResponse,
    GradeOut,
    ScanOut,
    ScannerFinding,
    TargetScanRequest,
    TargetScanResponse,
)
from app.services.external_scanners import which_scanner
from app.services.github import GitHubError
from app.services.scan_runner import run_scan
from app.services.scanner import analyze_code, grade_for, risk_score
from app.services.audit import record_audit

SCANNER_NAMES = ("semgrep", "trivy", "gitleaks", "checkov", "zaproxy")

router = APIRouter(prefix="/scans", tags=["scans"])


@router.get("/scanners", response_model=dict[str, bool], tags=["scans"])
def list_scanners() -> dict[str, bool]:
    return {name: bool(which_scanner(name)) for name in SCANNER_NAMES}


@router.post(
    "/target",
    response_model=TargetScanResponse,
    status_code=status.HTTP_202_ACCEPTED,
    tags=["scans"],
)
def start_target_scan(
    payload: TargetScanRequest,
    background: BackgroundTasks,
    request: Request,
    db: Session = Depends(get_db),
    user: User = Depends(require_permission("repo:write")),
) -> TargetScanResponse:
    target_type = (payload.target_type or "").lower()
    target_value = (payload.target_value or "").strip()
    if not target_value:
        raise HTTPException(status_code=422, detail="target_value is required.")
    if target_type not in {"source", "repository", "upload", "web", "api", "image", "network"}:
        raise HTTPException(status_code=422, detail="Unsupported target_type.")

    provider_map = {
        "source": "local",
        "repository": "local",
        "upload": "local",
        "web": "web",
        "api": "api",
        "image": "image",
        "network": "network",
    }
    provider = provider_map[target_type]
    name = Path(target_value).name if provider == "local" else target_value

    repository = db.scalar(
        select(Repository).where(
            Repository.user_id == user.id,
            Repository.provider == provider,
            Repository.full_name == target_value,
        )
    )
    if repository is None:
        repository = Repository(
            user_id=user.id,
            provider=provider,
            full_name=target_value,
            name=name or target_value,
            org="",
            branch="main",
            status="scanning",
        )
        db.add(repository)
        db.commit()
        db.refresh(repository)
    else:
        repository.status = "scanning"
        db.add(repository)
        db.commit()
        db.refresh(repository)

    scan = Scan(
        repository_id=repository.id,
        triggered_by=user.id,
        status="queued",
    )
    db.add(scan)
    db.commit()
    db.refresh(scan)
    background.add_task(run_scan, scan.id, payload.engines, payload.authorized)
    record_audit(
        db,
        actor=user,
        action="scan.start",
        target_type="scan",
        target_id=scan.id,
        detail={
            "repositoryId": repository.id,
            "provider": provider,
            "targetType": target_type,
            "targetValue": target_value,
        },
        request=request,
    )
    return TargetScanResponse(scan_id=scan.id, status="queued")


def _owned_scan(db: Session, user: User, scan_id: str) -> Scan:
    scan = db.scalar(
        select(Scan)
        .join(Repository, Scan.repository_id == Repository.id)
        .where(Scan.id == scan_id, Repository.user_id == user.id)
    )
    if scan is None:
        raise HTTPException(status_code=404, detail="Scan not found.")
    return scan


@router.post("/analyze", response_model=AnalyzeResponse)
def analyze_snippet(
    payload: AnalyzeRequest,
    _: User = Depends(get_current_user),
) -> AnalyzeResponse:
    results = analyze_code(payload.code, payload.file_path or "snippet")
    score = risk_score(results)
    return AnalyzeResponse(
        findings=[ScannerFinding.model_validate(item.as_dict()) for item in results],
        risk=score,
        grade=GradeOut(**grade_for(score)),
    )


@router.get("", response_model=list[ScanOut])
def list_scans(
    repository_id: str | None = Query(default=None, alias="repositoryId"),
    limit: int = Query(default=50, ge=1, le=200),
    db: Session = Depends(get_db),
    user: User = Depends(get_current_user),
) -> list[Scan]:
    stmt = (
        select(Scan)
        .join(Repository, Scan.repository_id == Repository.id)
        .where(Repository.user_id == user.id)
        .order_by(Scan.created_at.desc())
        .limit(limit)
    )
    if repository_id:
        stmt = stmt.where(Scan.repository_id == repository_id)
    return list(db.scalars(stmt))


@router.get("/{scan_id}", response_model=ScanOut)
def get_scan(
    scan_id: str,
    db: Session = Depends(get_db),
    user: User = Depends(get_current_user),
) -> Scan:
    return _owned_scan(db, user, scan_id)


@router.get("/{scan_id}/findings", response_model=list[FindingOut])
def scan_findings(
    scan_id: str,
    db: Session = Depends(get_db),
    user: User = Depends(get_current_user),
) -> list[FindingOut]:
    scan = _owned_scan(db, user, scan_id)
    return [FindingOut.model_validate(finding) for finding in scan.findings]
