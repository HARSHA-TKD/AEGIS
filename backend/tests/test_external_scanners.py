from fastapi.testclient import TestClient

from app.main import app
from app.services.external_scanners import (
    ExternalScannerError,
    _parse_checkov,
    _parse_gitleaks,
    _parse_semgrep,
    _parse_trivy_fs,
    _parse_zap,
    combined_findings,
    run_scanners,
    scanners_for_target,
)


def test_scanner_status_endpoint() -> None:
    with TestClient(app) as client:
        response = client.get("/api/scans/scanners")
    assert response.status_code == 200
    body = response.json()
    for name in ("semgrep", "trivy", "gitleaks", "checkov", "zaproxy"):
        assert name in body
        assert isinstance(body[name], bool)


def test_target_scan_endpoint_accepts_request_body() -> None:
    with TestClient(app) as client:
        login = client.post(
            "/api/auth/login",
            json={"email": "operator@aegis.dev", "password": "aegis-demo-2026"},
        )
        headers = {"Authorization": f"Bearer {login.json()['accessToken']}"}
        response = client.post(
            "/api/scans/target",
            headers=headers,
            json={
                "targetType": "source",
                "targetValue": "/tmp/aegis-scans",
                "engines": ["definitely-not-a-scanner"],
            },
        )
    assert response.status_code == 202, response.text
    assert response.json()["scanId"]


def test_scanners_for_target_source() -> None:
    assert set(scanners_for_target("repository")) == {"semgrep", "trivy", "gitleaks", "checkov"}
    assert set(scanners_for_target("local")) == {"semgrep", "trivy", "gitleaks", "checkov"}


def test_scanners_for_target_image() -> None:
    assert scanners_for_target("image") == ["trivy"]


def test_scanners_for_target_web_requires_authorization() -> None:
    assert scanners_for_target("web", authorized=False) == []
    assert scanners_for_target("api", authorized=True) == ["zaproxy"]


def test_missing_scanners_record_errors_without_findings() -> None:
    executions = run_scanners(workspace="/tmp/aegis-scans", target_type="repository", target="/tmp/aegis-scans", engines=["definitely-not-a-scanner"])
    assert executions
    assert all(execution.error for execution in executions)
    assert combined_findings(executions) == []


def test_semgrep_parser_clean_and_findings() -> None:
    empty = _parse_semgrep('{"results": []}', "example.ts")
    assert empty == []

    sample = '{"results": [{"rule_id":"rce-eval","check_id":"rce-eval","path":"example.ts","start":{"line":3},"extra":{"severity":"critical","message":"eval() found","metadata":{"cwe":"CWE-95","confidence":96,"impact":"RCE","fix":"remove eval","tags":["rce"]},"lines":"eval(x);"}}]}'
    findings = _parse_semgrep(sample, "example.ts")
    assert len(findings) == 1
    assert findings[0].scanner == "semgrep"
    assert findings[0].severity == "critical"
    assert findings[0].cwe == "CWE-95"
    assert findings[0].file_path == "example.ts"
    assert findings[0].line == 3


def test_trivy_parser_clean_and_findings() -> None:
    empty = _parse_trivy_fs('{"Results": []}', ".")
    assert empty == []

    sample = '{"Results": [{"Target":".","Vulnerabilities":[{"VulnerabilityID":"CVE-2024-1234","Severity":"HIGH","Title":"lodash prototype pollution","PkgPath":"lodash","InstalledVersion":"4.17.20","FixedVersion":"4.17.21","Description":"bad"}],"Misconfigurations":[{"MisconfigurationID":"TRIVY-CONFIG","Severity":"MEDIUM","Title":"public bucket","Description":"open","PrimaryLineNumber":2,"Fix":"make private"}],"Secrets":[{"RuleID":"secret-rule","Severity":"HIGH","Title":"AWS key","FilePath":"secrets.env","StartLine":5,"Match":"AKIA...","Description":"leaked key"}]}]}'
    findings = _parse_trivy_fs(sample, ".")
    assert len(findings) == 3
    assert all(finding.scanner == "trivy" for finding in findings)
    assert findings[0].severity == "high"
    assert findings[1].severity == "medium"
    assert findings[2].severity == "high"


def test_gitleaks_parser_clean_and_findings() -> None:
    empty = _parse_gitleaks("[]", ".")
    assert empty == []

    sample = '[{"RuleID":"aws-secret","Severity":"high","File":"secrets.env","StartLine":2,"Match":"AKIAIOSFODNN7EXAMPLE","Description":"AWS key","Title":"AWS access key"}]'
    findings = _parse_gitleaks(sample, ".")
    assert len(findings) == 1
    assert findings[0].scanner == "gitleaks"
    assert findings[0].severity == "high"
    assert findings[0].cwe == "CWE-798"


def test_checkov_parser_clean_and_findings() -> None:
    empty = _parse_checkov('{"results": {"failed_checks": []}}', ".")
    assert empty == []

    sample = '{"results": {"failed_checks": [{"check_id":"CKV_AWS_1","check_name":"Ensure S3 bucket has encryption","check_result":{"severity":"high"},"file_path":"main.tf","file_line":4,"code_block":["resource aws_s3_bucket b {}"],"resource":"aws_s3_bucket.b"}]}}'
    findings = _parse_checkov(sample, ".")
    assert len(findings) == 1
    assert findings[0].scanner == "checkov"
    assert findings[0].severity == "high"
    assert findings[0].file_path == "main.tf"


def test_checkov_parser_handles_nested_code_block() -> None:
    sample = '{"results": {"failed_checks": [{"check_id":"CKV_AWS_260","check_name":"Public ingress","check_result":{"severity":"high"},"file_path":"main.tf","file_line":7,"code_block":[[7,"cidr_blocks = [\\"0.0.0.0/0\\"]"]]}]}}'
    findings = _parse_checkov(sample, ".")
    assert len(findings) == 1
    assert "0.0.0.0/0" in findings[0].snippet


def test_zap_parser_clean_and_findings() -> None:
    empty = _parse_zap('{"alerts": []}', "http://localhost")
    assert empty == []

    sample = '{"alerts": [{"pluginId":"10001","alert":"XSS","risk":"High","confidence":"High","uri":"http://localhost/search","evidence":"<script>","description":"reflected XSS","impact":"session theft","solution":"sanitize output","cweid":"79"}]}'
    findings = _parse_zap(sample, "http://localhost")
    assert len(findings) == 1
    assert findings[0].scanner == "zaproxy"
    assert findings[0].severity == "high"
    assert findings[0].cwe == "79"


def test_external_scanner_error_is_not_a_finding() -> None:
    try:
        raise ExternalScannerError("semgrep", "not installed")
    except ExternalScannerError as exc:
        assert exc.scanner == "semgrep"
        assert "not installed" in exc.message
