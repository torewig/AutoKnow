from faktisk.stance import stance_label, stance_score
from faktisk.verdict import parse_verdict


def test_parse_canonical_labels():
    assert parse_verdict("Faktisk helt sant") == "helt_sant"
    assert parse_verdict("Faktisk helt feil") == "helt_feil"
    assert parse_verdict("Delvis sant") == "delvis_sant"
    assert parse_verdict("Delvis feil") == "delvis_feil"
    assert parse_verdict("Uavgjort") == "uavgjort"


def test_specific_wins_over_general():
    # "Faktisk helt feil" must not collapse to "Faktisk feil".
    assert parse_verdict("Faktisk helt feil") == "helt_feil"
    assert parse_verdict("Faktisk feil") == "helt_feil"


def test_unknown_and_empty():
    assert parse_verdict(None) == "unknown"
    assert parse_verdict("") == "unknown"
    assert parse_verdict("noe helt annet") == "unknown"


def test_stance_ordering():
    scores = [stance_score(v) for v in ("helt_sant", "delvis_sant", "uavgjort", "delvis_feil", "helt_feil")]
    assert scores == [2, 1, 0, -1, -2]
    assert stance_score("unknown") is None


def test_stance_labels():
    assert stance_label("helt_sant") == "supports"
    assert stance_label("helt_feil") == "refutes"
    assert stance_label("uavgjort") == "neutral"
