from __future__ import annotations

import importlib.util
from pathlib import Path

from logic_lib.base import RULE_REGISTRY, RuleResult
from logic_lib.registry import fire


ROOT = Path(__file__).resolve().parents[2]
REGISTRY_FILE = ROOT / "rule_registry.py"

spec = importlib.util.spec_from_file_location("pdr_rule_registry", REGISTRY_FILE)
mod = importlib.util.module_from_spec(spec)
assert spec.loader is not None
spec.loader.exec_module(mod)

EXPECTED_MODULE_BY_LAYER = {
    "L01_extraction": "logic_lib.extraction_resolver",
    "L02_decision": "logic_lib.decision_rules",
    "L03_composite": "logic_lib.composite_resolver",
    "L04_reconciliation": "logic_lib.reconciliation",
    "L05_narrative": "logic_lib.narrative_reasoner",
    "L06_verification": "logic_lib.verifier",
}


def _dummy_inputs(trigger_text: str):
    keys = [k.strip() for k in trigger_text.split(",") if k.strip()]
    return {k: 1 for k in keys} if keys else {"value": 1}


def _missing_inputs(trigger_text: str):
    keys = [k.strip() for k in trigger_text.split(",") if k.strip()]
    if not keys:
        return {"value": None}
    out = {k: 1 for k in keys}
    out[keys[0]] = None
    return out


def test_catalog_count_is_195():
    rows = []
    for layer_key, layer in mod.LAYERS.items():
        for rule in layer["rules"]:
            rows.append((layer_key, layer, rule))
    assert len(rows) == 195


def test_every_catalog_rule_registered_with_exact_metadata():
    for layer_key, layer in mod.LAYERS.items():
        for rid, name, _desc, logic, _triggers in layer["rules"]:
            assert rid in RULE_REGISTRY, f"Missing rule: {rid}"
            meta = RULE_REGISTRY[rid]
            assert meta["name"] == name
            assert meta["layer"] == layer_key
            assert meta["logic"] == logic
            assert meta["fn"].__module__ == EXPECTED_MODULE_BY_LAYER[layer_key]


def test_every_registered_rule_is_in_catalog():
    catalog_ids = set()
    for _layer_key, layer in mod.LAYERS.items():
        for rid, *_ in layer["rules"]:
            catalog_ids.add(rid)
    assert set(RULE_REGISTRY.keys()) == catalog_ids


def test_fire_success_for_all_rules_with_dummy_inputs():
    for layer_key, layer in mod.LAYERS.items():
        for rid, name, _desc, _logic, triggers in layer["rules"]:
            rr = fire(rid, **_dummy_inputs(triggers))
            assert isinstance(rr, RuleResult)
            assert rr.rule_id == rid
            assert rr.rule_name == name
            assert rr.layer == layer_key


def test_missing_input_abstains_for_all_rules():
    for layer_key, layer in mod.LAYERS.items():
        for rid, _name, _desc, _logic, triggers in layer["rules"]:
            rr = fire(rid, **_missing_inputs(triggers))
            assert rr.layer == layer_key
            assert rr.fired is False
            assert rr.output == "cannot determine"
