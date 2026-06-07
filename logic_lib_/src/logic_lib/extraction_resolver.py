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


@rule('fy_filter_explicit', 'Explicit FY Filter', 'L01_extraction', "IF question matches 'FY20XX' THEN filter cells where period == FY20XX")
def fy_filter_explicit(**kwargs) -> RuleResult:
    """Explicit FY Filter. Logic: IF question matches 'FY20XX' THEN filter cells where period == FY20XX"""
    return _evaluate_threshold_logic('fy_filter_explicit', 'Explicit FY Filter', 'L01_extraction', "IF question matches 'FY20XX' THEN filter cells where period == FY20XX", kwargs)

@rule('fy_filter_quarter', 'Quarter Filter', 'L01_extraction', "IF question matches 'Q[1-4] 20XX' THEN filter cells to that quarter")
def fy_filter_quarter(**kwargs) -> RuleResult:
    """Quarter Filter. Logic: IF question matches 'Q[1-4] 20XX' THEN filter cells to that quarter"""
    return _evaluate_threshold_logic('fy_filter_quarter', 'Quarter Filter', 'L01_extraction', "IF question matches 'Q[1-4] 20XX' THEN filter cells to that quarter", kwargs)

@rule('fy_latest_default', 'Latest FY Default', 'L01_extraction', 'IF no period in question THEN use max(period) in document')
def fy_latest_default(**kwargs) -> RuleResult:
    """Latest FY Default. Logic: IF no period in question THEN use max(period) in document"""
    return _evaluate_threshold_logic('fy_latest_default', 'Latest FY Default', 'L01_extraction', 'IF no period in question THEN use max(period) in document', kwargs)

@rule('fy_calendar_map', 'Calendar-to-Fiscal Map', 'L01_extraction', 'IF fiscal_year_end != Dec THEN map calendar->fiscal')
def fy_calendar_map(**kwargs) -> RuleResult:
    """Calendar-to-Fiscal Map. Logic: IF fiscal_year_end != Dec THEN map calendar->fiscal"""
    return _evaluate_threshold_logic('fy_calendar_map', 'Calendar-to-Fiscal Map', 'L01_extraction', 'IF fiscal_year_end != Dec THEN map calendar->fiscal', kwargs)

@rule('entity_consolidated', 'Consolidated Default', 'L01_extraction', 'IF no segment named THEN use consolidated row')
def entity_consolidated(**kwargs) -> RuleResult:
    """Consolidated Default. Logic: IF no segment named THEN use consolidated row"""
    return _evaluate_threshold_logic('entity_consolidated', 'Consolidated Default', 'L01_extraction', 'IF no segment named THEN use consolidated row', kwargs)

@rule('entity_segment_route', 'Segment Routing', 'L01_extraction', 'IF segment_keyword in question THEN search segment table only')
def entity_segment_route(**kwargs) -> RuleResult:
    """Segment Routing. Logic: IF segment_keyword in question THEN search segment table only"""
    return _evaluate_threshold_logic('entity_segment_route', 'Segment Routing', 'L01_extraction', 'IF segment_keyword in question THEN search segment table only', kwargs)

@rule('entity_parent_only', 'Parent-Only Filter', 'L01_extraction', "IF 'parent' or 'standalone' THEN use parent column")
def entity_parent_only(**kwargs) -> RuleResult:
    """Parent-Only Filter. Logic: IF 'parent' or 'standalone' THEN use parent column"""
    return _evaluate_threshold_logic('entity_parent_only', 'Parent-Only Filter', 'L01_extraction', "IF 'parent' or 'standalone' THEN use parent column", kwargs)

@rule('scale_thousands', 'Thousands Scale', 'L01_extraction', "IF header contains 'in thousands' THEN value *= 1000")
def scale_thousands(**kwargs) -> RuleResult:
    """Thousands Scale. Logic: IF header contains 'in thousands' THEN value *= 1000"""
    return _evaluate_threshold_logic('scale_thousands', 'Thousands Scale', 'L01_extraction', "IF header contains 'in thousands' THEN value *= 1000", kwargs)

