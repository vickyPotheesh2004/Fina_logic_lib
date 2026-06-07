from logic_lib.registry import fire, list_by_layer


def test_l06_verification_layer_count():
    assert len(list_by_layer("L06_verification")) == 25


def test_sanity_margin_bound_fires():
    rr = fire("sanity_margin_bound", margin=1)
    assert rr.fired is True
    assert rr.layer == "L06_verification"


def test_citation_required_fires():
    rr = fire("citation_required", answer=1, citation=1)
    assert rr.fired is True
    assert rr.rule_id == "citation_required"


def test_final_gate_missing_input_abstains():
    rr = fire("final_gate", missing_key=None)
    assert rr.fired is False
    assert rr.output == "cannot determine"
