"""Map Norwegian political actors to left/center/right blocks.

Placement follows the standard left–right ordering of the Storting parties.
See METHODOLOGY.md for caveats (notably MDG).
"""

from __future__ import annotations

import re
import unicodedata
from dataclasses import dataclass
from typing import Iterable, Literal

Lean = Literal["left", "center", "right", "other"]

PARTY_LEAN: dict[str, Lean] = {
    "rødt": "left",
    "r": "left",
    "sv": "left",
    "sosialistisk venstreparti": "left",
    "ap": "left",
    "arbeiderpartiet": "left",
    "mdg": "left",
    "miljøpartiet de grønne": "left",
    "sp": "center",
    "senterpartiet": "center",
    "v": "center",
    "venstre": "center",
    "krf": "center",
    "kristelig folkeparti": "center",
    "h": "right",
    "høyre": "right",
    "frp": "right",
    "fremskrittspartiet": "right",
}

# Individuals → party. Keep current and recent cabinet / parliamentary-group
# leaders; extend as needed.
PERSON_PARTY: dict[str, str] = {
    # AP
    "jonas gahr støre": "ap",
    "trond giske": "ap",
    "anniken huitfeldt": "ap",
    "hadia tajik": "ap",
    "tonje brenna": "ap",
    "espen barth eide": "ap",
    "jan christian vestre": "ap",
    "kjersti stenseng": "ap",
    # SV
    "kirsti bergstø": "sv",
    "audun lysbakken": "sv",
    "kari elisabeth kaski": "sv",
    "lars haltbrekken": "sv",
    # Rødt
    "bjørnar moxnes": "rødt",
    "marie sneve martinussen": "rødt",
    "mímir kristjánsson": "rødt",
    "mimir kristjansson": "rødt",
    "seher aydar": "rødt",
    # MDG
    "arild hermstad": "mdg",
    "une bastholm": "mdg",
    "rasmus hansson": "mdg",
    "lan marie berg": "mdg",
    # Sp
    "trygve slagsvold vedum": "sp",
    "jan bøhler": "sp",
    "marit arnstad": "sp",
    "ola borten moe": "sp",
    "sandra borch": "sp",
    # V
    "guri melby": "v",
    "abid raja": "v",
    "ola elvestuen": "v",
    "sveinung rotevatn": "v",
    # KrF
    "kjell ingolf ropstad": "krf",
    "dag inge ulstein": "krf",
    "olaug bollestad": "krf",
    "hans fredrik grøvan": "krf",
    # H
    "erna solberg": "h",
    "nikolai astrup": "h",
    "tina bru": "h",
    "henrik asheim": "h",
    "jan tore sanner": "h",
    "ine eriksen søreide": "h",
    "linda hofstad helleland": "h",
    # FrP
    "sylvi listhaug": "frp",
    "ketil solvik-olsen": "frp",
    "hans andreas limi": "frp",
    "carl i. hagen": "frp",
    "siv jensen": "frp",
    "jon helgheim": "frp",
}


@dataclass(frozen=True)
class ActorMatch:
    raw: str
    party: str | None
    lean: Lean


def _normalize(text: str) -> str:
    text = text.lower().strip()
    # Collapse whitespace; keep å/æ/ø intact.
    text = re.sub(r"\s+", " ", text)
    return text


_NORDIC_FOLD = str.maketrans(
    {"å": "a", "Å": "a", "ø": "o", "Ø": "o", "æ": "ae", "Æ": "ae"}
)


def _strip_diacritics(text: str) -> str:
    text = text.translate(_NORDIC_FOLD)
    return "".join(
        c for c in unicodedata.normalize("NFD", text) if unicodedata.category(c) != "Mn"
    )


def classify_actor(raw: str, *, mdg_as_center: bool = False) -> ActorMatch:
    """Return the political block for a single actor string.

    Matching is case-insensitive and tolerates missing diacritics. Party
    abbreviations (AP, H, FrP, …) are matched as whole words so a surname
    like "Håland" is not confused with party "H".
    """
    if not raw:
        return ActorMatch(raw=raw, party=None, lean="other")

    norm = _normalize(raw)
    norm_ascii = _strip_diacritics(norm)

    # 1. Direct person hit.
    for name, party in PERSON_PARTY.items():
        if name in norm or _strip_diacritics(name) in norm_ascii:
            lean = PARTY_LEAN[party]
            if mdg_as_center and party == "mdg":
                lean = "center"
            return ActorMatch(raw=raw, party=party, lean=lean)

    # 2. Party-name hit (multi-word names first so "Arbeiderpartiet" wins
    #    over a bare "AP" match on a different token).
    parties_sorted = sorted(PARTY_LEAN.keys(), key=len, reverse=True)
    for party in parties_sorted:
        if " " in party:
            if party in norm or _strip_diacritics(party) in norm_ascii:
                lean = PARTY_LEAN[party]
                if mdg_as_center and party == "mdg":
                    lean = "center"
                return ActorMatch(raw=raw, party=party, lean=lean)
        else:
            # Whole-word match for abbreviations and single-word party names.
            party_ascii = _strip_diacritics(party)
            pattern = rf"(?<![\wæøå])({re.escape(party)})(?![\wæøå])"
            pattern_ascii = rf"(?<![\w])({re.escape(party_ascii)})(?![\w])"
            if re.search(pattern, norm) or re.search(pattern_ascii, norm_ascii):
                lean = PARTY_LEAN[party]
                if mdg_as_center and party == "mdg":
                    lean = "center"
                return ActorMatch(raw=raw, party=party, lean=lean)

    return ActorMatch(raw=raw, party=None, lean="other")


def classify_actors(items: Iterable[str], **kwargs) -> list[ActorMatch]:
    return [classify_actor(x, **kwargs) for x in items]
