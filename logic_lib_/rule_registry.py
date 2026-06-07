"""
Rule registry for FinBench logic_lib PDR.
Each entry: (id, name, description, rule_logic, trigger/inputs)
6 logic layers. These are deterministic rules that sit ALONGSIDE
maths_lib formulas. Formulas do the math; logic picks the right
inputs and interprets the output.
"""

LAYERS = {}

# ════════════════════════════════════════════════════════════════════
# LAYER 1 — EXTRACTION RESOLVER (pick the RIGHT number)  ~45 rules
# ════════════════════════════════════════════════════════════════════
LAYERS["L01_extraction"] = {
    "title": "Extraction Resolver — Disambiguating Which Number",
    "module": "extraction_resolver.py",
    "node": "N06 Sniper extension",
    "rules": [
        ("fy_filter_explicit", "Explicit FY Filter", "If question names a fiscal year, restrict cells to that period", "IF question matches 'FY20XX' THEN filter cells where period == FY20XX", "question, table_cells"),
        ("fy_filter_quarter", "Quarter Filter", "Restrict to a named quarter", "IF question matches 'Q[1-4] 20XX' THEN filter cells to that quarter", "question, table_cells"),
        ("fy_latest_default", "Latest FY Default", "If no year named, use most recent reported period", "IF no period in question THEN use max(period) in document", "question, table_cells"),
        ("fy_calendar_map", "Calendar-to-Fiscal Map", "Map calendar year to company fiscal year end", "IF fiscal_year_end != Dec THEN map calendar->fiscal", "fiscal_year_end, calendar_year"),
        ("entity_consolidated", "Consolidated Default", "Prefer consolidated totals unless segment named", "IF no segment named THEN use consolidated row", "question, table_cells"),
        ("entity_segment_route", "Segment Routing", "If segment named, route to segment block", "IF segment_keyword in question THEN search segment table only", "question, segment_keywords"),
        ("entity_parent_only", "Parent-Only Filter", "Distinguish parent from consolidated when asked", "IF 'parent' or 'standalone' THEN use parent column", "question, table_cells"),
        ("scale_thousands", "Thousands Scale", "Multiply by 1,000 if table is in thousands", "IF header contains 'in thousands' THEN value *= 1000", "table_header, raw_value"),
        ("scale_millions", "Millions Scale", "Multiply by 1,000,000 if in millions", "IF header contains 'in millions' THEN value *= 1e6", "table_header, raw_value"),
        ("scale_billions", "Billions Scale", "Multiply by 1e9 if in billions", "IF header contains 'in billions' THEN value *= 1e9", "table_header, raw_value"),
        ("scale_consistency", "Scale Consistency Check", "Ensure all values in a computation share scale", "IF mixed scales THEN normalize to common scale", "values, scales"),
        ("sign_parentheses", "Parentheses = Negative", "Values in parentheses are negative", "IF value matches '(X)' THEN value = -X", "raw_value"),
        ("sign_minus_prefix", "Minus Prefix", "Leading minus indicates negative", "IF value starts with '-' THEN negative", "raw_value"),
        ("sign_expense_context", "Expense Sign Context", "Costs/expenses subtract from income", "IF row is expense AND context is income THEN treat negative", "row_header, context"),
        ("basic_vs_diluted", "Basic vs Diluted EPS", "Pick correct EPS variant", "IF 'diluted' in question THEN eps_diluted ELSE eps_basic if 'basic' ELSE diluted default", "question, eps_basic, eps_diluted"),
        ("gross_vs_net", "Gross vs Net", "Disambiguate gross/net figures", "IF 'gross' THEN gross_line ELSE IF 'net' THEN net_line", "question, gross_value, net_value"),
        ("gaap_vs_nongaap", "GAAP vs Non-GAAP", "Prefer GAAP unless adjusted requested", "IF 'adjusted'/'non-GAAP' THEN non_gaap ELSE gaap", "question, gaap_value, nongaap_value"),
        ("restated_vs_original", "Restated vs Original", "Use restated figures when present", "IF restated column exists THEN prefer restated", "table_cells"),
        ("total_vs_lineitem", "Total vs Line Item", "Pick total row when 'total' requested", "IF 'total' in question THEN total row ELSE specific line", "question, table_cells"),
        ("average_balance", "Average Balance", "Use average of begin/end for turnover ratios", "IF turnover ratio THEN (begin + end)/2", "begin_balance, end_balance"),
        ("ending_balance_default", "Ending Balance Default", "Use period-end for point-in-time metrics", "IF balance-sheet item THEN use ending balance", "balances"),
        ("currency_native", "Native Currency", "Identify reporting currency", "IF currency stated THEN tag value with currency", "table_header"),
        ("currency_usd_convert", "USD Conversion", "Convert to USD if FX rate available", "IF non-USD AND fx_rate THEN value * fx_rate", "value, currency, fx_rate"),
        ("period_length_normalize", "Period Length Normalize", "Annualize partial periods if asked", "IF partial period AND annual asked THEN scale by 12/months", "value, months_covered"),
        ("multi_year_collect", "Multi-Year Collection", "Gather same metric across several years", "IF 'X-year' in question THEN collect N consecutive periods", "question, table_cells"),
        ("row_header_fuzzy", "Fuzzy Row Match", "Match row by synonym set", "IF exact match fails THEN match against synonym list", "target_metric, row_headers"),
        ("col_header_period", "Column Period Match", "Identify which column is which period", "Map columns to periods via header parse", "column_headers"),
        ("footnote_adjustment", "Footnote Adjustment", "Apply footnote-referenced adjustments", "IF value has footnote ref THEN check footnote for adjustment", "value, footnotes"),
        ("subtotal_vs_grand", "Subtotal vs Grand Total", "Distinguish subtotals from grand totals", "Prefer grand total for 'total X'", "table_cells"),
        ("negative_revenue_guard", "Negative Revenue Guard", "Revenue should not be negative", "IF revenue < 0 THEN flag extraction error", "revenue"),
        ("zero_guard", "Zero Value Guard", "Distinguish true zero from missing", "IF cell empty THEN missing NOT zero", "raw_value"),
        ("dash_as_missing", "Dash as Missing", "Treat '-' or 'n/a' as missing not zero", "IF value in {-, n/a, NM} THEN missing", "raw_value"),
        ("comma_thousands_parse", "Comma Parsing", "Strip thousands separators correctly", "Remove commas before float parse", "raw_value"),
        ("percent_strip", "Percent Strip", "Parse percentage values", "IF '%' THEN strip and treat as percent", "raw_value"),
        ("unit_in_question", "Unit From Question", "Honor unit requested in answer", "IF question asks 'in billions' THEN convert answer", "answer_value, requested_unit"),
        ("rounding_match_source", "Source Rounding Match", "Round answer to source precision", "Match decimal places to source", "value, source_precision"),
        ("date_range_span", "Date Range Span", "Resolve 'between X and Y' ranges", "Collect periods within [X, Y]", "question, periods"),
        ("trailing_vs_calendar", "Trailing vs Calendar", "TTM vs calendar-year disambiguation", "IF 'trailing'/'TTM' THEN sum last 4Q ELSE calendar", "question, quarters"),
        ("segment_name_variant", "Segment Name Variants", "Match segment aliases (AWS, Cloud, etc.)", "Map question term to canonical segment", "question, segment_variants"),
        ("balance_vs_flow", "Balance vs Flow", "Distinguish stock (balance) from flow (period)", "IF balance-sheet metric THEN point-in-time ELSE period sum", "metric_type"),
        ("most_specific_match", "Most-Specific Match", "Prefer most specific row over general", "Rank candidate rows by specificity", "candidate_rows, target"),
        ("adjacent_year_pair", "Adjacent Year Pair", "Auto-fetch prior year for YoY", "IF YoY needed THEN fetch year and year-1", "metric, year, table_cells"),
        ("consolidated_elimination", "Elimination Awareness", "Account for inter-segment eliminations", "Segment sum may exceed total due to eliminations", "segment_values, total"),
        ("reported_vs_organic", "Reported vs Organic", "Separate organic from reported when asked", "IF 'organic' THEN strip M&A + FX contributions", "question, reported, ma, fx"),
        ("line_item_aggregation", "Line Item Aggregation", "Sum sub-items when total absent", "IF total missing THEN sum constituent rows", "sub_items"),
    ],
}

