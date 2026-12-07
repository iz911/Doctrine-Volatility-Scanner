"""Stateless, MCP-ready Doctrine Volatility Indicator engine.

Design principles:
- Stateless: zero global mutable state, zero disk writes, request-scoped client.
- Deterministic core: citation graph retrieval, temporal filtering, court hierarchy,
  coram counts, UKSC-in-SG counts, and candidate NLP queue extraction are 100% deterministic.
- Minimal NLP boundary: only judicial tone (explicit doubt, soft hesitation,
  distinguishing/confinement) and the SGCA-resolution gate are isolated in `NLPAssessment`,
  accepting either an external LLM judgment or a deterministic regex fallback.
"""

from __future__ import annotations

import argparse
import dataclasses
import datetime
import json
import re
from typing import Any, Callable, Dict, List, Optional, Tuple

from adapters import (
    CaseLawBackend,
    CourtListenerClient,
    TNACaseLawClient,
    get_court_rank,
    is_apex_court,
    is_jurisdiction_citation,
)
from opencourt_client import OpenCourtClient

COURT_RANK = {
    "SGCA(I)": 5,
    "SGCA": 5,
    "SGHC(A)": 4,
    "SGHC(I)": 3,
    "SGHC": 3,
    "SGHCF": 3,
    "SGHCR": 2,
    "SGDC": 1,
    "SGMC": 1,
}

DOUBT_PATTERNS = [
    re.compile(r"\bdoubt(?:ed|s|ful)?\b", re.IGNORECASE),
    re.compile(r"\breconsider(?:ed|ation)?\b", re.IGNORECASE),
    re.compile(r"\brevisit(?:ed|ing)?\b", re.IGNORECASE),
    re.compile(r"\bwrongly decided\b", re.IGNORECASE),
    re.compile(r"\bunsatisfactory\b", re.IGNORECASE),
    re.compile(r"\bdepart(?:ed|ing|ure)? from\b", re.IGNORECASE),
    re.compile(r"\bcriticis(?:ed|m|ms)\b", re.IGNORECASE),
]

FALSE_DOUBT_STRIP = [
    re.compile(r"\bbeyond reasonable doubt\b", re.IGNORECASE),
    re.compile(r"\breasonable doubt\b", re.IGNORECASE),
    re.compile(r"\bno doubt\b", re.IGNORECASE),
    re.compile(r"\bwithout doubt\b", re.IGNORECASE),
    re.compile(r"\bin doubt\b", re.IGNORECASE),
    re.compile(r"UK Supreme Court.*?\breconsider(?:ed|ation)?\b", re.IGNORECASE),
]

SOFT_HESITATION_PATTERNS = [
    re.compile(r"\bopen question\b", re.IGNORECASE),
    re.compile(r"\bleft open\b", re.IGNORECASE),
    re.compile(r"\bno concluded view\b", re.IGNORECASE),
    re.compile(r"\bexpress no view\b", re.IGNORECASE),
    re.compile(r"\bunnecessary to decide\b", re.IGNORECASE),
    re.compile(r"\bremains? (?:to be )?(?:settled|decided|open|uncertain)\b", re.IGNORECASE),
    re.compile(r"\bdebate\b", re.IGNORECASE),
    re.compile(r"\btension\b", re.IGNORECASE),
    re.compile(r"\bobiter\b", re.IGNORECASE),
]

DISTINGUISH_PATTERNS = [
    re.compile(r"\bdistinguish(?:ed|able|ing)?\b", re.IGNORECASE),
    re.compile(r"\bconfined to\b", re.IGNORECASE),
    re.compile(r"\blimited to (?:its|the) facts\b", re.IGNORECASE),
    re.compile(r"\bnot follow(?:ed)?\b", re.IGNORECASE),
    re.compile(r"\binapplicable\b", re.IGNORECASE),
]


@dataclasses.dataclass(frozen=True)
class NLPAssessment:
    """Isolated LLM/NLP judgment boundary."""

    explicit_doubt_count: int = 0
    soft_hesitation_count: int = 0
    distinguish_confinement_count: int = 0
    uk_shock_status: str = "none"  # "unsettled" | "resolved_by_sgca" | "incidental_only" | "none"
    off_doctrine_ratio: Optional[float] = None
    nlp_mode: str = "deterministic_fallback"  # "llm_verified" | "deterministic_fallback"

    def to_dict(self) -> Dict[str, Any]:
        return dataclasses.asdict(self)


def _is_sg_citation(cit: Dict[str, Any]) -> bool:
    doc_id = (cit.get("from_document_id") or "").lower()
    court = (cit.get("court_code") or "").upper()
    return doc_id.startswith("sg:") or court.startswith("SG")


