from __future__ import annotations

import html
import ipaddress
import re
from dataclasses import dataclass, field
from urllib.parse import urlparse

# ---------------------------------------------------------------------------
# Expanded threat intelligence lists
# ---------------------------------------------------------------------------
SUSPICIOUS_TLDS = {
    "xyz", "top", "click", "gq", "ml", "cf", "tk", "buzz", "work", "rest", "fit",
    "loan", "win", "club", "site", "online", "vip", "store", "shop", "bid",
    "date", "review", "download", "stream", "racing", "party", "country",
    "science", "trade", "tech", "wang", "ren", "men", "pw", "cricket",
    "accountant", "faith", "download", "stream", "racing", "party",
    "gdn", "men", "pw", "review", "trade", "science", "tech",
}
SHORTENERS = {
    "bit.ly", "tinyurl.com", "t.co", "goo.gl", "rb.gy", "ow.ly", "is.gd",
    "buff.ly", "cutt.ly", "rebrand.ly", "shorturl.at", "tiny.cc", "adf.ly",
    "bit.do", "bitly.com", "tiny.cc", "cutt.us", "reurl.cc", "shrtco.de",
    "short.gy", "tinyurl.com", "ow.ly", "po.st", "trib.al", "snip.ly",
    "clk.im", "cutwin.com", "shrtfly.com", "exe.io", "shorte.st",
}
OFFICIAL_DOMAINS = {
    "paypal": {"paypal.com", "paypal.co.uk", "paypal.com.au", "paypal.ca"},
    "microsoft": {"microsoft.com", "office.com", "live.com", "outlook.com",
                  "office365.com", "microsoftonline.com", "windows.com"},
    "google": {"google.com", "googlemail.com", "google.co.uk", "google.ca",
               "google.com.au", "gmail.com", "youtube.com", "googleapis.com"},
    "apple": {"apple.com", "icloud.com", "apple.co.uk", "apple.ca",
              "apple.com.au", "me.com", "mac.com"},
    "amazon": {"amazon.com", "amazon.co.uk", "amazon.ca", "amazon.com.au",
               "amazon.de", "amazon.fr", "aws.amazon.com", "amazon.in"},
    "netflix": {"netflix.com", "netflix.co.uk", "netflix.ca", "netflix.com.au"},
    "facebook": {"facebook.com", "fb.com", "facebook.co.uk", "facebook.ca",
                 "facebook.com.au", "messenger.com"},
    "instagram": {"instagram.com", "instagram.co.uk", "instagram.ca",
                  "instagram.com.au"},
    "chase": {"chase.com", "chase.co.uk", "chase.ca"},
    "wellsfargo": {"wellsfargo.com", "wellsfargo.co.uk", "wellsfargo.ca"},
    "dropbox": {"dropbox.com", "dropbox.co.uk", "dropbox.ca"},
    "adobe": {"adobe.com", "adobe.co.uk", "adobe.ca", "adobe.com.au"},
    "docusign": {"docusign.com", "docusign.co.uk", "docusign.ca"},
    "irs": {"irs.gov", "irs.gov.uk"},
    "dhl": {"dhl.com", "dhl.co.uk", "dhl.ca", "dhl.com.au"},
    "fedex": {"fedex.com", "fedex.co.uk", "fedex.ca", "fedex.com.au"},
    "bank": {"bankofamerica.com", "hsbc.com", "barclays.com", "santander.com",
             "lloydsbank.com", "nationwide.co.uk", "natwest.com"},
}
BANK_KEYWORDS = {"bank", "chase", "wellsfargo", "hsbc", "barclays", "santander",
                 "lloyds", "nationwide", "natwest", "irs", "irs.gov"}