# ════════════════════════════════════════════════════════════════════
# LAYER 2 — DECISION RULES (qualitative yes/no/judgment)  ~50 rules
# ════════════════════════════════════════════════════════════════════
LAYERS["L02_decision"] = {
    "title": "Decision Rules — Qualitative Judgments & Thresholds",
    "module": "decision_rules.py",
    "node": "N20 rule engine",
    "rules": [
        ("liquidity_current_ratio", "Liquidity by Current Ratio", "Classify liquidity health", ">2.0 very healthy; 1.5-2.0 healthy; 1.0-1.5 adequate; <1.0 concern", "current_ratio"),
        ("liquidity_quick_ratio", "Liquidity by Quick Ratio", "Acid-test based liquidity", ">1.0 strong; 0.7-1.0 acceptable; <0.7 tight", "quick_ratio"),
        ("liquidity_cash_ratio", "Cash Liquidity", "Cash-only liquidity check", ">0.5 strong; 0.2-0.5 moderate; <0.2 thin", "cash_ratio"),
        ("liquidity_composite", "Composite Liquidity", "Combine current+quick+cash", "Weighted classification across 3 ratios", "current_ratio, quick_ratio, cash_ratio"),
        ("capital_intensity_class", "Capital Intensity Class", "Classify capital intensity", ">15% highly; 5-15% moderately; <5% not capital-intensive", "capex_to_revenue"),
        ("leverage_debt_ebitda", "Leverage by Debt/EBITDA", "Classify leverage level", "<1 conservative; 1-3 moderate; 3-4 elevated; >4 high", "debt_to_ebitda"),
        ("leverage_debt_equity", "Leverage by D/E", "Classify capital structure risk", "<0.5 low; 0.5-1.5 moderate; >1.5 high", "debt_to_equity"),
        ("solvency_interest_coverage", "Interest Coverage Health", "Debt servicing capacity", ">5 strong; 2-5 adequate; 1.5-2 weak; <1.5 risk", "interest_coverage"),
        ("solvency_dscr", "DSCR Health", "Debt service coverage classification", ">1.5 healthy; 1.0-1.5 tight; <1.0 default risk", "dscr"),
        ("profitability_net_margin", "Net Margin Quality", "Classify profitability", ">20% excellent; 10-20% good; 0-10% modest; <0 loss", "net_margin"),
        ("profitability_roe", "ROE Quality", "Return on equity classification", ">20% excellent; 10-20% good; <10% weak", "roe"),
        ("profitability_roic_wacc", "ROIC vs WACC", "Value creation test", "IF ROIC > WACC THEN creating value ELSE destroying", "roic, wacc"),
        ("margin_direction", "Margin Direction", "Did margin improve or worsen?", "IF current > prior THEN improved ELSE worsened (by pp)", "margin_current, margin_prior"),
        ("growth_direction", "Growth Direction", "Growing or declining?", "IF current > prior THEN growing ELSE declining", "current, prior"),
        ("growth_acceleration", "Growth Acceleration", "Is growth accelerating?", "IF growth_rate_now > growth_rate_prior THEN accelerating", "growth_now, growth_prior"),
        ("trend_three_period", "Three-Period Trend", "Classify multi-period trend", "Compare 3 consecutive: rising/falling/stable/volatile", "values"),
        ("dividend_sustainability", "Dividend Sustainability", "Is dividend covered?", "IF payout < 60% THEN sustainable; 60-90% watch; >90% at-risk", "payout_ratio"),
        ("dividend_stability", "Dividend Stability", "Stable dividend trend?", "IF dividends non-decreasing over N years THEN stable", "dividend_series"),
        ("efficiency_ccc", "Cash Conversion Cycle Health", "CCC classification", "<0 excellent; 0-30 strong; 30-60 normal; >60 slow", "cash_conversion_cycle"),
        ("efficiency_inventory_turn", "Inventory Turnover Health", "Inventory efficiency", "Industry-relative: higher = better", "inventory_turnover, industry_avg"),
        ("peer_comparison_better", "Peer Comparison", "Better or worse than peer?", "Compare metric vs peer with direction awareness", "company_value, peer_value, higher_is_better"),
        ("peer_rank", "Peer Ranking", "Rank among peer set", "Sort and return position", "company_value, peer_values"),
        ("yes_no_threshold", "Generic Yes/No Threshold", "Boolean from threshold", "IF value [op] threshold THEN yes ELSE no", "value, threshold, operator"),
        ("cannot_determine", "Cannot Determine", "Insufficient data abstention", "IF required inputs missing THEN 'cannot determine'", "available_inputs, required_inputs"),
        ("materiality_check", "Materiality Check", "Is change material?", "IF abs(change) > 5% of base THEN material", "change, base"),
        ("concentration_risk", "Concentration Risk", "Customer/geographic concentration", "IF top share > 10% THEN concentration risk flag", "top_share"),
        ("altman_zone", "Altman Z Zone", "Bankruptcy risk zone", ">2.99 safe; 1.81-2.99 grey; <1.81 distress", "altman_z_score"),
        ("piotroski_strength", "Piotroski Strength", "Financial strength tier", ">=8 strong; 4-7 moderate; <=3 weak", "piotroski_f_score"),
        ("revenue_quality", "Revenue Quality", "Recurring vs one-time", "IF recurring share > 70% THEN high quality", "recurring_share"),
        ("earnings_quality_flag", "Earnings Quality Flag", "Accrual-based quality", "IF cash_conversion < 0.8 THEN low quality flag", "cash_conversion"),
        ("working_capital_health", "Working Capital Health", "WC adequacy", "IF WC > 0 AND current_ratio > 1.2 THEN healthy", "working_capital, current_ratio"),
        ("debt_maturity_risk", "Debt Maturity Risk", "Near-term refinancing risk", "IF ST_debt / total_debt > 40% THEN refinancing risk", "short_term_debt, total_debt"),
        ("margin_vs_peer", "Margin vs Peer", "Margin competitiveness", "Compare margin to peer median", "margin, peer_median"),
        ("size_classification", "Size Classification", "Market cap tier", ">200B mega; 10-200B large; 2-10B mid; <2B small", "market_cap"),
        ("valuation_pe_signal", "P/E Signal", "Relative valuation flag", "Compare P/E to sector median", "pe_ratio, sector_pe"),
        ("growth_vs_value", "Growth vs Value", "Style classification", "High P/E + high growth = growth; low P/E = value", "pe_ratio, growth_rate"),
        ("fcf_positive", "FCF Positivity", "Is FCF positive and growing?", "IF FCF > 0 AND growing THEN healthy cash generation", "fcf_current, fcf_prior"),
        ("buyback_vs_dividend", "Capital Return Mix", "Buyback vs dividend preference", "Compare buyback yield to dividend yield", "buyback_yield, dividend_yield"),
        ("tax_rate_normal", "Tax Rate Normality", "Is effective tax rate normal?", "IF 15-30% THEN normal; outliers flagged", "effective_tax_rate"),
        ("operating_leverage_signal", "Operating Leverage Signal", "High fixed-cost sensitivity?", "IF DOL > 2 THEN high operating leverage", "degree_operating_leverage"),
        ("seasonality_flag", "Seasonality Flag", "Detect seasonal pattern", "IF quarterly variance high THEN seasonal", "quarterly_values"),
        ("one_time_item_flag", "One-Time Item Flag", "Detect non-recurring items", "IF item flagged unusual THEN exclude from run-rate", "line_items"),
        ("guidance_beat_miss", "Guidance Beat/Miss", "Actual vs guidance", "IF actual > guidance THEN beat ELSE miss", "actual, guidance"),
        ("covenant_compliance", "Covenant Compliance", "Debt covenant check", "IF ratio within covenant THEN compliant ELSE breach", "actual_ratio, covenant_limit, direction"),
        ("margin_expansion_driver", "Margin Driver Classification", "What type of margin change", "Volume / price / mix / cost classification", "revenue_change, cost_change, volume_change"),
        ("trend_reversal", "Trend Reversal Detection", "Did trend reverse?", "IF direction changed vs prior trend THEN reversal", "recent_values"),
        ("relative_strength", "Relative Strength", "Outperform/underperform peer", "Compare return to peer/benchmark", "company_return, benchmark_return"),
        ("efficiency_improving", "Efficiency Improving", "Are efficiency ratios improving?", "Compare turnover/CCC across periods", "current_metrics, prior_metrics"),
        ("balance_sheet_strength", "Balance Sheet Strength", "Overall BS health composite", "Combine leverage + liquidity + coverage", "leverage, liquidity, coverage"),
        ("going_concern_signal", "Going Concern Signal", "Distress warning composite", "Combine Altman + liquidity + losses", "altman_z, current_ratio, net_income"),
    ],
}