def _infer_court_code_from_text(text: str) -> Optional[str]:
    upper = (text or "").upper()
    for code in ("SGCA(I)", "SGCA", "SGHC(A)", "SGHC(I)", "SGHCR", "SGHCF", "SGHC", "SGDC", "SGMC"):
        if code in upper or code.replace("(", "_").replace(")", "") in upper:
            return code
    return None


def _clean_doubt_text(text: str) -> str:
    cleaned = text
    for pat in FALSE_DOUBT_STRIP:
        cleaned = pat.sub(" ", cleaned)
    return cleaned


PINPOINT_RANGE_RE = re.compile(
    r"\[(\d+)(?:\([a-z0-9]+\))?\](?:\s*[–\-]\s*\[(\d+)(?:\([a-z0-9]+\))?\])?",
    re.IGNORECASE,
)


def _extract_cited_para_ranges(context: str) -> List[Tuple[int, int]]:
    """Extract cited paragraph numbers/ranges like [96] or [42]-[43] from citation context."""
    ranges: List[Tuple[int, int]] = []
    for m in PINPOINT_RANGE_RE.finditer(context or ""):
        start = int(m.group(1))
        # Ignore 4-digit year brackets like [2013] or [2024]
        if 1900 <= start <= 2100:
            continue
        end = int(m.group(2)) if m.group(2) else start
        ranges.append((min(start, end), max(start, end)))
    return ranges


def _classify_span_relevance(
    context: str,
    anchor: Optional[str],
    doctrine_keywords: Optional[List[str]],
    anchor_para_ranges: Optional[Dict[str, Tuple[int, int]]],
) -> str:
    """Deterministically tag span as 'unverified', 'on_doctrine', or 'off_doctrine'."""
    has_kw = bool(doctrine_keywords)
    has_para = bool(anchor_para_ranges)
    if not has_kw and not has_para:
        return "unverified"

    ctx_lower = (context or "").lower()
    if has_kw and any(kw.lower() in ctx_lower for kw in (doctrine_keywords or []) if kw.strip()):
        return "on_doctrine"

    if has_para and anchor and anchor in (anchor_para_ranges or {}):
        target_lo, target_hi = anchor_para_ranges[anchor]
        for lo, hi in _extract_cited_para_ranges(context):
            if lo <= target_hi and hi >= target_lo:
                return "on_doctrine"

    return "off_doctrine"


def _match_patterns(text: str, patterns: List[re.Pattern]) -> List[str]:
    hits: List[str] = []
    for pat in patterns:
        m = pat.search(text)
        if m:
            hits.append(m.group(0))
    return hits


def resolve_sg_anchor_metadata(
    client: CaseLawBackend, citation: str, target_jurisdiction: str = "SG"
) -> Dict[str, Any]:
    """Deterministically resolve an anchor citation to document_id, court_code, and decision_date."""
    res = client.resolve_case(citation, jurisdiction=target_jurisdiction)
    matches = res.get("matches") or []
    doc = (matches[0].get("document") if matches else None) or res.get("document") or {}
    doc_id = doc.get("id") or res.get("document_id")
    neutral = doc.get("neutral_citation") or citation
    court_code = (doc.get("court_code") or "").upper() or _infer_court_code_from_text(neutral) or _infer_court_code_from_text(doc_id or "")
    return {
        "citation": citation,
        "status": res.get("status"),
        "document_id": doc_id,
        "title": doc.get("title"),
        "neutral_citation": neutral,
        "court_code": court_code,
        "decision_date": doc.get("decision_date"),
    }


