"""Generate a small static digest from RSS feeds for GitHub Actions."""

from datetime import datetime, timezone
from email.utils import parsedate_to_datetime
from pathlib import Path
import json
import re
import urllib.request
import xml.etree.ElementTree as ET
from html import unescape

ROOT = Path(__file__).resolve().parents[1]
OUTPUT = ROOT / "data" / "today.json"
FEEDS = [
    ("科技", "少数派", "https://sspai.com/feed"),
    ("科技", "36氪", "https://36kr.com/feed"),
    ("国际", "BBC World", "https://feeds.bbci.co.uk/news/world/rss.xml"),
]


def clean(value):
    return unescape(re.sub(r"<[^>]+>", "", value or "")).strip()


def parse_time(value):
    try:
        return parsedate_to_datetime(value).astimezone(timezone.utc).isoformat()
    except (TypeError, ValueError, OverflowError):
        return datetime.now(timezone.utc).isoformat()


def fetch(feed):
    category, source, url = feed
    request = urllib.request.Request(url, headers={"User-Agent": "TurtleNews/1.0"})
    with urllib.request.urlopen(request, timeout=20) as response:
        root = ET.fromstring(response.read())
    stories = []
    items = root.findall(".//item") or root.findall(".//{*}entry")
    for item in items[:5]:
        title = clean(item.findtext("title") or item.findtext("{*}title"))
        link = (item.findtext("link") or item.findtext("{*}link") or "").strip()
        if not link:
            link_node = item.find("{*}link")
            if link_node is not None:
                link = link_node.attrib.get("href", "")
        summary = clean(item.findtext("description") or item.findtext("{*}summary") or item.findtext("{*}content"))[:260]
        published = parse_time(item.findtext("pubDate") or item.findtext("{*}published") or item.findtext("{*}updated"))
        if title and link:
            stories.append({
                "category": category,
                "time": published[11:16],
                "title": title,
                "summary": summary or "打开原文查看完整报道。",
                "source": source,
                "url": link,
                "_published": published,
            })
    return stories


def main():
    stories = []
    for feed in FEEDS:
        try:
            stories.extend(fetch(feed))
        except Exception as error:
            print(f"Skipping {feed[1]}: {error}")

    stories.sort(key=lambda story: story["_published"], reverse=True)
    stories = stories[:15]
    for story in stories:
        story.pop("_published", None)

    now = datetime.now().astimezone()
    payload = {
        "date": now.date().isoformat(),
        "updatedAt": now.strftime("%H:%M"),
        "stories": stories,
    }
    OUTPUT.parent.mkdir(parents=True, exist_ok=True)
    OUTPUT.write_text(json.dumps(payload, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")


if __name__ == "__main__":
    main()
