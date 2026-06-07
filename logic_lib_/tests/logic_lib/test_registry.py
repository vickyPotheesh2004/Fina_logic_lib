from logic_lib.base import RULE_REGISTRY
from logic_lib.registry import describe, fire, list_by_layer, search_rules


def test_registry_has_all_rules():
    assert len(RULE_REGISTRY) == 195


def test_registry_ids_unique():
    ids = list(RULE_REGISTRY.keys())
    assert len(ids) == len(set(ids))


def test_list_by_layer_counts():
    assert len(list_by_layer("L01_extraction")) == 45
    assert len(list_by_layer("L02_decision")) == 50
    assert len(list_by_layer("L03_composite")) == 30
    assert len(list_by_layer("L04_reconciliation")) == 25
    assert len(list_by_layer("L05_narrative")) == 20
    assert len(list_by_layer("L06_verification")) == 25


def test_search_and_describe_and_fire():
    ids = search_rules("liquidity")
    assert "liquidity_current_ratio" in ids
    meta = describe("liquidity_current_ratio")
    assert meta["layer"] == "L02_decision"
    rr = fire("liquidity_current_ratio", current_ratio=2.1)
    assert rr.fired is True
