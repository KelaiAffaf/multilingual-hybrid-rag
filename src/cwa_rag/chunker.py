"""Structure-aware Markdown chunking.

Rules, in order of priority:
1. A chunk never crosses an H2/H3 heading: one chunk, one topic.
2. Code fences and tables are atomic blocks: never cut a code sample in half.
3. Blocks are packed up to `max_words`; the next chunk starts with the last
   blocks of the previous one (up to `overlap_words`) so boundary facts survive.
4. A single block longer than `max_words` is split on sentence boundaries.
5. Every chunk is prefixed with "title / section" so it reads well on its own,
   which helps both BM25 and the embedding model.
"""

from __future__ import annotations

import re
from dataclasses import dataclass

from .loader import slugify
from .models import Chunk, Document

_HEADING = re.compile(r"^(#{2,3})\s+(.+?)\s*#*\s*$")
_FENCE = re.compile(r"^\s*(```|~~~)")
_IMAGE = re.compile(r"!\[([^\]]*)\]\([^)]*\)")
_LINK = re.compile(r"\[([^\]]+)\]\([^)]*\)")
_HTML = re.compile(r"<[^>]+>")
_EMPH = re.compile(r"(\*\*|__|\*|_)(?=\S)(.+?)(?<=\S)\1")
_SENTENCE = re.compile(r"(?<=[.!?…])\s+(?=[A-ZÀ-ÖØ-Þ0-9\"“«(])")


def clean_inline(text: str) -> str:
    text = _IMAGE.sub(lambda m: m.group(1), text)
    text = _LINK.sub(lambda m: m.group(1), text)
    text = _HTML.sub("", text)
    text = _EMPH.sub(lambda m: m.group(2), text)
    return text


def n_words(text: str) -> int:
    return len(text.split())


@dataclass
class _Section:
    path: list[str]
    blocks: list[str]


def split_sections(body: str) -> list[_Section]:
    """Walk the Markdown line by line and group it into sections of blocks."""
    sections = [_Section(path=[], blocks=[])]
    h2: str | None = None
    buf: list[str] = []
    in_fence = False

    def flush() -> None:
        if buf:
            block = "\n".join(buf).strip()
            if block:
                sections[-1].blocks.append(block)
            buf.clear()

    for line in body.splitlines():
        if _FENCE.match(line):
            if not in_fence:
                flush()
            buf.append(line)
            in_fence = not in_fence
            if not in_fence:
                flush()
            continue
        if in_fence:
            buf.append(line)
            continue
        heading = _HEADING.match(line)
        if heading:
            flush()
            level, title = len(heading.group(1)), clean_inline(heading.group(2)).strip()
            if level == 2:
                h2 = title
                path = [title]
            else:
                path = [h2, title] if h2 else [title]
            sections.append(_Section(path=path, blocks=[]))
            continue
        if not line.strip():
            flush()
            continue
        # Keep list items and table rows in the same block as their neighbours.
        buf.append(clean_inline(line) if not line.lstrip().startswith("|") else line)
    flush()
    return [s for s in sections if s.blocks]


def _split_long(block: str, max_words: int) -> list[str]:
    if n_words(block) <= max_words or _FENCE.match(block):
        return [block]
    pieces: list[str] = []
    cur: list[str] = []
    for sentence in _SENTENCE.split(block):
        if cur and n_words(" ".join([*cur, sentence])) > max_words:
            pieces.append(" ".join(cur))
            cur = []
        cur.append(sentence)
    if cur:
        pieces.append(" ".join(cur))
    return pieces


def pack_blocks(blocks: list[str], max_words: int, overlap_words: int) -> list[str]:
    units = [piece for b in blocks for piece in _split_long(b, max_words)]
    chunks: list[list[str]] = []
    cur: list[str] = []
    for unit in units:
        if cur and n_words("\n\n".join([*cur, unit])) > max_words:
            chunks.append(cur)
            # Overlap: carry trailing units, newest first, while they fit.
            carry: list[str] = []
            for prev in reversed(cur):
                if n_words("\n\n".join([prev, *carry])) > overlap_words:
                    break
                carry.insert(0, prev)
            cur = carry
        cur.append(unit)
    if cur:
        chunks.append(cur)
    return ["\n\n".join(c) for c in chunks]


def chunk_document(doc: Document, max_words: int = 220, overlap_words: int = 40) -> list[Chunk]:
    chunks: list[Chunk] = []
    for section in split_sections(doc.body):
        breadcrumb = " > ".join(section.path)
        anchor = slugify(section.path[-1]) if section.path else ""
        blocks = section.blocks
        if not section.path and doc.summary:
            blocks = [doc.summary, *blocks]
        for body in pack_blocks(blocks, max_words, overlap_words):
            header = doc.title if not breadcrumb else f"{doc.title} / {breadcrumb}"
            chunks.append(
                Chunk(
                    chunk_id=f"{doc.doc_id}#{len(chunks)}",
                    doc_id=doc.doc_id,
                    slug=doc.slug,
                    lang=doc.lang,
                    title=doc.title,
                    section=breadcrumb,
                    url=f"{doc.url}#{anchor}" if anchor else doc.url,
                    text=f"{header}\n\n{body}",
                    series=doc.series,
                    tags=doc.tags,
                    date=doc.date,
                )
            )
    return chunks