# ════════════════════════════════════════════════════════════════════
# LAYER 3 — COMPOSITE RESOLVER (JEE multi-hop decomposition)  ~30 rules
# ════════════════════════════════════════════════════════════════════
LAYERS["L03_composite"] = {
    "title": "Composite Resolver — Multi-Hop Decomposition (JEE Side-Word Method)",
    "module": "composite_resolver.py",
    "node": "N20 core",
    "rules": [
        ("sideword_excluding", "Side-Word: Excluding", "Detect exclusion clause", "IF 'excluding'/'net of'/'without' THEN subtract that component", "question"),
        ("sideword_assuming", "Side-Word: Assuming", "Detect hypothetical condition", "IF 'assuming'/'if' THEN apply stated assumption", "question"),
        ("sideword_rate_multiplier", "Side-Word: Rate Multiplier", "Detect '2x the rate' style", "IF 'Nx the rate' THEN multiply base rate by N", "question"),
        ("sideword_same_as", "Side-Word: Same As", "Detect formula reuse", "IF 'same rate/pace as' THEN reuse prior computed rate", "question"),
        ("sideword_between", "Side-Word: Between", "Detect range/window", "IF 'between X and Y' THEN define period window", "question"),
        ("sideword_per", "Side-Word: Per", "Detect per-unit normalization", "IF 'per share/employee/store' THEN divide by count", "question"),
        ("sideword_compared_to", "Side-Word: Compared To", "Detect comparison target", "IF 'compared to/vs' THEN set comparison operand", "question"),
        ("sideword_change_in", "Side-Word: Change In", "Detect delta request", "IF 'change in/growth in' THEN compute difference", "question"),
        ("sideword_average_of", "Side-Word: Average Of", "Detect aggregation", "IF 'average/mean of' THEN collect and average", "question"),
        ("sideword_negation", "Side-Word: Negation", "Detect negation flip", "IF 'not'/'excluding' THEN invert logic", "question"),
        ("decompose_compound", "Decompose Compound Question", "Split into atomic sub-questions", "Parse conjunctions into ordered sub-tasks", "question"),
        ("build_dependency_graph", "Build Dependency Graph", "Map which sub-formula needs which", "Construct DAG of formula inputs/outputs", "sub_formulas"),
        ("topological_sort", "Topological Solve Order", "Order sub-formulas by dependency", "Sort DAG so inputs computed before use", "dependency_graph"),
        ("single_value_anchor", "Single-Value Anchor", "Find the one given hidden value", "Identify the seed value the chain depends on", "question, extracted_values"),
        ("chain_extract_compute", "Extract-Compute Chain", "Sequence extract then compute", "Pipeline: extract inputs -> apply formula -> output", "sub_tasks"),
        ("sub_formula_match", "Sub-Formula Matching", "Match each side-word to a formula", "Map detected hints to maths_lib formula IDs", "side_words, formula_registry"),
        ("intermediate_carry", "Intermediate Result Carry", "Pass intermediate into next step", "Output of step N becomes input of step N+1", "step_results"),
        ("multi_year_chain", "Multi-Year Chain", "Chain across multiple periods", "Collect each year, then aggregate/compare", "periods, metric"),
        ("ratio_of_ratios", "Ratio of Ratios", "Handle nested ratio questions", "Compute inner ratios then outer", "components"),
        ("conditional_branch", "Conditional Branch", "Branch on a condition", "IF condition THEN path A ELSE path B", "condition, paths"),
        ("unit_propagation", "Unit Propagation", "Track units through chain", "Carry and reconcile units across steps", "step_units"),
        ("assumption_injection", "Assumption Injection", "Insert stated assumptions as inputs", "Add 'assuming X' values to input set", "assumptions, inputs"),
        ("two_stage_growth", "Two-Stage Growth Chain", "Apply different rates per stage", "Stage1 rate for years 1-n, stage2 after", "stage1_rate, stage2_rate, periods"),
        ("forecast_chain", "Forecast Chain", "Project forward then compute", "Grow base by rate then apply formula", "base, rate, periods"),
        ("backsolve", "Back-Solve", "Solve for unknown input", "Given output, invert formula for missing input", "output, known_inputs, formula"),
        ("scenario_branch", "Scenario Branch", "Compute under multiple scenarios", "Run chain under bull/base/bear inputs", "scenarios"),
        ("aggregate_then_ratio", "Aggregate Then Ratio", "Sum components before ratio", "Sum parts, then compute ratio on totals", "components"),
        ("difference_then_pct", "Difference Then Percent", "Absolute then relative", "Compute delta, then express as percent", "current, prior"),
        ("weighted_combine", "Weighted Combine", "Combine sub-results by weight", "Sum(weight_i * result_i)", "results, weights"),
        ("self_consistency_3path", "3-Path Self-Consistency", "Solve via 3 routes, compare", "Compute by 3 decompositions; agree=confident", "computation_paths"),
    ],
}

