# Product Design Requirements (PDR)
# FinBench `logic_lib` — Deterministic Reasoning & Decision Library

**Document ID:** PDR-LOGICLIB-001  
**Revision:** 1.0  
**Date:** 2026-05-28  
**Parent System:** FinBench Multi-Agent Business Analyst AI (PDR-BAAAI-001)  
**Companion To:** PDR-MATHSLIB-001 (910 formulas)  
**Total Rules:** 195 across 6 logic layers  
**Status:** APPROVED FOR BUILD  

---

## 1. Purpose & Rationale

`logic_lib` is the **reasoning counterpart** to `maths_lib`. Where `maths_lib` does the arithmetic, `logic_lib` decides *which* numbers to feed it, *how* to interpret the result, and *whether* to trust the answer.

**The core insight:** In real benchmark failures, the math is rarely wrong — the *logic around the math* is. A perfect `gross_margin` formula applied to the wrong fiscal year's revenue still gives a wrong answer. FinanceBench questions fail on: picking the wrong number, missing a yes/no threshold, not decomposing a multi-step question, mismatched units/periods, or hallucinating instead of abstaining. `logic_lib` makes all of that **deterministic**.

This completes the **"banana peel"**: `maths_lib` (910 formulas) + `logic_lib` (195 rules) together mean the LLM only orchestrates — it never has to remember a formula or guess a threshold. Both libraries are pure-Python, deterministic, zero-cost, fully local, and auditable.

**Design goals:** deterministic (same input → same decision), auditable (every rule logs which threshold/branch fired), zero-cost & local (C1/C2), reproducible (C5), and abstention-first (never hallucinate when data is missing).

## 2. Layer Overview

`logic_lib` has **6 layers** totaling **195 rules**. Each layer maps to one module and plugs into a specific pipeline node.

| # | Layer | Module File | Pipeline Node | Rules |
|---|-------|-------------|---------------|-------|
| 1 | Extraction Resolver — Disambiguating Which Number | `extraction_resolver.py` | N06 Sniper extension | 45 |
| 2 | Decision Rules — Qualitative Judgments & Thresholds | `decision_rules.py` | N20 rule engine | 50 |
| 3 | Composite Resolver — Multi-Hop Decomposition (JEE Side-Word Method) | `composite_resolver.py` | N20 core | 30 |
| 4 | Reconciliation — Unit & Temporal Alignment | `reconciliation.py` | N10 pre-prompt | 25 |
| 5 | Narrative Reasoning — Text & Qualitative Questions | `narrative_reasoner.py` | N07 BM25 + N11 LLM | 20 |
| 6 | Verification & Abstention — Sanity Checks & Confidence | `verifier.py` | N15 mediator extension | 25 |
| | **TOTAL** | | | **195** |

## 3. Library Structure

```
src/
└── logic_lib/
    ├── __init__.py              # exports RULE_REGISTRY + all rule fns
    ├── registry.py              # rule lookup, keyword search, fire()
    ├── base.py                  # RuleResult dataclass, @rule decorator
    ├── thresholds.py            # centralized threshold constants
    │
    ├── extraction_resolver.py   # L01 - 45 rules (N06 Sniper)
    ├── decision_rules.py        # L02 - 50 rules (N20)
    ├── composite_resolver.py    # L03 - 30 rules (N20 - JEE method)
    ├── reconciliation.py        # L04 - 25 rules (N10)
    ├── narrative_reasoner.py    # L05 - 20 rules (N07/N11)
    └── verifier.py              # L06 - 25 rules (N15)

tests/
└── logic_lib/
    ├── test_extraction_resolver.py
    ├── test_decision_rules.py
    ├── test_composite_resolver.py
    ├── test_reconciliation.py
    ├── test_narrative_reasoner.py
    ├── test_verifier.py
    ├── test_registry.py
    └── golden/                  # known question->decision references
```

## 4. Core Contracts (`base.py`)

Every rule returns a `RuleResult` — auditable, showing which branch fired.

```python
from dataclasses import dataclass, field
from typing import Any, Dict, List, Optional

@dataclass
class RuleResult:
    rule_id:    str                    # e.g. 'liquidity_current_ratio'
    rule_name:  str                    # e.g. 'Liquidity by Current Ratio'
    fired:      bool                   # did the rule apply?
    output:     Any                    # decision/value/classification
    branch:     str = ''               # which threshold/branch fired
    reason:     str = ''               # human-readable explanation
    confidence: float = 1.0            # 1.0 deterministic; <1 if heuristic
    layer:      str = ''               # 'L02_decision'
    inputs_used: Dict[str, Any] = field(default_factory=dict)

RULE_REGISTRY: Dict[str, dict] = {}

def rule(rid, name, layer, logic_desc):
    def wrap(fn):
        RULE_REGISTRY[rid] = {'fn': fn, 'name': name,
                              'layer': layer, 'logic': logic_desc}
        return fn
    return wrap
```

**Example rule implementation:**

