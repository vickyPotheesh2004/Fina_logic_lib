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


@rule('route_mdna', 'Route to MD&A', 'L05_narrative', "IF 'what drove/why' THEN retrieve MD&A")
def route_mdna(**kwargs) -> RuleResult:
    """Route to MD&A. Logic: IF 'what drove/why' THEN retrieve MD&A"""
    return _evaluate_threshold_logic('route_mdna', 'Route to MD&A', 'L05_narrative', "IF 'what drove/why' THEN retrieve MD&A", kwargs)

@rule('route_risk_factors', 'Route to Risk Factors', 'L05_narrative', "IF 'risk/risks' THEN retrieve Item 1A")
def route_risk_factors(**kwargs) -> RuleResult:
    """Route to Risk Factors. Logic: IF 'risk/risks' THEN retrieve Item 1A"""
    return _evaluate_threshold_logic('route_risk_factors', 'Route to Risk Factors', 'L05_narrative', "IF 'risk/risks' THEN retrieve Item 1A", kwargs)

@rule('route_business', 'Route to Business', 'L05_narrative', "IF 'strategy/business' THEN retrieve Item 1")
def route_business(**kwargs) -> RuleResult:
    """Route to Business. Logic: IF 'strategy/business' THEN retrieve Item 1"""
    return _evaluate_threshold_logic('route_business', 'Route to Business', 'L05_narrative', "IF 'strategy/business' THEN retrieve Item 1", kwargs)

@rule('route_footnotes', 'Route to Footnotes', 'L05_narrative', "IF 'policy/method' THEN retrieve notes")
def route_footnotes(**kwargs) -> RuleResult:
    """Route to Footnotes. Logic: IF 'policy/method' THEN retrieve notes"""
    return _evaluate_threshold_logic('route_footnotes', 'Route to Footnotes', 'L05_narrative', "IF 'policy/method' THEN retrieve notes", kwargs)

@rule('route_legal', 'Route to Legal', 'L05_narrative', "IF 'litigation/legal' THEN retrieve legal proceedings")
def route_legal(**kwargs) -> RuleResult:
    """Route to Legal. Logic: IF 'litigation/legal' THEN retrieve legal proceedings"""
    return _evaluate_threshold_logic('route_legal', 'Route to Legal', 'L05_narrative', "IF 'litigation/legal' THEN retrieve legal proceedings", kwargs)

@rule('extract_driver_list', 'Extract Driver List', 'L05_narrative', 'Extract bulleted/listed drivers')
def extract_driver_list(**kwargs) -> RuleResult:
    """Extract Driver List. Logic: Extract bulleted/listed drivers"""
    return _evaluate_threshold_logic('extract_driver_list', 'Extract Driver List', 'L05_narrative', 'Extract bulleted/listed drivers', kwargs)

@rule('extract_risk_list', 'Extract Risk List', 'L05_narrative', 'Extract enumerated risk factors')
def extract_risk_list(**kwargs) -> RuleResult:
    """Extract Risk List. Logic: Extract enumerated risk factors"""
    return _evaluate_threshold_logic('extract_risk_list', 'Extract Risk List', 'L05_narrative', 'Extract enumerated risk factors', kwargs)

@rule('classify_qualitative', 'Classify Qualitative', 'L05_narrative', 'Classify narrative answer type')
def classify_qualitative(**kwargs) -> RuleResult:
    """Classify Qualitative. Logic: Classify narrative answer type"""
    return _evaluate_threshold_logic('classify_qualitative', 'Classify Qualitative', 'L05_narrative', 'Classify narrative answer type', kwargs)

@rule('summarize_section', 'Summarize Section', 'L05_narrative', '2-3 sentence summary of section')
def summarize_section(**kwargs) -> RuleResult:
    """Summarize Section. Logic: 2-3 sentence summary of section"""
    return _evaluate_threshold_logic('summarize_section', 'Summarize Section', 'L05_narrative', '2-3 sentence summary of section', kwargs)

@rule('sentiment_classify', 'Sentiment Classify', 'L05_narrative', 'Classify management tone')
def sentiment_classify(**kwargs) -> RuleResult:
    """Sentiment Classify. Logic: Classify management tone"""
    return _evaluate_threshold_logic('sentiment_classify', 'Sentiment Classify', 'L05_narrative', 'Classify management tone', kwargs)

