# Doctrine Volatility Indicator — Stateless Data Pipeline

**Implementation:** [`src/doctrine_volatility.py`](../src/doctrine_volatility.py)  
**Transport:** [`src/opencourt_client.py`](../src/opencourt_client.py)  
**Metrics Reference:** [`docs/metrics_reference.md`](./metrics_reference.md)  
**Schema Version:** `2.3-stateless`

---

## 1. End-to-End Architecture

The pipeline is **100% stateless** (no mutable module globals, no local cache or disk writes) and splits computation strictly between a **deterministic citation-graph core** and a **minimal, isolated LLM/NLP boundary** (which handles only judicial tone and the SGCA-resolution gate).

```mermaid
flowchart TD
    Q["Query<br/>(sg_anchors, uk_anchors, cutoff_date,<br/>doctrine_keywords, anchor_para_ranges)"] --> R["1. Anchor Resolution<br/>resolve_citation() -> court_code, decision_date"]
    R --> G["2. Citation Graph Extraction<br/>get_case_citations(direction='in')<br/>Filter: SG courts & decision_date &lt; cutoff_date"]
    G --> D["3. Deterministic Feature & Relevance Layer<br/>- Tag spans: on_doctrine / off_doctrine / unverified<br/>- Filter off-doctrine spans out of stress counts<br/>- highest_local_court & hierarchy_ceiling_risk<br/>- uk_cited_in_sg_count, sgca_attention_count, 5J coram<br/>- Verbatim evidence store + off-doctrine ratio<br/>- Compact nlp_review_queue"]
    D --> N{"4. Isolated NLP / LLM Gate"}
    N -- "Host LLM / caller supplies NLPAssessment" --> L["LLM-Verified NLPAssessment<br/>- explicit_doubt_count<br/>- soft_hesitation_count<br/>- distinguish_confinement_count<br/>- uk_shock_status (unsettled / resolved_by_sgca / incidental_only)<br/>- off_doctrine_ratio (same-doctrine check)"]
    N -- "No LLM passed (zero-token fallback)" --> F["Deterministic Regex/Pinpoint Fallback<br/>Cleaned patterns + keyword/para relevance"]
    L --> S["5. Stateless 3-Tier Scorer & Attribution Confidence<br/>raw = Tier1 + Tier2 + Tier3 (on-doctrine spans only)<br/>-> Volatility Level 1–5 + Confidence (High/Med/Low/Unverified)"]
    F --> S
    S --> O["6. Explainable JSON Output<br/>- score & volatility_level (1=Most Volatile .. 5=Stable)<br/>- attribution_confidence (data purity + filtered spans)<br/>- summary_reasons<br/>- evidence_by_metric (verbatim snippets + URLs)<br/>- nlp_review_queue (for optional host-LLM refinement)"]
```

---

## 2. Deterministic vs. LLM/NLP Responsibility Matrix

| Component / Metric | Mode | OpenCourt Tool | Deterministic vs. LLM Boundary | Verbatim Explainability Output |
|---|---|---|---|---|
| **Anchor resolution** (`court_code`, `decision_date`) | **100% Deterministic** | `resolve_citation` | Exact metadata lookup (+ neutral-citation fallback parser) | `anchors.sg`, `anchors.uk` |
| **Inbound SG graph & temporal freeze** | **100% Deterministic** | `get_case_citations` (`direction="in"`) | Filter `sg:` / `SG*` and `decision_date < cutoff_date`; dedup by `(doc_id, para, raw)` | `deterministic_metrics.max_citation_date`, `total_sg_citation_spans` |
| **`hierarchy_ceiling_risk`** | **100% Deterministic** | `resolve_citation` | `0.0` if SGCA/SGCA(I) without split; `0.5` if `has_local_split=true`; `1.0` if SGHC/SGHCR/SGDC/none | `evidence_by_metric.hierarchy_ceiling` |
| **`uk_cited_in_sg_count` & `uk_sgca_citing_count`** | **100% Deterministic** | `get_case_citations` (`jurisdiction="UK"`) | Count unique SG / SGCA judgments citing any `uk_anchor` before `cutoff_date` | `evidence_by_metric.uk_divergence_shock` (`neutral_citation`, `para`, `canonical_url`, `verbatim_context`) |
| **`sgca_attention_count` & `five_judge_coram_count`** | **100% Deterministic** | `get_case_citations` | Count citing `SGCA`/`SGCA(I)` docs and `len(coram) >= 5` | `evidence_by_metric.apex_attention` (`is_five_judge_coram`, `coram`, `verbatim_context`) |
| **Candidate NLP queue extraction** | **100% Deterministic** | In-memory filter | Selects only SGCA-to-UKSC spans, lexical-trigger spans, and `doctrine_relevance_spans` | `nlp_review_queue` |
| **Doctrine-relevance filtering & Attribution Confidence** | **Hybrid** *(Deterministic keywords/pinpoints + LLM NLP)* | Host LLM (or `_classify_span_relevance`) | Excludes off-doctrine citations (e.g., citing *Alwie Handoyo* `[160]` for civil fraud instead of `[96]` veil piercing) upstream from all 6 volatility metrics, and reports `attribution_confidence` separately without double-counting | `attribution_confidence` (`confidence_level`, `note`, `filtered_off_doctrine_citations`) |
| **Tone classification** (`explicit_doubt_count`, `soft_hesitation_count`, `distinguish_confinement_count`) | **LLM / NLP** *(with regex fallback)* | Host LLM (or `fallback_nlp_assessment`) | Judges whether an on-doctrine snippet genuinely expresses judicial doubt, open-question hesitation, or distinguishing/confinement | `evidence_by_metric.explicit_doubt`, `soft_hesitation`, `distinguish_confinement` |
| **SGCA-resolution gate** (`uk_shock_status`) | **LLM / NLP** *(with deterministic fallback)* | Host LLM | Classifies SGCA citations to `uk_anchor` as `"unsettled"`, `"resolved_by_sgca"`, or `"incidental_only"` | `nlp_assessment.uk_shock_status` |
| **Composite 3-tier score & Level 1–5** | **100% Deterministic** | Pure function (`score_volatility`) | Fixed 3-tier weighting (`50 / 30 / 20`) over on-doctrine spans, clamped `[0, 100]` → `Level 1..5` | `score.breakdown` + `explainability.summary_reasons` |