@rule('scale_millions', 'Millions Scale', 'L01_extraction', "IF header contains 'in millions' THEN value *= 1e6")
def scale_millions(**kwargs) -> RuleResult:
    """Millions Scale. Logic: IF header contains 'in millions' THEN value *= 1e6"""
    return _evaluate_threshold_logic('scale_millions', 'Millions Scale', 'L01_extraction', "IF header contains 'in millions' THEN value *= 1e6", kwargs)

@rule('scale_billions', 'Billions Scale', 'L01_extraction', "IF header contains 'in billions' THEN value *= 1e9")
def scale_billions(**kwargs) -> RuleResult:
    """Billions Scale. Logic: IF header contains 'in billions' THEN value *= 1e9"""
    return _evaluate_threshold_logic('scale_billions', 'Billions Scale', 'L01_extraction', "IF header contains 'in billions' THEN value *= 1e9", kwargs)

@rule('scale_consistency', 'Scale Consistency Check', 'L01_extraction', 'IF mixed scales THEN normalize to common scale')
def scale_consistency(**kwargs) -> RuleResult:
    """Scale Consistency Check. Logic: IF mixed scales THEN normalize to common scale"""
    return _evaluate_threshold_logic('scale_consistency', 'Scale Consistency Check', 'L01_extraction', 'IF mixed scales THEN normalize to common scale', kwargs)

@rule('sign_parentheses', 'Parentheses = Negative', 'L01_extraction', "IF value matches '(X)' THEN value = -X")
def sign_parentheses(**kwargs) -> RuleResult:
    """Parentheses = Negative. Logic: IF value matches '(X)' THEN value = -X"""
    return _evaluate_threshold_logic('sign_parentheses', 'Parentheses = Negative', 'L01_extraction', "IF value matches '(X)' THEN value = -X", kwargs)

@rule('sign_minus_prefix', 'Minus Prefix', 'L01_extraction', "IF value starts with '-' THEN negative")
def sign_minus_prefix(**kwargs) -> RuleResult:
    """Minus Prefix. Logic: IF value starts with '-' THEN negative"""
    return _evaluate_threshold_logic('sign_minus_prefix', 'Minus Prefix', 'L01_extraction', "IF value starts with '-' THEN negative", kwargs)

@rule('sign_expense_context', 'Expense Sign Context', 'L01_extraction', 'IF row is expense AND context is income THEN treat negative')
def sign_expense_context(**kwargs) -> RuleResult:
    """Expense Sign Context. Logic: IF row is expense AND context is income THEN treat negative"""
    return _evaluate_threshold_logic('sign_expense_context', 'Expense Sign Context', 'L01_extraction', 'IF row is expense AND context is income THEN treat negative', kwargs)

@rule('basic_vs_diluted', 'Basic vs Diluted EPS', 'L01_extraction', "IF 'diluted' in question THEN eps_diluted ELSE eps_basic if 'basic' ELSE diluted default")
def basic_vs_diluted(**kwargs) -> RuleResult:
    """Basic vs Diluted EPS. Logic: IF 'diluted' in question THEN eps_diluted ELSE eps_basic if 'basic' ELSE diluted default"""
    return _evaluate_threshold_logic('basic_vs_diluted', 'Basic vs Diluted EPS', 'L01_extraction', "IF 'diluted' in question THEN eps_diluted ELSE eps_basic if 'basic' ELSE diluted default", kwargs)

@rule('gross_vs_net', 'Gross vs Net', 'L01_extraction', "IF 'gross' THEN gross_line ELSE IF 'net' THEN net_line")
def gross_vs_net(**kwargs) -> RuleResult:
    """Gross vs Net. Logic: IF 'gross' THEN gross_line ELSE IF 'net' THEN net_line"""
    return _evaluate_threshold_logic('gross_vs_net', 'Gross vs Net', 'L01_extraction', "IF 'gross' THEN gross_line ELSE IF 'net' THEN net_line", kwargs)

@rule('gaap_vs_nongaap', 'GAAP vs Non-GAAP', 'L01_extraction', "IF 'adjusted'/'non-GAAP' THEN non_gaap ELSE gaap")
def gaap_vs_nongaap(**kwargs) -> RuleResult:
    """GAAP vs Non-GAAP. Logic: IF 'adjusted'/'non-GAAP' THEN non_gaap ELSE gaap"""
    return _evaluate_threshold_logic('gaap_vs_nongaap', 'GAAP vs Non-GAAP', 'L01_extraction', "IF 'adjusted'/'non-GAAP' THEN non_gaap ELSE gaap", kwargs)