def fetch_doctrine_graph(
    sg_anchors: List[str],
    uk_anchors: List[str],
    cutoff_date: str,
    client: CaseLawBackend,
    max_items_per_anchor: int = 200,
    target_jurisdiction: str = "SG",
) -> Dict[str, Any]:
    """Statelessly retrieve anchor metadata and strictly point-in-time inbound citations."""
    eff_jur = (target_jurisdiction or "SG").upper()
    resolved_sg_anchors = [resolve_sg_anchor_metadata(client, cit, target_jurisdiction=eff_jur) for cit in sg_anchors]
    resolved_uk_anchors: List[Dict[str, Any]] = []

    sg_citations_all: List[Dict[str, Any]] = []
    uk_sg_citations: List[Dict[str, Any]] = []
    seen_spans = set()

    for cit in sg_anchors:
        res = client.fetch_all_inbound_citations(cit, jurisdiction=eff_jur, max_items=max_items_per_anchor)
        for item in res.get("citations", []):
            d = item.get("decision_date")
            if is_jurisdiction_citation(item, eff_jur) and d and d < cutoff_date:
                span_key = (item.get("from_document_id"), item.get("para"), item.get("raw"))
                if span_key not in seen_spans:
                    seen_spans.add(span_key)
                    copy = dict(item)
                    copy["_anchor"] = cit
                    copy["_anchor_jur"] = eff_jur
                    sg_citations_all.append(copy)

    for cit in uk_anchors:
        res = client.fetch_all_inbound_citations(cit, jurisdiction="UK", max_items=max_items_per_anchor)
        doc_meta = res.get("document") or {}
        resolved_uk_anchors.append(
            {
                "citation": cit,
                "status": res.get("status"),
                "document_id": res.get("document_id") or doc_meta.get("id"),
                "title": doc_meta.get("title"),
                "raw_total": res.get("total", 0),
            }
        )
        for item in res.get("citations", []):
            d = item.get("decision_date")
            if is_jurisdiction_citation(item, eff_jur) and d and d < cutoff_date:
                span_key = (item.get("from_document_id"), item.get("para"), item.get("raw"))
                copy = dict(item)
                copy["_anchor"] = cit
                copy["_anchor_jur"] = "UK"
                uk_sg_citations.append(copy)
                if span_key not in seen_spans:
                    seen_spans.add(span_key)
                    sg_citations_all.append(copy)

    return {
        "cutoff_date": cutoff_date,
        "target_jurisdiction": eff_jur,
        "resolved_sg_anchors": resolved_sg_anchors,
        "resolved_uk_anchors": resolved_uk_anchors,
        "sg_citations_all": sg_citations_all,
        "uk_sg_citations": uk_sg_citations,
    }