---

## 3. Stateless Execution Contract (`assess_doctrine_volatility`)

### Two-Pass Host-LLM Refinement Pattern
1. A caller or host agent calls `assess_doctrine_volatility(...)` in one stateless pass over `resolve_citation` and `get_case_citations`:
   - Computes deterministic metrics (`nlp_mode = "deterministic_fallback"`),
   - Builds `explainability.evidence_by_metric` with verbatim case snippets, pinpoints, and eLitigation/UKSC URLs, **and**
   - Emits a compact `nlp_review_queue` (typically 0–5 short snippets).
2. If `nlp_review_queue` is non-empty (e.g., an SGCA judgment cited the UKSC anchor, or a regex flagged `"doubt"` / `"reconsider"`), the caller's LLM can review those snippets in-context and pass an `NLPAssessment` override (`nlp_mode = "llm_verified"`) to recompute the final score.

### Input Parameters Schema
```json
{
  "type": "object",
  "properties": {
    "sg_anchors": {
      "type": "array",
      "items": { "type": "string" },
      "description": "Leading Singapore citations for the doctrine, e.g. ['[2013] SGHC 262']"
    },
    "uk_anchors": {
      "type": "array",
      "items": { "type": "string" },
      "description": "Recent UKSC/UKHL departure citations, e.g. ['[2022] UKSC 34']"
    },
    "cutoff_date": {
      "type": "string",
      "description": "Optional YYYY-MM-DD upper bound (exclusive) for point-in-time analysis; defaults to today."
    },
    "has_local_split": {
      "type": "boolean",
      "default": false,
      "description": "True if two local SG lines of authority conflict."
    },
    "doctrine_keywords": {
      "type": "array",
      "items": { "type": "string" },
      "description": "Keywords identifying the target doctrine to filter out unrelated holdings (e.g. ['veil', 'alter ego', 'evasion'])."
    },
    "anchor_para_ranges": {
      "type": "object",
      "description": "Optional pinpoint paragraph ranges per anchor citation, e.g. {'[2013] 4 SLR 308': [90, 105]}."
    },
    "nlp_assessment": {
      "type": "object",
      "description": "Optional host-LLM classification overriding deterministic regex fallback.",
      "properties": {
        "explicit_doubt_count": { "type": "integer" },
        "soft_hesitation_count": { "type": "integer" },
        "distinguish_confinement_count": { "type": "integer" },
        "uk_shock_status": {
          "type": "string",
          "enum": ["unsettled", "resolved_by_sgca", "incidental_only", "none"]
        },
        "off_doctrine_ratio": {
          "type": "number",
          "description": "Optional LLM-computed share (0.0-1.0) of citing spans that cite the anchor(s) for a different doctrine."
        }
      }
    }
  }
}
```

### Example Output Shape (Abbreviated)
```json
{
  "schema_version": "2.3-stateless",
  "deterministic_metrics": {
    "total_sg_citation_spans": 12,
    "highest_local_court": "SGHC",
    "hierarchy_ceiling_risk": 1.0,
    "sgca_attention_count": 6,
    "five_judge_coram_count": 2
  },
  "score": {
    "raw_score": 26.0,
    "volatility_level": 3,
    "volatility_label": "Level 3 (Moderate / Watchlist)",
    "breakdown": {
      "tier1_explicit_doubt_pts": 0.0,
      "tier1_uk_shock_pts": 0.0,
      "tier2_soft_hesitation_pts": 6.0,
      "tier2_distinguish_pts": 0.0,
      "tier3_hierarchy_pts": 12.0,
      "tier3_apex_pts": 8.0
    }
  },
  "explainability": {
    "summary_reasons": [
      "[+6.0 pts | Tier 2 Soft Hesitation] 1 citation span(s) flagged open questions, tension, or obiter reservations.",
      "[+12.0 pts | Tier 3 Hierarchy Ceiling] Highest local anchor court is 'SGHC' (has_local_split=False).",
      "[+8.0 pts | Tier 3 Apex Attention] Cited by 6 SGCA decision(s), including 2 five-judge bench(es), while under stress."
    ],
    "evidence_by_metric": {
      "soft_hesitation": {
        "points_awarded": 6.0,
        "citations": [
          {
            "neutral_citation": "[2021] SGHC 285",
            "para": "47",
            "decision_date": "2021-12-16",
            "canonical_url": "https://www.elitigation.sg/gd/s/2021_SGHC_285",
            "matched_terms": ["open question"],
            "verbatim_context": "...the legal status of this doctrine in Singapore is an open question..."
          }
        ]
      }
    }
  }
}
```
