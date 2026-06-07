from logic_lib.registry import fire, list_by_layer


def test_l01_extraction_layer_count():
    assert len(list_by_layer("L01_extraction")) == 45


def test_fy_filter_explicit_fires():
    rr = fire("fy_filter_explicit", question=1, table_cells=1)
    assert rr.fired is True
    assert rr.layer == "L01_extraction"


def test_currency_usd_convert_fires():
    rr = fire("currency_usd_convert", value=1, currency=1, fx_rate=1)
    assert rr.fired is True
    assert rr.rule_id == "currency_usd_convert"


def test_line_item_aggregation_missing_input_abstains():
    rr = fire("line_item_aggregation", missing_key=None)
    assert rr.fired is False
    assert rr.output == "cannot determine"
