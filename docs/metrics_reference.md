# Doctrine Volatility Indicator — Metrics Reference

**Engine:** [`src/doctrine_volatility.py`](../src/doctrine_volatility.py)  
**Pipeline Spec:** [`docs/data_pipeline.md`](./data_pipeline.md)

The Doctrine Volatility Indicator measures **the legal fragility and probability of judicial reconsideration of a common-law doctrine** on a `0–100` raw scale (mapped to **Levels 1–5**, where `1 = Critical Volatility` and `5 = Settled / Stable`).

Every metric is computed strictly from **on-doctrine Singapore citations** published before `cutoff_date` (`decision_date < cutoff_date`), paired with an orthogonal **Attribution Confidence** block so multi-holding landmark judgments do not pollute the doctrine's score.

---

## 1. Score Tiers & Thresholds Overview

| Tier | Max Points | Metrics Included |
|---|---:|---|
| **Tier 1 (Highest Weight)** | **50.0** | `explicit_doubt` (25.0) + `uk_divergence_shock` (25.0) |
| **Tier 2 (High-Medium Weight)** | **30.0** | `soft_hesitation` (18.0) + `distinguish_confinement` (12.0) |
| **Tier 3 (Supporting Structural)** | **20.0** | `hierarchy_ceiling_risk` (12.0) + `apex_attention` (8.0, gated) |
| **Total Raw Score** | **100.0** | `min(100.0, Tier 1 + Tier 2 + Tier 3)` |

**Level Mapping:**
- **Level 1 (Critical Volatility):** `raw >= 55`
- **Level 2 (High Volatility):** `35 <= raw < 55`
- **Level 3 (Moderate / Watchlist):** `20 <= raw < 35`
- **Level 4 (Low Volatility):** `5 <= raw < 20`
- **Level 5 (Settled / Stable):** `raw < 5`

---

## 2. Detailed Metric Definitions

### Metric 1: `explicit_doubt` (Tier 1 — Max 25.0 pts)
* **Legal rationale:** The classic common-law signal — later Singapore judges explicitly questioning, criticizing, doubting, or calling to revisit/depart from an existing doctrine.
* **Formula:**
  $$\text{tier1\_explicit\_doubt\_pts} = \min\big(25.0,\; \text{explicit\_doubt\_count} \times 12.5\big)$$
* **Deterministic vs. NLP Boundary:**
  * *Deterministic:* Extracts candidate spans matching lexical triggers (`doubt*`, `reconsider*`, `revisit*`, `wrongly decided`, `unsatisfactory`, `depart* from`, `criticis*`) after stripping standard-of-proof idioms (`"beyond reasonable doubt"`, `"no doubt"`) and UKSC self-reconsideration phrases.
  * *NLP/LLM:* Confirms the judge is actually expressing doubt about the Singapore doctrine (not reciting counsel's submission or a foreign court's action).
* **Explainability payload:** `evidence_by_metric.explicit_doubt.citations` (`neutral_citation`, `para`, `decision_date`, `canonical_url`, `matched_terms`, `verbatim_context`).

---

### Metric 2: `uk_divergence_shock` (Tier 1 — Max 25.0 pts)
* **Legal rationale:** Empirically the strongest pre-judgment predictor in Singapore commercial law. When the UK Supreme Court reformulates or departs from a shared common-law rule (e.g., *Cavendish*, *AIB*, *Rock Advertising*, *Willers v Joyce*, *Prest*, *Philipp*, *SIB v HSBC*) and Singapore litigants/courts begin citing that UKSC decision, Singapore's own position becomes highly likely to be re-examined by the SGCA.
* **Formula:** Active only when `uk_shock_status == "unsettled"` and `uk_cited_in_sg_count > 0`:
  $$\text{tier1\_uk\_shock\_pts} = 15.0 + \min\big(10.0,\; \text{uk\_cited\_in\_sg\_count} \times 2.0\big)$$
  *(0.0 pts if `uk_shock_status` is `"resolved_by_sgca"`, `"incidental_only"`, or `"none"`.)*
* **Deterministic vs. NLP Boundary:**
  * *Deterministic:* `uk_cited_in_sg_count` counts unique on-doctrine SG judgments citing the `uk_anchor` before `cutoff_date`; `uk_sgca_citing_count` flags any SGCA citations to it.
  * *NLP/LLM (SGCA-Resolution Gate):* Reads `nlp_review_queue.sgca_uk_resolution_spans` and classifies whether SGCA has already squarely adopted/rejected the UKSC holding (`"resolved_by_sgca"`), cited it only on an unrelated maxim (`"incidental_only"`), or left the divergence live (`"unsettled"`).
* **Explainability payload:** `evidence_by_metric.uk_divergence_shock.citations` (newest SG citations to the UKSC anchor with pinpoints and verbatim snippets).

---

### Metric 3: `soft_hesitation` (Tier 2 — Max 18.0 pts)
* **Legal rationale:** Judges frequently signal doctrinal instability *without* explicit criticism — by noting a point is `"an open question"`, `"expressly left open"`, `"unnecessary to decide"`, subject to `"debate"` or `"tension"`, or resting on `"obiter"` remarks.
* **Formula:**
  $$\text{tier2\_soft\_hesitation\_pts} = \min\big(18.0,\; \text{soft\_hesitation\_count} \times 6.0\big)$$
* **Deterministic vs. NLP Boundary:**
  * *Deterministic:* Flags candidate spans matching hesitation phrases (`open question`, `left open`, `no concluded view`, `express no view`, `unnecessary to decide`, `remains uncertain/open`, `debate`, `tension`, `obiter`).
  * *NLP/LLM:* Verifies that the hesitation attaches to the target doctrine rather than an unrelated procedural point.