def extract_deterministic_features(
    graph_data: Dict[str, Any],
    has_local_split: bool = False,
    doctrine_keywords: Optional[List[str]] = None,
    anchor_para_ranges: Optional[Dict[str, Tuple[int, int]]] = None,
    target_jurisdiction: Optional[str] = None,
) -> Dict[str, Any]:
    """Compute 100% deterministic graph, hierarchy, coram, relevance, and NLP review queue features."""
    eff_jur = (target_jurisdiction or graph_data.get("target_jurisdiction") or "SG").upper()
    resolved_sg = graph_data.get("resolved_sg_anchors") or []
    sg_citations_all = graph_data.get("sg_citations_all") or []
    uk_sg_citations = graph_data.get("uk_sg_citations") or []
    uk_anchors = graph_data.get("resolved_uk_anchors") or []

    relevance_active = bool(doctrine_keywords or anchor_para_ranges)

    # Auto-derive highest local court and hierarchy ceiling risk
    best_rank = 0
    highest_local_court = "none"
    for a in resolved_sg:
        code = (a.get("court_code") or "").upper()
        rank = get_court_rank(code, eff_jur)
        if rank > best_rank:
            best_rank = rank
            highest_local_court = code

    if best_rank >= 5:
        hierarchy_ceiling_risk = 0.5 if has_local_split else 0.0
    elif resolved_sg:
        hierarchy_ceiling_risk = 1.0
    else:
        hierarchy_ceiling_risk = 1.0

    unique_citing_docs = set()
    sgca_docs = set()
    five_judge_docs = set()
    dates: List[str] = []

    uk_citing_docs = set()
    uk_sgca_docs = set()
    sgca_uk_resolution_spans: List[Dict[str, Any]] = []
    candidate_tone_spans: List[Dict[str, Any]] = []
    doctrine_relevance_spans: List[Dict[str, Any]] = []

    uk_shock_evidence: List[Dict[str, Any]] = []
    explicit_doubt_evidence: List[Dict[str, Any]] = []
    soft_hesitation_evidence: List[Dict[str, Any]] = []
    distinguish_confinement_evidence: List[Dict[str, Any]] = []
    apex_attention_evidence: List[Dict[str, Any]] = []
    off_doctrine_evidence: List[Dict[str, Any]] = []
    seen_apex_docs = set()

    for c in uk_sg_citations:
        doc_id = c.get("from_document_id") or ""
        ctx = c.get("context") or ""
        anchor = c.get("_anchor")
        rel_tag = _classify_span_relevance(ctx, anchor, doctrine_keywords, anchor_para_ranges)
        if relevance_active and rel_tag == "off_doctrine":
            continue
        uk_citing_docs.add(doc_id)
        court = (c.get("court_code") or "").upper()
        item_ev = {
            "neutral_citation": c.get("neutral_citation") or doc_id,
            "title": c.get("title"),
            "decision_date": c.get("decision_date"),
            "court_code": court,
            "para": c.get("para"),
            "canonical_url": c.get("canonical_url"),
            "anchor": anchor,
            "doctrine_relevance": rel_tag,
            "verbatim_context": ctx,
        }
        uk_shock_evidence.append(item_ev)
        if is_apex_court(court, eff_jur):
            uk_sgca_docs.add(doc_id)
            sgca_uk_resolution_spans.append(
                {
                    **{k: v for k, v in item_ev.items() if k != "verbatim_context"},
                    "coram": c.get("coram") or [],
                    "context": ctx,
                }
            )

    on_doctrine_span_count = 0
    off_doctrine_span_count = 0

    for c in sg_citations_all:
        doc_id = c.get("from_document_id") or ""
        unique_citing_docs.add(doc_id)
        if c.get("decision_date"):
            dates.append(c["decision_date"])
        court = (c.get("court_code") or "").upper()
        coram = c.get("coram") or []
        ctx = c.get("context") or ""
        anchor = c.get("_anchor")
        rel_tag = _classify_span_relevance(ctx, anchor, doctrine_keywords, anchor_para_ranges)

        base_ev = {
            "neutral_citation": c.get("neutral_citation") or doc_id,
            "title": c.get("title"),
            "decision_date": c.get("decision_date"),
            "court_code": court,
            "para": c.get("para"),
            "canonical_url": c.get("canonical_url"),
            "anchor": anchor,
            "doctrine_relevance": rel_tag,
            "verbatim_context": ctx,
        }

        doctrine_relevance_spans.append(
            {
                "neutral_citation": base_ev["neutral_citation"],
                "decision_date": base_ev["decision_date"],
                "court_code": court,
                "para": base_ev["para"],
                "anchor": anchor,
                "deterministic_tag": rel_tag,
                "context": ctx,
            }
        )

        if relevance_active and rel_tag == "off_doctrine":
            off_doctrine_span_count += 1
            off_doctrine_evidence.append(base_ev)
            continue

        if relevance_active:
            on_doctrine_span_count += 1

        if is_apex_court(court, eff_jur):
            sgca_docs.add(doc_id)
            is_five = len(coram) >= 5
            if is_five:
                five_judge_docs.add(doc_id)
            if doc_id not in seen_apex_docs:
                seen_apex_docs.add(doc_id)
                apex_attention_evidence.append(
                    {
                        **base_ev,
                        "is_five_judge_coram": is_five,
                        "coram": coram,
                    }
                )

        d_hits = _match_patterns(_clean_doubt_text(ctx), DOUBT_PATTERNS)
        s_hits = _match_patterns(ctx, SOFT_HESITATION_PATTERNS)
        dist_hits = _match_patterns(ctx, DISTINGUISH_PATTERNS)

        if d_hits:
            explicit_doubt_evidence.append({**base_ev, "matched_terms": d_hits})
        if s_hits:
            soft_hesitation_evidence.append({**base_ev, "matched_terms": s_hits})
        if dist_hits:
            distinguish_confinement_evidence.append({**base_ev, "matched_terms": dist_hits})

        if d_hits or s_hits or dist_hits:
            candidate_tone_spans.append(
                {
                    "neutral_citation": base_ev["neutral_citation"],
                    "title": base_ev["title"],
                    "decision_date": base_ev["decision_date"],
                    "court_code": court,
                    "para": base_ev["para"],
                    "canonical_url": base_ev["canonical_url"],
                    "anchor": anchor,
                    "doctrine_relevance": rel_tag,
                    "triggers": {
                        "doubt": d_hits,
                        "soft_hesitation": s_hits,
                        "distinguish": dist_hits,
                    },
                    "context": ctx,
                }
            )

    total_spans = len(sg_citations_all)
    off_doctrine_ratio = round(off_doctrine_span_count / total_spans, 3) if (relevance_active and total_spans > 0) else 0.0

    uk_shock_evidence_sorted = sorted(
        uk_shock_evidence, key=lambda x: (x.get("decision_date") or "", x.get("neutral_citation") or ""), reverse=True
    )
    apex_attention_sorted = sorted(
        apex_attention_evidence,
        key=lambda x: (1 if x.get("is_five_judge_coram") else 0, x.get("decision_date") or "", x.get("neutral_citation") or ""),
        reverse=True,
    )

    return {
        "total_sg_citation_spans": total_spans,
        "unique_sg_citing_cases": len(unique_citing_docs),
        "max_citation_date": max(dates) if dates else None,
        "relevance_filter_active": relevance_active,
        "on_doctrine_span_count": on_doctrine_span_count if relevance_active else total_spans,
        "off_doctrine_span_count": off_doctrine_span_count,
        "off_doctrine_ratio": off_doctrine_ratio,
        "highest_local_court": highest_local_court,
        "has_local_split": bool(has_local_split),
        "hierarchy_ceiling_risk": hierarchy_ceiling_risk,
        "has_uk_anchors": len(uk_anchors) > 0,
        "uk_cited_in_sg_count": len(uk_citing_docs),
        "uk_sgca_citing_count": len(uk_sgca_docs),
        "sgca_attention_count": len(sgca_docs),
        "five_judge_coram_count": len(five_judge_docs),
        "evidence_store": {
            "uk_shock_evidence": uk_shock_evidence_sorted[:10],
            "uk_shock_total_count": len(uk_shock_evidence_sorted),
            "explicit_doubt_evidence": explicit_doubt_evidence[:10],
            "soft_hesitation_evidence": soft_hesitation_evidence[:10],
            "distinguish_confinement_evidence": distinguish_confinement_evidence[:10],
            "off_doctrine_evidence": off_doctrine_evidence[:10],
            "off_doctrine_total_count": off_doctrine_span_count,
            "hierarchy_evidence": {
                "highest_local_court": highest_local_court,
                "has_local_split": bool(has_local_split),
                "resolved_sg_anchors": resolved_sg,
            },
            "apex_attention_evidence": apex_attention_sorted[:10],
        },
        "nlp_review_queue": {
            "sgca_uk_resolution_spans": sgca_uk_resolution_spans,
            "candidate_tone_spans": candidate_tone_spans,
            "doctrine_relevance_spans": doctrine_relevance_spans,
        },
    }


