"""Load blog posts (Markdown with a small front matter block) into Documents.

File naming follows the codewithAfaf site: content/blog/<slug>.<lang>.md.
"""

from __future__ import annotations

import hashlib
import re
import unicodedata
from collections.abc import Iterator
from pathlib import Path

from .models import Document

_FRONT_MATTER = re.compile(r"\A---\s*\n(.*?)\n---\s*\n", re.DOTALL)
_NAME = re.compile(r"^(?P<slug>.+)\.(?P<lang>[a-z]{2})\.md$")


def slugify(text: str) -> str:
    """Same rule the site uses for heading ids, so citation links land on the section."""
    text = unicodedata.normalize("NFKD", text.lower())
    text = "".join(c for c in text if not unicodedata.combining(c))
    return re.sub(r"[^a-z0-9]+", "-", text).strip("-")


def parse_front_matter(raw: str) -> tuple[dict[str, str], str]:
    m = _FRONT_MATTER.match(raw)
    if not m:
        return {}, raw
    meta: dict[str, str] = {}
    for line in m.group(1).splitlines():
        if ":" not in line:
            continue
        key, _, value = line.partition(":")
        value = value.strip()
        if len(value) >= 2 and value[0] == value[-1] and value[0] in "\"'":
            value = value[1:-1]
        meta[key.strip().lower()] = value
    return meta, raw[m.end() :]


def post_url(site_url: str, slug: str, lang: str) -> str:
    prefix = "" if lang == "en" else f"/{lang}"
    return f"{site_url.rstrip('/')}{prefix}/blog/{slug}"


def load_document(path: Path, site_url: str) -> Document | None:
    m = _NAME.match(path.name)
    if not m:
        return None
    raw = path.read_text(encoding="utf-8")
    meta, body = parse_front_matter(raw)
    if meta.get("draft", "").lower() == "true":
        return None
    slug, lang = m["slug"], m["lang"]
    part = meta.get("part", "")
    return Document(
        doc_id=f"{slug}.{lang}",
        slug=slug,
        lang=lang,
        title=meta.get("title", slug),
        summary=meta.get("summary", ""),
        date=meta.get("date", ""),
        tags=tuple(t.strip() for t in meta.get("tags", "").split(",") if t.strip()),
        series=meta.get("series") or None,
        part=int(part) if part.isdigit() else None,
        url=post_url(site_url, slug, lang),
        body=body.strip(),
        content_hash=hashlib.sha256(raw.encode("utf-8")).hexdigest()[:16],
    )


def load_corpus(corpus_dir: Path, site_url: str) -> Iterator[Document]:
    for path in sorted(Path(corpus_dir).glob("*.md")):
        doc = load_document(path, site_url)
        if doc is not None:
            yield doc
