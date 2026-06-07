from logic_lib.registry import fire, list_by_layer


def test_l03_composite_layer_count():
    assert len(list_by_layer("L03_composite")) == 30


def test_sideword_excluding_fires():
    rr = fire("sideword_excluding", question=1)
    assert rr.fired is True
    assert rr.layer == "L03_composite"


def test_sub_formula_match_fires():
    rr = fire("sub_formula_match", side_words=1, formula_registry=1)
    assert rr.fired is True
    assert rr.rule_id == "sub_formula_match"


def test_self_consistency_3path_missing_input_abstains():
    rr = fire("self_consistency_3path", missing_key=None)
    assert rr.fired is False
    assert rr.output == "cannot determine"
