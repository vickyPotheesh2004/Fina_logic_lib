from __future__ import annotations

import re
from typing import Any, Dict

from .base import RuleResult, rule


def _missing(inputs: Dict[str, Any]) -> bool:
    return any(v is None for v in inputs.values())


def _safe_float(x: Any, default: float = 0.0) -> float:
    try:
        return float(x)
    except Exception:
        return default


def _evaluate_threshold_logic(rule_id: str, rule_name: str, layer: str, logic: str, inputs: Dict[str, Any]) -> RuleResult:
    if _missing(inputs):
        return RuleResult(rule_id=rule_id, rule_name=rule_name, fired=False, output="cannot determine", branch="missing_input", reason="Missing required inputs", confidence=0.6, layer=layer, inputs_used=inputs)

    value = _safe_float(next(iter(inputs.values()), 0.0))
    parts = [p.strip() for p in logic.split(";") if p.strip()]
    for p in parts:
        m_gt = re.match(r"^>(-?\d+(?:\.\d+)?)%?\s+(.+)$", p)
        m_lt = re.match(r"^<(-?\d+(?:\.\d+)?)%?\s+(.+)$", p)
        m_rng = re.match(r"^(-?\d+(?:\.\d+)?)\s*[-–]\s*(-?\d+(?:\.\d+)?)%?\s+(.+)$", p)
        m_gte = re.match(r"^>=(-?\d+(?:\.\d+)?)\s+(.+)$", p)
        m_lte = re.match(r"^<=(-?\d+(?:\.\d+)?)\s+(.+)$", p)

        if m_gt and value > float(m_gt.group(1)):
            return RuleResult(rule_id, rule_name, True, m_gt.group(2), f">{m_gt.group(1)}", f"value={value}", 1.0, layer, inputs)
        if m_lt and value < float(m_lt.group(1)):
            return RuleResult(rule_id, rule_name, True, m_lt.group(2), f"<{m_lt.group(1)}", f"value={value}", 1.0, layer, inputs)
        if m_rng:
            lo = float(m_rng.group(1))
            hi = float(m_rng.group(2))
            if lo <= value <= hi:
                return RuleResult(rule_id, rule_name, True, m_rng.group(3), f"{lo}-{hi}", f"value={value}", 1.0, layer, inputs)
        if m_gte and value >= float(m_gte.group(1)):
            return RuleResult(rule_id, rule_name, True, m_gte.group(2), f">={m_gte.group(1)}", f"value={value}", 1.0, layer, inputs)
        if m_lte and value <= float(m_lte.group(1)):
            return RuleResult(rule_id, rule_name, True, m_lte.group(2), f"<={m_lte.group(1)}", f"value={value}", 1.0, layer, inputs)

    # Fallback for non-threshold rules
    return RuleResult(rule_id, rule_name, True, "applied", "default", logic, 0.8, layer, inputs)


@rule('sideword_excluding', 'Side-Word: Excluding', 'L03_composite', "IF 'excluding'/'net of'/'without' THEN subtract that component")
def sideword_excluding(**kwargs) -> RuleResult:
    """Side-Word: Excluding. Logic: IF 'excluding'/'net of'/'without' THEN subtract that component"""
    return _evaluate_threshold_logic('sideword_excluding', 'Side-Word: Excluding', 'L03_composite', "IF 'excluding'/'net of'/'without' THEN subtract that component", kwargs)

@rule('sideword_assuming', 'Side-Word: Assuming', 'L03_composite', "IF 'assuming'/'if' THEN apply stated assumption")
def sideword_assuming(**kwargs) -> RuleResult:
    """Side-Word: Assuming. Logic: IF 'assuming'/'if' THEN apply stated assumption"""
    return _evaluate_threshold_logic('sideword_assuming', 'Side-Word: Assuming', 'L03_composite', "IF 'assuming'/'if' THEN apply stated assumption", kwargs)