# ════════════════════════════════════════════════════════════════════
# LAYER 4 — RECONCILIATION (unit & temporal)  ~25 rules
# ════════════════════════════════════════════════════════════════════
LAYERS["L04_reconciliation"] = {
    "title": "Reconciliation — Unit & Temporal Alignment",
    "module": "reconciliation.py",
    "node": "N10 pre-prompt",
    "rules": [
        ("align_period_annual", "Align to Annual", "Convert quarterly to annual before compare", "IF comparing annual THEN sum/annualize quarters", "values, period_type"),
        ("align_period_quarter", "Align to Quarter", "Convert annual to quarterly basis", "IF quarterly basis THEN divide annual by 4 (flow)", "annual_value"),
        ("ttm_construct", "TTM Construction", "Build trailing twelve months", "Sum last 4 consecutive quarters", "quarters"),
        ("unit_to_common", "Common Unit Conversion", "Normalize mixed units", "Convert all to smallest common unit", "values, units"),
        ("currency_normalize", "Currency Normalization", "Convert to single currency", "Apply FX rates to common currency", "values, currencies, fx_rates"),
        ("fiscal_calendar_align", "Fiscal-Calendar Align", "Map fiscal to calendar periods", "Shift fiscal periods to calendar basis", "fiscal_periods, fiscal_year_end"),
        ("flow_vs_stock_align", "Flow vs Stock Align", "Match flow to period, stock to point", "Flow = period sum; Stock = point-in-time", "metric_type"),
        ("inflation_adjust", "Inflation Adjustment", "Real vs nominal alignment", "Deflate nominal by CPI for real comparison", "nominal, cpi_ratio"),
        ("split_adjust", "Split Adjustment", "Adjust per-share for stock splits", "Multiply historical per-share by split factor", "per_share, split_factor"),
        ("share_count_align", "Share Count Alignment", "Use consistent share basis", "Basic vs diluted consistency across periods", "share_counts"),
        ("period_length_scale", "Period Length Scaling", "Scale partial periods", "Annualize via 12/months_covered", "value, months"),
        ("avg_balance_compute", "Average Balance Compute", "Begin/end average for ratios", "(begin + end)/2 for flow-over-stock ratios", "begin, end"),
        ("restate_align", "Restatement Alignment", "Use consistent restated basis", "Prefer restated across all periods", "original, restated"),
        ("segment_total_reconcile", "Segment-Total Reconcile", "Reconcile segments to total", "Account for eliminations/corporate", "segment_values, total, eliminations"),
        ("rounding_reconcile", "Rounding Reconciliation", "Handle rounding mismatches", "Allow tolerance for source rounding", "values, tolerance"),
        ("yoy_period_match", "YoY Period Match", "Match comparable periods", "Compare Q2 to Q2, FY to FY", "current_period, prior_period"),
        ("partial_year_flag", "Partial Year Flag", "Flag stub/partial periods", "IF period < full THEN flag for annualization", "period_months"),
        ("days_basis_align", "Day-Count Basis", "Use consistent day count", "360 vs 365 day convention", "day_count_basis"),
        ("multi_currency_segment", "Multi-Currency Segment", "Handle segments in different currencies", "Convert each segment then aggregate", "segment_values, segment_currencies"),
        ("constant_currency_strip", "Constant Currency Strip", "Remove FX effect", "Restate prior at current FX", "value, fx_current, fx_prior"),
        ("seasonality_adjust", "Seasonality Adjustment", "Deseasonalize for trend", "Divide by seasonal index", "value, seasonal_index"),
        ("scale_answer_to_request", "Scale Answer to Request", "Output in requested unit", "Convert final answer to asked unit", "answer, requested_unit"),
        ("precision_align", "Precision Alignment", "Match decimal precision", "Round to source/requested precision", "value, precision"),
        ("cumulative_to_period", "Cumulative to Period", "Convert YTD to single period", "Subtract prior YTD from current YTD", "ytd_current, ytd_prior"),
        ("period_to_cumulative", "Period to Cumulative", "Sum periods to YTD", "Cumulative sum of periods", "period_values"),
    ],
}

