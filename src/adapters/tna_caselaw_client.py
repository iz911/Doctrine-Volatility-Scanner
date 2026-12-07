"""UK The National Archives (TNA) Find Case Law adapter using Python stdlib only."""

from __future__ import annotations

import re
import urllib.parse
import urllib.request
import xml.etree.ElementTree as ET
from typing import Any, Dict, List, Optional, Tuple

DEFAULT_TNA_ORIGIN = "https://caselaw.nationalarchives.gov.uk"

ATOM_NS = {"atom": "http://www.w3.org/2005/Atom", "tna": "https://caselaw.nationalarchives.gov.uk"}
AKN_NS = {
    "akn": "http://docs.oasis-open.org/legaldocml/ns/akn/3.0",
    "uk": "https://caselaw.nationalarchives.gov.uk/akn",
}

NCN_PATH_PATTERNS = [
    # e.g. [2022] UKSC 34 -> uksc/2022/34
    (re.compile(r"^\[(\d{4})\]\s+(UKSC|UKHL|UKPC|EWCA|EWHC|UKUT|UKFTT)\s+(\d+)$", re.I), False),
    # e.g. [2024] EWCA Civ 123 -> ewca/civ/2024/123
    (re.compile(r"^\[(\d{4})\]\s+(EWCA)\s+(Civ|Crim)\s+(\d+)$", re.I), True),
    # e.g. [2023] EWHC 456 (Comm) -> ewhc/comm/2023/456
    (re.compile(r"^\[(\d{4})\]\s+(EWHC)\s+(\d+)\s+\(([A-Za-z]+)\)$", re.I), True),
]


def ncn_to_tna_path(citation: str) -> Optional[str]:
    """Convert a UK neutral citation like '[2022] UKSC 34' into a TNA path slug."""
    cit = (citation or "").strip()
    m0 = NCN_PATH_PATTERNS[0][0].match(cit)
    if m0:
        year, court, num = m0.groups()
        return f"{court.lower()}/{year}/{num}"
    m1 = NCN_PATH_PATTERNS[1][0].match(cit)
    if m1:
        year, court, div, num = m1.groups()
        return f"{court.lower()}/{div.lower()}/{year}/{num}"
    m2 = NCN_PATH_PATTERNS[2][0].match(cit)
    if m2:
        year, court, num, div = m2.groups()
        return f"{court.lower()}/{div.lower()}/{year}/{num}"
    return None


def _infer_uk_court_code(text: str) -> str:
    upper = (text or "").upper()
    for code in ("UKSC", "UKHL", "UKPC", "EWCA", "EWHC", "CSIH", "CSOH", "NICA", "NIHC", "UKUT", "UKFTT"):
        if code in upper:
            return code
    return ""


def _uri_to_slug(uri: str) -> str:
    cleaned = (uri or "").strip()
    if cleaned.startswith("https://") or cleaned.startswith("http://"):
        cleaned = urllib.parse.urlparse(cleaned).path
    cleaned = cleaned.strip("/")
    if cleaned.startswith("id/"):
        cleaned = cleaned[3:]
    if cleaned.endswith("/data.xml"):
        cleaned = cleaned[: -len("/data.xml")]
    return cleaned


def _extract_snippet(text: str, needle: str, radius: int = 130) -> str:
    idx = text.lower().find(needle.lower())
    if idx < 0:
        return text[:260].strip()
    start = max(0, idx - radius)
    end = min(len(text), idx + len(needle) + radius)
    return text[start:end].strip()


