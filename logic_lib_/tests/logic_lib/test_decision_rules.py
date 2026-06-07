from logic_lib.registry import fire, list_by_layer


def test_l02_decision_layer_count():
    assert len(list_by_layer("L02_decision")) == 50


def test_liquidity_current_ratio_fires():
    rr = fire("liquidity_current_ratio", current_ratio=1)
    assert rr.fired is True
    assert rr.layer == "L02_decision"


def test_concentration_risk_fires():
    rr = fire("concentration_risk", top_share=1)
    assert rr.fired is True
    assert rr.rule_id == "concentration_risk"


def test_going_concern_signal_missing_input_abstains():
    rr = fire("going_concern_signal", missing_key=None)
    assert rr.fired is False
    assert rr.output == "cannot determine"
