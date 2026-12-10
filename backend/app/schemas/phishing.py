from pydantic import Field

from app.schemas.common import CamelModel


class PhishingAnalyzeRequest(CamelModel):
    text: str = Field(default="")
    url: str | None = None


class PhishingFinding(CamelModel):
    type: str
    severity: str
    detail: str


class PhishingIndicator(CamelModel):
    kind: str
    value: str
    severity: str
    reasons: list[str]


class PhishingAnalyzeResponse(CamelModel):
    score: int
    verdict: str
    risk_level: str
    findings: list[PhishingFinding]
    recommendations: list[str]
    emails: list[str]
    urls: list[str]
    indicators: list[PhishingIndicator]
    summary: dict