```python
@rule('liquidity_current_ratio', 'Liquidity by Current Ratio',
      'L02_decision', '>2.0 very healthy; 1.5-2.0 healthy; 1.0-1.5 adequate; <1.0 concern')
def liquidity_current_ratio(current_ratio: float) -> RuleResult:
    if   current_ratio > 2.0: br, out = '>2.0',     'very healthy liquidity'
    elif current_ratio > 1.5: br, out = '1.5-2.0',  'healthy liquidity'
    elif current_ratio > 1.0: br, out = '1.0-1.5',  'adequate liquidity'
    else:                     br, out = '<1.0',     'liquidity concern'
    return RuleResult(
        rule_id='liquidity_current_ratio', rule_name='Liquidity by Current Ratio',
        fired=True, output=out, branch=br,
        reason=f'current ratio {current_ratio:.2f} -> {out}',
        layer='L02_decision', inputs_used={'current_ratio': current_ratio})
```

## 5. Complete Rule Catalog

All 195 rules enumerated by layer. Columns: **#**, **ID**, **Name**, **Description**, **Rule Logic**, **Trigger/Inputs**.

### 5.1 Extraction Resolver — Disambiguating Which Number  ·  `extraction_resolver.py`  ·  N06 Sniper extension  ·  45 rules

| # | ID | Name | Description | Rule Logic | Trigger/Inputs |
|---|----|------|-------------|------------|----------------|
| 1 | `fy_filter_explicit` | Explicit FY Filter | If question names a fiscal year, restrict cells to that period | IF question matches 'FY20XX' THEN filter cells where period == FY20XX | question, table_cells |
| 2 | `fy_filter_quarter` | Quarter Filter | Restrict to a named quarter | IF question matches 'Q[1-4] 20XX' THEN filter cells to that quarter | question, table_cells |
| 3 | `fy_latest_default` | Latest FY Default | If no year named, use most recent reported period | IF no period in question THEN use max(period) in document | question, table_cells |
| 4 | `fy_calendar_map` | Calendar-to-Fiscal Map | Map calendar year to company fiscal year end | IF fiscal_year_end != Dec THEN map calendar->fiscal | fiscal_year_end, calendar_year |
| 5 | `entity_consolidated` | Consolidated Default | Prefer consolidated totals unless segment named | IF no segment named THEN use consolidated row | question, table_cells |
| 6 | `entity_segment_route` | Segment Routing | If segment named, route to segment block | IF segment_keyword in question THEN search segment table only | question, segment_keywords |
| 7 | `entity_parent_only` | Parent-Only Filter | Distinguish parent from consolidated when asked | IF 'parent' or 'standalone' THEN use parent column | question, table_cells |
| 8 | `scale_thousands` | Thousands Scale | Multiply by 1,000 if table is in thousands | IF header contains 'in thousands' THEN value *= 1000 | table_header, raw_value |
| 9 | `scale_millions` | Millions Scale | Multiply by 1,000,000 if in millions | IF header contains 'in millions' THEN value *= 1e6 | table_header, raw_value |
| 10 | `scale_billions` | Billions Scale | Multiply by 1e9 if in billions | IF header contains 'in billions' THEN value *= 1e9 | table_header, raw_value |
| 11 | `scale_consistency` | Scale Consistency Check | Ensure all values in a computation share scale | IF mixed scales THEN normalize to common scale | values, scales |
| 12 | `sign_parentheses` | Parentheses = Negative | Values in parentheses are negative | IF value matches '(X)' THEN value = -X | raw_value |
| 13 | `sign_minus_prefix` | Minus Prefix | Leading minus indicates negative | IF value starts with '-' THEN negative | raw_value |
| 14 | `sign_expense_context` | Expense Sign Context | Costs/expenses subtract from income | IF row is expense AND context is income THEN treat negative | row_header, context |
| 15 | `basic_vs_diluted` | Basic vs Diluted EPS | Pick correct EPS variant | IF 'diluted' in question THEN eps_diluted ELSE eps_basic if 'basic' ELSE diluted default | question, eps_basic, eps_diluted |
| 16 | `gross_vs_net` | Gross vs Net | Disambiguate gross/net figures | IF 'gross' THEN gross_line ELSE IF 'net' THEN net_line | question, gross_value, net_value |
| 17 | `gaap_vs_nongaap` | GAAP vs Non-GAAP | Prefer GAAP unless adjusted requested | IF 'adjusted'/'non-GAAP' THEN non_gaap ELSE gaap | question, gaap_value, nongaap_value |
| 18 | `restated_vs_original` | Restated vs Original | Use restated figures when present | IF restated column exists THEN prefer restated | table_cells |
| 19 | `total_vs_lineitem` | Total vs Line Item | Pick total row when 'total' requested | IF 'total' in question THEN total row ELSE specific line | question, table_cells |
| 20 | `average_balance` | Average Balance | Use average of begin/end for turnover ratios | IF turnover ratio THEN (begin + end)/2 | begin_balance, end_balance |
| 21 | `ending_balance_default` | Ending Balance Default | Use period-end for point-in-time metrics | IF balance-sheet item THEN use ending balance | balances |
| 22 | `currency_native` | Native Currency | Identify reporting currency | IF currency stated THEN tag value with currency | table_header |
| 23 | `currency_usd_convert` | USD Conversion | Convert to USD if FX rate available | IF non-USD AND fx_rate THEN value * fx_rate | value, currency, fx_rate |
| 24 | `period_length_normalize` | Period Length Normalize | Annualize partial periods if asked | IF partial period AND annual asked THEN scale by 12/months | value, months_covered |
| 25 | `multi_year_collect` | Multi-Year Collection | Gather same metric across several years | IF 'X-year' in question THEN collect N consecutive periods | question, table_cells |
| 26 | `row_header_fuzzy` | Fuzzy Row Match | Match row by synonym set | IF exact match fails THEN match against synonym list | target_metric, row_headers |
| 27 | `col_header_period` | Column Period Match | Identify which column is which period | Map columns to periods via header parse | column_headers |
| 28 | `footnote_adjustment` | Footnote Adjustment | Apply footnote-referenced adjustments | IF value has footnote ref THEN check footnote for adjustment | value, footnotes |
| 29 | `subtotal_vs_grand` | Subtotal vs Grand Total | Distinguish subtotals from grand totals | Prefer grand total for 'total X' | table_cells |
| 30 | `negative_revenue_guard` | Negative Revenue Guard | Revenue should not be negative | IF revenue < 0 THEN flag extraction error | revenue |
| 31 | `zero_guard` | Zero Value Guard | Distinguish true zero from missing | IF cell empty THEN missing NOT zero | raw_value |
| 32 | `dash_as_missing` | Dash as Missing | Treat '-' or 'n/a' as missing not zero | IF value in {-, n/a, NM} THEN missing | raw_value |
| 33 | `comma_thousands_parse` | Comma Parsing | Strip thousands separators correctly | Remove commas before float parse | raw_value |
| 34 | `percent_strip` | Percent Strip | Parse percentage values | IF '%' THEN strip and treat as percent | raw_value |
| 35 | `unit_in_question` | Unit From Question | Honor unit requested in answer | IF question asks 'in billions' THEN convert answer | answer_value, requested_unit |
| 36 | `rounding_match_source` | Source Rounding Match | Round answer to source precision | Match decimal places to source | value, source_precision |
| 37 | `date_range_span` | Date Range Span | Resolve 'between X and Y' ranges | Collect periods within [X, Y] | question, periods |
| 38 | `trailing_vs_calendar` | Trailing vs Calendar | TTM vs calendar-year disambiguation | IF 'trailing'/'TTM' THEN sum last 4Q ELSE calendar | question, quarters |
| 39 | `segment_name_variant` | Segment Name Variants | Match segment aliases (AWS, Cloud, etc.) | Map question term to canonical segment | question, segment_variants |
| 40 | `balance_vs_flow` | Balance vs Flow | Distinguish stock (balance) from flow (period) | IF balance-sheet metric THEN point-in-time ELSE period sum | metric_type |
| 41 | `most_specific_match` | Most-Specific Match | Prefer most specific row over general | Rank candidate rows by specificity | candidate_rows, target |
| 42 | `adjacent_year_pair` | Adjacent Year Pair | Auto-fetch prior year for YoY | IF YoY needed THEN fetch year and year-1 | metric, year, table_cells |
| 43 | `consolidated_elimination` | Elimination Awareness | Account for inter-segment eliminations | Segment sum may exceed total due to eliminations | segment_values, total |
| 44 | `reported_vs_organic` | Reported vs Organic | Separate organic from reported when asked | IF 'organic' THEN strip M&A + FX contributions | question, reported, ma, fx |
| 45 | `line_item_aggregation` | Line Item Aggregation | Sum sub-items when total absent | IF total missing THEN sum constituent rows | sub_items |

