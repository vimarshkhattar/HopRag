"""Build the Neo4j graph from extractions + resolved entities.

Usage:  ./.venv/bin/python scripts/load_graph.py [--rebuild]
"""

from __future__ import annotations

import argparse
import json
import sys
import time
from collections import defaultdict
from pathlib import Path

from hoprag.graph import (create_graph_schema, drop_graph, entity_id, graph_stats,
                          upsert_entities, upsert_mentions, upsert_relations)
from hoprag.index import count_chunks
from hoprag.resolution import normalize_name

EXTRACTIONS = Path("data/extractions.jsonl")
RESOLVED = Path("data/entities_resolved.json")


def build_lookup(resolved: dict):
    """(type, normalised surface form) -> (canonical, entity_id).

    Relations reference the surface forms the model emitted, not canonical
    names, so every endpoint has to be mapped through resolution before it can
    become an edge.
    """
    lookup, entities = {}, []
    for c in resolved["clusters"]:
        eid = entity_id(c["canonical"], c["type"])
        entities.append({
            "entity_id": eid, "canonical": c["canonical"], "type": c["type"],
            "generic": c["generic"], "n_chunks": c["n_chunks"],
            "aliases": sorted(c["members"]),
        })
        for m in c["members"]:
            lookup[(c["type"], m)] = eid
    return lookup, entities


def main() -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("--rebuild", action="store_true",
                    help="drop existing Entity nodes first")
    args = ap.parse_args()

    if count_chunks() == 0:
        print("No :Chunk nodes in Neo4j. Run scripts/ingest_baseline.py first.")
        return 1

    resolved = json.loads(RESOLVED.read_text())
    src = resolved.get("source_extraction", {})
    print(f"resolution built from extraction sha={src.get('sha')} rows={src.get('rows')}")

    lookup, entities = build_lookup(resolved)
    print(f"entities: {len(entities)}  surface forms: {len(lookup)}")

    mentions, relations = [], []
    unmapped = defaultdict(int)
    for line in EXTRACTIONS.open(encoding="utf-8"):
        r = json.loads(line)
        if not r["ok"]:
            continue
        cid = r["chunk_id"]
        seen = set()
        for e in r["entities"]:
            eid = lookup.get((e["type"], normalize_name(e["name"])))
            if eid is None:
                unmapped[e["type"]] += 1
                continue
            if eid not in seen:
                seen.add(eid)
                mentions.append({"chunk_id": cid, "entity_id": eid})
        # Relation endpoints carry no type, so try every type the name has.
        by_name = defaultdict(list)
        for e in r["entities"]:
            by_name[normalize_name(e["name"])].append(e["type"])
        for rel in r["relations"]:
            s_n, t_n = normalize_name(rel["source"]), normalize_name(rel["target"])
            s_id = next((lookup[(t, s_n)] for t in by_name.get(s_n, [])
                         if (t, s_n) in lookup), None)
            t_id = next((lookup[(t, t_n)] for t in by_name.get(t_n, [])
                         if (t, t_n) in lookup), None)
            if s_id and t_id and s_id != t_id:
                relations.append({"source_id": s_id, "target_id": t_id,
                                  "type": rel["type"], "chunk_id": cid})

    print(f"mentions: {len(mentions)}  relations: {len(relations)}")
    if unmapped:
        print(f"  unmapped entity mentions: {dict(unmapped)}")

    t = time.perf_counter()
    create_graph_schema()
    if args.rebuild:
        print("dropping existing Entity nodes ...")
        drop_graph()
    print("writing entities ...");  upsert_entities(entities)
    print("writing mentions ...");  upsert_mentions(mentions)
    print("writing relations ..."); upsert_relations(relations)
    print(f"  load took {time.perf_counter() - t:.1f}s\n")

    print("=== graph ===")
    for k, v in graph_stats().items():
        print(f"  {k:<26} {v}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