def fallback_nlp_assessment(det_features: Dict[str, Any]) -> NLPAssessment:
    """Deterministic regex fallback when no external LLM NLP assessment is provided."""
    queue = det_features.get("nlp_review_queue") or {}
    tone_spans = queue.get("candidate_tone_spans") or []

    doubt_count = sum(1 for s in tone_spans if (s.get("triggers") or {}).get("doubt"))
    soft_count = sum(1 for s in tone_spans if (s.get("triggers") or {}).get("soft_hesitation"))
    dist_count = sum(1 for s in tone_spans if (s.get("triggers") or {}).get("distinguish"))

    if det_features.get("has_uk_anchors") and det_features.get("uk_cited_in_sg_count", 0) > 0:
        uk_status = "unsettled"
    else:
        uk_status = "none"

    return NLPAssessment(
        explicit_doubt_count=doubt_count,
        soft_hesitation_count=soft_count,
        distinguish_confinement_count=dist_count,
        uk_shock_status=uk_status,
        off_doctrine_ratio=(
            det_features.get("off_doctrine_ratio", 0.0) if det_features.get("relevance_filter_active") else None
        ),
        nlp_mode="deterministic_fallback",
    )


def level_from_raw(raw_score: float) -> Tuple[int, str]:
    """Map 0-100 raw volatility score to Level 1 (most volatile) .. Level 5 (most stable)."""
    if raw_score >= 55.0:
        return 1, "Level 1 (Critical Volatility)"
    if raw_score >= 35.0:
        return 2, "Level 2 (High Volatility)"
    if raw_score >= 20.0:
        return 3, "Level 3 (Moderate / Watchlist)"
    if raw_score >= 5.0:
        return 4, "Level 4 (Low Volatility)"
    return 5, "Level 5 (Settled / Stable)"


