"""Map a fact-check verdict to an ordinal stance score.

Faktisk.no's verdict *is* the article's stance toward the checked claim:
"helt sant" (+2) = full support, "helt feil" (-2) = full refutation.
Using the verdict directly keeps the measurement transparent and avoids
the reliability problems of a black-box classifier.

A `stance_from_text` hook is included for optional embedding-based stance
detection; it is not wired into the default pipeline.
"""

from __future__ import annotations

from .verdict import Verdict

STANCE_SCORE: dict[Verdict, int | None] = {
    "helt_sant": 2,
    "delvis_sant": 1,
    "uavgjort": 0,
    "delvis_feil": -1,
    "helt_feil": -2,
    "unknown": None,
}

STANCE_LABEL: dict[Verdict, str] = {
    "helt_sant": "supports",
    "delvis_sant": "partly_supports",
    "uavgjort": "neutral",
    "delvis_feil": "partly_refutes",
    "helt_feil": "refutes",
    "unknown": "unknown",
}


def stance_score(verdict: Verdict) -> int | None:
    return STANCE_SCORE[verdict]


def stance_label(verdict: Verdict) -> str:
    return STANCE_LABEL[verdict]


def stance_from_text(article_text: str) -> int | None:
    """Hook for a future text-based stance classifier.

    Deliberately not implemented — the verdict is a stronger signal than
    anything we can recover from the article body with a rule-based
    classifier, and a learned model needs labelled training data outside
    the scope of this repo.
    """
    raise NotImplementedError(
        "Text-based stance detection is a planned extension; see METHODOLOGY.md §3."
    )