# ════════════════════════════════════════════════════════════════════
# LAYER 5 — NARRATIVE REASONING (text questions)  ~20 rules
# ════════════════════════════════════════════════════════════════════
LAYERS["L05_narrative"] = {
    "title": "Narrative Reasoning — Text & Qualitative Questions",
    "module": "narrative_reasoner.py",
    "node": "N07 BM25 + N11 LLM",
    "rules": [
        ("route_mdna", "Route to MD&A", "Send driver questions to MD&A section", "IF 'what drove/why' THEN retrieve MD&A", "question"),
        ("route_risk_factors", "Route to Risk Factors", "Send risk questions to Item 1A", "IF 'risk/risks' THEN retrieve Item 1A", "question"),
        ("route_business", "Route to Business", "Send strategy to Item 1", "IF 'strategy/business' THEN retrieve Item 1", "question"),
        ("route_footnotes", "Route to Footnotes", "Send accounting-policy Qs to notes", "IF 'policy/method' THEN retrieve notes", "question"),
        ("route_legal", "Route to Legal", "Send litigation Qs to legal section", "IF 'litigation/legal' THEN retrieve legal proceedings", "question"),
        ("extract_driver_list", "Extract Driver List", "Pull cause list from narrative", "Extract bulleted/listed drivers", "narrative_text"),
        ("extract_risk_list", "Extract Risk List", "Pull top risks from text", "Extract enumerated risk factors", "risk_text"),
        ("classify_qualitative", "Classify Qualitative", "Map text to yes/no/category", "Classify narrative answer type", "question, text"),
        ("summarize_section", "Summarize Section", "Condense long section", "2-3 sentence summary of section", "section_text"),
        ("sentiment_classify", "Sentiment Classify", "Positive/negative/neutral tone", "Classify management tone", "narrative_text"),
        ("compare_narrative", "Narrative Comparison", "Compare statements across periods", "Diff MD&A across two filings", "text_current, text_prior"),
        ("evidence_citation", "Evidence Citation", "Attach source citation", "Tag answer with section + page", "answer, source"),
        ("definition_lookup", "Definition Lookup", "Resolve term definitions", "Find defined-term in document", "term, document"),
        ("yes_no_from_text", "Yes/No from Text", "Boolean from narrative", "Determine yes/no from textual evidence", "question, text"),
        ("list_extraction", "List Extraction", "Extract enumerated items", "Pull items from list structures", "text"),
        ("causal_extraction", "Causal Extraction", "Identify cause-effect statements", "Extract 'X due to Y' relationships", "narrative_text"),
        ("temporal_event_order", "Event Ordering", "Order events chronologically", "Sort narrative events by date", "events"),
        ("management_guidance_extract", "Guidance Extraction", "Pull forward guidance statements", "Extract outlook/guidance text", "narrative_text"),
        ("contradiction_detect", "Contradiction Detection", "Flag conflicting statements", "Detect text contradicting numbers", "narrative, numbers"),
        ("hedge_language_flag", "Hedge Language Flag", "Detect uncertainty language", "Flag 'may/could/uncertain' qualifiers", "narrative_text"),
    ],
}