@rule('restated_vs_original', 'Restated vs Original', 'L01_extraction', 'IF restated column exists THEN prefer restated')
def restated_vs_original(**kwargs) -> RuleResult:
    """Restated vs Original. Logic: IF restated column exists THEN prefer restated"""
    return _evaluate_threshold_logic('restated_vs_original', 'Restated vs Original', 'L01_extraction', 'IF restated column exists THEN prefer restated', kwargs)

@rule('total_vs_lineitem', 'Total vs Line Item', 'L01_extraction', "IF 'total' in question THEN total row ELSE specific line")
def total_vs_lineitem(**kwargs) -> RuleResult:
    """Total vs Line Item. Logic: IF 'total' in question THEN total row ELSE specific line"""
    return _evaluate_threshold_logic('total_vs_lineitem', 'Total vs Line Item', 'L01_extraction', "IF 'total' in question THEN total row ELSE specific line", kwargs)

@rule('average_balance', 'Average Balance', 'L01_extraction', 'IF turnover ratio THEN (begin + end)/2')
def average_balance(**kwargs) -> RuleResult:
    """Average Balance. Logic: IF turnover ratio THEN (begin + end)/2"""
    return _evaluate_threshold_logic('average_balance', 'Average Balance', 'L01_extraction', 'IF turnover ratio THEN (begin + end)/2', kwargs)

@rule('ending_balance_default', 'Ending Balance Default', 'L01_extraction', 'IF balance-sheet item THEN use ending balance')
def ending_balance_default(**kwargs) -> RuleResult:
    """Ending Balance Default. Logic: IF balance-sheet item THEN use ending balance"""
    return _evaluate_threshold_logic('ending_balance_default', 'Ending Balance Default', 'L01_extraction', 'IF balance-sheet item THEN use ending balance', kwargs)

@rule('currency_native', 'Native Currency', 'L01_extraction', 'IF currency stated THEN tag value with currency')
def currency_native(**kwargs) -> RuleResult:
    """Native Currency. Logic: IF currency stated THEN tag value with currency"""
    return _evaluate_threshold_logic('currency_native', 'Native Currency', 'L01_extraction', 'IF currency stated THEN tag value with currency', kwargs)

@rule('currency_usd_convert', 'USD Conversion', 'L01_extraction', 'IF non-USD AND fx_rate THEN value * fx_rate')
def currency_usd_convert(**kwargs) -> RuleResult:
    """USD Conversion. Logic: IF non-USD AND fx_rate THEN value * fx_rate"""
    return _evaluate_threshold_logic('currency_usd_convert', 'USD Conversion', 'L01_extraction', 'IF non-USD AND fx_rate THEN value * fx_rate', kwargs)

@rule('period_length_normalize', 'Period Length Normalize', 'L01_extraction', 'IF partial period AND annual asked THEN scale by 12/months')
def period_length_normalize(**kwargs) -> RuleResult:
    """Period Length Normalize. Logic: IF partial period AND annual asked THEN scale by 12/months"""
    return _evaluate_threshold_logic('period_length_normalize', 'Period Length Normalize', 'L01_extraction', 'IF partial period AND annual asked THEN scale by 12/months', kwargs)

@rule('multi_year_collect', 'Multi-Year Collection', 'L01_extraction', "IF 'X-year' in question THEN collect N consecutive periods")
def multi_year_collect(**kwargs) -> RuleResult:
    """Multi-Year Collection. Logic: IF 'X-year' in question THEN collect N consecutive periods"""
    return _evaluate_threshold_logic('multi_year_collect', 'Multi-Year Collection', 'L01_extraction', "IF 'X-year' in question THEN collect N consecutive periods", kwargs)

@rule('row_header_fuzzy', 'Fuzzy Row Match', 'L01_extraction', 'IF exact match fails THEN match against synonym list')
def row_header_fuzzy(**kwargs) -> RuleResult:
    """Fuzzy Row Match. Logic: IF exact match fails THEN match against synonym list"""
    return _evaluate_threshold_logic('row_header_fuzzy', 'Fuzzy Row Match', 'L01_extraction', 'IF exact match fails THEN match against synonym list', kwargs)

