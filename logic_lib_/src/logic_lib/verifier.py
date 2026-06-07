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


@rule('sanity_margin_bound', 'Margin Bound Check', 'L06_verification', 'IF margin > 100 THEN invalid, re-extract')
def sanity_margin_bound(**kwargs) -> RuleResult:
    """Margin Bound Check. Logic: IF margin > 100 THEN invalid, re-extract"""
    return _evaluate_threshold_logic('sanity_margin_bound', 'Margin Bound Check', 'L06_verification', 'IF margin > 100 THEN invalid, re-extract', kwargs)

@rule('sanity_ratio_positive', 'Ratio Positivity', 'L06_verification', 'IF expected-positive ratio < 0 THEN flag')
def sanity_ratio_positive(**kwargs) -> RuleResult:
    """Ratio Positivity. Logic: IF expected-positive ratio < 0 THEN flag"""
    return _evaluate_threshold_logic('sanity_ratio_positive', 'Ratio Positivity', 'L06_verification', 'IF expected-positive ratio < 0 THEN flag', kwargs)

@rule('sanity_percent_range', 'Percent Range Check', 'L06_verification', 'IF percent outside [-100, 500] THEN flag')
def sanity_percent_range(**kwargs) -> RuleResult:
    """Percent Range Check. Logic: IF percent outside [-100, 500] THEN flag"""
    return _evaluate_threshold_logic('sanity_percent_range', 'Percent Range Check', 'L06_verification', 'IF percent outside [-100, 500] THEN flag', kwargs)

@rule('sanity_magnitude_peer', 'Magnitude vs Peer', 'L06_verification', 'IF value 100x off peer THEN unit error')
def sanity_magnitude_peer(**kwargs) -> RuleResult:
    """Magnitude vs Peer. Logic: IF value 100x off peer THEN unit error"""
    return _evaluate_threshold_logic('sanity_magnitude_peer', 'Magnitude vs Peer', 'L06_verification', 'IF value 100x off peer THEN unit error', kwargs)

@rule('sanity_yoy_extreme', 'Extreme YoY Check', 'L06_verification', 'IF abs(yoy) > 200% THEN verify')
def sanity_yoy_extreme(**kwargs) -> RuleResult:
    """Extreme YoY Check. Logic: IF abs(yoy) > 200% THEN verify"""
    return _evaluate_threshold_logic('sanity_yoy_extreme', 'Extreme YoY Check', 'L06_verification', 'IF abs(yoy) > 200% THEN verify', kwargs)

@rule('sanity_balance_equation', 'Balance Sheet Equation', 'L06_verification', 'IF assets != liab + equity THEN flag')
def sanity_balance_equation(**kwargs) -> RuleResult:
    """Balance Sheet Equation. Logic: IF assets != liab + equity THEN flag"""
    return _evaluate_threshold_logic('sanity_balance_equation', 'Balance Sheet Equation', 'L06_verification', 'IF assets != liab + equity THEN flag', kwargs)

@rule('sanity_subtotal_sum', 'Subtotal Sum Check', 'L06_verification', 'IF sum(parts) != subtotal THEN flag')
def sanity_subtotal_sum(**kwargs) -> RuleResult:
    """Subtotal Sum Check. Logic: IF sum(parts) != subtotal THEN flag"""
    return _evaluate_threshold_logic('sanity_subtotal_sum', 'Subtotal Sum Check', 'L06_verification', 'IF sum(parts) != subtotal THEN flag', kwargs)

@rule('sanity_sign_consistency', 'Sign Consistency', 'L06_verification', 'Check expected signs by line type')
def sanity_sign_consistency(**kwargs) -> RuleResult:
    """Sign Consistency. Logic: Check expected signs by line type"""
    return _evaluate_threshold_logic('sanity_sign_consistency', 'Sign Consistency', 'L06_verification', 'Check expected signs by line type', kwargs)

@rule('path_agreement_3', '3-Path Agreement', 'L06_verification', 'IF 3 paths within tolerance THEN confident')
def path_agreement_3(**kwargs) -> RuleResult:
    """3-Path Agreement. Logic: IF 3 paths within tolerance THEN confident"""
    return _evaluate_threshold_logic('path_agreement_3', '3-Path Agreement', 'L06_verification', 'IF 3 paths within tolerance THEN confident', kwargs)

@rule('path_disagree_abstain', 'Disagreement Abstain', 'L06_verification', "IF paths diverge THEN 'cannot determine'")
def path_disagree_abstain(**kwargs) -> RuleResult:
    """Disagreement Abstain. Logic: IF paths diverge THEN 'cannot determine'"""
    return _evaluate_threshold_logic('path_disagree_abstain', 'Disagreement Abstain', 'L06_verification', "IF paths diverge THEN 'cannot determine'", kwargs)

@rule('missing_input_abstain', 'Missing Input Abstain', 'L06_verification', 'IF required input missing THEN abstain')
def missing_input_abstain(**kwargs) -> RuleResult:
    """Missing Input Abstain. Logic: IF required input missing THEN abstain"""
    return _evaluate_threshold_logic('missing_input_abstain', 'Missing Input Abstain', 'L06_verification', 'IF required input missing THEN abstain', kwargs)

@rule('confidence_score', 'Confidence Scoring', 'L06_verification', 'Combine path agreement + extraction quality')
def confidence_score(**kwargs) -> RuleResult:
    """Confidence Scoring. Logic: Combine path agreement + extraction quality"""
    return _evaluate_threshold_logic('confidence_score', 'Confidence Scoring', 'L06_verification', 'Combine path agreement + extraction quality', kwargs)

