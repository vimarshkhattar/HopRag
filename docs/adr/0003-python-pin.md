# ADR-0003: Pin Python to 3.14, and never resolve the interpreter via PATH

- **Status:** Accepted
- **Date:** 2026-12-19

## Context

Installing Ollama via Homebrew pulls in `python@3.15` as a dependency. That places
`/opt/homebrew/bin/python3` (3.15.3) first on PATH. Meanwhile `langchain-neo4j 0.11.0`
declares `requires-python = <3.15,>=3.10`.

So after installing Ollama, the obvious command `python3 -m venv .venv` produces an
environment the stack **cannot install into**, and the failure surfaces later as an opaque
dependency-resolver error rather than as "wrong Python".

This machine has three interpreters:

| Path | Version | Usable |
| --- | --- | --- |
| `/opt/homebrew/bin/python3` | 3.15.3 | No — violates `<3.15` |
| `/opt/anaconda3/bin/python3` | 3.14.6 | Yes, but conda `(base)` auto-activates |
| `/Library/Frameworks/Python.framework/Versions/3.14/bin/python3` | 3.14.2 | Yes |

`torch 2.16.0` does publish a `cp314-macosx_14_0_arm64` wheel, so 3.14 is viable for the
PyTorch work in Phase 6. It publishes `cp315` too, but that does not help while
`langchain-neo4j` caps below it.

## Decision

1. The venv is built from the **python.org 3.14 framework interpreter by absolute path**, never
   from whatever `python3` resolves to.
2. `pyproject.toml` declares `requires-python = ">=3.14,<3.15"` so a wrong interpreter fails
   loudly at install time instead of silently later.
3. The `Makefile` invokes `./.venv/bin/python` and `./.venv/bin/pip` explicitly, never bare
   `python`/`pip`, so an active conda env cannot leak into a build step.

## Why not conda's 3.14.6

It satisfies the constraint and is a newer patch release. Rejected because the shell
auto-activates conda `(base)`: a venv layered on an auto-activating base is a recurring source
of "works in my terminal, fails in CI" bugs. A standalone framework Python keeps the project
independent of the conda installation.

## Consequences

- **Accepted:** 3.14.2 rather than the newer 3.14.6. Patch-level difference, no relevant impact.
- **Accepted:** the project is stuck below 3.15 until `langchain-neo4j` raises its cap. That is
  the real constraint; revisit when it does.
- **Watch for:** `brew upgrade` may move Homebrew's Python again. It cannot affect the venv,
  which is why the venv exists — but it will keep changing what bare `python3` means.