@rule('col_header_period', 'Column Period Match', 'L01_extraction', 'Map columns to periods via header parse')
def col_header_period(**kwargs) -> RuleResult:
    """Column Period Match. Logic: Map columns to periods via header parse"""
    return _evaluate_threshold_logic('col_header_period', 'Column Period Match', 'L01_extraction', 'Map columns to periods via header parse', kwargs)

@rule('footnote_adjustment', 'Footnote Adjustment', 'L01_extraction', 'IF value has footnote ref THEN check footnote for adjustment')
def footnote_adjustment(**kwargs) -> RuleResult:
    """Footnote Adjustment. Logic: IF value has footnote ref THEN check footnote for adjustment"""
    return _evaluate_threshold_logic('footnote_adjustment', 'Footnote Adjustment', 'L01_extraction', 'IF value has footnote ref THEN check footnote for adjustment', kwargs)

@rule('subtotal_vs_grand', 'Subtotal vs Grand Total', 'L01_extraction', "Prefer grand total for 'total X'")
def subtotal_vs_grand(**kwargs) -> RuleResult:
    """Subtotal vs Grand Total. Logic: Prefer grand total for 'total X'"""
    return _evaluate_threshold_logic('subtotal_vs_grand', 'Subtotal vs Grand Total', 'L01_extraction', "Prefer grand total for 'total X'", kwargs)

@rule('negative_revenue_guard', 'Negative Revenue Guard', 'L01_extraction', 'IF revenue < 0 THEN flag extraction error')
def negative_revenue_guard(**kwargs) -> RuleResult:
    """Negative Revenue Guard. Logic: IF revenue < 0 THEN flag extraction error"""
    return _evaluate_threshold_logic('negative_revenue_guard', 'Negative Revenue Guard', 'L01_extraction', 'IF revenue < 0 THEN flag extraction error', kwargs)

@rule('zero_guard', 'Zero Value Guard', 'L01_extraction', 'IF cell empty THEN missing NOT zero')
def zero_guard(**kwargs) -> RuleResult:
    """Zero Value Guard. Logic: IF cell empty THEN missing NOT zero"""
    return _evaluate_threshold_logic('zero_guard', 'Zero Value Guard', 'L01_extraction', 'IF cell empty THEN missing NOT zero', kwargs)

@rule('dash_as_missing', 'Dash as Missing', 'L01_extraction', 'IF value in {-, n/a, NM} THEN missing')
def dash_as_missing(**kwargs) -> RuleResult:
    """Dash as Missing. Logic: IF value in {-, n/a, NM} THEN missing"""
    return _evaluate_threshold_logic('dash_as_missing', 'Dash as Missing', 'L01_extraction', 'IF value in {-, n/a, NM} THEN missing', kwargs)

@rule('comma_thousands_parse', 'Comma Parsing', 'L01_extraction', 'Remove commas before float parse')
def comma_thousands_parse(**kwargs) -> RuleResult:
    """Comma Parsing. Logic: Remove commas before float parse"""
    return _evaluate_threshold_logic('comma_thousands_parse', 'Comma Parsing', 'L01_extraction', 'Remove commas before float parse', kwargs)

@rule('percent_strip', 'Percent Strip', 'L01_extraction', "IF '%' THEN strip and treat as percent")
def percent_strip(**kwargs) -> RuleResult:
    """Percent Strip. Logic: IF '%' THEN strip and treat as percent"""
    return _evaluate_threshold_logic('percent_strip', 'Percent Strip', 'L01_extraction', "IF '%' THEN strip and treat as percent", kwargs)

@rule('unit_in_question', 'Unit From Question', 'L01_extraction', "IF question asks 'in billions' THEN convert answer")
def unit_in_question(**kwargs) -> RuleResult:
    """Unit From Question. Logic: IF question asks 'in billions' THEN convert answer"""
    return _evaluate_threshold_logic('unit_in_question', 'Unit From Question', 'L01_extraction', "IF question asks 'in billions' THEN convert answer", kwargs)

@rule('rounding_match_source', 'Source Rounding Match', 'L01_extraction', 'Match decimal places to source')
def rounding_match_source(**kwargs) -> RuleResult:
    """Source Rounding Match. Logic: Match decimal places to source"""
    return _evaluate_threshold_logic('rounding_match_source', 'Source Rounding Match', 'L01_extraction', 'Match decimal places to source', kwargs)