def score_volatility(det_features: Dict[str, Any], nlp: NLPAssessment) -> Dict[str, Any]:
    """Pure 3-tier scorer combining deterministic features and isolated NLP judgment."""
    total_spans = int(det_features.get("total_sg_citation_spans", 0))
    on_spans = int(det_features.get("on_doctrine_span_count", total_spans))
    uk_cites = int(det_features.get("uk_cited_in_sg_count", 0))
    hier_risk = float(det_features.get("hierarchy_ceiling_risk", 0.0))
    sgca_count = int(det_features.get("sgca_attention_count", 0))
    five_j_count = int(det_features.get("five_judge_coram_count", 0))

    denom = on_spans if on_spans > 0 else total_spans
    dist_ratio = round(nlp.distinguish_confinement_count / denom, 3) if denom > 0 else 0.0

    # Tier 1 — Highest weight (max 50 pts)
    explicit_doubt_pts = round(min(25.0, nlp.explicit_doubt_count * 12.5), 2)
    uk_shock_active = 1 if (nlp.uk_shock_status == "unsettled" and uk_cites > 0) else 0
    uk_shock_pts = round(15.0 + min(10.0, uk_cites * 2.0), 2) if uk_shock_active else 0.0

    # Tier 2 — High-medium weight (max 30 pts)
    soft_hesitation_pts = round(min(18.0, nlp.soft_hesitation_count * 6.0), 2)
    distinguish_pts = round(min(12.0, nlp.distinguish_confinement_count * 3.0 + dist_ratio * 20.0), 2)

    # Tier 3 — Supporting structural weight (max 20 pts)
    hierarchy_pts = round(12.0 * hier_risk, 2)
    has_stress = (
        explicit_doubt_pts > 0
        or uk_shock_pts > 0
        or soft_hesitation_pts > 0
        or distinguish_pts > 0
        or hierarchy_pts > 0
    )
    apex_pts = round(min(8.0, five_j_count * 3.0 + min(4.0, sgca_count * 0.5)), 2) if has_stress else 0.0

    raw_score = round(
        min(
            100.0,
            explicit_doubt_pts + uk_shock_pts + soft_hesitation_pts + distinguish_pts + hierarchy_pts + apex_pts,
        ),
        2,
    )
    level_num, level_label = level_from_raw(raw_score)

    return {
        "raw_score": raw_score,
        "volatility_level": level_num,
        "volatility_label": level_label,
        "distinguish_ratio": dist_ratio,
        "uk_shock_active": uk_shock_active,
        "breakdown": {
            "tier1_explicit_doubt_pts": explicit_doubt_pts,
            "tier1_uk_shock_pts": uk_shock_pts,
            "tier2_soft_hesitation_pts": soft_hesitation_pts,
            "tier2_distinguish_pts": distinguish_pts,
            "tier3_hierarchy_pts": hierarchy_pts,
            "tier3_apex_pts": apex_pts,
        },
    }


def compute_attribution_confidence(det_features: Dict[str, Any], nlp: NLPAssessment) -> Dict[str, Any]:
    """Compute orthogonal data-purity / attribution confidence without double-counting volatility."""
    total_spans = int(det_features.get("total_sg_citation_spans", 0))
    on_spans = int(det_features.get("on_doctrine_span_count", total_spans))
    off_spans = int(det_features.get("off_doctrine_span_count", 0))
    filter_active = bool(det_features.get("relevance_filter_active"))
    store = det_features.get("evidence_store") or {}

    eff_off_ratio = (
        float(nlp.off_doctrine_ratio)
        if nlp.off_doctrine_ratio is not None
        else float(det_features.get("off_doctrine_ratio", 0.0))
    )
    eff_off_ratio = round(max(0.0, min(1.0, eff_off_ratio)), 3)

    if not filter_active and nlp.off_doctrine_ratio is None:
        confidence_level = "unverified"
        note = (
            f"Relevance filter not specified; all {total_spans} citing span(s) included without multi-holding filtering."
        )
    else:
        if on_spans >= 5 and eff_off_ratio < 0.5:
            confidence_level = "high"
        elif on_spans >= 3:
            confidence_level = "medium"
        else:
            confidence_level = "low"
        note = (
            f"Based on {on_spans} on-doctrine citation span(s); "
            f"{off_spans}/{total_spans} unrelated citation(s) ({eff_off_ratio * 100:.1f}%) were filtered out upstream."
        )

    return {
        "confidence_level": confidence_level,
        "relevance_filter_active": filter_active,
        "on_doctrine_span_count": on_spans,
        "off_doctrine_span_count": off_spans,
        "off_doctrine_ratio": eff_off_ratio,
        "note": note,
        "filtered_off_doctrine_citations": store.get("off_doctrine_evidence") or [],
    }


