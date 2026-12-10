from fastapi import APIRouter, Depends

from app.api.deps import get_current_user
from app.core.config import settings
from app.models import User
from app.schemas.phishing import PhishingAnalyzeRequest, PhishingAnalyzeResponse
from app.services.assistant import generate_reply
from app.services.phishing import analyze_email_or_url


router = APIRouter()


def _ai_phishing_analysis(text: str, url: str | None) -> dict:
    """Use the local AI to detect subtle phishing cues (lookalike URLs, urgency, etc.)."""
    if not settings.ai_enabled:
        return {}
    try:
        prompt = f"""Analyze this email/message for phishing. Text: "{text}". URL: "{url or ''}".
Look for: (1) URLs where a single letter/number is changed (e.g., paypa1.com vs paypal.com), (2) brand impersonation, (3) urgency/credential harvesting language, (4) suspicious TLDs, (5) link shorteners.
Return ONLY valid JSON with keys: verdict (Low Risk/Caution Advised/Suspicious/Likely Phishing), risk_score (0-100), indicators (array of {{value, reason, severity}}), recommendations (array of strings).
No markdown, no explanation, just JSON."""
        reply = generate_reply(
            [
                {"role": "system", "content": "You are Aegis Assistant, a security-focused AI."},
                {"role": "user", "content": prompt},
            ],
            page="/phishing",
            workspace=None,
        )
        import json
        try:
            return json.loads(reply)
        except Exception:
            return {}
    except Exception:
        return {}


@router.post("/phishing/analyze", response_model=PhishingAnalyzeResponse)
def analyze(payload: PhishingAnalyzeRequest, _: User = Depends(get_current_user)) -> PhishingAnalyzeResponse:
    result = analyze_email_or_url(payload.text, payload.url)

    # AI enhancement for subtle detection (lookalike URLs, hidden cues)
    ai = _ai_phishing_analysis(payload.text, payload.url)
    ai_indicators = ai.get("indicators", [])
    ai_recommendations = ai.get("recommendations", [])

    # Merge AI indicators into existing list (avoid exact duplicates)
    existing_values = {i.get("value") for i in result.indicators}
    for ind in ai_indicators:
        val = ind.get("value", "")
        if val and val not in existing_values:
            result.indicators.append(ind)
            existing_values.add(val)
            if ind.get("severity") == "high":
                result.summary["highSeverity"] = result.summary.get("highSeverity", 0) + 1

    # Merge AI recommendations
    for rec in ai_recommendations:
        if rec and rec not in result.recommendations:
            result.recommendations.append(rec)

    # Adjust score/verdict upward if AI detected serious issues
    ai_score = ai.get("risk_score", 0)
    if ai_score > result.score:
        result.score = min(100, ai_score)
        if result.score >= 70:
            result.verdict, result.risk_level = "Likely Phishing", "critical"
        elif result.score >= 45:
            result.verdict, result.risk_level = "Suspicious", "high"
        elif result.score >= 25:
            result.verdict, result.risk_level = "Caution Advised", "medium"
        else:
            result.verdict, result.risk_level = "Low Risk", "low"

    return PhishingAnalyzeResponse(
        score=result.score,
        verdict=result.verdict,
        risk_level=result.risk_level,
        findings=[{"type": f["type"], "severity": f["severity"], "detail": f["detail"]} for f in result.findings],
        recommendations=result.recommendations,
        emails=result.emails,
        urls=result.urls,
        indicators=result.indicators,
        summary=result.summary,
    )
