from __future__ import annotations

from typing import Any, Dict, List

from .base import RULE_REGISTRY

# Import modules so decorators register all rules.
from . import extraction_resolver  # noqa: F401
from . import decision_rules  # noqa: F401
from . import composite_resolver  # noqa: F401
from . import reconciliation  # noqa: F401
from . import narrative_reasoner  # noqa: F401
from . import verifier  # noqa: F401


def fire(rule_id: str, **kwargs):
    if rule_id not in RULE_REGISTRY:
        raise KeyError(f"Unknown rule_id: {rule_id}")
    return RULE_REGISTRY[rule_id]["fn"](**kwargs)


def search_rules(query: str) -> List[str]:
    q = query.lower().strip()
    out = []
    for rid, meta in RULE_REGISTRY.items():
        if q in rid.lower() or q in meta["name"].lower() or q in meta["logic"].lower():
            out.append(rid)
    return sorted(out)


def list_by_layer(layer: str) -> List[str]:
    return sorted([rid for rid, meta in RULE_REGISTRY.items() if meta["layer"] == layer])


def describe(rule_id: str) -> Dict[str, Any]:
    if rule_id not in RULE_REGISTRY:
        raise KeyError(f"Unknown rule_id: {rule_id}")
    m = RULE_REGISTRY[rule_id]
    return {"id": rule_id, "name": m["name"], "layer": m["layer"], "logic": m["logic"]}