### 5.2 Decision Rules — Qualitative Judgments & Thresholds  ·  `decision_rules.py`  ·  N20 rule engine  ·  50 rules

| # | ID | Name | Description | Rule Logic | Trigger/Inputs |
|---|----|------|-------------|------------|----------------|
| 46 | `liquidity_current_ratio` | Liquidity by Current Ratio | Classify liquidity health | >2.0 very healthy; 1.5-2.0 healthy; 1.0-1.5 adequate; <1.0 concern | current_ratio |
| 47 | `liquidity_quick_ratio` | Liquidity by Quick Ratio | Acid-test based liquidity | >1.0 strong; 0.7-1.0 acceptable; <0.7 tight | quick_ratio |
| 48 | `liquidity_cash_ratio` | Cash Liquidity | Cash-only liquidity check | >0.5 strong; 0.2-0.5 moderate; <0.2 thin | cash_ratio |
| 49 | `liquidity_composite` | Composite Liquidity | Combine current+quick+cash | Weighted classification across 3 ratios | current_ratio, quick_ratio, cash_ratio |
| 50 | `capital_intensity_class` | Capital Intensity Class | Classify capital intensity | >15% highly; 5-15% moderately; <5% not capital-intensive | capex_to_revenue |
| 51 | `leverage_debt_ebitda` | Leverage by Debt/EBITDA | Classify leverage level | <1 conservative; 1-3 moderate; 3-4 elevated; >4 high | debt_to_ebitda |
| 52 | `leverage_debt_equity` | Leverage by D/E | Classify capital structure risk | <0.5 low; 0.5-1.5 moderate; >1.5 high | debt_to_equity |
| 53 | `solvency_interest_coverage` | Interest Coverage Health | Debt servicing capacity | >5 strong; 2-5 adequate; 1.5-2 weak; <1.5 risk | interest_coverage |
| 54 | `solvency_dscr` | DSCR Health | Debt service coverage classification | >1.5 healthy; 1.0-1.5 tight; <1.0 default risk | dscr |
| 55 | `profitability_net_margin` | Net Margin Quality | Classify profitability | >20% excellent; 10-20% good; 0-10% modest; <0 loss | net_margin |
| 56 | `profitability_roe` | ROE Quality | Return on equity classification | >20% excellent; 10-20% good; <10% weak | roe |
| 57 | `profitability_roic_wacc` | ROIC vs WACC | Value creation test | IF ROIC > WACC THEN creating value ELSE destroying | roic, wacc |
| 58 | `margin_direction` | Margin Direction | Did margin improve or worsen? | IF current > prior THEN improved ELSE worsened (by pp) | margin_current, margin_prior |
| 59 | `growth_direction` | Growth Direction | Growing or declining? | IF current > prior THEN growing ELSE declining | current, prior |
| 60 | `growth_acceleration` | Growth Acceleration | Is growth accelerating? | IF growth_rate_now > growth_rate_prior THEN accelerating | growth_now, growth_prior |
| 61 | `trend_three_period` | Three-Period Trend | Classify multi-period trend | Compare 3 consecutive: rising/falling/stable/volatile | values |
| 62 | `dividend_sustainability` | Dividend Sustainability | Is dividend covered? | IF payout < 60% THEN sustainable; 60-90% watch; >90% at-risk | payout_ratio |
| 63 | `dividend_stability` | Dividend Stability | Stable dividend trend? | IF dividends non-decreasing over N years THEN stable | dividend_series |
| 64 | `efficiency_ccc` | Cash Conversion Cycle Health | CCC classification | <0 excellent; 0-30 strong; 30-60 normal; >60 slow | cash_conversion_cycle |
| 65 | `efficiency_inventory_turn` | Inventory Turnover Health | Inventory efficiency | Industry-relative: higher = better | inventory_turnover, industry_avg |
| 66 | `peer_comparison_better` | Peer Comparison | Better or worse than peer? | Compare metric vs peer with direction awareness | company_value, peer_value, higher_is_better |
| 67 | `peer_rank` | Peer Ranking | Rank among peer set | Sort and return position | company_value, peer_values |
| 68 | `yes_no_threshold` | Generic Yes/No Threshold | Boolean from threshold | IF value [op] threshold THEN yes ELSE no | value, threshold, operator |
| 69 | `cannot_determine` | Cannot Determine | Insufficient data abstention | IF required inputs missing THEN 'cannot determine' | available_inputs, required_inputs |
| 70 | `materiality_check` | Materiality Check | Is change material? | IF abs(change) > 5% of base THEN material | change, base |
| 71 | `concentration_risk` | Concentration Risk | Customer/geographic concentration | IF top share > 10% THEN concentration risk flag | top_share |
| 72 | `altman_zone` | Altman Z Zone | Bankruptcy risk zone | >2.99 safe; 1.81-2.99 grey; <1.81 distress | altman_z_score |
| 73 | `piotroski_strength` | Piotroski Strength | Financial strength tier | >=8 strong; 4-7 moderate; <=3 weak | piotroski_f_score |
| 74 | `revenue_quality` | Revenue Quality | Recurring vs one-time | IF recurring share > 70% THEN high quality | recurring_share |
| 75 | `earnings_quality_flag` | Earnings Quality Flag | Accrual-based quality | IF cash_conversion < 0.8 THEN low quality flag | cash_conversion |
| 76 | `working_capital_health` | Working Capital Health | WC adequacy | IF WC > 0 AND current_ratio > 1.2 THEN healthy | working_capital, current_ratio |
| 77 | `debt_maturity_risk` | Debt Maturity Risk | Near-term refinancing risk | IF ST_debt / total_debt > 40% THEN refinancing risk | short_term_debt, total_debt |
| 78 | `margin_vs_peer` | Margin vs Peer | Margin competitiveness | Compare margin to peer median | margin, peer_median |
| 79 | `size_classification` | Size Classification | Market cap tier | >200B mega; 10-200B large; 2-10B mid; <2B small | market_cap |
| 80 | `valuation_pe_signal` | P/E Signal | Relative valuation flag | Compare P/E to sector median | pe_ratio, sector_pe |
| 81 | `growth_vs_value` | Growth vs Value | Style classification | High P/E + high growth = growth; low P/E = value | pe_ratio, growth_rate |
| 82 | `fcf_positive` | FCF Positivity | Is FCF positive and growing? | IF FCF > 0 AND growing THEN healthy cash generation | fcf_current, fcf_prior |
| 83 | `buyback_vs_dividend` | Capital Return Mix | Buyback vs dividend preference | Compare buyback yield to dividend yield | buyback_yield, dividend_yield |
| 84 | `tax_rate_normal` | Tax Rate Normality | Is effective tax rate normal? | IF 15-30% THEN normal; outliers flagged | effective_tax_rate |
| 85 | `operating_leverage_signal` | Operating Leverage Signal | High fixed-cost sensitivity? | IF DOL > 2 THEN high operating leverage | degree_operating_leverage |
| 86 | `seasonality_flag` | Seasonality Flag | Detect seasonal pattern | IF quarterly variance high THEN seasonal | quarterly_values |
| 87 | `one_time_item_flag` | One-Time Item Flag | Detect non-recurring items | IF item flagged unusual THEN exclude from run-rate | line_items |
| 88 | `guidance_beat_miss` | Guidance Beat/Miss | Actual vs guidance | IF actual > guidance THEN beat ELSE miss | actual, guidance |
| 89 | `covenant_compliance` | Covenant Compliance | Debt covenant check | IF ratio within covenant THEN compliant ELSE breach | actual_ratio, covenant_limit, direction |
| 90 | `margin_expansion_driver` | Margin Driver Classification | What type of margin change | Volume / price / mix / cost classification | revenue_change, cost_change, volume_change |
| 91 | `trend_reversal` | Trend Reversal Detection | Did trend reverse? | IF direction changed vs prior trend THEN reversal | recent_values |
| 92 | `relative_strength` | Relative Strength | Outperform/underperform peer | Compare return to peer/benchmark | company_return, benchmark_return |
| 93 | `efficiency_improving` | Efficiency Improving | Are efficiency ratios improving? | Compare turnover/CCC across periods | current_metrics, prior_metrics |
| 94 | `balance_sheet_strength` | Balance Sheet Strength | Overall BS health composite | Combine leverage + liquidity + coverage | leverage, liquidity, coverage |
| 95 | `going_concern_signal` | Going Concern Signal | Distress warning composite | Combine Altman + liquidity + losses | altman_z, current_ratio, net_income |

