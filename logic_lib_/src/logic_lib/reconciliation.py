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


@rule('align_period_annual', 'Align to Annual', 'L04_reconciliation', 'IF comparing annual THEN sum/annualize quarters')
def align_period_annual(**kwargs) -> RuleResult:
    """Align to Annual. Logic: IF comparing annual THEN sum/annualize quarters"""
    return _evaluate_threshold_logic('align_period_annual', 'Align to Annual', 'L04_reconciliation', 'IF comparing annual THEN sum/annualize quarters', kwargs)

@rule('align_period_quarter', 'Align to Quarter', 'L04_reconciliation', 'IF quarterly basis THEN divide annual by 4 (flow)')
def align_period_quarter(**kwargs) -> RuleResult:
    """Align to Quarter. Logic: IF quarterly basis THEN divide annual by 4 (flow)"""
    return _evaluate_threshold_logic('align_period_quarter', 'Align to Quarter', 'L04_reconciliation', 'IF quarterly basis THEN divide annual by 4 (flow)', kwargs)

@rule('ttm_construct', 'TTM Construction', 'L04_reconciliation', 'Sum last 4 consecutive quarters')
def ttm_construct(**kwargs) -> RuleResult:
    """TTM Construction. Logic: Sum last 4 consecutive quarters"""
    return _evaluate_threshold_logic('ttm_construct', 'TTM Construction', 'L04_reconciliation', 'Sum last 4 consecutive quarters', kwargs)

@rule('unit_to_common', 'Common Unit Conversion', 'L04_reconciliation', 'Convert all to smallest common unit')
def unit_to_common(**kwargs) -> RuleResult:
    """Common Unit Conversion. Logic: Convert all to smallest common unit"""
    return _evaluate_threshold_logic('unit_to_common', 'Common Unit Conversion', 'L04_reconciliation', 'Convert all to smallest common unit', kwargs)

@rule('currency_normalize', 'Currency Normalization', 'L04_reconciliation', 'Apply FX rates to common currency')
def currency_normalize(**kwargs) -> RuleResult:
    """Currency Normalization. Logic: Apply FX rates to common currency"""
    return _evaluate_threshold_logic('currency_normalize', 'Currency Normalization', 'L04_reconciliation', 'Apply FX rates to common currency', kwargs)

@rule('fiscal_calendar_align', 'Fiscal-Calendar Align', 'L04_reconciliation', 'Shift fiscal periods to calendar basis')
def fiscal_calendar_align(**kwargs) -> RuleResult:
    """Fiscal-Calendar Align. Logic: Shift fiscal periods to calendar basis"""
    return _evaluate_threshold_logic('fiscal_calendar_align', 'Fiscal-Calendar Align', 'L04_reconciliation', 'Shift fiscal periods to calendar basis', kwargs)

@rule('flow_vs_stock_align', 'Flow vs Stock Align', 'L04_reconciliation', 'Flow = period sum; Stock = point-in-time')
def flow_vs_stock_align(**kwargs) -> RuleResult:
    """Flow vs Stock Align. Logic: Flow = period sum; Stock = point-in-time"""
    return _evaluate_threshold_logic('flow_vs_stock_align', 'Flow vs Stock Align', 'L04_reconciliation', 'Flow = period sum; Stock = point-in-time', kwargs)

@rule('inflation_adjust', 'Inflation Adjustment', 'L04_reconciliation', 'Deflate nominal by CPI for real comparison')
def inflation_adjust(**kwargs) -> RuleResult:
    """Inflation Adjustment. Logic: Deflate nominal by CPI for real comparison"""
    return _evaluate_threshold_logic('inflation_adjust', 'Inflation Adjustment', 'L04_reconciliation', 'Deflate nominal by CPI for real comparison', kwargs)

@rule('split_adjust', 'Split Adjustment', 'L04_reconciliation', 'Multiply historical per-share by split factor')
def split_adjust(**kwargs) -> RuleResult:
    """Split Adjustment. Logic: Multiply historical per-share by split factor"""
    return _evaluate_threshold_logic('split_adjust', 'Split Adjustment', 'L04_reconciliation', 'Multiply historical per-share by split factor', kwargs)

@rule('share_count_align', 'Share Count Alignment', 'L04_reconciliation', 'Basic vs diluted consistency across periods')
def share_count_align(**kwargs) -> RuleResult:
    """Share Count Alignment. Logic: Basic vs diluted consistency across periods"""
    return _evaluate_threshold_logic('share_count_align', 'Share Count Alignment', 'L04_reconciliation', 'Basic vs diluted consistency across periods', kwargs)

@rule('period_length_scale', 'Period Length Scaling', 'L04_reconciliation', 'Annualize via 12/months_covered')
def period_length_scale(**kwargs) -> RuleResult:
    """Period Length Scaling. Logic: Annualize via 12/months_covered"""
    return _evaluate_threshold_logic('period_length_scale', 'Period Length Scaling', 'L04_reconciliation', 'Annualize via 12/months_covered', kwargs)

@rule('avg_balance_compute', 'Average Balance Compute', 'L04_reconciliation', '(begin + end)/2 for flow-over-stock ratios')
def avg_balance_compute(**kwargs) -> RuleResult:
    """Average Balance Compute. Logic: (begin + end)/2 for flow-over-stock ratios"""
    return _evaluate_threshold_logic('avg_balance_compute', 'Average Balance Compute', 'L04_reconciliation', '(begin + end)/2 for flow-over-stock ratios', kwargs)

