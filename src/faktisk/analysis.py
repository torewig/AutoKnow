"""Aggregate labelled articles into the lean/verdict tables used in the report."""

from __future__ import annotations

from dataclasses import dataclass
from typing import Iterable

import pandas as pd
from scipy.stats import chi2_contingency

from .actors import Lean, classify_actor
from .stance import STANCE_LABEL, stance_score
from .verdict import Verdict, parse_verdict

LEAN_ORDER: list[Lean] = ["left", "center", "right", "other"]
VERDICT_ORDER: list[Verdict] = [
    "helt_sant",
    "delvis_sant",
    "uavgjort",
    "delvis_feil",
    "helt_feil",
    "unknown",
]


@dataclass
class LabelledArticle:
    url: str
    target: str
    party: str | None
    lean: Lean
    verdict: Verdict
    stance: int | None
    stance_label: str


def label_articles(
    articles: Iterable[dict], *, mdg_as_center: bool = False
) -> list[LabelledArticle]:
    labelled: list[LabelledArticle] = []
    for a in articles:
        match = classify_actor(a.get("target", ""), mdg_as_center=mdg_as_center)
        verdict = parse_verdict(a.get("verdict_raw", ""))
        labelled.append(
            LabelledArticle(
                url=a.get("url", ""),
                target=a.get("target", ""),
                party=match.party,
                lean=match.lean,
                verdict=verdict,
                stance=stance_score(verdict),
                stance_label=STANCE_LABEL[verdict],
            )
        )
    return labelled


def to_frame(labelled: list[LabelledArticle]) -> pd.DataFrame:
    return pd.DataFrame(
        [
            {
                "url": x.url,
                "target": x.target,
                "party": x.party,
                "lean": x.lean,
                "verdict": x.verdict,
                "stance": x.stance,
                "stance_label": x.stance_label,
            }
            for x in labelled
        ]
    )


def actor_counts(df: pd.DataFrame) -> pd.DataFrame:
    counts = (
        df.groupby(["lean", "party"], dropna=False)
        .size()
        .reset_index(name="n")
        .sort_values(["lean", "n"], ascending=[True, False])
    )
    return counts


def verdict_by_lean(df: pd.DataFrame, *, include_other: bool = False) -> pd.DataFrame:
    if not include_other:
        df = df[df["lean"] != "other"]
    table = (
        df.pivot_table(
            index="lean",
            columns="verdict",
            values="url",
            aggfunc="count",
            fill_value=0,
        )
        .reindex(index=[l for l in LEAN_ORDER if include_other or l != "other"])
        .reindex(columns=VERDICT_ORDER, fill_value=0)
    )
    return table


def mean_stance_by_lean(df: pd.DataFrame) -> pd.DataFrame:
    out = (
        df[df["stance"].notna() & (df["lean"] != "other")]
        .groupby("lean")["stance"]
        .agg(["count", "mean", "std"])
        .reindex(["left", "center", "right"])
    )
    return out


def chi_square_lean_verdict(df: pd.DataFrame) -> dict:
    table = verdict_by_lean(df, include_other=False)
    # Drop all-zero columns so chi2 is defined.
    table = table.loc[:, (table.sum(axis=0) > 0)]
    if table.shape[0] < 2 or table.shape[1] < 2:
        return {"chi2": None, "p": None, "dof": None, "note": "too few cells"}
    chi2, p, dof, _ = chi2_contingency(table.values)
    return {"chi2": float(chi2), "p": float(p), "dof": int(dof), "n": int(table.values.sum())}


def summary(df: pd.DataFrame) -> dict:
    targeted = df[df["lean"] != "other"]
    return {
        "n_articles": int(len(df)),
        "n_with_political_target": int(len(targeted)),
        "target_share": {
            lean: float((targeted["lean"] == lean).mean()) if len(targeted) else 0.0
            for lean in ["left", "center", "right"]
        },
        "mean_stance": mean_stance_by_lean(df)["mean"].to_dict(),
        "chi_square_lean_verdict": chi_square_lean_verdict(df),
    }