def build_explainability(
    det_features: Dict[str, Any],
    nlp: NLPAssessment,
    score: Dict[str, Any],
) -> Dict[str, Any]:
    """Build per-metric explainability with summary reasons and verbatim case citations."""
    breakdown = score["breakdown"]
    store = det_features.get("evidence_store") or {}
    reasons: List[str] = []

    if breakdown["tier1_explicit_doubt_pts"] > 0:
        reasons.append(
            f"[+{breakdown['tier1_explicit_doubt_pts']:.1f} pts | Tier 1 Explicit Doubt] "
            f"{nlp.explicit_doubt_count} Singapore citation span(s) expressed explicit judicial doubt or reconsideration."
        )
    if breakdown["tier1_uk_shock_pts"] > 0:
        reasons.append(
            f"[+{breakdown['tier1_uk_shock_pts']:.1f} pts | Tier 1 UK Divergence Shock] "
            f"UKSC anchor cited in {det_features['uk_cited_in_sg_count']} Singapore judgment(s) with status='{nlp.uk_shock_status}'."
        )
    if breakdown["tier2_soft_hesitation_pts"] > 0:
        reasons.append(
            f"[+{breakdown['tier2_soft_hesitation_pts']:.1f} pts | Tier 2 Soft Hesitation] "
            f"{nlp.soft_hesitation_count} citation span(s) flagged open questions, tension, or obiter reservations."
        )
    if breakdown["tier2_distinguish_pts"] > 0:
        reasons.append(
            f"[+{breakdown['tier2_distinguish_pts']:.1f} pts | Tier 2 Distinguishing / Confinement] "
            f"{nlp.distinguish_confinement_count} span(s) distinguished or confined the anchor (ratio={score['distinguish_ratio']:.3f})."
        )
    if breakdown["tier3_hierarchy_pts"] > 0:
        reasons.append(
            f"[+{breakdown['tier3_hierarchy_pts']:.1f} pts | Tier 3 Hierarchy Ceiling] "
            f"Highest local anchor court is '{det_features['highest_local_court']}' (has_local_split={det_features['has_local_split']})."
        )
    if breakdown["tier3_apex_pts"] > 0:
        reasons.append(
            f"[+{breakdown['tier3_apex_pts']:.1f} pts | Tier 3 Apex Attention] "
            f"Cited by {det_features['sgca_attention_count']} SGCA decision(s), including {det_features['five_judge_coram_count']} five-judge bench(es), while under stress."
        )

    if not reasons:
        reasons.append("No volatility stress signals detected; doctrine appears settled.")

    evidence_by_metric = {
        "explicit_doubt": {
            "points_awarded": breakdown["tier1_explicit_doubt_pts"],
            "citations": store.get("explicit_doubt_evidence") or [],
        },
        "uk_divergence_shock": {
            "points_awarded": breakdown["tier1_uk_shock_pts"],
            "total_sg_citations": store.get("uk_shock_total_count", 0),
            "citations": store.get("uk_shock_evidence") or [],
        },
        "soft_hesitation": {
            "points_awarded": breakdown["tier2_soft_hesitation_pts"],
            "citations": store.get("soft_hesitation_evidence") or [],
        },
        "distinguish_confinement": {
            "points_awarded": breakdown["tier2_distinguish_pts"],
            "citations": store.get("distinguish_confinement_evidence") or [],
        },
        "hierarchy_ceiling": {
            "points_awarded": breakdown["tier3_hierarchy_pts"],
            **(store.get("hierarchy_evidence") or {}),
        },
        "apex_attention": {
            "points_awarded": breakdown["tier3_apex_pts"],
            "sgca_attention_count": det_features.get("sgca_attention_count", 0),
            "five_judge_coram_count": det_features.get("five_judge_coram_count", 0),
            "citations": store.get("apex_attention_evidence") or [],
        },
    }

    return {
        "summary_reasons": reasons,
        "evidence_by_metric": evidence_by_metric,
    }


def _parse_para_ranges(raw_items: Optional[List[str]]) -> Dict[str, Tuple[int, int]]:
    """Parse CLI `--para` values like '[2013] 4 SLR 308:90-105' into {citation: (lo, hi)}."""
    parsed: Dict[str, Tuple[int, int]] = {}
    for item in raw_items or []:
        if ":" not in item:
            raise ValueError(f"Invalid --para format {item!r}; expected '<citation>:<lo>-<hi>' or '<citation>:<para>'")
        cit, span_str = item.rsplit(":", 1)
        if "-" in span_str:
            lo_s, hi_s = span_str.split("-", 1)
            parsed[cit.strip()] = (int(lo_s), int(hi_s))
        else:
            val = int(span_str)
            parsed[cit.strip()] = (val, val)
    return parsed