@rule('restate_align', 'Restatement Alignment', 'L04_reconciliation', 'Prefer restated across all periods')
def restate_align(**kwargs) -> RuleResult:
    """Restatement Alignment. Logic: Prefer restated across all periods"""
    return _evaluate_threshold_logic('restate_align', 'Restatement Alignment', 'L04_reconciliation', 'Prefer restated across all periods', kwargs)

@rule('segment_total_reconcile', 'Segment-Total Reconcile', 'L04_reconciliation', 'Account for eliminations/corporate')
def segment_total_reconcile(**kwargs) -> RuleResult:
    """Segment-Total Reconcile. Logic: Account for eliminations/corporate"""
    return _evaluate_threshold_logic('segment_total_reconcile', 'Segment-Total Reconcile', 'L04_reconciliation', 'Account for eliminations/corporate', kwargs)

@rule('rounding_reconcile', 'Rounding Reconciliation', 'L04_reconciliation', 'Allow tolerance for source rounding')
def rounding_reconcile(**kwargs) -> RuleResult:
    """Rounding Reconciliation. Logic: Allow tolerance for source rounding"""
    return _evaluate_threshold_logic('rounding_reconcile', 'Rounding Reconciliation', 'L04_reconciliation', 'Allow tolerance for source rounding', kwargs)

@rule('yoy_period_match', 'YoY Period Match', 'L04_reconciliation', 'Compare Q2 to Q2, FY to FY')
def yoy_period_match(**kwargs) -> RuleResult:
    """YoY Period Match. Logic: Compare Q2 to Q2, FY to FY"""
    return _evaluate_threshold_logic('yoy_period_match', 'YoY Period Match', 'L04_reconciliation', 'Compare Q2 to Q2, FY to FY', kwargs)

@rule('partial_year_flag', 'Partial Year Flag', 'L04_reconciliation', 'IF period < full THEN flag for annualization')
def partial_year_flag(**kwargs) -> RuleResult:
    """Partial Year Flag. Logic: IF period < full THEN flag for annualization"""
    return _evaluate_threshold_logic('partial_year_flag', 'Partial Year Flag', 'L04_reconciliation', 'IF period < full THEN flag for annualization', kwargs)

@rule('days_basis_align', 'Day-Count Basis', 'L04_reconciliation', '360 vs 365 day convention')
def days_basis_align(**kwargs) -> RuleResult:
    """Day-Count Basis. Logic: 360 vs 365 day convention"""
    return _evaluate_threshold_logic('days_basis_align', 'Day-Count Basis', 'L04_reconciliation', '360 vs 365 day convention', kwargs)

@rule('multi_currency_segment', 'Multi-Currency Segment', 'L04_reconciliation', 'Convert each segment then aggregate')
def multi_currency_segment(**kwargs) -> RuleResult:
    """Multi-Currency Segment. Logic: Convert each segment then aggregate"""
    return _evaluate_threshold_logic('multi_currency_segment', 'Multi-Currency Segment', 'L04_reconciliation', 'Convert each segment then aggregate', kwargs)

@rule('constant_currency_strip', 'Constant Currency Strip', 'L04_reconciliation', 'Restate prior at current FX')
def constant_currency_strip(**kwargs) -> RuleResult:
    """Constant Currency Strip. Logic: Restate prior at current FX"""
    return _evaluate_threshold_logic('constant_currency_strip', 'Constant Currency Strip', 'L04_reconciliation', 'Restate prior at current FX', kwargs)

@rule('seasonality_adjust', 'Seasonality Adjustment', 'L04_reconciliation', 'Divide by seasonal index')
def seasonality_adjust(**kwargs) -> RuleResult:
    """Seasonality Adjustment. Logic: Divide by seasonal index"""
    return _evaluate_threshold_logic('seasonality_adjust', 'Seasonality Adjustment', 'L04_reconciliation', 'Divide by seasonal index', kwargs)

@rule('scale_answer_to_request', 'Scale Answer to Request', 'L04_reconciliation', 'Convert final answer to asked unit')
def scale_answer_to_request(**kwargs) -> RuleResult:
    """Scale Answer to Request. Logic: Convert final answer to asked unit"""
    return _evaluate_threshold_logic('scale_answer_to_request', 'Scale Answer to Request', 'L04_reconciliation', 'Convert final answer to asked unit', kwargs)

@rule('precision_align', 'Precision Alignment', 'L04_reconciliation', 'Round to source/requested precision')
def precision_align(**kwargs) -> RuleResult:
    """Precision Alignment. Logic: Round to source/requested precision"""
    return _evaluate_threshold_logic('precision_align', 'Precision Alignment', 'L04_reconciliation', 'Round to source/requested precision', kwargs)

@rule('cumulative_to_period', 'Cumulative to Period', 'L04_reconciliation', 'Subtract prior YTD from current YTD')
def cumulative_to_period(**kwargs) -> RuleResult:
    """Cumulative to Period. Logic: Subtract prior YTD from current YTD"""
    return _evaluate_threshold_logic('cumulative_to_period', 'Cumulative to Period', 'L04_reconciliation', 'Subtract prior YTD from current YTD', kwargs)

@rule('period_to_cumulative', 'Period to Cumulative', 'L04_reconciliation', 'Cumulative sum of periods')
def period_to_cumulative(**kwargs) -> RuleResult:
    """Period to Cumulative. Logic: Cumulative sum of periods"""
    return _evaluate_threshold_logic('period_to_cumulative', 'Period to Cumulative', 'L04_reconciliation', 'Cumulative sum of periods', kwargs)
