"""LLM-as-judge for extracted relations.

The guide endorses an LLM judge for scoring, but a judge is only worth the
calibration behind it. Two safeguards:

  * Ideally the judge is not the extraction model. That is no longer possible:
    qwen3:8b is the only local model that can do both jobs. qwen3:4b ignores
    reasoning=False and narrates ("First, the question is...") so every verdict
    is unparseable; llama3.2:3b parses but answers UNCLEAR 82% of the time.
    So the 8B judges its own output, and the bias that invites is bounded by
    measurement rather than assumed away: on the 28 relations llama3.2:3b was
    willing to decide, it agreed with qwen3:8b 27/28 (96%).
  * Every verdict is written to disk with the evidence sentence, so a human
    can spot-check a sample and we can report judge-vs-human agreement rather
    than asking anyone to trust the judge.

A judged number is an estimate. It is labelled as one.
"""

from __future__ import annotations

import re
from dataclasses import dataclass

from langchain_ollama import ChatOllama

from .config import get_settings

PROMPT = """You are checking whether a relation was correctly extracted from a text.

Text:
{text}

Claimed relation: {source} --{relation}--> {target}

Does the text explicitly state this relation, in this direction?
Answer with exactly one word: CORRECT, WRONG, or UNCLEAR.
- CORRECT: the text states it, and the direction is right.
- WRONG: the text does not state it, or the direction is reversed.
- UNCLEAR: arguable or only implied.

Answer:"""

_VERDICT = re.compile(r"\b(CORRECT|WRONG|UNCLEAR)\b", re.IGNORECASE)


@dataclass
class Verdict:
    source: str
    relation: str
    target: str
    title: str
    verdict: str          # CORRECT | WRONG | UNCLEAR | UNPARSEABLE
    raw: str


def get_judge(model: str | None = None) -> ChatOllama:
    s = get_settings()
    return ChatOllama(
        model=model or s.judge_model,
        base_url=s.ollama_base_url,
        temperature=0.0,
        seed=s.random_seed,
        reasoning=False,
        num_predict=8,     # one word; anything longer is the model rambling
        num_ctx=4096,
        keep_alive="30m",
    )


def judge_relation(judge, text: str, title: str,
                   source: str, relation: str, target: str) -> Verdict:
    reply = judge.invoke(PROMPT.format(
        text=text[:1200], source=source, relation=relation, target=target))
    raw = (reply.content or "").strip()
    m = _VERDICT.search(raw)
    return Verdict(source, relation, target, title,
                   m.group(1).upper() if m else "UNPARSEABLE", raw[:60])


def summarize(verdicts: list[Verdict]) -> dict:
    """Precision counts UNCLEAR as neither correct nor wrong.

    Folding arguable cases into either bucket would quietly move the headline
    number, so they are reported separately and excluded from the denominator.
    """
    n = len(verdicts)
    correct = sum(v.verdict == "CORRECT" for v in verdicts)
    wrong = sum(v.verdict == "WRONG" for v in verdicts)
    unclear = sum(v.verdict == "UNCLEAR" for v in verdicts)
    bad = sum(v.verdict == "UNPARSEABLE" for v in verdicts)
    decided = correct + wrong
    return {
        "n": n,
        "correct": correct,
        "wrong": wrong,
        "unclear": unclear,
        "unparseable": bad,
        "precision_excluding_unclear": round(correct / decided, 4) if decided else None,
        "precision_unclear_as_wrong": round(correct / n, 4) if n else None,
    }
