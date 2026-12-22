"""`make health` -- one command that says what is and is not reachable."""

from __future__ import annotations

import sys

from .config import get_settings
from .db import verify_connectivity
from .llm import available_models, ollama_is_up


def main() -> int:
    s = get_settings()
    ok = True

    print("HopRAG health check")
    print("-" * 46)

    neo = verify_connectivity()
    print(f"Neo4j   {s.neo4j_uri:<32} {'OK' if neo else 'UNREACHABLE'}")
    if not neo:
        print("        -> is Docker Desktop running? try: make up")
        ok = False

    oll = ollama_is_up()
    print(f"Ollama  {s.ollama_base_url:<32} {'OK' if oll else 'UNREACHABLE'}")
    if not oll:
        print("        -> try: brew services start ollama")
        ok = False
    else:
        models = available_models()
        present = s.ollama_model in models
        print(f"Model   {s.ollama_model:<32} {'OK' if present else 'NOT PULLED'}")
        if not present:
            print(f"        -> available: {models or 'none'}")
            print(f"        -> try: ollama pull {s.ollama_model}")
            ok = False

    print("-" * 46)
    print("all good" if ok else "problems above")
    return 0 if ok else 1


if __name__ == "__main__":
    sys.exit(main())