def assess_doctrine_volatility(
    sg_anchors: Optional[List[str]] = None,
    uk_anchors: Optional[List[str]] = None,
    cutoff_date: Optional[str] = None,
    has_local_split: bool = False,
    doctrine_keywords: Optional[List[str]] = None,
    anchor_para_ranges: Optional[Dict[str, Tuple[int, int]]] = None,
    max_items_per_anchor: int = 200,
    nlp_assessment: Optional[NLPAssessment] = None,
    nlp_fn: Optional[Callable[[Dict[str, Any]], NLPAssessment]] = None,
    client: Optional[CaseLawBackend] = None,
    target_jurisdiction: str = "SG",
) -> Dict[str, Any]:
    """Stateless end-to-end volatility assessment ready to wrap as an MCP tool."""
    sg_list = list(sg_anchors or [])
    uk_list = list(uk_anchors or [])
    if not sg_list and not uk_list:
        raise ValueError("Provide at least one citation in sg_anchors or uk_anchors.")
    eff_cutoff = cutoff_date or datetime.date.today().isoformat()
    eff_jur = (target_jurisdiction or "SG").upper()
    active_client: CaseLawBackend = client or OpenCourtClient()

    graph_data = fetch_doctrine_graph(
        sg_anchors=sg_list,
        uk_anchors=uk_list,
        cutoff_date=eff_cutoff,
        client=active_client,
        max_items_per_anchor=max_items_per_anchor,
        target_jurisdiction=eff_jur,
    )
    det_features = extract_deterministic_features(
        graph_data,
        has_local_split=has_local_split,
        doctrine_keywords=doctrine_keywords,
        anchor_para_ranges=anchor_para_ranges,
        target_jurisdiction=eff_jur,
    )

    if nlp_assessment is not None:
        nlp = nlp_assessment
    elif nlp_fn is not None:
        nlp = nlp_fn(det_features["nlp_review_queue"])
    else:
        nlp = fallback_nlp_assessment(det_features)

    score = score_volatility(det_features, nlp)
    attribution_confidence = compute_attribution_confidence(det_features, nlp)
    explainability = build_explainability(det_features, nlp, score)

    return {
        "schema_version": "2.3-stateless",
        "query": {
            "sg_anchors": sg_list,
            "uk_anchors": uk_list,
            "target_jurisdiction": eff_jur,
            "cutoff_date": eff_cutoff,
            "has_local_split": has_local_split,
            "doctrine_keywords": list(doctrine_keywords or []),
            "anchor_para_ranges": {k: list(v) for k, v in (anchor_para_ranges or {}).items()},
        },
        "anchors": {
            "sg": graph_data["resolved_sg_anchors"],
            "uk": graph_data["resolved_uk_anchors"],
        },
        "deterministic_metrics": {
            k: v for k, v in det_features.items() if k not in ("nlp_review_queue", "evidence_store")
        },
        "nlp_assessment": nlp.to_dict(),
        "score": score,
        "attribution_confidence": attribution_confidence,
        "explainability": explainability,
        "nlp_review_queue": det_features["nlp_review_queue"],
    }


def _parse_args() -> argparse.Namespace:
    parser = argparse.ArgumentParser(description="Stateless Doctrine Volatility Indicator CLI (JSON stdout).")
    parser.add_argument("--sg", nargs="*", default=[], help="Singapore anchor citation(s), e.g. '[2013] SGHC 262'")
    parser.add_argument("--primary", nargs="*", default=[], help="Primary anchor citation(s) for US/UK backends")
    parser.add_argument("--uk", nargs="*", default=[], help="UKSC anchor citation(s), e.g. '[2022] UKSC 34'")
    parser.add_argument("--cutoff", default=None, help="Strict upper-bound YYYY-MM-DD (default: today)")
    parser.add_argument("--has-local-split", action="store_true", help="Flag if competing local authorities conflict")
    parser.add_argument("--keywords", nargs="*", default=[], help="Doctrine keywords to filter relevant citing spans")
    parser.add_argument(
        "--para",
        nargs="*",
        default=[],
        help="Pinpoint paragraph range per anchor, e.g. '[2013] 4 SLR 308:90-105'",
    )
    parser.add_argument(
        "--backend",
        choices=["opencourt", "courtlistener", "tna"],
        default="opencourt",
        help="Case-law data backend (default: opencourt)",
    )
    parser.add_argument(
        "--jurisdiction",
        choices=["SG", "UK", "US"],
        default=None,
        help="Target court-hierarchy profile (auto-defaults from --backend)",
    )
    parser.add_argument("--url", default=None, help="Remote Azure OpenCourt MCP HTTPS URL (overrides OPENCOURT_MCP_URL)")
    parser.add_argument("--max-items", type=int, default=200, help="Max inbound citations fetched per anchor")
    return parser.parse_args()


def _build_backend_client(args: argparse.Namespace) -> Tuple[CaseLawBackend, str]:
    if args.backend == "courtlistener":
        return CourtListenerClient(), (args.jurisdiction or "US")
    if args.backend == "tna":
        return TNACaseLawClient(), (args.jurisdiction or "UK")
    client = OpenCourtClient(url=args.url) if args.url else OpenCourtClient()
    return client, (args.jurisdiction or "SG")


def main() -> None:
    args = _parse_args()
    client, target_jur = _build_backend_client(args)
    primary_anchors = list(args.sg or []) + list(args.primary or [])
    result = assess_doctrine_volatility(
        sg_anchors=primary_anchors,
        uk_anchors=args.uk,
        cutoff_date=args.cutoff,
        has_local_split=args.has_local_split,
        doctrine_keywords=args.keywords or None,
        anchor_para_ranges=_parse_para_ranges(args.para) or None,
        max_items_per_anchor=args.max_items,
        client=client,
        target_jurisdiction=target_jur,
    )
    print(json.dumps(result, indent=2, ensure_ascii=False))


if __name__ == "__main__":
    main()
