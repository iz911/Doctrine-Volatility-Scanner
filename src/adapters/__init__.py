"""Pluggable case-law backend adapters and jurisdiction hierarchy profiles."""

from __future__ import annotations

from typing import Any, Dict, List, Optional, Protocol

JURISDICTION_PROFILES: Dict[str, Dict[str, Any]] = {
    "SG": {
        "ranks": {
            "SGCA(I)": 5,
            "SGCA": 5,
            "SGHC(A)": 4,
            "SGHC(I)": 3,
            "SGHC": 3,
            "SGHCF": 3,
            "SGHCR": 2,
            "SGDC": 1,
            "SGMC": 1,
        },
        "apex": {"SGCA", "SGCA(I)"},
        "doc_prefix": "sg:",
    },
    "UK": {
        "ranks": {
            "UKSC": 5,
            "UKHL": 5,
            "UKPC": 5,
            "EWCA": 4,
            "EWCA_CIV": 4,
            "EWCA_CRIM": 4,
            "CSIH": 4,
            "NICA": 4,
            "EWHC": 3,
            "CSOH": 3,
            "NIHC": 3,
            "UKUT": 2,
            "UKFTT": 1,
        },
        "apex": {"UKSC", "UKHL", "UKPC"},
        "doc_prefix": "uk:",
    },
    "US": {
        "ranks": {
            "SCOTUS": 5,
            "CA1": 4,
            "CA2": 4,
            "CA3": 4,
            "CA4": 4,
            "CA5": 4,
            "CA6": 4,
            "CA7": 4,
            "CA8": 4,
            "CA9": 4,
            "CA10": 4,
            "CA11": 4,
            "CADC": 4,
            "CAFC": 4,
        },
        "apex": {"SCOTUS"},
        "doc_prefix": "us:",
        "default_nonempty_rank": 3,
    },
}


class CaseLawBackend(Protocol):
    """Backend interface required by Doctrine Volatility Scanner."""

    def resolve_case(self, citation: str, jurisdiction: str = "SG") -> Dict[str, Any]: ...

    def fetch_all_inbound_citations(
        self, citation: str, jurisdiction: str = "SG", max_items: int = 150
    ) -> Dict[str, Any]: ...


def get_court_rank(court_code: str, jurisdiction: str = "SG") -> int:
    """Return numeric hierarchy rank (5=apex .. 1=lower) for a court code in a jurisdiction."""
    code = (court_code or "").upper().strip()
    if not code:
        return 0
    jur = (jurisdiction or "SG").upper()
    profile = JURISDICTION_PROFILES.get(jur, JURISDICTION_PROFILES["SG"])
    ranks: Dict[str, int] = profile["ranks"]
    if code in ranks:
        return ranks[code]
    if jur == "UK":
        for prefix in ("UKSC", "UKHL", "UKPC", "EWCA", "CSIH", "NICA", "EWHC", "CSOH", "NIHC", "UKUT", "UKFTT"):
            if code.startswith(prefix):
                return ranks[prefix]
    if jur == "US":
        if code.startswith("CA") and len(code) <= 5:
            return 4
        return int(profile.get("default_nonempty_rank", 3))
    return 0


def is_apex_court(court_code: str, jurisdiction: str = "SG") -> bool:
    """Return True if court_code belongs to the apex appellate court of the jurisdiction."""
    code = (court_code or "").upper().strip()
    jur = (jurisdiction or "SG").upper()
    profile = JURISDICTION_PROFILES.get(jur, JURISDICTION_PROFILES["SG"])
    return code in profile["apex"]


def is_jurisdiction_citation(cit: Dict[str, Any], jurisdiction: str = "SG") -> bool:
    """Return True if an inbound citation record belongs to the target jurisdiction."""
    jur = (jurisdiction or "SG").upper()
    doc_id = (cit.get("from_document_id") or "").lower()
    court = (cit.get("court_code") or "").upper()
    if jur == "SG":
        return doc_id.startswith("sg:") or court.startswith("SG")
    profile = JURISDICTION_PROFILES.get(jur)
    if profile and doc_id.startswith(profile["doc_prefix"]):
        return True
    if jur == "UK":
        return any(court.startswith(p) for p in ("UK", "EW", "CS", "NI"))
    if jur == "US":
        return bool(court) and not court.startswith(("SG", "UK", "EW"))
    return True


from .courtlistener_client import CourtListenerClient  # noqa: E402
from .tna_caselaw_client import TNACaseLawClient  # noqa: E402

__all__ = [
    "CaseLawBackend",
    "CourtListenerClient",
    "JURISDICTION_PROFILES",
    "TNACaseLawClient",
    "get_court_rank",
    "is_apex_court",
    "is_jurisdiction_citation",
]