EMAIL_RE = re.compile(r"[a-z0-9._%+-]+@[a-z0-9.-]+\.[a-z]{2,}", re.I)
URL_RE = re.compile(r"(?:https?|hxxp|hxxps|ftp|www\.)[^\s<>\"')\]}]+", re.I)
SENSITIVE_PATH_RE = re.compile(r"(login|signin|verify|password|account|update|secure|reset|confirm|activate|unlock|suspend)", re.I)
URL_ENCODED_RE = re.compile(r"%[0-9a-fA-F]{2}")
PUNYCODE_RE = re.compile(r"xn--")
HOMOGLYPH_MAP = {
    "a": "а", "b": "Ь", "c": "с", "d": "ԁ", "e": "е", "f": "Ғ", "g": "ɡ",
    "h": "հ", "i": "і", "j": "Ј", "k": "κ", "l": "l", "m": "м", "n": "п",
    "o": "о", "p": "р", "q": "ԛ", "r": "г", "s": "ѕ", "t": "т", "u": "υ",
    "v": "ѵ", "w": "ԝ", "x": "х", "y": "у", "z": "ᴢ",
}
BRAND_IMPERSONATION_PATTERNS = [
    r"(paypal|microsoft|apple|amazon|netflix|facebook|instagram|chase|wellsfargo|dropbox|adobe|docusign|irs|dhl|fedex|bank|hsbc|barclays|santander|lloyds|nationwide|natwest)",
    r"(verify|suspend|locked|confirm|activate|unlock|security|alert|warning|urgent|immediate)",
    r"(login|signin|password|credential|account|reset|verify|update)",
]
URL_SHORTENER_PATH_RE = re.compile(r"/[a-zA-Z0-9]{6,12}$")


@dataclass
class PhishingResult:
    score: int
    verdict: str
    risk_level: str
    findings: list[dict]
    recommendations: list[str]
    emails: list[str] = field(default_factory=list)
    urls: list[str] = field(default_factory=list)
    indicators: list[dict] = field(default_factory=list)
    summary: dict = field(default_factory=dict)


def _dedupe(values: list[str]) -> list[str]:
    seen: set[str] = set()
    result: list[str] = []
    for value in values:
        key = value.strip()
        if key and key.lower() not in seen:
            seen.add(key.lower())
            result.append(key)
    return result


def _normalize_url(value: str) -> str:
    cleaned = html.unescape(value).strip()
    cleaned = re.sub(r"\[\.\]", ".", cleaned, flags=re.I)
    cleaned = re.sub(r"\(\.\)", ".", cleaned, flags=re.I)
    cleaned = re.sub(r"\[:\]", ":", cleaned, flags=re.I)
    cleaned = re.sub(r"^hxxps://", "https://", cleaned, flags=re.I)
    cleaned = re.sub(r"^hxxp://", "http://", cleaned, flags=re.I)
    cleaned = cleaned.rstrip(".,;:!?)]}>\"'")
    if cleaned.lower().startswith("www."):
        cleaned = f"https://{cleaned}"
    return cleaned


def extract_emails(text: str) -> list[str]:
    return _dedupe([match.group(0) for match in EMAIL_RE.finditer(text or "")])


def extract_urls(text: str, explicit_url: str | None = None) -> list[str]:
    candidates = [match.group(0) for match in URL_RE.finditer(text or "")]
    if explicit_url:
        candidates.insert(0, explicit_url)
    return _dedupe([_normalize_url(candidate) for candidate in candidates])


def _is_homoglyph(host: str) -> bool:
    """Detect if a host uses lookalike characters from non-Latin scripts."""
    for ascii_char, lookalike in HOMOGLYPH_MAP.items():
        if lookalike in host:
            return True
    return False


def _has_punycode(host: str) -> bool:
    """Detect IDN homoglyph attacks via punycode encoding."""
    return bool(PUNYCODE_RE.search(host))


def _has_url_encoding(value: str) -> bool:
    """Detect obfuscated URLs using percent-encoding."""
    return bool(URL_ENCODED_RE.search(value))


def _is_subdomain_abuse(host: str, brand: str) -> bool:
    """Detect brand.name.evil.com patterns."""
    parts = host.split(".")
    if len(parts) < 3:
        return False
    # Check if brand appears as a subdomain (not the registrable domain)
    for i in range(len(parts) - 2):
        if parts[i].lower() == brand.lower():
            return True
    return False