* **Explainability payload:** `evidence_by_metric.soft_hesitation.citations`.

---

### Metric 4: `distinguish_confinement` (Tier 2 — Max 12.0 pts)
* **Legal rationale:** Precedents rarely get overruled immediately; first they accumulate `"distinguishable"`, `"confined to its facts"`, or `"not followed"` citations as subsequent benches try to work around an uncomfortable rule.
* **Formula:** Combines raw count and share of on-doctrine citations (`distinguish_ratio = count / on_doctrine_span_count`):
  $$\text{tier2\_distinguish\_pts} = \min\big(12.0,\; \text{distinguish\_confinement\_count} \times 3.0 + \text{distinguish\_ratio} \times 20.0\big)$$
* **Deterministic vs. NLP Boundary:**
  * *Deterministic:* Flags `distinguish*`, `confined to`, `limited to its/the facts`, `not follow*`, `inapplicable` and computes `distinguish_ratio`.
  * *NLP/LLM:* Confirms negative/narrowing treatment of the doctrine (vs. distinguishing only an opposing party's factual analogy).
* **Explainability payload:** `evidence_by_metric.distinguish_confinement.citations`.

---

### Metric 5: `hierarchy_ceiling_risk` (Tier 3 — Max 12.0 pts)
* **Legal rationale:** A doctrine whose highest affirmative local authority sits at the **High Court (`SGHC` / `SGHC(A)` / `SGHCR`)** — or has **no SGCA anchor at all** — has zero apex stare decisis protection. Similarly, two conflicting local lines of authority (`has_local_split = true`) create structural pressure for SGCA reconciliation.
* **Formula:**
  $$\text{tier3\_hierarchy\_pts} = 12.0 \times \text{hierarchy\_ceiling\_risk}$$
  where `hierarchy_ceiling_risk` is:
  - **`1.0` (`12.0 pts`)**: Highest resolved SG anchor is below `SGCA` (`SGHC`, `SGHC(A)`, `SGHCR`, `SGDC`) or `sg_anchors` is empty.
  - **`0.5` (`6.0 pts`)**: Local anchor reaches `SGCA`/`SGCA(I)`, **and** `has_local_split = true`.
  - **`0.0` (`0.0 pts`)**: Local anchor reaches `SGCA`/`SGCA(I)` with no split.
* **Deterministic vs. NLP Boundary:** **100% deterministic** from `resolve_citation` metadata (`court_code`), except `has_local_split` which is an explicit boolean input.
* **Explainability payload:** `evidence_by_metric.hierarchy_ceiling` (`highest_local_court`, `has_local_split`, `resolved_sg_anchors`).

---

### Metric 6: `apex_attention` (Tier 3 — Max 8.0 pts, Gated)
* **Legal rationale:** Frequent SGCA citations — and especially **5-judge SGCA corams** (`len(coram) >= 5`) — signal that a doctrine is repeatedly surfacing at the apex appellate level. **Crucially, this metric is gated:** it adds points **only** when at least one stress signal (Tier 1, Tier 2, or `hierarchy_ceiling_risk > 0`) is already active, so rock-solid SGCA landmarks cited 50 times (like *Chan Yuen Lan* or *Bouvier*) score `0.0` instead of being penalized for popularity.
* **Formula:** If `Tier 1 + Tier 2 + tier3_hierarchy_pts > 0`:
  $$\text{tier3\_apex\_pts} = \min\big(8.0,\; \text{five\_judge\_coram\_count} \times 3.0 + \min(4.0,\; \text{sgca\_attention\_count} \times 0.5)\big)$$
  Else `0.0`.
* **Deterministic vs. NLP Boundary:** **100% deterministic** from on-doctrine citing spans' `court_code` and `coram` metadata.
* **Explainability payload:** `evidence_by_metric.apex_attention.citations` (sorted 5-judge corams first, then newest-first).

---

## 3. Orthogonal Quality Metric: `attribution_confidence`

Multi-issue judgments (like *Alwie Handoyo* `[2013] 4 SLR 308`, which covers corporate veil piercing at `[96]`, unjust enrichment at `[115]–[122]`, civil fraud burden at `[160]`, and misrepresentation inducement at `[187]`) can attract dozens of citations unrelated to the doctrine under study.

Instead of subtracting a blind penalty from the volatility score (which would double-count once off-doctrine spans are filtered out and wrongly make an unsettled doctrine look "more stable"), the pipeline handles this cleanly in two steps:

1. **Upstream Per-Metric Filtering:**  
   When `doctrine_keywords` and/or `anchor_para_ranges` are supplied (or when the host LLM classifies `nlp_review_queue.doctrine_relevance_spans`), every span tagged `"off_doctrine"` is **excluded upfront** from all 6 volatility metrics.
2. **Confidence Badge (`attribution_confidence`):**  
   Reports data purity orthogonally alongside the volatility level:
   - **`unverified`**: No keyword/pinpoint filter or LLM relevance pass was run (`all spans included`).
   - **`high`**: `on_doctrine_span_count >= 5` and `off_doctrine_ratio < 0.5`.
   - **`medium`**: `on_doctrine_span_count >= 3` (even if many off-doctrine spans had to be filtered out).
   - **`low`**: `on_doctrine_span_count < 3` (sparse on-doctrine evidence; verify manually before relying).
   - Includes `filtered_off_doctrine_citations` so the user can audit exactly which unrelated citations were excluded.