### 5.3 Composite Resolver — Multi-Hop Decomposition (JEE Side-Word Method)  ·  `composite_resolver.py`  ·  N20 core  ·  30 rules

| # | ID | Name | Description | Rule Logic | Trigger/Inputs |
|---|----|------|-------------|------------|----------------|
| 96 | `sideword_excluding` | Side-Word: Excluding | Detect exclusion clause | IF 'excluding'/'net of'/'without' THEN subtract that component | question |
| 97 | `sideword_assuming` | Side-Word: Assuming | Detect hypothetical condition | IF 'assuming'/'if' THEN apply stated assumption | question |
| 98 | `sideword_rate_multiplier` | Side-Word: Rate Multiplier | Detect '2x the rate' style | IF 'Nx the rate' THEN multiply base rate by N | question |
| 99 | `sideword_same_as` | Side-Word: Same As | Detect formula reuse | IF 'same rate/pace as' THEN reuse prior computed rate | question |
| 100 | `sideword_between` | Side-Word: Between | Detect range/window | IF 'between X and Y' THEN define period window | question |
| 101 | `sideword_per` | Side-Word: Per | Detect per-unit normalization | IF 'per share/employee/store' THEN divide by count | question |
| 102 | `sideword_compared_to` | Side-Word: Compared To | Detect comparison target | IF 'compared to/vs' THEN set comparison operand | question |
| 103 | `sideword_change_in` | Side-Word: Change In | Detect delta request | IF 'change in/growth in' THEN compute difference | question |
| 104 | `sideword_average_of` | Side-Word: Average Of | Detect aggregation | IF 'average/mean of' THEN collect and average | question |
| 105 | `sideword_negation` | Side-Word: Negation | Detect negation flip | IF 'not'/'excluding' THEN invert logic | question |
| 106 | `decompose_compound` | Decompose Compound Question | Split into atomic sub-questions | Parse conjunctions into ordered sub-tasks | question |
| 107 | `build_dependency_graph` | Build Dependency Graph | Map which sub-formula needs which | Construct DAG of formula inputs/outputs | sub_formulas |
| 108 | `topological_sort` | Topological Solve Order | Order sub-formulas by dependency | Sort DAG so inputs computed before use | dependency_graph |
| 109 | `single_value_anchor` | Single-Value Anchor | Find the one given hidden value | Identify the seed value the chain depends on | question, extracted_values |
| 110 | `chain_extract_compute` | Extract-Compute Chain | Sequence extract then compute | Pipeline: extract inputs -> apply formula -> output | sub_tasks |
| 111 | `sub_formula_match` | Sub-Formula Matching | Match each side-word to a formula | Map detected hints to maths_lib formula IDs | side_words, formula_registry |
| 112 | `intermediate_carry` | Intermediate Result Carry | Pass intermediate into next step | Output of step N becomes input of step N+1 | step_results |
| 113 | `multi_year_chain` | Multi-Year Chain | Chain across multiple periods | Collect each year, then aggregate/compare | periods, metric |
| 114 | `ratio_of_ratios` | Ratio of Ratios | Handle nested ratio questions | Compute inner ratios then outer | components |
| 115 | `conditional_branch` | Conditional Branch | Branch on a condition | IF condition THEN path A ELSE path B | condition, paths |
| 116 | `unit_propagation` | Unit Propagation | Track units through chain | Carry and reconcile units across steps | step_units |
| 117 | `assumption_injection` | Assumption Injection | Insert stated assumptions as inputs | Add 'assuming X' values to input set | assumptions, inputs |
| 118 | `two_stage_growth` | Two-Stage Growth Chain | Apply different rates per stage | Stage1 rate for years 1-n, stage2 after | stage1_rate, stage2_rate, periods |
| 119 | `forecast_chain` | Forecast Chain | Project forward then compute | Grow base by rate then apply formula | base, rate, periods |
| 120 | `backsolve` | Back-Solve | Solve for unknown input | Given output, invert formula for missing input | output, known_inputs, formula |
| 121 | `scenario_branch` | Scenario Branch | Compute under multiple scenarios | Run chain under bull/base/bear inputs | scenarios |
| 122 | `aggregate_then_ratio` | Aggregate Then Ratio | Sum components before ratio | Sum parts, then compute ratio on totals | components |
| 123 | `difference_then_pct` | Difference Then Percent | Absolute then relative | Compute delta, then express as percent | current, prior |
| 124 | `weighted_combine` | Weighted Combine | Combine sub-results by weight | Sum(weight_i * result_i) | results, weights |
| 125 | `self_consistency_3path` | 3-Path Self-Consistency | Solve via 3 routes, compare | Compute by 3 decompositions; agree=confident | computation_paths |

