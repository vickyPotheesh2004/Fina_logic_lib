from logic_lib.registry import fire, list_by_layer


def test_l04_reconciliation_layer_count():
    assert len(list_by_layer("L04_reconciliation")) == 25


def test_align_period_annual_fires():
    rr = fire("align_period_annual", values=1, period_type=1)
    assert rr.fired is True
    assert rr.layer == "L04_reconciliation"


def test_restate_align_fires():
    rr = fire("restate_align", original=1, restated=1)
    assert rr.fired is True
    assert rr.rule_id == "restate_align"


def test_period_to_cumulative_missing_input_abstains():
    rr = fire("period_to_cumulative", missing_key=None)
    assert rr.fired is False
    assert rr.output == "cannot determine"