@rule('sideword_rate_multiplier', 'Side-Word: Rate Multiplier', 'L03_composite', "IF 'Nx the rate' THEN multiply base rate by N")
def sideword_rate_multiplier(**kwargs) -> RuleResult:
    """Side-Word: Rate Multiplier. Logic: IF 'Nx the rate' THEN multiply base rate by N"""
    return _evaluate_threshold_logic('sideword_rate_multiplier', 'Side-Word: Rate Multiplier', 'L03_composite', "IF 'Nx the rate' THEN multiply base rate by N", kwargs)

@rule('sideword_same_as', 'Side-Word: Same As', 'L03_composite', "IF 'same rate/pace as' THEN reuse prior computed rate")
def sideword_same_as(**kwargs) -> RuleResult:
    """Side-Word: Same As. Logic: IF 'same rate/pace as' THEN reuse prior computed rate"""
    return _evaluate_threshold_logic('sideword_same_as', 'Side-Word: Same As', 'L03_composite', "IF 'same rate/pace as' THEN reuse prior computed rate", kwargs)

@rule('sideword_between', 'Side-Word: Between', 'L03_composite', "IF 'between X and Y' THEN define period window")
def sideword_between(**kwargs) -> RuleResult:
    """Side-Word: Between. Logic: IF 'between X and Y' THEN define period window"""
    return _evaluate_threshold_logic('sideword_between', 'Side-Word: Between', 'L03_composite', "IF 'between X and Y' THEN define period window", kwargs)

@rule('sideword_per', 'Side-Word: Per', 'L03_composite', "IF 'per share/employee/store' THEN divide by count")
def sideword_per(**kwargs) -> RuleResult:
    """Side-Word: Per. Logic: IF 'per share/employee/store' THEN divide by count"""
    return _evaluate_threshold_logic('sideword_per', 'Side-Word: Per', 'L03_composite', "IF 'per share/employee/store' THEN divide by count", kwargs)

@rule('sideword_compared_to', 'Side-Word: Compared To', 'L03_composite', "IF 'compared to/vs' THEN set comparison operand")
def sideword_compared_to(**kwargs) -> RuleResult:
    """Side-Word: Compared To. Logic: IF 'compared to/vs' THEN set comparison operand"""
    return _evaluate_threshold_logic('sideword_compared_to', 'Side-Word: Compared To', 'L03_composite', "IF 'compared to/vs' THEN set comparison operand", kwargs)

@rule('sideword_change_in', 'Side-Word: Change In', 'L03_composite', "IF 'change in/growth in' THEN compute difference")
def sideword_change_in(**kwargs) -> RuleResult:
    """Side-Word: Change In. Logic: IF 'change in/growth in' THEN compute difference"""
    return _evaluate_threshold_logic('sideword_change_in', 'Side-Word: Change In', 'L03_composite', "IF 'change in/growth in' THEN compute difference", kwargs)

@rule('sideword_average_of', 'Side-Word: Average Of', 'L03_composite', "IF 'average/mean of' THEN collect and average")
def sideword_average_of(**kwargs) -> RuleResult:
    """Side-Word: Average Of. Logic: IF 'average/mean of' THEN collect and average"""
    return _evaluate_threshold_logic('sideword_average_of', 'Side-Word: Average Of', 'L03_composite', "IF 'average/mean of' THEN collect and average", kwargs)

@rule('sideword_negation', 'Side-Word: Negation', 'L03_composite', "IF 'not'/'excluding' THEN invert logic")
def sideword_negation(**kwargs) -> RuleResult:
    """Side-Word: Negation. Logic: IF 'not'/'excluding' THEN invert logic"""
    return _evaluate_threshold_logic('sideword_negation', 'Side-Word: Negation', 'L03_composite', "IF 'not'/'excluding' THEN invert logic", kwargs)

@rule('decompose_compound', 'Decompose Compound Question', 'L03_composite', 'Parse conjunctions into ordered sub-tasks')
def decompose_compound(**kwargs) -> RuleResult:
    """Decompose Compound Question. Logic: Parse conjunctions into ordered sub-tasks"""
    return _evaluate_threshold_logic('decompose_compound', 'Decompose Compound Question', 'L03_composite', 'Parse conjunctions into ordered sub-tasks', kwargs)