### 5.4 Reconciliation — Unit & Temporal Alignment  ·  `reconciliation.py`  ·  N10 pre-prompt  ·  25 rules

| # | ID | Name | Description | Rule Logic | Trigger/Inputs |
|---|----|------|-------------|------------|----------------|
| 126 | `align_period_annual` | Align to Annual | Convert quarterly to annual before compare | IF comparing annual THEN sum/annualize quarters | values, period_type |
| 127 | `align_period_quarter` | Align to Quarter | Convert annual to quarterly basis | IF quarterly basis THEN divide annual by 4 (flow) | annual_value |
| 128 | `ttm_construct` | TTM Construction | Build trailing twelve months | Sum last 4 consecutive quarters | quarters |
| 129 | `unit_to_common` | Common Unit Conversion | Normalize mixed units | Convert all to smallest common unit | values, units |
| 130 | `currency_normalize` | Currency Normalization | Convert to single currency | Apply FX rates to common currency | values, currencies, fx_rates |
| 131 | `fiscal_calendar_align` | Fiscal-Calendar Align | Map fiscal to calendar periods | Shift fiscal periods to calendar basis | fiscal_periods, fiscal_year_end |
| 132 | `flow_vs_stock_align` | Flow vs Stock Align | Match flow to period, stock to point | Flow = period sum; Stock = point-in-time | metric_type |
| 133 | `inflation_adjust` | Inflation Adjustment | Real vs nominal alignment | Deflate nominal by CPI for real comparison | nominal, cpi_ratio |
| 134 | `split_adjust` | Split Adjustment | Adjust per-share for stock splits | Multiply historical per-share by split factor | per_share, split_factor |
| 135 | `share_count_align` | Share Count Alignment | Use consistent share basis | Basic vs diluted consistency across periods | share_counts |
| 136 | `period_length_scale` | Period Length Scaling | Scale partial periods | Annualize via 12/months_covered | value, months |
| 137 | `avg_balance_compute` | Average Balance Compute | Begin/end average for ratios | (begin + end)/2 for flow-over-stock ratios | begin, end |
| 138 | `restate_align` | Restatement Alignment | Use consistent restated basis | Prefer restated across all periods | original, restated |
| 139 | `segment_total_reconcile` | Segment-Total Reconcile | Reconcile segments to total | Account for eliminations/corporate | segment_values, total, eliminations |
| 140 | `rounding_reconcile` | Rounding Reconciliation | Handle rounding mismatches | Allow tolerance for source rounding | values, tolerance |
| 141 | `yoy_period_match` | YoY Period Match | Match comparable periods | Compare Q2 to Q2, FY to FY | current_period, prior_period |
| 142 | `partial_year_flag` | Partial Year Flag | Flag stub/partial periods | IF period < full THEN flag for annualization | period_months |
| 143 | `days_basis_align` | Day-Count Basis | Use consistent day count | 360 vs 365 day convention | day_count_basis |
| 144 | `multi_currency_segment` | Multi-Currency Segment | Handle segments in different currencies | Convert each segment then aggregate | segment_values, segment_currencies |
| 145 | `constant_currency_strip` | Constant Currency Strip | Remove FX effect | Restate prior at current FX | value, fx_current, fx_prior |
| 146 | `seasonality_adjust` | Seasonality Adjustment | Deseasonalize for trend | Divide by seasonal index | value, seasonal_index |
| 147 | `scale_answer_to_request` | Scale Answer to Request | Output in requested unit | Convert final answer to asked unit | answer, requested_unit |
| 148 | `precision_align` | Precision Alignment | Match decimal precision | Round to source/requested precision | value, precision |
| 149 | `cumulative_to_period` | Cumulative to Period | Convert YTD to single period | Subtract prior YTD from current YTD | ytd_current, ytd_prior |
| 150 | `period_to_cumulative` | Period to Cumulative | Sum periods to YTD | Cumulative sum of periods | period_values |