def analyze_email_or_url(text: str, url: str | None = None) -> PhishingResult:
    findings: list[dict] = []
    seen_findings: set[tuple[str, str, str]] = set()
    indicators: list[dict] = []
    score = 0
    content = (text or "").lower()

    emails = extract_emails(text or "")
    urls = extract_urls(text or "", url)

    def add_finding(kind: str, severity: str, detail: str, points: int, value: str | None = None) -> None:
        nonlocal score
        key = (kind, severity, detail)
        if key in seen_findings:
            return
        seen_findings.add(key)
        findings.append({"type": kind, "severity": severity, "detail": detail})
        score += points
        if value:
            existing = next((item for item in indicators if item["value"] == value), None)
            if existing is not None:
                existing["reasons"].append(detail)
                if severity in {"high", "medium"}:
                    existing["severity"] = severity
                return
        indicators.append(
            {
                "kind": kind,
                "value": value or detail,
                "severity": severity,
                "reasons": [detail],
            }
        )

    # ---------------- Email analysis ----------------
    for address in emails:
        domain = address.rsplit("@", 1)[-1].lower()
        tld = domain.rsplit(".", 1)[-1]
        if tld in SUSPICIOUS_TLDS:
            add_finding("email", "medium", f"Email address uses suspicious domain: {domain}", 8, address)
        else:
            indicators.append(
                {
                    "kind": "email",
                    "value": address,
                    "severity": "low",
                    "reasons": ["Email address found in message"],
                }
            )

    # ---------------- URL analysis ----------------
    for candidate in urls:
        has_encoding = _has_url_encoding(candidate)
        try:
            parsed = urlparse(candidate)
            host = (parsed.hostname or parsed.netloc).lower().rstrip(".")
            credentials = parsed.username or ""
        except ValueError:
            add_finding("url", "medium", f"Malformed URL could not be parsed safely: {candidate}", 10, candidate)
            continue

        reasons: list[str] = []
        if credentials or "@" in parsed.netloc:
            add_finding("url", "high", "URL contains credentials before the host", 18, candidate)
            reasons.append("credentials in authority")
        if not host:
            add_finding("url", "medium", f"URL has no recognizable host: {candidate}", 10, candidate)
            continue
        try:
            ipaddress.ip_address(host)
            add_finding("url", "high", f"URL uses raw IP address: {host}", 18, candidate)
            reasons.append("raw IP host")
        except ValueError:
            pass
        if any(ord(char) > 127 for char in host):
            add_finding("url", "high", f"URL host contains non-ASCII characters: {host}", 20, candidate)
            reasons.append("non-ASCII host")
        if _is_homoglyph(host):
            add_finding("url", "high", f"URL host uses lookalike/homoglyph characters: {host}", 20, candidate)
            reasons.append("homoglyph characters")
        if _has_punycode(host):
            add_finding("url", "high", f"URL host uses punycode/IDN: {host}", 18, candidate)
            reasons.append("punycode IDN")
        if _has_url_encoding(candidate):
            add_finding("url", "medium", f"URL contains percent-encoded characters: {candidate}", 10, candidate)
            reasons.append("URL encoding obfuscation")
        if host in SHORTENERS or any(host.endswith(f".{item}") for item in SHORTENERS):
            add_finding("url", "high", f"URL uses link shortener: {host}", 22, candidate)
            reasons.append("link shortener")
        tld = host.rsplit(".", 1)[-1]
        if tld in SUSPICIOUS_TLDS:
            add_finding("url", "medium", f"Suspicious TLD: .{tld}", 10, candidate)
            reasons.append("suspicious TLD")
        lookalike = host.replace("0", "o").replace("1", "l").replace("rn", "m").replace("ii", "l")
        for brand, official in OFFICIAL_DOMAINS.items():
            host_is_official = any(host == domain or host.endswith(f".{domain}") for domain in official)
            brand_in_host = brand in host or brand in lookalike
            if brand_in_host and not host_is_official:
                add_finding("url", "high", f"Possible brand impersonation: {host}", 24, candidate)
                reasons.append("brand impersonation")
                break
            if _is_subdomain_abuse(host, brand) and not host_is_official:
                add_finding("url", "high", f"Possible subdomain brand impersonation: {host}", 22, candidate)
                reasons.append("subdomain brand abuse")
                break
        if SENSITIVE_PATH_RE.search(f"{parsed.path}?{parsed.query}"):
            add_finding("url", "medium", "URL path requests account or credential action", 9, candidate)
            reasons.append("credential action path")
        if parsed.scheme == "http":
            add_finding("url", "low", "URL does not use HTTPS", 4, candidate)
            reasons.append("no HTTPS")
        # Check for password-like patterns in URL path
        if re.search(r"(password|pass|pwd|token|secret|key)", parsed.path, re.I):
            add_finding("url", "medium", "URL path contains credential-related keywords", 8, candidate)
            reasons.append("credential keywords in path")
        if URL_SHORTENER_PATH_RE.search(parsed.path):
            add_finding("url", "medium", "URL uses suspicious shortened path", 6, candidate)
            reasons.append("shortened path pattern")
        if not reasons:
            indicators.append(
                {
                    "kind": "url",
                    "value": candidate,
                    "severity": "low",
                    "reasons": [f"Parsed host: {host}"],
                }
            )

    # ---------------- Text analysis ----------------
    if re.search(r"(urgent|immediate|suspend|verify|password|login|update.*account|click.*now|wire.*transfer|gift.*card|act now|limited time|expire|final notice|action required)", content):
        add_finding("text", "medium", "Urgency or credential-harvesting language detected", 12)
    if re.search(r"(paypal|microsoft|apple|amazon|irs|dhl|fedex|bank|chase|wellsfargo|bank of america|hsbc|barclays|santander|lloyds|nationwide|natwest).{0,100}(verify|suspend|locked|confirm|update|secure|reset|unlock|action required)", content):
        add_finding("text", "high", "Brand and account-action combination is a common phishing pattern", 15)
    if emails and urls:
        add_finding("text", "low", "Sender-like email address and external link appear together", 5)
    if re.search(r"([a-z0-9._%+-]+@[a-z0-9.-]+\.[a-z]{2,}).{0,120}(login|verify|password|reset|confirm|account)", content):
        add_finding("text", "medium", "Email address paired with credential language", 10)
    if re.search(r"(attachment|\.exe|\.zip|\.html|\.scr|\.pdf|\.doc|\.docx|\.xls|\.xlsx|\.zip|\.rar|\.7z|\.iso|\.img|\.dmg|\.pkg|\.deb|\.rpm|\.msi|\.vbs|\.js|\.jar|\.bat|\.cmd|\.ps1|\.sh|\.py|\.rb|\.pl|\.cgi|\.asp|\.aspx|\.php|\.jsp|\.cfm|\.swf|\.flv|\.mov|\.avi|\.mp4|\.mp3|\.wav|\.ogg|\.zip|\.rar|\.7z|\.tar|\.gz|\.bz2|\.xz|\.zip|\.rar|\.7z|\.tar|\.gz|\.bz2|\.xz).{0,120}(click|open|download|install|run|execute)", content):
        add_finding("attachment", "high", "Suspicious attachment reference", 16)
    if re.search(r"(click here|verify now|act now|limited time|expire soon|final notice|action required|confirm identity|update payment|security alert|unusual activity|login attempt|password reset|account verification)", content):
        add_finding("text", "medium", "Social engineering language detected", 10)
    if re.search(r"(bitcoin|btc|ethereum|eth|crypto|cryptocurrency|wallet|invest|profit|guaranteed|earn money|make money fast|work from home|millionaire|lottery|prize|winner|congratulations|inheritance|prince|nigeria|africa|beneficiary|transfer|wire|western union|moneygram)", content):
        add_finding("text", "medium", "Financial scam / advance-fee fraud language detected", 12)
    if re.search(r"(free|gift|prize|winner|congratulations|you won|claim now|no cost|100% free|risk free|no obligation|no credit card|no purchase necessary)", content):
        add_finding("text", "low", "Too-good-to-be-true offer language detected", 6)

    score = min(100, score)

    if score >= 70:
        verdict, risk_level = "Likely Phishing", "critical"
    elif score >= 45:
        verdict, risk_level = "Suspicious", "high"
    elif score >= 25:
        verdict, risk_level = "Caution Advised", "medium"
    else:
        verdict, risk_level = "Low Risk", "low"

    recommendations: list[str] = []
    if score >= 25:
        recommendations.append("Do not click links or download attachments from this message")
        recommendations.append("Verify the request through the official website or app")
    if score >= 45:
        recommendations.append("Report the message to your email provider or security team")
        recommendations.append("Check login activity if credentials were entered")
    if urls:
        recommendations.append("Inspect each parsed URL before opening it; type the official address yourself")
    if not findings:
        recommendations.append("No obvious phishing indicators found, but stay cautious")

    return PhishingResult(
        score=score,
        verdict=verdict,
        risk_level=risk_level,
        findings=findings,
        recommendations=recommendations,
        emails=emails,
        urls=urls,
        indicators=indicators,
        summary={
            "emails": len(emails),
            "urls": len(urls),
            "indicators": len(indicators),
            "highSeverity": sum(1 for item in indicators if item["severity"] == "high"),
        },
    )
