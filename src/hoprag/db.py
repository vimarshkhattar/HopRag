"""Neo4j connection handling.

One driver per process. The driver is thread-safe and manages its own
connection pool, so creating one per query is a real performance bug.
"""

from __future__ import annotations

import atexit
from contextlib import contextmanager
from functools import lru_cache
from typing import Any, Iterator

from neo4j import Driver, GraphDatabase, Session

from .config import get_settings


@lru_cache
def get_driver() -> Driver:
    s = get_settings()
    return GraphDatabase.driver(s.neo4j_uri, auth=(s.neo4j_user, s.neo4j_password))


@contextmanager
def session() -> Iterator[Session]:
    s = get_settings()
    with get_driver().session(database=s.neo4j_database) as sess:
        yield sess


def run(cypher: str, **params: Any) -> list[dict[str, Any]]:
    """Run a query and materialise the results.

    Results are materialised inside the session on purpose: a neo4j Result is
    tied to its session and raises if consumed after the session closes.
    """
    with session() as sess:
        return [record.data() for record in sess.run(cypher, **params)]


def verify_connectivity() -> bool:
    try:
        get_driver().verify_connectivity()
        return True
    except Exception:
        return False


def close_driver() -> None:
    if get_driver.cache_info().currsize:
        get_driver().close()
        get_driver.cache_clear()


# Without this the driver is finalised by the garbage collector during
# interpreter shutdown, when imports no longer resolve, and every script ends
# with a spurious "Exception ignored ... ImportError: sys.meta_path is None".
# Successful runs should not look like crashes.
atexit.register(close_driver)