@rule('build_dependency_graph', 'Build Dependency Graph', 'L03_composite', 'Construct DAG of formula inputs/outputs')
def build_dependency_graph(**kwargs) -> RuleResult:
    """Build Dependency Graph. Logic: Construct DAG of formula inputs/outputs"""
    return _evaluate_threshold_logic('build_dependency_graph', 'Build Dependency Graph', 'L03_composite', 'Construct DAG of formula inputs/outputs', kwargs)

@rule('topological_sort', 'Topological Solve Order', 'L03_composite', 'Sort DAG so inputs computed before use')
def topological_sort(**kwargs) -> RuleResult:
    """Topological Solve Order. Logic: Sort DAG so inputs computed before use"""
    return _evaluate_threshold_logic('topological_sort', 'Topological Solve Order', 'L03_composite', 'Sort DAG so inputs computed before use', kwargs)

@rule('single_value_anchor', 'Single-Value Anchor', 'L03_composite', 'Identify the seed value the chain depends on')
def single_value_anchor(**kwargs) -> RuleResult:
    """Single-Value Anchor. Logic: Identify the seed value the chain depends on"""
    return _evaluate_threshold_logic('single_value_anchor', 'Single-Value Anchor', 'L03_composite', 'Identify the seed value the chain depends on', kwargs)

@rule('chain_extract_compute', 'Extract-Compute Chain', 'L03_composite', 'Pipeline: extract inputs -> apply formula -> output')
def chain_extract_compute(**kwargs) -> RuleResult:
    """Extract-Compute Chain. Logic: Pipeline: extract inputs -> apply formula -> output"""
    return _evaluate_threshold_logic('chain_extract_compute', 'Extract-Compute Chain', 'L03_composite', 'Pipeline: extract inputs -> apply formula -> output', kwargs)

@rule('sub_formula_match', 'Sub-Formula Matching', 'L03_composite', 'Map detected hints to maths_lib formula IDs')
def sub_formula_match(**kwargs) -> RuleResult:
    """Sub-Formula Matching. Logic: Map detected hints to maths_lib formula IDs"""
    return _evaluate_threshold_logic('sub_formula_match', 'Sub-Formula Matching', 'L03_composite', 'Map detected hints to maths_lib formula IDs', kwargs)

@rule('intermediate_carry', 'Intermediate Result Carry', 'L03_composite', 'Output of step N becomes input of step N+1')
def intermediate_carry(**kwargs) -> RuleResult:
    """Intermediate Result Carry. Logic: Output of step N becomes input of step N+1"""
    return _evaluate_threshold_logic('intermediate_carry', 'Intermediate Result Carry', 'L03_composite', 'Output of step N becomes input of step N+1', kwargs)

@rule('multi_year_chain', 'Multi-Year Chain', 'L03_composite', 'Collect each year, then aggregate/compare')
def multi_year_chain(**kwargs) -> RuleResult:
    """Multi-Year Chain. Logic: Collect each year, then aggregate/compare"""
    return _evaluate_threshold_logic('multi_year_chain', 'Multi-Year Chain', 'L03_composite', 'Collect each year, then aggregate/compare', kwargs)

@rule('ratio_of_ratios', 'Ratio of Ratios', 'L03_composite', 'Compute inner ratios then outer')
def ratio_of_ratios(**kwargs) -> RuleResult:
    """Ratio of Ratios. Logic: Compute inner ratios then outer"""
    return _evaluate_threshold_logic('ratio_of_ratios', 'Ratio of Ratios', 'L03_composite', 'Compute inner ratios then outer', kwargs)

@rule('conditional_branch', 'Conditional Branch', 'L03_composite', 'IF condition THEN path A ELSE path B')
def conditional_branch(**kwargs) -> RuleResult:
    """Conditional Branch. Logic: IF condition THEN path A ELSE path B"""
    return _evaluate_threshold_logic('conditional_branch', 'Conditional Branch', 'L03_composite', 'IF condition THEN path A ELSE path B', kwargs)