### 5.5 Narrative Reasoning — Text & Qualitative Questions  ·  `narrative_reasoner.py`  ·  N07 BM25 + N11 LLM  ·  20 rules

| # | ID | Name | Description | Rule Logic | Trigger/Inputs |
|---|----|------|-------------|------------|----------------|
| 151 | `route_mdna` | Route to MD&A | Send driver questions to MD&A section | IF 'what drove/why' THEN retrieve MD&A | question |
| 152 | `route_risk_factors` | Route to Risk Factors | Send risk questions to Item 1A | IF 'risk/risks' THEN retrieve Item 1A | question |
| 153 | `route_business` | Route to Business | Send strategy to Item 1 | IF 'strategy/business' THEN retrieve Item 1 | question |
| 154 | `route_footnotes` | Route to Footnotes | Send accounting-policy Qs to notes | IF 'policy/method' THEN retrieve notes | question |
| 155 | `route_legal` | Route to Legal | Send litigation Qs to legal section | IF 'litigation/legal' THEN retrieve legal proceedings | question |
| 156 | `extract_driver_list` | Extract Driver List | Pull cause list from narrative | Extract bulleted/listed drivers | narrative_text |
| 157 | `extract_risk_list` | Extract Risk List | Pull top risks from text | Extract enumerated risk factors | risk_text |
| 158 | `classify_qualitative` | Classify Qualitative | Map text to yes/no/category | Classify narrative answer type | question, text |
| 159 | `summarize_section` | Summarize Section | Condense long section | 2-3 sentence summary of section | section_text |
| 160 | `sentiment_classify` | Sentiment Classify | Positive/negative/neutral tone | Classify management tone | narrative_text |
| 161 | `compare_narrative` | Narrative Comparison | Compare statements across periods | Diff MD&A across two filings | text_current, text_prior |
| 162 | `evidence_citation` | Evidence Citation | Attach source citation | Tag answer with section + page | answer, source |
| 163 | `definition_lookup` | Definition Lookup | Resolve term definitions | Find defined-term in document | term, document |
| 164 | `yes_no_from_text` | Yes/No from Text | Boolean from narrative | Determine yes/no from textual evidence | question, text |
| 165 | `list_extraction` | List Extraction | Extract enumerated items | Pull items from list structures | text |
| 166 | `causal_extraction` | Causal Extraction | Identify cause-effect statements | Extract 'X due to Y' relationships | narrative_text |
| 167 | `temporal_event_order` | Event Ordering | Order events chronologically | Sort narrative events by date | events |
| 168 | `management_guidance_extract` | Guidance Extraction | Pull forward guidance statements | Extract outlook/guidance text | narrative_text |
| 169 | `contradiction_detect` | Contradiction Detection | Flag conflicting statements | Detect text contradicting numbers | narrative, numbers |
| 170 | `hedge_language_flag` | Hedge Language Flag | Detect uncertainty language | Flag 'may/could/uncertain' qualifiers | narrative_text |

