"""Parse and normalise faktisk.no verdict labels."""

from __future__ import annotations

import re
from typing import Literal

Verdict = Literal[
    "helt_sant",
    "delvis_sant",
    "uavgjort",
    "delvis_feil",
    "helt_feil",
    "unknown",
]

# Order matters: longest / most specific patterns first, so "faktisk helt feil"
# is not shadowed by "faktisk feil".
_PATTERNS: list[tuple[re.Pattern[str], Verdict]] = [
    (re.compile(r"faktisk\s+helt\s+sant", re.I), "helt_sant"),
    (re.compile(r"faktisk\s+helt\s+feil", re.I), "helt_feil"),
    (re.compile(r"delvis\s+sant", re.I), "delvis_sant"),
    (re.compile(r"delvis\s+feil", re.I), "delvis_feil"),
    (re.compile(r"(uavgjort|ikke\s+sikkert|usikkert)", re.I), "uavgjort"),
    (re.compile(r"faktisk\s+sant", re.I), "helt_sant"),
    (re.compile(r"faktisk\s+feil", re.I), "helt_feil"),
]


def parse_verdict(raw: str | None) -> Verdict:
    if not raw:
        return "unknown"
    for pattern, label in _PATTERNS:
        if pattern.search(raw):
            return label
    return "unknown"
