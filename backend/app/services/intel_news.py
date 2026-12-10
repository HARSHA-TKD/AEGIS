from __future__ import annotations

import logging
import re
from datetime import datetime, timezone
from email.utils import parsedate_to_datetime
from html import unescape
from urllib.parse import urlparse
from xml.etree import ElementTree

import httpx
from sqlalchemy import desc, func, or_, select
from sqlalchemy.orm import Session

from app.db import new_id, utcnow
from app.models import IntelNews

logger = logging.getLogger(__name__)

FEEDS = [
    ("CISA Advisories", "https://www.cisa.gov/cybersecurity-advisories/all.xml", ["advisory", "government"]),
    ("The Hacker News", "https://feeds.feedburner.com/TheHackersNews", ["news"]),
    ("BleepingComputer", "https://www.bleepingcomputer.com/feed/", ["news"]),
    ("KrebsOnSecurity", "https://krebsonsecurity.com/feed/", ["analysis"]),
]

USER_AGENT = "AEGIS/1.0 (+https://opencode.ai) security-news"


def _text(element: ElementTree.Element | None, *names: str) -> str:
    if element is None:
        return ""
    for name in names:
        child = element.find(name)
        if child is not None and child.text:
            return unescape(child.text.strip())
        for node in element.iter():
            if node.tag.lower().endswith(name.lower()) and node.text:
                return unescape(node.text.strip())
    return ""


def _parse_date(value: str) -> datetime:
    if not value:
        return utcnow()
    try:
        parsed = parsedate_to_datetime(value)
        if parsed.tzinfo is None:
            return parsed.replace(tzinfo=timezone.utc)
        return parsed.astimezone(timezone.utc)
    except Exception:
        pass
    try:
        parsed = datetime.fromisoformat(value.replace("Z", "+00:00"))
        return parsed if parsed.tzinfo else parsed.replace(tzinfo=timezone.utc)
    except Exception:
        return utcnow()


def _strip_html(value: str) -> str:
    cleaned = re.sub(r"<[^>]+>", " ", value or "", flags=re.S)
    cleaned = unescape(cleaned)
    return re.sub(r"\s+", " ", cleaned).strip()[:600]


def _item_link(item: ElementTree.Element) -> str:
    link = item.findtext("link")
    if link and link.strip():
        return link.strip()
    for node in item.iter():
        if node.tag.lower().endswith("link"):
            href = node.attrib.get("href")
            if href:
                return href.strip()
            if node.text and node.text.strip().startswith("http"):
                return node.text.strip()
    return ""


def _parse_feed(xml_text: str, source: str, default_tags: list[str]) -> list[dict]:
    root = ElementTree.fromstring(xml_text)
    items: list[dict] = []
    candidates = [node for node in root.iter() if node.tag.lower().endswith("item") or node.tag.lower().endswith("entry")]
    for node in candidates:
        title = _text(node, "title")
        url = _item_link(node)
        summary = _strip_html(_text(node, "description", "summary", "content"))
        published_raw = _text(node, "pubDate", "published", "updated", "dc:date")
        guid = _text(node, "guid", "id") or url or f"{source}:{title}"
        if not title or not url:
            continue
        parsed = urlparse(url)
        if parsed.scheme not in {"http", "https"}:
            continue
        items.append(
            {
                "guid": guid[:512],
                "source": source,
                "title": title[:500],
                "url": url,
                "summary": summary,
                "published_at": _parse_date(published_raw),
                "tags": list(default_tags),
            }
        )
    return items


def sync_intel_news(db: Session, limit_per_feed: int = 12) -> dict:
    fetched = created = updated = 0
    errors: list[str] = []
    with httpx.Client(timeout=20, headers={"User-Agent": USER_AGENT}, follow_redirects=True) as client:
        for source, url, tags in FEEDS:
            try:
                response = client.get(url)
                response.raise_for_status()
                entries = _parse_feed(response.text, source, tags)[:limit_per_feed]
            except Exception as exc:
                logger.warning("Intel news sync failed for %s: %s", source, exc)
                errors.append(source)
                continue
            fetched += len(entries)
            for entry in entries:
                row = db.scalar(select(IntelNews).where(IntelNews.guid == entry["guid"]))
                if row is None:
                    row = IntelNews(id=new_id(), guid=entry["guid"])
                    db.add(row)
                    created += 1
                else:
                    updated += 1
                row.source = entry["source"]
                row.title = entry["title"]
                row.url = entry["url"]
                row.summary = entry["summary"]
                row.published_at = entry["published_at"]
                row.fetched_at = utcnow()
                row.tags = entry["tags"]
    db.commit()
    return {"created": created, "updated": updated, "fetched": fetched, "errors": errors, "status": "ok"}


def list_intel_news(db: Session, *, q: str | None = None, source: str | None = None, limit: int = 24) -> list[IntelNews]:
    stmt = select(IntelNews).order_by(desc(IntelNews.published_at)).limit(limit)
    if source:
        stmt = stmt.where(IntelNews.source == source)
    if q:
        like = f"%{q.strip()}%"
        stmt = stmt.where(or_(IntelNews.title.ilike(like), IntelNews.summary.ilike(like), IntelNews.source.ilike(like)))
    return list(db.scalars(stmt))


def news_sources(db: Session) -> list[str]:
    return [row[0] for row in db.execute(select(IntelNews.source).group_by(IntelNews.source).order_by(func.count().desc()))]
