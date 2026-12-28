"""LangGraph decomposition agent.

The dangerous failure of an agent loop is not a wrong answer -- it is a loop
that never returns. Phase 2 already produced one unbounded-generation hang;
these tests exist so the agent cannot produce another.
"""

import pytest

from hoprag.agent import AgentResult, _same_question, build_agent, run_agent
from hoprag.config import get_settings
from hoprag.db import verify_connectivity
from hoprag.llm import ollama_is_up


def test_same_question_detects_repeats_and_near_repeats():
    """The decomposer re-emits the previous sub-question instead of saying
    DONE; without this the agent spends its whole budget learning nothing."""
    assert _same_question("Who directed Ed Wood?", "who directed ed wood")
    assert _same_question("Who directed Ed Wood?", "Who directed Ed Wood???")
    assert not _same_question("Who directed Ed Wood?", "Where was Tim Burton born?")


def test_graph_shape_has_the_cycle_and_one_exit():
    """decompose -> retrieve -> answer_hop -> (decompose | finalize) -> END."""
    g = build_agent().get_graph()
    nodes = {n for n in g.nodes}
    assert {"decompose", "retrieve", "answer_hop", "finalize"} <= nodes
    edges = {(e.source, e.target) for e in g.edges}
    assert ("answer_hop", "decompose") in edges, "the loop edge is missing"
    assert ("answer_hop", "finalize") in edges, "no exit from the loop"


@pytest.mark.integration
def test_hop_cap_is_enforced_on_an_unanswerable_question():
    """An adversarial question the corpus cannot answer must still terminate,
    and must not exceed the configured hop budget."""
    if not (verify_connectivity() and ollama_is_up()):
        pytest.skip("services unavailable")
    s = get_settings()
    r = run_agent(
        "What is the favourite colour of the seventh assistant to the "
        "undersecretary of an organisation that does not exist?",
        max_hops=2)
    assert r.hops <= 2, f"hop cap breached: {r.hops}"
    assert isinstance(r.answer, str)
    # 2 hops * (decompose + answer) + 1 finalize = 5 upper bound
    assert r.llm_calls <= 5, f"call budget breached: {r.llm_calls}"


@pytest.mark.integration
def test_state_accumulates_across_hops():
    if not (verify_connectivity() and ollama_is_up()):
        pytest.skip("services unavailable")
    from hoprag.data import load_sample
    ex = [e for e in load_sample() if e.qtype == "bridge"][0]
    r = run_agent(ex.question, max_hops=3)
    assert r.hops >= 1
    assert len(r.facts) == r.hops, "one recorded fact per hop"
    assert len(r.sub_questions) >= 1
    assert r.chunks, "no chunks accumulated"
    assert all("->" in f for f in r.facts)


@pytest.mark.integration
def test_agent_stops_early_when_one_hop_suffices():
    """A comparison question names both entities, so decomposition should
    terminate rather than invent a second hop."""
    if not (verify_connectivity() and ollama_is_up()):
        pytest.skip("services unavailable")
    r = run_agent('Who released the song "With or Without You" first, '
                  'Jai McDowall or U2?', max_hops=3)
    assert r.hops < 3, f"did not stop early: {r.hops} hops"


@pytest.mark.integration
def test_latency_budget():
    """Local inference makes an agent loop expensive; a regression here is a
    cost regression even when accuracy is unchanged."""
    if not (verify_connectivity() and ollama_is_up()):
        pytest.skip("services unavailable")
    from hoprag.data import load_sample
    ex = [e for e in load_sample() if e.qtype == "bridge"][0]
    r = run_agent(ex.question, max_hops=3)
    assert r.total_s < 90, f"agent took {r.total_s:.0f}s"
