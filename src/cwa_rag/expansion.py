"""Cross-lingual query expansion from the site's own bilingual glossary.

BM25 cannot match "harnais d'agent" to an English post about an "agent harness".
The codewithAfaf glossary already pairs every term in English and French, so we use
it as a small, curated dictionary: when a query contains a glossary term in one
language, the other language's term is added to the lexical query. Dense search is
left untouched. No hand-written word list, so nothing is tuned to the eval set.
"""

from __future__ import annotations

import json
import re
from pathlib import Path

from .text import fold

_PAREN = re.compile(r"\s*\(([^)]*)\)\s*")


def _variants(term: str) -> list[str]:
    """'Harnais d'agent (harness)' -> ['harnais d'agent', 'harness']"""
    inner = [m.strip() for m in _PAREN.findall(term)]
    outer = _PAREN.sub(" ", term).strip()
    return [fold(v).replace("’", "'") for v in [outer, *inner] if len(v) >= 3]


class GlossaryExpander:
    def __init__(self, pairs: list[tuple[str, str]]):
        # phrase (folded) -> terms to add, longest phrases first so they match before their parts
        table: dict[str, set[str]] = {}
        for en, fr in pairs:
            en_v, fr_v = _variants(en), _variants(fr)
            for v in fr_v:
                table.setdefault(v, set()).update(x for x in en_v if x != v)
            for v in en_v:
                table.setdefault(v, set()).update(x for x in fr_v if x != v)
        self._table = sorted(((k, sorted(v)) for k, v in table.items() if v), key=lambda kv: -len(kv[0]))

    @classmethod
    def from_file(cls, path: Path) -> GlossaryExpander:
        terms = json.loads(Path(path).read_text(encoding="utf-8"))["terms"]
        return cls([(t["term"]["en"], t["term"]["fr"]) for t in terms])

    def expand(self, query: str) -> str:
        q = f" {fold(query).replace('’', chr(39))} "
        extra: list[str] = []
        for phrase, targets in self._table:
            if re.search(rf"(?<![a-z0-9]){re.escape(phrase)}(?![a-z0-9])", q):
                extra.extend(targets)
                q = q.replace(phrase, " ")
        return query if not extra else f"{query} {' '.join(extra)}"