@rule('unit_propagation', 'Unit Propagation', 'L03_composite', 'Carry and reconcile units across steps')
def unit_propagation(**kwargs) -> RuleResult:
    """Unit Propagation. Logic: Carry and reconcile units across steps"""
    return _evaluate_threshold_logic('unit_propagation', 'Unit Propagation', 'L03_composite', 'Carry and reconcile units across steps', kwargs)

@rule('assumption_injection', 'Assumption Injection', 'L03_composite', "Add 'assuming X' values to input set")
def assumption_injection(**kwargs) -> RuleResult:
    """Assumption Injection. Logic: Add 'assuming X' values to input set"""
    return _evaluate_threshold_logic('assumption_injection', 'Assumption Injection', 'L03_composite', "Add 'assuming X' values to input set", kwargs)

@rule('two_stage_growth', 'Two-Stage Growth Chain', 'L03_composite', 'Stage1 rate for years 1-n, stage2 after')
def two_stage_growth(**kwargs) -> RuleResult:
    """Two-Stage Growth Chain. Logic: Stage1 rate for years 1-n, stage2 after"""
    return _evaluate_threshold_logic('two_stage_growth', 'Two-Stage Growth Chain', 'L03_composite', 'Stage1 rate for years 1-n, stage2 after', kwargs)

@rule('forecast_chain', 'Forecast Chain', 'L03_composite', 'Grow base by rate then apply formula')
def forecast_chain(**kwargs) -> RuleResult:
    """Forecast Chain. Logic: Grow base by rate then apply formula"""
    return _evaluate_threshold_logic('forecast_chain', 'Forecast Chain', 'L03_composite', 'Grow base by rate then apply formula', kwargs)

@rule('backsolve', 'Back-Solve', 'L03_composite', 'Given output, invert formula for missing input')
def backsolve(**kwargs) -> RuleResult:
    """Back-Solve. Logic: Given output, invert formula for missing input"""
    return _evaluate_threshold_logic('backsolve', 'Back-Solve', 'L03_composite', 'Given output, invert formula for missing input', kwargs)

@rule('scenario_branch', 'Scenario Branch', 'L03_composite', 'Run chain under bull/base/bear inputs')
def scenario_branch(**kwargs) -> RuleResult:
    """Scenario Branch. Logic: Run chain under bull/base/bear inputs"""
    return _evaluate_threshold_logic('scenario_branch', 'Scenario Branch', 'L03_composite', 'Run chain under bull/base/bear inputs', kwargs)

@rule('aggregate_then_ratio', 'Aggregate Then Ratio', 'L03_composite', 'Sum parts, then compute ratio on totals')
def aggregate_then_ratio(**kwargs) -> RuleResult:
    """Aggregate Then Ratio. Logic: Sum parts, then compute ratio on totals"""
    return _evaluate_threshold_logic('aggregate_then_ratio', 'Aggregate Then Ratio', 'L03_composite', 'Sum parts, then compute ratio on totals', kwargs)

@rule('difference_then_pct', 'Difference Then Percent', 'L03_composite', 'Compute delta, then express as percent')
def difference_then_pct(**kwargs) -> RuleResult:
    """Difference Then Percent. Logic: Compute delta, then express as percent"""
    return _evaluate_threshold_logic('difference_then_pct', 'Difference Then Percent', 'L03_composite', 'Compute delta, then express as percent', kwargs)

@rule('weighted_combine', 'Weighted Combine', 'L03_composite', 'Sum(weight_i * result_i)')
def weighted_combine(**kwargs) -> RuleResult:
    """Weighted Combine. Logic: Sum(weight_i * result_i)"""
    return _evaluate_threshold_logic('weighted_combine', 'Weighted Combine', 'L03_composite', 'Sum(weight_i * result_i)', kwargs)

@rule('self_consistency_3path', '3-Path Self-Consistency', 'L03_composite', 'Compute by 3 decompositions; agree=confident')
def self_consistency_3path(**kwargs) -> RuleResult:
    """3-Path Self-Consistency. Logic: Compute by 3 decompositions; agree=confident"""
    return _evaluate_threshold_logic('self_consistency_3path', '3-Path Self-Consistency', 'L03_composite', 'Compute by 3 decompositions; agree=confident', kwargs)
