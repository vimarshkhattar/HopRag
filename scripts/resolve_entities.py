"""Apply entity resolution and measure what it bought.

The only metric that matters here is whether more gold pairs become
connectable. Entity-count reduction is not success on its own -- a merger that
fuses distinct entities reduces the count while making traversal worse.

Usage:  ./.venv/bin/python scripts/resolve_entities.py [--write]
"""

from __future__ import annotations

import argparse
import hashlib
import json
import sys
from pathlib import Path

from hoprag.chunking import chunk_id_for
from hoprag.data import load_sample
from hoprag.resolution import normalize_name, resolve
from hoprag.schema import EntityType

EXTRACTIONS = Path("data/extractions.jsonl")
OUT = Path("data/entities_resolved.json")


def extraction_fingerprint() -> dict:
    """Identify exactly which extraction file produced this resolution.

    In Phase 1 two eval runs disagreed and the cause could not be
    reconstructed, because nothing recorded which corpus each run saw. The
    same thing nearly happened here: this artifact was generated while a retry
    pass was still appending chunks, so it described an older corpus than the
    one on disk. A stale artifact should announce itself, not be caught by
    luck.
    """
    h = hashlib.md5()
    n_rows = n_ok = 0
    with EXTRACTIONS.open("rb") as fh:
        for raw in fh:
            h.update(raw)
            n_rows += 1
            if b'"ok": true' in raw:
                n_ok += 1
    return {"path": str(EXTRACTIONS), "rows": n_rows, "ok_rows": n_ok,
            "sha": h.hexdigest()[:16]}


def load_mentions():
    mentions, per_chunk = [], {}
    for line in EXTRACTIONS.open(encoding="utf-8"):
        r = json.loads(line)
        if not r["ok"]:
            continue
        per_chunk[r["chunk_id"]] = r
        for e in r["entities"]:
            try:
                mentions.append((e["name"], EntityType(e["type"]), r["chunk_id"]))
            except ValueError:
                continue
    return mentions, per_chunk


def bridge_stats(name_of, per_chunk, examples, label, exclude_generic=False, generic=frozenset()):
    """Fraction of gold pairs sharing at least one entity."""
    def ents(cid):
        r = per_chunk.get(cid)
        if not r:
            return set()
        out = set()
        for e in r["entities"]:
            if e["type"] == "DATE":
                continue
            n = name_of(e["name"], e["type"])
            if n and not (exclude_generic and n in generic):
                out.add(n)
        return out

    rows = {"bridge": [0, 0], "comparison": [0, 0], "all": [0, 0]}
    for ex in examples:
        cids = [chunk_id_for(t) for t in ex.gold_titles]
        if any(c not in per_chunk for c in cids):
            continue
        sets = [ents(c) for c in cids]
        hit = bool(all(sets) and set.intersection(*sets))
        for k in (ex.qtype, "all"):
            rows[k][1] += 1
            rows[k][0] += hit
    print(f"  {label:<34} "
          + "  ".join(f"{k}={v[0]}/{v[1]} ({v[0]/v[1]:.0%})" for k, v in rows.items() if v[1]))
    return rows


def main() -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("--write", action="store_true")
    ap.add_argument("--generic-doc-freq", type=int, default=25)
    args = ap.parse_args()

    fp = extraction_fingerprint()
    print(f"source: {fp['path']}  rows={fp['rows']} ok={fp['ok_rows']} sha={fp['sha']}")
    if OUT.exists():
        try:
            prev = json.loads(OUT.read_text()).get("source_extraction", {})
            if prev and prev.get("sha") != fp["sha"]:
                print(f"  NOTE: existing {OUT.name} was built from a DIFFERENT "
                      f"extraction (sha={prev.get('sha')}, rows={prev.get('rows')}) "
                      f"-- it is stale.")
        except (json.JSONDecodeError, AttributeError):
            pass
    mentions, per_chunk = load_mentions()
    examples = load_sample()
    # Count (type, name) pairs both before and after: clusters are per-type,
    # so counting bare names before would not be a like-for-like comparison.
    raw_names = {(t.value, normalize_name(n)) for n, t, _ in mentions
                 if normalize_name(n)}
    print(f"mentions={len(mentions)}  distinct normalised names={len(raw_names)}\n")

    print("=== gold-pair bridging ===")
    bridge_stats(lambda n, t: normalize_name(n), per_chunk, examples, "before (normalised only)")

    clusters = resolve(mentions, generic_doc_freq=args.generic_doc_freq)
    lookup = {}
    for c in clusters.values():
        for m in c.members:
            lookup[(c.etype.value, m)] = c.canonical
    generic = {c.canonical for c in clusters.values() if c.generic}

    def canon(name, etype):
        return lookup.get((etype, normalize_name(name)), normalize_name(name))

    bridge_stats(canon, per_chunk, examples, "after resolution")
    bridge_stats(canon, per_chunk, examples, "after, generic suppressed",
                 exclude_generic=True, generic=generic)

    merged = [c for c in clusters.values() if len(c.members) > 1]
    print(f"\n=== clusters ===")
    print(f"  entities before : {len(raw_names)}")
    print(f"  entities after  : {len(clusters)}  ({len(raw_names)-len(clusters)} merged away)")
    print(f"  multi-member    : {len(merged)}")
    print(f"  generic flagged : {len(generic)}  (>{args.generic_doc_freq} chunks)")
    print(f"  largest merges  :")
    for c in sorted(merged, key=lambda c: -len(c.members))[:6]:
        print(f"    {c.canonical[:40]:40} <- {sorted(c.members)[:4]}")

    if args.write:
        OUT.parent.mkdir(exist_ok=True)
        OUT.write_text(json.dumps({
            "source_extraction": fp,
            "generic_doc_freq": args.generic_doc_freq,
            "n_clusters": len(clusters),
            "clusters": [{"canonical": c.canonical, "type": c.etype.value,
                          "members": sorted(c.members), "n_chunks": len(c.chunk_ids),
                          "generic": c.generic} for c in clusters.values()],
        }, indent=2))
        print(f"\n-> {OUT}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