def parse_akoma_ntoso_xml(xml_text: str, target_citation: Optional[str] = None) -> Dict[str, Any]:
    """Parse TNA LegalDocML (Akoma Ntoso) XML for metadata and optional paragraph matches."""
    root = ET.fromstring(xml_text)

    title_el = root.find(".//akn:FRBRWork/akn:FRBRname", AKN_NS)
    date_el = root.find(".//akn:FRBRWork/akn:FRBRdate", AKN_NS)
    cite_el = root.find(".//uk:cite", AKN_NS)
    court_el = root.find(".//uk:court", AKN_NS)

    neutral = (cite_el.text or "").strip() if cite_el is not None and cite_el.text else ""
    title = (title_el.attrib.get("value") or "").strip() if title_el is not None else ""
    decision_date = (date_el.attrib.get("date") or "").strip() if date_el is not None else None
    court_raw = (court_el.text or "").strip() if court_el is not None and court_el.text else ""
    court_code = _infer_uk_court_code(court_raw) or _infer_uk_court_code(neutral)

    matches: List[Dict[str, Optional[str]]] = []
    if target_citation:
        needle = target_citation.strip()
        for para_el in root.findall(".//akn:paragraph", AKN_NS):
            num_el = para_el.find("akn:num", AKN_NS)
            para_num = (num_el.text or "").strip().strip(".").strip("[]") if num_el is not None and num_el.text else None
            full_text = re.sub(r"\s+", " ", "".join(para_el.itertext())).strip()
            if needle.lower() in full_text.lower():
                matches.append(
                    {
                        "para": para_num,
                        "context": _extract_snippet(full_text, needle),
                    }
                )

    return {
        "title": title or neutral,
        "neutral_citation": neutral,
        "court_code": court_code,
        "decision_date": decision_date,
        "matches": matches,
    }


def _parse_atom_feed(xml_text: str) -> List[Dict[str, Any]]:
    root = ET.fromstring(xml_text)
    entries: List[Dict[str, Any]] = []
    for entry in root.findall("atom:entry", ATOM_NS):
        entry_id = (entry.findtext("atom:id", default="", namespaces=ATOM_NS) or "").strip()
        title = (entry.findtext("atom:title", default="", namespaces=ATOM_NS) or "").strip()
        summary = (entry.findtext("atom:summary", default="", namespaces=ATOM_NS) or "").strip()
        published = (entry.findtext("atom:published", default="", namespaces=ATOM_NS) or "").strip()
        updated = (entry.findtext("atom:updated", default="", namespaces=ATOM_NS) or "").strip()
        date_val = (published or updated)[:10] or None

        alt_link = None
        for link in entry.findall("atom:link", ATOM_NS):
            rel = link.attrib.get("rel", "alternate")
            if rel == "alternate":
                alt_link = link.attrib.get("href")
                break

        slug = _uri_to_slug(alt_link or entry_id)
        ncn_match = re.search(r"\[(\d{4})\]\s+[A-Z]+(?:\s+[A-Za-z]+)?\s+\d+(?:\s+\([A-Za-z]+\))?", title + " " + summary)
        neutral = ncn_match.group(0) if ncn_match else title
        court_code = _infer_uk_court_code(neutral) or _infer_uk_court_code(slug)
        entries.append(
            {
                "slug": slug,
                "title": title,
                "neutral_citation": neutral,
                "court_code": court_code,
                "decision_date": date_val,
                "summary": re.sub(r"\s+", " ", summary).strip(),
                "canonical_url": f"{DEFAULT_TNA_ORIGIN}/{slug}" if slug else alt_link,
            }
        )
    return entries


