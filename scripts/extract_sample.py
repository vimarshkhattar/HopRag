"""Extract a small sample to a readable file for hand-checking.

Phase 2 is a gate, and the gate is a human reading real output. This writes
Markdown rather than JSONL because the point is for a person to judge whether
the entities and relations are actually correct -- a judgement no metric makes.

Usage:  ./.venv/bin/python scripts/extract_sample.py [--n 30] [--model qwen3:8b]
"""

from __future__ import annotations

import argparse
import sys
from pathlib import Path

from hoprag.config import get_settings
from hoprag.extraction import extract_chunk, get_extractor

sys.path.insert(0, str(Path(__file__).parent))
from bakeoff import sample_chunks  # noqa: E402


def main() -> int:
    s = get_settings()
    ap = argparse.ArgumentParser()
    ap.add_argument("--n", type=int, default=30)
    ap.add_argument("--model", default=s.extraction_model)
    ap.add_argument("--out", type=Path, default=Path("results/handcheck.md"))
    args = ap.parse_args()

    chunks = sample_chunks(args.n)
    extractor = get_extractor(model=args.model)
    args.out.parent.mkdir(exist_ok=True)

    lines = [f"# Extraction hand-check — {args.model}", "",
             "Mark each relation ✅ correct / ❌ wrong / ⚠️ arguable.",
             "Relation precision = ✅ / (✅ + ❌).", ""]

    for i, c in enumerate(chunks, 1):
        r = extract_chunk(c, extractor=extractor)
        print(f"  {i}/{len(chunks)} {c.title[:50]}", flush=True)
        lines += [f"## {i}. {c.title}", "", f"> {c.text[:700]}", ""]
        if not r.ok:
            lines += [f"**EXTRACTION FAILED** after {r.attempts} attempts: `{r.error}`", ""]
            continue
        lines.append("**Entities:** " + ", ".join(
            f"`{e.name}` ({e.type.value})" for e in r.extraction.entities) or "_none_")
        lines += ["", "**Relations:**", ""]
        if r.extraction.relations:
            lines += [f"- [ ] `{x.source}` --{x.type.value}--> `{x.target}`"
                      for x in r.extraction.relations]
        else:
            lines.append("- _none kept_")
        if r.repaired:
            lines += ["", f"_({r.repaired} relation(s) auto-reversed by domain/range repair)_", ""]
        if r.dropped:
            lines += ["", "**Dropped by domain/range:**", ""]
            lines += [f"- ~~`{a}` --{b}--> `{c_}`~~ ({why})" for a, b, c_, why in r.dropped]
        lines.append("")

    args.out.write_text("\n".join(lines), encoding="utf-8")
    print(f"\n-> {args.out}  ({len(chunks)} chunks)")
    return 0


if __name__ == "__main__":
    sys.exit(main())