### 5.6 Verification & Abstention — Sanity Checks & Confidence  ·  `verifier.py`  ·  N15 mediator extension  ·  25 rules

| # | ID | Name | Description | Rule Logic | Trigger/Inputs |
|---|----|------|-------------|------------|----------------|
| 171 | `sanity_margin_bound` | Margin Bound Check | Margin must be <= 100% | IF margin > 100 THEN invalid, re-extract | margin |
| 172 | `sanity_ratio_positive` | Ratio Positivity | Ratios that must be positive | IF expected-positive ratio < 0 THEN flag | ratio, expected_sign |
| 173 | `sanity_percent_range` | Percent Range Check | Percent within plausible range | IF percent outside [-100, 500] THEN flag | percent |
| 174 | `sanity_magnitude_peer` | Magnitude vs Peer | Value within peer magnitude | IF value 100x off peer THEN unit error | value, peer_value |
| 175 | `sanity_yoy_extreme` | Extreme YoY Check | Flag implausible growth | IF abs(yoy) > 200% THEN verify | yoy_change |
| 176 | `sanity_balance_equation` | Balance Sheet Equation | Assets = Liabilities + Equity | IF assets != liab + equity THEN flag | assets, liabilities, equity |
| 177 | `sanity_subtotal_sum` | Subtotal Sum Check | Components sum to subtotal | IF sum(parts) != subtotal THEN flag | parts, subtotal |
| 178 | `sanity_sign_consistency` | Sign Consistency | Expense negative, revenue positive | Check expected signs by line type | value, line_type |
| 179 | `path_agreement_3` | 3-Path Agreement | Three computations agree | IF 3 paths within tolerance THEN confident | path_results, tolerance |
| 180 | `path_disagree_abstain` | Disagreement Abstain | Abstain on path conflict | IF paths diverge THEN 'cannot determine' | path_results |
| 181 | `missing_input_abstain` | Missing Input Abstain | Abstain when data absent | IF required input missing THEN abstain | required, available |
| 182 | `confidence_score` | Confidence Scoring | Compute answer confidence | Combine path agreement + extraction quality | agreement, extraction_quality |
| 183 | `citation_required` | Citation Required | Answer must cite source | IF no citation THEN lower confidence | answer, citation |
| 184 | `unit_consistency_check` | Unit Consistency | All inputs same unit | IF mixed units in computation THEN flag | input_units |
| 185 | `period_consistency_check` | Period Consistency | All inputs same period | IF mixed periods THEN flag | input_periods |
| 186 | `recompute_verify` | Recompute Verification | Recompute via alt formula | Verify answer with independent formula | answer, alt_result |
| 187 | `range_plausibility` | Range Plausibility | Answer within domain range | IF answer outside plausible domain THEN flag | answer, domain |
| 188 | `zero_denominator_guard` | Zero Denominator Guard | No division by zero | IF denominator 0 THEN abstain not crash | denominator |
| 189 | `nan_inf_guard` | NaN/Inf Guard | Reject non-finite results | IF result NaN/Inf THEN invalid | result |
| 190 | `extraction_confidence` | Extraction Confidence | Score extraction certainty | Based on match strength + context | match_quality |
| 191 | `answer_format_check` | Answer Format Check | Answer matches expected type | IF numeric Q but text answer THEN flag | question_type, answer |
| 192 | `rounding_sanity` | Rounding Sanity | Excessive precision flag | Don't report more precision than inputs | answer, input_precision |
| 193 | `contradiction_number_text` | Number-Text Contradiction | Number vs narrative conflict | IF narrative contradicts number THEN flag | number, narrative |
| 194 | `benford_anomaly` | Benford Anomaly | First-digit distribution check | IF digit distribution abnormal THEN forensic flag | values |
| 195 | `final_gate` | Final Answer Gate | Pass all checks before output | IF any critical check fails THEN abstain/low-confidence | all_check_results |

