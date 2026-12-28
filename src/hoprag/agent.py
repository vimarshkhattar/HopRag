"""Multi-hop decomposition agent (LangGraph).

ADR-0001 confines LangGraph to query-time orchestration, and this is the only
place in the project with a genuine cycle: a bridge question's second
retrieval depends on the *answer* to the first. "Where was the director of
film X born?" cannot be answered by one retrieval, because the query for hop 2
("where was <name> born") does not exist until hop 1 resolves <name>.

    decompose -> retrieve -> answer_hop -> decide --(continue)--> decompose
                                              |
                                              +--(finish)------> finalize

The loop is bounded by `max_hops`. An unbounded agent loop against a local
model is the same failure mode as the unbounded `num_predict` in Phase 2: it
does not error, it just never returns.
"""

from __future__ import annotations

import re
import time
from typing import Annotated, TypedDict

from langgraph.graph import END, START, StateGraph

from .config import get_settings
from .rag import PROMPT_WITH_TRIPLES, clean_answer, format_context, get_chat_model

DECOMPOSE_PROMPT = """You are answering a multi-hop question one step at a time.

Original question: {question}
{facts_block}
Write the SINGLE next sub-question to look up. Rules:
- It must be answerable by one lookup, not two.
- Substitute any fact you already know instead of referring to it indirectly.
  Given "Where was the director of Ed Wood born?" and the known fact
  "director of Ed Wood = Tim Burton", the next sub-question is
  "Where was Tim Burton born?".
- If the known facts already answer the original question, reply exactly DONE.
- If a known fact already answers a sub-question, do NOT ask it again.
- Never repeat a sub-question that has already been asked.
- Reply with the sub-question only, no explanation.

Next sub-question:"""

HOP_PROMPT = """Answer the question using ONLY the context below.

Rules:
- Reply with the shortest possible answer span copied from the context.
- If the context does not contain the answer, reply exactly "unknown".
- No explanation, no full sentences.

Context:
{context}

Question: {question}
Answer:"""

FINAL_PROMPT = """Answer the original question using the facts and context below.

Facts gathered step by step:
{facts}

Context:
{context}

Rules:
- Reply with the shortest possible answer span.
- For yes/no questions reply exactly "yes" or "no".
- If you cannot answer, reply exactly "unknown".
- No explanation.

Original question: {question}
Answer:"""


def _keep_last(_: list, new: list) -> list:
    return new


def _same_question(a: str, b: str) -> bool:
    """Loose equality for loop detection.

    The decomposer sometimes re-emits the previous sub-question verbatim
    instead of replying DONE, which spends a hop and three LLM calls to learn
    nothing. Comparing on normalised words catches the near-misses too.
    """
    norm = lambda s: " ".join(re.sub(r"[^a-z0-9\s]", " ", s.lower()).split())
    return norm(a) == norm(b)


class AgentState(TypedDict, total=False):
    question: str
    sub_questions: list[str]
    facts: list[str]              # "sub-question -> answer"
    hop_count: int
    chunks: Annotated[list, _keep_last]
    all_chunks: list
    triples: list[str]
    answer: str
    llm_calls: int
    done_signalled: bool