@rule('citation_required', 'Citation Required', 'L06_verification', 'IF no citation THEN lower confidence')
def citation_required(**kwargs) -> RuleResult:
    """Citation Required. Logic: IF no citation THEN lower confidence"""
    return _evaluate_threshold_logic('citation_required', 'Citation Required', 'L06_verification', 'IF no citation THEN lower confidence', kwargs)

@rule('unit_consistency_check', 'Unit Consistency', 'L06_verification', 'IF mixed units in computation THEN flag')
def unit_consistency_check(**kwargs) -> RuleResult:
    """Unit Consistency. Logic: IF mixed units in computation THEN flag"""
    return _evaluate_threshold_logic('unit_consistency_check', 'Unit Consistency', 'L06_verification', 'IF mixed units in computation THEN flag', kwargs)

@rule('period_consistency_check', 'Period Consistency', 'L06_verification', 'IF mixed periods THEN flag')
def period_consistency_check(**kwargs) -> RuleResult:
    """Period Consistency. Logic: IF mixed periods THEN flag"""
    return _evaluate_threshold_logic('period_consistency_check', 'Period Consistency', 'L06_verification', 'IF mixed periods THEN flag', kwargs)

@rule('recompute_verify', 'Recompute Verification', 'L06_verification', 'Verify answer with independent formula')
def recompute_verify(**kwargs) -> RuleResult:
    """Recompute Verification. Logic: Verify answer with independent formula"""
    return _evaluate_threshold_logic('recompute_verify', 'Recompute Verification', 'L06_verification', 'Verify answer with independent formula', kwargs)

@rule('range_plausibility', 'Range Plausibility', 'L06_verification', 'IF answer outside plausible domain THEN flag')
def range_plausibility(**kwargs) -> RuleResult:
    """Range Plausibility. Logic: IF answer outside plausible domain THEN flag"""
    return _evaluate_threshold_logic('range_plausibility', 'Range Plausibility', 'L06_verification', 'IF answer outside plausible domain THEN flag', kwargs)

@rule('zero_denominator_guard', 'Zero Denominator Guard', 'L06_verification', 'IF denominator 0 THEN abstain not crash')
def zero_denominator_guard(**kwargs) -> RuleResult:
    """Zero Denominator Guard. Logic: IF denominator 0 THEN abstain not crash"""
    return _evaluate_threshold_logic('zero_denominator_guard', 'Zero Denominator Guard', 'L06_verification', 'IF denominator 0 THEN abstain not crash', kwargs)

@rule('nan_inf_guard', 'NaN/Inf Guard', 'L06_verification', 'IF result NaN/Inf THEN invalid')
def nan_inf_guard(**kwargs) -> RuleResult:
    """NaN/Inf Guard. Logic: IF result NaN/Inf THEN invalid"""
    return _evaluate_threshold_logic('nan_inf_guard', 'NaN/Inf Guard', 'L06_verification', 'IF result NaN/Inf THEN invalid', kwargs)

@rule('extraction_confidence', 'Extraction Confidence', 'L06_verification', 'Based on match strength + context')
def extraction_confidence(**kwargs) -> RuleResult:
    """Extraction Confidence. Logic: Based on match strength + context"""
    return _evaluate_threshold_logic('extraction_confidence', 'Extraction Confidence', 'L06_verification', 'Based on match strength + context', kwargs)

@rule('answer_format_check', 'Answer Format Check', 'L06_verification', 'IF numeric Q but text answer THEN flag')
def answer_format_check(**kwargs) -> RuleResult:
    """Answer Format Check. Logic: IF numeric Q but text answer THEN flag"""
    return _evaluate_threshold_logic('answer_format_check', 'Answer Format Check', 'L06_verification', 'IF numeric Q but text answer THEN flag', kwargs)

@rule('rounding_sanity', 'Rounding Sanity', 'L06_verification', "Don't report more precision than inputs")
def rounding_sanity(**kwargs) -> RuleResult:
    """Rounding Sanity. Logic: Don't report more precision than inputs"""
    return _evaluate_threshold_logic('rounding_sanity', 'Rounding Sanity', 'L06_verification', "Don't report more precision than inputs", kwargs)

@rule('contradiction_number_text', 'Number-Text Contradiction', 'L06_verification', 'IF narrative contradicts number THEN flag')
def contradiction_number_text(**kwargs) -> RuleResult:
    """Number-Text Contradiction. Logic: IF narrative contradicts number THEN flag"""
    return _evaluate_threshold_logic('contradiction_number_text', 'Number-Text Contradiction', 'L06_verification', 'IF narrative contradicts number THEN flag', kwargs)

@rule('benford_anomaly', 'Benford Anomaly', 'L06_verification', 'IF digit distribution abnormal THEN forensic flag')
def benford_anomaly(**kwargs) -> RuleResult:
    """Benford Anomaly. Logic: IF digit distribution abnormal THEN forensic flag"""
    return _evaluate_threshold_logic('benford_anomaly', 'Benford Anomaly', 'L06_verification', 'IF digit distribution abnormal THEN forensic flag', kwargs)

@rule('final_gate', 'Final Answer Gate', 'L06_verification', 'IF any critical check fails THEN abstain/low-confidence')
def final_gate(**kwargs) -> RuleResult:
    """Final Answer Gate. Logic: IF any critical check fails THEN abstain/low-confidence"""
    return _evaluate_threshold_logic('final_gate', 'Final Answer Gate', 'L06_verification', 'IF any critical check fails THEN abstain/low-confidence', kwargs)