# ════════════════════════════════════════════════════════════════════
# LAYER 6 — VERIFICATION & ABSTENTION  ~25 rules
# ════════════════════════════════════════════════════════════════════
LAYERS["L06_verification"] = {
    "title": "Verification & Abstention — Sanity Checks & Confidence",
    "module": "verifier.py",
    "node": "N15 mediator extension",
    "rules": [
        ("sanity_margin_bound", "Margin Bound Check", "Margin must be <= 100%", "IF margin > 100 THEN invalid, re-extract", "margin"),
        ("sanity_ratio_positive", "Ratio Positivity", "Ratios that must be positive", "IF expected-positive ratio < 0 THEN flag", "ratio, expected_sign"),
        ("sanity_percent_range", "Percent Range Check", "Percent within plausible range", "IF percent outside [-100, 500] THEN flag", "percent"),
        ("sanity_magnitude_peer", "Magnitude vs Peer", "Value within peer magnitude", "IF value 100x off peer THEN unit error", "value, peer_value"),
        ("sanity_yoy_extreme", "Extreme YoY Check", "Flag implausible growth", "IF abs(yoy) > 200% THEN verify", "yoy_change"),
        ("sanity_balance_equation", "Balance Sheet Equation", "Assets = Liabilities + Equity", "IF assets != liab + equity THEN flag", "assets, liabilities, equity"),
        ("sanity_subtotal_sum", "Subtotal Sum Check", "Components sum to subtotal", "IF sum(parts) != subtotal THEN flag", "parts, subtotal"),
        ("sanity_sign_consistency", "Sign Consistency", "Expense negative, revenue positive", "Check expected signs by line type", "value, line_type"),
        ("path_agreement_3", "3-Path Agreement", "Three computations agree", "IF 3 paths within tolerance THEN confident", "path_results, tolerance"),
        ("path_disagree_abstain", "Disagreement Abstain", "Abstain on path conflict", "IF paths diverge THEN 'cannot determine'", "path_results"),
        ("missing_input_abstain", "Missing Input Abstain", "Abstain when data absent", "IF required input missing THEN abstain", "required, available"),
        ("confidence_score", "Confidence Scoring", "Compute answer confidence", "Combine path agreement + extraction quality", "agreement, extraction_quality"),
        ("citation_required", "Citation Required", "Answer must cite source", "IF no citation THEN lower confidence", "answer, citation"),
        ("unit_consistency_check", "Unit Consistency", "All inputs same unit", "IF mixed units in computation THEN flag", "input_units"),
        ("period_consistency_check", "Period Consistency", "All inputs same period", "IF mixed periods THEN flag", "input_periods"),
        ("recompute_verify", "Recompute Verification", "Recompute via alt formula", "Verify answer with independent formula", "answer, alt_result"),
        ("range_plausibility", "Range Plausibility", "Answer within domain range", "IF answer outside plausible domain THEN flag", "answer, domain"),
        ("zero_denominator_guard", "Zero Denominator Guard", "No division by zero", "IF denominator 0 THEN abstain not crash", "denominator"),
        ("nan_inf_guard", "NaN/Inf Guard", "Reject non-finite results", "IF result NaN/Inf THEN invalid", "result"),
        ("extraction_confidence", "Extraction Confidence", "Score extraction certainty", "Based on match strength + context", "match_quality"),
        ("answer_format_check", "Answer Format Check", "Answer matches expected type", "IF numeric Q but text answer THEN flag", "question_type, answer"),
        ("rounding_sanity", "Rounding Sanity", "Excessive precision flag", "Don't report more precision than inputs", "answer, input_precision"),
        ("contradiction_number_text", "Number-Text Contradiction", "Number vs narrative conflict", "IF narrative contradicts number THEN flag", "number, narrative"),
        ("benford_anomaly", "Benford Anomaly", "First-digit distribution check", "IF digit distribution abnormal THEN forensic flag", "values"),
        ("final_gate", "Final Answer Gate", "Pass all checks before output", "IF any critical check fails THEN abstain/low-confidence", "all_check_results"),
    ],
}


def all_rules():
    rows = []
    for lkey, lval in LAYERS.items():
        for r in lval["rules"]:
            rows.append((lkey, lval["title"], lval["module"], lval["node"], r))
    return rows


def count_summary():
    total = 0
    summary = []
    for lkey, lval in LAYERS.items():
        n = len(lval["rules"])
        total += n
        summary.append((lkey, lval["title"], lval["module"], lval["node"], n))
    return summary, total


if __name__ == "__main__":
    summary, total = count_summary()
    print(f"{'Layer':<22} {'Module':<28} Rules")
    print("-" * 70)
    for lkey, title, module, node, n in summary:
        print(f"{lkey:<22} {module:<28} {n}")
    print("-" * 70)
    print(f"{'TOTAL':<22} {'':<28} {total}")

    ids = [r[0] for *_, r in all_rules()]
    dupes = sorted(set([x for x in ids if ids.count(x) > 1]))
    print(f"\nUnique rule IDs: {len(set(ids))} / {len(ids)}")
    print("Duplicates:", dupes if dupes else "NONE")
