# ADR-0004: Keep the project out of iCloud-synced folders

- **Status:** Accepted
- **Date:** 2026-12-22

## Context

Phase 0 passed its tests on 2026-12-19 and failed with `ModuleNotFoundError: No module named
'hoprag'` on 2026-12-22, with no code change in between.

Root cause, established by experiment rather than inspection:

1. Python 3.14's `site.py` added a guard in `addpackage()` that **silently skips any `.pth`
   file carrying the macOS `UF_HIDDEN` flag** — it `return`s with no warning and no error.
2. The project lived in `~/Desktop`, which is synced by iCloud "Desktop & Documents".
3. That sync sets `UF_HIDDEN` on files inside the dot-prefixed `.venv` directory.
4. So `__editable__.hoprag-0.0.1.pth` was ignored, `src/` never reached `sys.path`, and the
   package became unimportable. `distutils-precedence.pth` was being skipped for the same
   reason.

Measurements:

| Observation | Result |
| --- | --- |
| `.pth` files in venv carrying `hidden` | 2 of 2 |
| `.py` files in venv carrying `hidden` | 17,603 |
| `chflags nohidden` on a `.pth` | reverted within 3 seconds |
| Fresh `.pth` created inside the Desktop venv | clean at t+0, `hidden` at t+5s |
| Fresh `.pth` created in `~/.hoprag_flagtest/` | clean at t+0, clean at t+5s |
| `~/.claude`, `~/.docker`, `~/.cache` | no flag |

The A/B is conclusive: the behaviour is location-specific, not venv-specific.

## Decision

The project lives at `~/Projects/hoprag`, outside any iCloud-synced directory.

## Why not the alternatives

- **`chflags nohidden`** — reverted in ~3 seconds by the sync daemon. Not a fix.
- **Move only the venv** (e.g. `~/.virtualenvs/hoprag`) — fixes the import, but Phase 1
  downloads HotpotQA and Phase 6 downloads model weights and checkpoints. Several GB of
  regenerable data would still sync to iCloud, consuming storage and slowing every file
  operation.
- **Disable iCloud Desktop & Documents sync** — works, but changes behaviour for everything
  else the user keeps on the Desktop. Too broad a fix for a project-scoped problem.

## Executing the move: `mv` does not work out of iCloud

The first attempt failed:

```
mv: rename /Users/.../Desktop/My Projects/RAG Project
    to /Users/.../Projects/hoprag: Stale NFS file handle
```

`ESTALE` from a local path means a userspace file provider refused `rename(2)` — iCloud's,
and Docker's bind mount of the same directory was also live at the time. Two lessons:

1. **Stop anything holding a bind mount first.** Docker Desktop shares host directories over a
   virtiofs/NFS-style layer; a live mount makes directory renames fail this way.
2. **Copy, do not rename, when leaving a cloud-synced tree.** `rsync -a` (or `ditto`) succeeded
   where `mv` could not, because it never calls `rename(2)` on the synced directory.

The move was verified by file count — 116 files before, 116 after, excluding the venv and
caches — before anything was removed.

## Consequences

- **Accepted:** the project is no longer backed up by iCloud. Git is the backup — which is what
  it should have been. This makes pushing to the remote load-bearing rather than optional.
- **Watch for:** iCloud can evict synced files into dataless placeholders. A venv or dataset
  silently replaced by a placeholder would fail in ways much harder to diagnose than this was.
  Avoiding that class of bug is most of the value of this decision.
- **General rule for this project:** virtualenvs, datasets and model checkpoints never live in
  a cloud-synced directory.

## Interview note

The useful part of this story is not the fix, it is the diagnosis. The failure mode was a
*silent* `return` in the standard library, the file contents were correct, the file was in the
right directory, and other `.pth` files appeared to work. It was isolated by a controlled A/B
on file location after an initial wrong hypothesis (filename, then spaces in the path) was
falsified by experiment.
