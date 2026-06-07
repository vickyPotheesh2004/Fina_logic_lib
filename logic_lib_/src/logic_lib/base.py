from __future__ import annotations

from dataclasses import dataclass, field
from typing import Any, Callable, Dict


@dataclass
class RuleResult:
    rule_id: str
    rule_name: str
    fired: bool
    output: Any
    branch: str = ""
    reason: str = ""
    confidence: float = 1.0
    layer: str = ""
    inputs_used: Dict[str, Any] = field(default_factory=dict)


RULE_REGISTRY: Dict[str, Dict[str, Any]] = {}


def rule(rid: str, name: str, layer: str, logic_desc: str) -> Callable[[Callable[..., RuleResult]], Callable[..., RuleResult]]:
    def wrap(fn: Callable[..., RuleResult]) -> Callable[..., RuleResult]:
        RULE_REGISTRY[rid] = {
            "fn": fn,
            "name": name,
            "layer": layer,
            "logic": logic_desc,
        }
        return fn

    return wrap