## 6. Testing Strategy

Each rule requires **≥ 3 test cases**: one per major branch (e.g. healthy / adequate / concern), one edge case (boundary values, missing inputs), and one real-filing case from the golden set.

Minimum test count: **195 × 3 = 585 cases**.

```python
def test_liquidity_healthy():
    r = liquidity_current_ratio(current_ratio=1.8)
    assert r.output == 'healthy liquidity'
    assert r.branch == '1.5-2.0'

def test_liquidity_concern():
    r = liquidity_current_ratio(current_ratio=0.9)
    assert r.output == 'liquidity concern'

def test_liquidity_boundary():
    r = liquidity_current_ratio(current_ratio=1.5)   # exact boundary
    assert r.output == 'adequate liquidity'          # 1.5 not > 1.5
```

**Golden set** (`tests/logic_lib/golden/`): real FinanceBench questions paired with the correct decision/classification, so rules are regression-anchored to actual benchmark items (e.g. "Is 3M capital-intensive in FY2022?" → "Yes").

**CI gate:**
```bash
pytest tests/logic_lib/ -v
pytest tests/logic_lib/ --cov=src.logic_lib --cov-fail-under=100
pytest tests/logic_lib/test_registry.py -v   # unique IDs, all registered
```

## 7. Registry & Lookup API (`registry.py`)

```python
from src.logic_lib.registry import fire, search_rules, list_by_layer

# Fire one rule by ID
res = fire('capital_intensity_class', {'capex_to_revenue': 6.2})
#   -> RuleResult(output='moderately capital-intensive', branch='5-15%', ...)

# Find applicable rules from question side-words (for N20)
rules = search_rules('excluding')
#   -> ['sideword_excluding', ...]

# List a whole layer
decision_rules = list_by_layer('L02_decision')
```

## 8. Integration With the Pipeline

`logic_lib` wires into the pipeline alongside `maths_lib`:

```
N06 Sniper ──uses──> L01 extraction_resolver  (pick right number)
       │
N10 Prompt ──uses──> L04 reconciliation        (align units/periods)
       │
N20 Composite ─uses─> L03 composite_resolver    (JEE multi-hop)
       │              L02 decision_rules         (yes/no/judgment)
       │              + maths_lib formulas
       │
N07/N11 ───uses──> L05 narrative_reasoner       (text questions)
       │
N15 Mediator ─uses─> L06 verifier               (sanity + abstain)
```

**End-to-end example** — "Is 3M capital-intensive in FY2022?":

1. **L01** `fy_filter_explicit` → restrict to FY2022 cells.
2. **L01** `row_header_fuzzy` → find CapEx and Revenue rows.
3. **maths_lib** `capital_intensity` → CapEx/Revenue × 100 = 6.1%.
4. **L02** `capital_intensity_class` → 5-15% branch → "moderately capital-intensive".
5. **L06** `final_gate` → sanity checks pass → emit answer + audit trail.

No LLM needed for this entire chain — fully deterministic, fully auditable.

## 9. Build Plan (Layer-by-Layer)

Priority order is driven by **eval failure frequency**, not layer number.

| Priority | Layer | Module | Rules | Why First |
|----------|-------|--------|-------|-----------|
| 1 | L02 Decision | `decision_rules.py` | 50 | Fixes 'is X healthy?' Qs — fast win |
| 2 | L01 Extraction | `extraction_resolver.py` | 45 | Biggest failure category (wrong number) |
| 3 | L03 Composite | `composite_resolver.py` | 30 | JEE method — multi-hop questions |
| 4 | L04 Reconciliation | `reconciliation.py` | 25 | Unit/period mismatches |
| 5 | L06 Verification | `verifier.py` | 25 | Stops hallucinated wrong answers |
| 6 | L05 Narrative | `narrative_reasoner.py` | 20 | Text questions (LLM-assisted) |

## 10. Constraints Compliance

| Constraint | How `logic_lib` complies |
|------------|--------------------------|
| C1 Zero Cost | Pure Python rules — no paid APIs |
| C2 Local Inference | All rule evaluation in-process |
| C5 Deterministic | Same inputs → same decision, always |
| C7 Context-First | Reconciliation runs before prompt assembly |
| C9 Private Fields | Never reads/writes `_rlef_` fields |

## 11. Acceptance Criteria

- [ ] All 195 rules implemented across 6 modules.
- [ ] All 195 rules registered with unique IDs.
- [ ] ≥ 585 test cases passing.
- [ ] 100% line coverage on `src/logic_lib/`.
- [ ] Golden set from real FinanceBench questions.
- [ ] Every `RuleResult` records branch + reason (audit trail).
- [ ] L01 + L02 integrated into Sniper/N20 and re-run on FinanceBench.
- [ ] Abstention verified: missing data → 'cannot determine', never hallucinate.

---

*End of PDR-LOGICLIB-001 Rev 1.0 — 195 rules specified. Companion to PDR-MATHSLIB-001 (910 formulas).*