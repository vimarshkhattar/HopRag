# ADR-0002: Neo4j's built-in vector index, not Qdrant

- **Status:** Accepted
- **Date:** 2026-12-19
- **Supersedes:** VaultRAG ADR "Qdrant, not pgvector" (2026-11-27, never committed)

## Context

VaultRAG chose Qdrant because payload filters are first-class and ACL filtering happens inside
HNSW traversal. That reason was specific to permission-aware retrieval and no longer applies —
there are no ACLs in this project.

GraphRAG needs a graph store regardless, and Neo4j ships a built-in vector index.

## Decision

Store chunk embeddings in Neo4j's vector index. Do not run Qdrant.

## Rationale

- Keeping chunks, embeddings, entities and edges in **one store** removes the dual-write
  consistency problem that VaultRAG had to mitigate with `acl_version` stamping and a
  reconciliation job. That mitigation was real complexity bought for a real reason; here there
  is no such reason.
- Every answer must cite its source chunk, and hybrid retrieval merges vector hits with
  graph-traversal hits. Both paths resolving `chunk_id` in the same query engine is simpler and
  lets a single Cypher query do work that would otherwise be two round-trips plus a join in
  Python.
- Corpus size is ~100–200 HotpotQA paragraph sets. Neo4j's HNSW is comfortably sufficient at
  this scale.

## Consequences

- **Accepted:** Neo4j's vector index is less featureful than Qdrant's (fewer distance metrics,
  less control over HNSW parameters, weaker payload filtering). Acceptable at this corpus size.
- **Revisit if:** chunk count exceeds roughly 1M, or filtered vector search becomes hot. At that
  point a dedicated vector store earns its keep again — and "I would revisit above ~1M chunks"
  is the honest interview answer, not "Neo4j is always enough."
- One fewer container in `docker-compose.yml`.
