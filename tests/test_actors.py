from faktisk.actors import classify_actor


def test_person_lookup():
    assert classify_actor("Jonas Gahr Støre").lean == "left"
    assert classify_actor("Erna Solberg").lean == "right"
    assert classify_actor("Trygve Slagsvold Vedum").lean == "center"


def test_party_abbreviation_whole_word():
    # "H" matches only as a whole token, not inside "Håland".
    assert classify_actor("Håland").lean == "other"
    assert classify_actor("Ordfører (H)").lean == "right"


def test_party_full_name():
    assert classify_actor("Arbeiderpartiet").lean == "left"
    assert classify_actor("Fremskrittspartiet").lean == "right"
    assert classify_actor("Senterpartiet").lean == "center"


def test_diacritic_tolerance():
    assert classify_actor("Hoyre").lean == "right"
    assert classify_actor("Rodt").lean == "left"


def test_mdg_placement_flag():
    assert classify_actor("Arild Hermstad").lean == "left"
    assert classify_actor("Arild Hermstad", mdg_as_center=True).lean == "center"
    assert classify_actor("MDG", mdg_as_center=True).lean == "center"


def test_non_political_target_is_other():
    assert classify_actor("VG Nett").lean == "other"
    assert classify_actor("Donald Trump").lean == "other"
    assert classify_actor("").lean == "other"


def test_target_with_party_suffix():
    match = classify_actor("Kirsti Bergstø (SV)")
    assert match.lean == "left"
    assert match.party == "sv"
