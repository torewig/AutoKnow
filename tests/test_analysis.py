import json
from pathlib import Path

from faktisk.analysis import (
    actor_counts,
    label_articles,
    summary,
    to_frame,
    verdict_by_lean,
)

FIXTURE = Path(__file__).resolve().parents[1] / "data" / "sample" / "articles.json"


def _load():
    return json.loads(FIXTURE.read_text(encoding="utf-8"))


def test_labelling_covers_all_blocks():
    labelled = label_articles(_load())
    leans = {x.lean for x in labelled}
    assert {"left", "center", "right", "other"} <= leans


def test_verdict_by_lean_shape():
    df = to_frame(label_articles(_load()))
    table = verdict_by_lean(df)
    # 3 political blocks × 6 verdict buckets, even if some are 0.
    assert table.shape == (3, 6)
    assert set(table.index) == {"left", "center", "right"}


def test_actor_counts_nonempty():
    df = to_frame(label_articles(_load()))
    counts = actor_counts(df)
    assert len(counts) > 0
    assert set(counts.columns) == {"lean", "party", "n"}


def test_summary_shape_and_shares():
    df = to_frame(label_articles(_load()))
    stats = summary(df)
    assert stats["n_articles"] == 20
    shares = stats["target_share"]
    assert set(shares.keys()) == {"left", "center", "right"}
    total = sum(shares.values())
    assert abs(total - 1.0) < 1e-9 or total == 0.0