class TNACaseLawClient:
    """Stateless adapter implementing CaseLawBackend over UK TNA Find Case Law."""

    def __init__(
        self,
        origin: str = DEFAULT_TNA_ORIGIN,
        timeout: int = 30,
        max_xml_fetches: int = 15,
        user_agent: str = "DoctrineVolatilityScanner/1.0 (Academic/Open-Source Legal Research)",
    ):
        self.origin = origin.rstrip("/")
        self.timeout = timeout
        self.max_xml_fetches = max(0, int(max_xml_fetches))
        self.user_agent = user_agent

    def _fetch_text(self, url: str) -> str:
        req = urllib.request.Request(
            url,
            headers={
                "Accept": "application/xml, application/atom+xml, text/xml",
                "User-Agent": self.user_agent,
            },
            method="GET",
        )
        with urllib.request.urlopen(req, timeout=self.timeout) as resp:
            return resp.read().decode("utf-8", errors="replace")

    def resolve_case(self, citation: str, jurisdiction: str = "UK") -> Dict[str, Any]:
        """Resolve a UK neutral citation via direct data.xml or atom.xml search."""
        slug = ncn_to_tna_path(citation)
        if slug:
            try:
                xml_text = self._fetch_text(f"{self.origin}/{slug}/data.xml")
                meta = parse_akoma_ntoso_xml(xml_text)
                doc = {
                    "id": f"uk:{slug}",
                    "slug": slug,
                    "title": meta["title"] or citation,
                    "neutral_citation": meta["neutral_citation"] or citation,
                    "court_code": meta["court_code"] or _infer_uk_court_code(slug),
                    "decision_date": meta["decision_date"],
                    "canonical_url": f"{self.origin}/{slug}",
                }
                return {"status": "resolved", "document_id": doc["id"], "document": doc, "matches": [{"document": doc}]}
            except Exception:
                pass

        search_res = self.search_judgments(f'"{citation}"', limit=5)
        entries = search_res.get("results") or []
        if entries:
            first = entries[0]
            doc = {
                "id": f"uk:{first['slug']}",
                "slug": first["slug"],
                "title": first["title"],
                "neutral_citation": first["neutral_citation"] or citation,
                "court_code": first["court_code"],
                "decision_date": first["decision_date"],
                "canonical_url": first["canonical_url"],
            }
            return {"status": "resolved", "document_id": doc["id"], "document": doc, "matches": [{"document": doc}]}

        return {"status": "not_found", "document_id": None, "document": {}, "matches": []}

    def search_judgments(
        self, query: str, jurisdictions: Optional[List[str]] = None, limit: int = 10
    ) -> Dict[str, Any]:
        """Search UK judgments via atom.xml."""
        params = urllib.parse.urlencode({"query": query, "page": 1})
        xml_text = self._fetch_text(f"{self.origin}/atom.xml?{params}")
        entries = _parse_atom_feed(xml_text)[:limit]
        return {"count": len(entries), "results": entries}

    def fetch_all_inbound_citations(
        self,
        citation: str,
        jurisdiction: str = "UK",
        max_items: int = 50,
        fetch_xml_snippets: bool = True,
    ) -> Dict[str, Any]:
        """Search atom.xml for citing UK judgments and optionally enrich from /data.xml."""
        anchor_res = self.resolve_case(citation, jurisdiction=jurisdiction)
        anchor_doc = anchor_res.get("document") or {}
        anchor_slug = anchor_doc.get("slug") or ncn_to_tna_path(citation)

        all_citations: List[Dict[str, Any]] = []
        seen = set()
        page = 1
        xml_fetches = 0

        while len(all_citations) < max_items:
            params = urllib.parse.urlencode({"query": f'"{citation}"', "page": page})
            xml_text = self._fetch_text(f"{self.origin}/atom.xml?{params}")
            entries = _parse_atom_feed(xml_text)
            if not entries:
                break

            for entry in entries:
                slug = entry["slug"]
                if not slug or (anchor_slug and slug == anchor_slug):
                    continue
                from_doc_id = f"uk:{slug}"

                spans: List[Tuple[Optional[str], str]] = []
                if fetch_xml_snippets and xml_fetches < self.max_xml_fetches:
                    xml_fetches += 1
                    try:
                        case_xml = self._fetch_text(f"{self.origin}/{slug}/data.xml")
                        parsed_case = parse_akoma_ntoso_xml(case_xml, target_citation=citation)
                        if parsed_case["decision_date"]:
                            entry["decision_date"] = parsed_case["decision_date"]
                        if parsed_case["court_code"]:
                            entry["court_code"] = parsed_case["court_code"]
                        if parsed_case["neutral_citation"]:
                            entry["neutral_citation"] = parsed_case["neutral_citation"]
                        for m in parsed_case["matches"]:
                            spans.append((m["para"], m["context"] or ""))
                    except Exception:
                        pass

                if not spans:
                    spans = [(None, entry["summary"])]

                for para, context in spans:
                    key = (from_doc_id, para, citation)
                    if key in seen:
                        continue
                    seen.add(key)
                    all_citations.append(
                        {
                            "from_document_id": from_doc_id,
                            "neutral_citation": entry["neutral_citation"],
                            "title": entry["title"],
                            "court_code": entry["court_code"],
                            "decision_date": entry["decision_date"],
                            "coram": [],
                            "para": para,
                            "raw": citation,
                            "context": context,
                            "canonical_url": entry["canonical_url"],
                        }
                    )
                    if len(all_citations) >= max_items:
                        break
                if len(all_citations) >= max_items:
                    break

            if len(entries) < 50:
                break
            page += 1

        return {
            "status": anchor_res.get("status", "resolved"),
            "document_id": anchor_doc.get("id"),
            "document": anchor_doc,
            "total": len(all_citations),
            "citations": all_citations,
        }
