"""Copy published posts from the codewithAfaf site repo into data/corpus/blog.

    python scripts/sync_corpus.py ../codewithAfaf/content/blog

Only <slug>.<lang>.md files are copied (quizzes and images are not needed).
Deleted posts are removed, so the index never serves a post that is gone.
Run `cwa-rag ingest` afterwards: only changed posts are re-embedded.
"""

from __future__ import annotations

import re
import shutil
import sys
from pathlib import Path

NAME = re.compile(r"^.+\.[a-z]{2}\.md$")
DEST = Path(__file__).resolve().parents[1] / "data" / "corpus" / "blog"


def main(src: str) -> None:
    source = Path(src)
    if not source.is_dir():
        sys.exit(f"Not a directory: {source}")
    DEST.mkdir(parents=True, exist_ok=True)
    wanted = {p.name: p for p in source.iterdir() if NAME.match(p.name)}
    glossary = source.parent / "glossary.json"
    if glossary.exists():
        shutil.copy2(glossary, DEST.parent / "glossary.json")
    added = changed = 0
    for name, path in wanted.items():
        target = DEST / name
        if not target.exists():
            added += 1
        elif target.read_bytes() != path.read_bytes():
            changed += 1
        else:
            continue
        shutil.copy2(path, target)
    removed = [p for p in DEST.glob("*.md") if p.name not in wanted]
    for p in removed:
        p.unlink()
    print(f"added={added} changed={changed} removed={len(removed)} total={len(wanted)}")


if __name__ == "__main__":
    main(sys.argv[1] if len(sys.argv) > 1 else "../codewithAfaf/content/blog")