def build_agent(mode: str = "rel1", k: int | None = None,
                max_hops: int | None = None, with_triples: bool = True):
    s = get_settings()
    max_hops = max_hops if max_hops is not None else s.agent_max_hops
    from .hybrid import retrieve

    def decompose(state: AgentState) -> dict:
        facts = state.get("facts", [])
        block = ("\nKnown facts:\n" + "\n".join(f"- {f}" for f in facts) + "\n") if facts else "\n"
        reply = get_chat_model().invoke(
            DECOMPOSE_PROMPT.format(question=state["question"], facts_block=block))
        sub = clean_answer(reply.content)
        done = sub.strip().upper().startswith("DONE") or not sub

        # No-progress guard: a repeated sub-question means the decomposer has
        # nothing new to ask, so continuing only burns the hop budget.
        asked = state.get("sub_questions", [])
        if not done and any(_same_question(sub, prev) for prev in asked):
            done = True
        # Asking the original question back, once a fact already exists, is
        # the same signal in a different costume.
        if not done and state.get("facts") and _same_question(sub, state["question"]):
            done = True

        return {
            "sub_questions": state.get("sub_questions", []) + ([] if done else [sub]),
            "done_signalled": done,
            "llm_calls": state.get("llm_calls", 0) + 1,
        }

    def retrieve_node(state: AgentState) -> dict:
        if state.get("done_signalled"):
            return {}
        res = retrieve(state["sub_questions"][-1], mode=mode, k=k,
                       with_triples=with_triples)
        seen = {c["chunk_id"] for c in state.get("all_chunks", [])}
        new = [c for c in res.chunks if c["chunk_id"] not in seen]
        return {"chunks": res.chunks,
                "all_chunks": state.get("all_chunks", []) + new,
                "triples": sorted(set(state.get("triples", []) + res.triples))}

    def answer_hop(state: AgentState) -> dict:
        if state.get("done_signalled"):
            return {"hop_count": state.get("hop_count", 0)}
        sub = state["sub_questions"][-1]
        reply = get_chat_model().invoke(
            HOP_PROMPT.format(context=format_context(state["chunks"]), question=sub))
        ans = clean_answer(reply.content)
        facts = state.get("facts", [])
        # An "unknown" hop is recorded rather than dropped: without it the
        # decomposer would propose the same unanswerable sub-question forever
        # and burn the hop budget on a loop.
        facts = facts + [f"{sub} -> {ans}"]
        return {"facts": facts,
                "hop_count": state.get("hop_count", 0) + 1,
                "llm_calls": state.get("llm_calls", 0) + 1}

    def decide(state: AgentState) -> str:
        if state.get("done_signalled"):
            return "finish"
        if state.get("hop_count", 0) >= max_hops:
            return "finish"
        return "continue"

    def finalize(state: AgentState) -> dict:
        facts = state.get("facts", [])
        chunks = state.get("all_chunks", [])[:8]
        prompt = FINAL_PROMPT.format(
            facts="\n".join(f"- {f}" for f in facts) or "- (none)",
            context=format_context(chunks), question=state["question"])
        reply = get_chat_model().invoke(prompt)
        return {"answer": clean_answer(reply.content),
                "llm_calls": state.get("llm_calls", 0) + 1}

    g = StateGraph(AgentState)
    g.add_node("decompose", decompose)
    g.add_node("retrieve", retrieve_node)
    g.add_node("answer_hop", answer_hop)
    g.add_node("finalize", finalize)
    g.add_edge(START, "decompose")
    g.add_edge("decompose", "retrieve")
    g.add_edge("retrieve", "answer_hop")
    g.add_conditional_edges("answer_hop", decide,
                            {"continue": "decompose", "finish": "finalize"})
    g.add_edge("finalize", END)
    return g.compile()


class AgentResult:
    def __init__(self, state: dict, elapsed: float):
        self.answer: str = state.get("answer", "")
        self.sub_questions: list[str] = state.get("sub_questions", [])
        self.facts: list[str] = state.get("facts", [])
        self.hops: int = state.get("hop_count", 0)
        self.llm_calls: int = state.get("llm_calls", 0)
        self.chunks: list = state.get("all_chunks", [])
        self.total_s: float = elapsed

    @property
    def titles(self) -> list[str]:
        return [c["title"] for c in self.chunks]


def run_agent(question: str, agent=None, **kw) -> AgentResult:
    agent = agent or build_agent(**kw)
    t = time.perf_counter()
    # recursion_limit is a second, independent guard: if a future edit broke
    # the hop counter, LangGraph still stops instead of looping forever.
    state = agent.invoke({"question": question},
                         {"recursion_limit": 40})
    return AgentResult(state, time.perf_counter() - t)
