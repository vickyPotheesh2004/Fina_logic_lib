from logic_lib.registry import fire, list_by_layer


def test_l05_narrative_layer_count():
    assert len(list_by_layer("L05_narrative")) == 20


def test_route_mdna_fires():
    rr = fire("route_mdna", question=1)
    assert rr.fired is True
    assert rr.layer == "L05_narrative"


def test_compare_narrative_fires():
    rr = fire("compare_narrative", text_current=1, text_prior=1)
    assert rr.fired is True
    assert rr.rule_id == "compare_narrative"


def test_hedge_language_flag_missing_input_abstains():
    rr = fire("hedge_language_flag", missing_key=None)
    assert rr.fired is False
    assert rr.output == "cannot determine"