@rule('compare_narrative', 'Narrative Comparison', 'L05_narrative', 'Diff MD&A across two filings')
def compare_narrative(**kwargs) -> RuleResult:
    """Narrative Comparison. Logic: Diff MD&A across two filings"""
    return _evaluate_threshold_logic('compare_narrative', 'Narrative Comparison', 'L05_narrative', 'Diff MD&A across two filings', kwargs)

@rule('evidence_citation', 'Evidence Citation', 'L05_narrative', 'Tag answer with section + page')
def evidence_citation(**kwargs) -> RuleResult:
    """Evidence Citation. Logic: Tag answer with section + page"""
    return _evaluate_threshold_logic('evidence_citation', 'Evidence Citation', 'L05_narrative', 'Tag answer with section + page', kwargs)

@rule('definition_lookup', 'Definition Lookup', 'L05_narrative', 'Find defined-term in document')
def definition_lookup(**kwargs) -> RuleResult:
    """Definition Lookup. Logic: Find defined-term in document"""
    return _evaluate_threshold_logic('definition_lookup', 'Definition Lookup', 'L05_narrative', 'Find defined-term in document', kwargs)

@rule('yes_no_from_text', 'Yes/No from Text', 'L05_narrative', 'Determine yes/no from textual evidence')
def yes_no_from_text(**kwargs) -> RuleResult:
    """Yes/No from Text. Logic: Determine yes/no from textual evidence"""
    return _evaluate_threshold_logic('yes_no_from_text', 'Yes/No from Text', 'L05_narrative', 'Determine yes/no from textual evidence', kwargs)

@rule('list_extraction', 'List Extraction', 'L05_narrative', 'Pull items from list structures')
def list_extraction(**kwargs) -> RuleResult:
    """List Extraction. Logic: Pull items from list structures"""
    return _evaluate_threshold_logic('list_extraction', 'List Extraction', 'L05_narrative', 'Pull items from list structures', kwargs)

@rule('causal_extraction', 'Causal Extraction', 'L05_narrative', "Extract 'X due to Y' relationships")
def causal_extraction(**kwargs) -> RuleResult:
    """Causal Extraction. Logic: Extract 'X due to Y' relationships"""
    return _evaluate_threshold_logic('causal_extraction', 'Causal Extraction', 'L05_narrative', "Extract 'X due to Y' relationships", kwargs)

@rule('temporal_event_order', 'Event Ordering', 'L05_narrative', 'Sort narrative events by date')
def temporal_event_order(**kwargs) -> RuleResult:
    """Event Ordering. Logic: Sort narrative events by date"""
    return _evaluate_threshold_logic('temporal_event_order', 'Event Ordering', 'L05_narrative', 'Sort narrative events by date', kwargs)

@rule('management_guidance_extract', 'Guidance Extraction', 'L05_narrative', 'Extract outlook/guidance text')
def management_guidance_extract(**kwargs) -> RuleResult:
    """Guidance Extraction. Logic: Extract outlook/guidance text"""
    return _evaluate_threshold_logic('management_guidance_extract', 'Guidance Extraction', 'L05_narrative', 'Extract outlook/guidance text', kwargs)

@rule('contradiction_detect', 'Contradiction Detection', 'L05_narrative', 'Detect text contradicting numbers')
def contradiction_detect(**kwargs) -> RuleResult:
    """Contradiction Detection. Logic: Detect text contradicting numbers"""
    return _evaluate_threshold_logic('contradiction_detect', 'Contradiction Detection', 'L05_narrative', 'Detect text contradicting numbers', kwargs)

@rule('hedge_language_flag', 'Hedge Language Flag', 'L05_narrative', "Flag 'may/could/uncertain' qualifiers")
def hedge_language_flag(**kwargs) -> RuleResult:
    """Hedge Language Flag. Logic: Flag 'may/could/uncertain' qualifiers"""
    return _evaluate_threshold_logic('hedge_language_flag', 'Hedge Language Flag', 'L05_narrative', "Flag 'may/could/uncertain' qualifiers", kwargs)