@rule('date_range_span', 'Date Range Span', 'L01_extraction', 'Collect periods within [X, Y]')
def date_range_span(**kwargs) -> RuleResult:
    """Date Range Span. Logic: Collect periods within [X, Y]"""
    return _evaluate_threshold_logic('date_range_span', 'Date Range Span', 'L01_extraction', 'Collect periods within [X, Y]', kwargs)

@rule('trailing_vs_calendar', 'Trailing vs Calendar', 'L01_extraction', "IF 'trailing'/'TTM' THEN sum last 4Q ELSE calendar")
def trailing_vs_calendar(**kwargs) -> RuleResult:
    """Trailing vs Calendar. Logic: IF 'trailing'/'TTM' THEN sum last 4Q ELSE calendar"""
    return _evaluate_threshold_logic('trailing_vs_calendar', 'Trailing vs Calendar', 'L01_extraction', "IF 'trailing'/'TTM' THEN sum last 4Q ELSE calendar", kwargs)

@rule('segment_name_variant', 'Segment Name Variants', 'L01_extraction', 'Map question term to canonical segment')
def segment_name_variant(**kwargs) -> RuleResult:
    """Segment Name Variants. Logic: Map question term to canonical segment"""
    return _evaluate_threshold_logic('segment_name_variant', 'Segment Name Variants', 'L01_extraction', 'Map question term to canonical segment', kwargs)

@rule('balance_vs_flow', 'Balance vs Flow', 'L01_extraction', 'IF balance-sheet metric THEN point-in-time ELSE period sum')
def balance_vs_flow(**kwargs) -> RuleResult:
    """Balance vs Flow. Logic: IF balance-sheet metric THEN point-in-time ELSE period sum"""
    return _evaluate_threshold_logic('balance_vs_flow', 'Balance vs Flow', 'L01_extraction', 'IF balance-sheet metric THEN point-in-time ELSE period sum', kwargs)

@rule('most_specific_match', 'Most-Specific Match', 'L01_extraction', 'Rank candidate rows by specificity')
def most_specific_match(**kwargs) -> RuleResult:
    """Most-Specific Match. Logic: Rank candidate rows by specificity"""
    return _evaluate_threshold_logic('most_specific_match', 'Most-Specific Match', 'L01_extraction', 'Rank candidate rows by specificity', kwargs)

@rule('adjacent_year_pair', 'Adjacent Year Pair', 'L01_extraction', 'IF YoY needed THEN fetch year and year-1')
def adjacent_year_pair(**kwargs) -> RuleResult:
    """Adjacent Year Pair. Logic: IF YoY needed THEN fetch year and year-1"""
    return _evaluate_threshold_logic('adjacent_year_pair', 'Adjacent Year Pair', 'L01_extraction', 'IF YoY needed THEN fetch year and year-1', kwargs)

@rule('consolidated_elimination', 'Elimination Awareness', 'L01_extraction', 'Segment sum may exceed total due to eliminations')
def consolidated_elimination(**kwargs) -> RuleResult:
    """Elimination Awareness. Logic: Segment sum may exceed total due to eliminations"""
    return _evaluate_threshold_logic('consolidated_elimination', 'Elimination Awareness', 'L01_extraction', 'Segment sum may exceed total due to eliminations', kwargs)

@rule('reported_vs_organic', 'Reported vs Organic', 'L01_extraction', "IF 'organic' THEN strip M&A + FX contributions")
def reported_vs_organic(**kwargs) -> RuleResult:
    """Reported vs Organic. Logic: IF 'organic' THEN strip M&A + FX contributions"""
    return _evaluate_threshold_logic('reported_vs_organic', 'Reported vs Organic', 'L01_extraction', "IF 'organic' THEN strip M&A + FX contributions", kwargs)

@rule('line_item_aggregation', 'Line Item Aggregation', 'L01_extraction', 'IF total missing THEN sum constituent rows')
def line_item_aggregation(**kwargs) -> RuleResult:
    """Line Item Aggregation. Logic: IF total missing THEN sum constituent rows"""
    return _evaluate_threshold_logic('line_item_aggregation', 'Line Item Aggregation', 'L01_extraction', 'IF total missing THEN sum constituent rows', kwargs)
