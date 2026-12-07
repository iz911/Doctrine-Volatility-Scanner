"""US CourtListener REST API v4 adapter using Python stdlib only."""

from __future__ import annotations

import html
import json
import os
import re
import urllib.parse
import urllib.request
from pathlib import Path
from typing import Any, Dict, List, Optional

from opencourt_client import load_env

DEFAULT_COURTLISTENER_BASE_URL = "https://www.courtlistener.com/api/rest/v4"
COURTLISTENER_WEB_ORIGIN = "https://www.courtlistener.com"
TAG_RE = re.compile(r"<[^>]+>")


def _strip_html(raw: str) -> str:
    cleaned = TAG_RE.sub("", raw or "")
    cleaned = html.unescape(cleaned)
    return re.sub(r"\s+", " ", cleaned).strip()


def _normalize_us_court(court_id: Optional[str]) -> str:
    return (court_id or "").strip().upper()


def _full_web_url(absolute_url: Optional[str]) -> Optional[str]:
    if not absolute_url:
        return None
    if absolute_url.startswith("http://") or absolute_url.startswith("https://"):
        return absolute_url
    return f"{COURTLISTENER_WEB_ORIGIN}{absolute_url}"


class CourtListenerClient:
    """Stateless adapter implementing CaseLawBackend over CourtListener REST API v4."""

    def __init__(
        self,
        api_token: Optional[str] = None,
        base_url: str = DEFAULT_COURTLISTENER_BASE_URL,
        timeout: int = 30,
        env_path: Optional[Path] = None,
    ):
        env_vars = load_env(env_path)
        self.base_url = base_url.rstrip("/")
        self.api_token = (
            api_token
            or os.environ.get("COURTLISTENER_API_TOKEN")
            or env_vars.get("COURTLISTENER_API_TOKEN")
        )
        if not self.api_token:
            raise RuntimeError(
                "COURTLISTENER_API_TOKEN not found in environment or .env. "
                "Generate a free token in your CourtListener profile settings."
            )
        self.timeout = timeout

    def _headers(self, content_type: Optional[str] = None) -> Dict[str, str]:
        headers = {
            "Accept": "application/json",
            "Authorization": f"Token {self.api_token}",
            "User-Agent": "DoctrineVolatilityScanner/1.0",
        }
        if content_type:
            headers["Content-Type"] = content_type
        return headers

    def _request_json(
        self,
        url: str,
        method: str = "GET",
        form_data: Optional[Dict[str, str]] = None,
    ) -> Any:
        data_bytes = None
        content_type = None
        if form_data is not None:
            data_bytes = urllib.parse.urlencode(form_data).encode("utf-8")
            content_type = "application/x-www-form-urlencoded"
        req = urllib.request.Request(
            url,
            data=data_bytes,
            headers=self._headers(content_type=content_type),
            method=method,
        )
        with urllib.request.urlopen(req, timeout=self.timeout) as resp:
            return json.loads(resp.read().decode("utf-8", errors="replace"))

    def _cluster_to_doc(self, cluster: Dict[str, Any], fallback_citation: str = "") -> Dict[str, Any]:
        cid = cluster.get("id") or cluster.get("cluster_id")
        citations = cluster.get("citations") or cluster.get("citation") or []
        if isinstance(citations, list) and citations:
            first_cit = citations[0]
            neutral = first_cit.get("cite") if isinstance(first_cit, dict) else str(first_cit)
        else:
            neutral = fallback_citation or (f"cluster:{cid}" if cid is not None else "")
        court_raw = cluster.get("court_id") or cluster.get("court") or ""
        if isinstance(court_raw, str) and "/courts/" in court_raw:
            court_raw = court_raw.rstrip("/").rsplit("/", 1)[-1]
        return {
            "id": f"us:{cid}" if cid is not None else None,
            "cluster_id": str(cid) if cid is not None else None,
            "title": cluster.get("caseName") or cluster.get("case_name") or cluster.get("case_name_short"),
            "neutral_citation": neutral,
            "court_code": _normalize_us_court(court_raw),
            "decision_date": cluster.get("dateFiled") or cluster.get("date_filed"),
            "canonical_url": _full_web_url(cluster.get("absolute_url")),
        }

    def resolve_case(self, citation: str, jurisdiction: str = "US") -> Dict[str, Any]:
        """Resolve a US citation via POST /citation-lookup/, falling back to /search/."""
        lookup_url = f"{self.base_url}/citation-lookup/"
        try:
            payload = self._request_json(lookup_url, method="POST", form_data={"text": citation})
        except Exception:
            payload = []

        if isinstance(payload, list):
            for entry in payload:
                clusters = entry.get("clusters") or []
                if clusters:
                    doc = self._cluster_to_doc(clusters[0], fallback_citation=citation)
                    return {
                        "status": "resolved",
                        "document_id": doc["id"],
                        "document": doc,
                        "matches": [{"document": self._cluster_to_doc(c, citation)} for c in clusters],
                    }

        search_res = self.search_judgments(f'"{citation}"', limit=5)
        results = search_res.get("results") or []
        if results:
            doc = self._cluster_to_doc(results[0], fallback_citation=citation)
            return {
                "status": "resolved",
                "document_id": doc["id"],
                "document": doc,
                "matches": [{"document": self._cluster_to_doc(r, citation)} for r in results],
            }

        return {
            "status": "not_found",
            "document_id": None,
            "document": {},
            "matches": [],
        }

    def search_judgments(
        self, query: str, jurisdictions: Optional[List[str]] = None, limit: int = 10
    ) -> Dict[str, Any]:
        """Search US opinions via GET /api/rest/v4/search/?type=o."""
        params = urllib.parse.urlencode({"type": "o", "q": query})
        url = f"{self.base_url}/search/?{params}"
        raw = self._request_json(url, method="GET")
        results = (raw.get("results") or [])[:limit]
        return {
            "count": raw.get("count", len(results)),
            "results": results,
        }

    def fetch_all_inbound_citations(
        self, citation: str, jurisdiction: str = "US", max_items: int = 100
    ) -> Dict[str, Any]:
        """Resolve cluster_id and paginate /search/?type=o&q=cites:(<cluster_id>)."""
        resolved = self.resolve_case(citation, jurisdiction=jurisdiction)
        doc_meta = resolved.get("document") or {}
        cluster_id = doc_meta.get("cluster_id")
        if not cluster_id:
            return {
                "status": "not_found",
                "document_id": None,
                "document": {},
                "total": 0,
                "citations": [],
            }

        query_params = urllib.parse.urlencode({"type": "o", "q": f"cites:({cluster_id})"})
        next_url: Optional[str] = f"{self.base_url}/search/?{query_params}"

        all_citations: List[Dict[str, Any]] = []
        seen = set()
        total = 0

        while next_url and len(all_citations) < max_items:
            page = self._request_json(next_url, method="GET")
            if not total:
                total = int(page.get("count") or 0)
            results = page.get("results") or []
            if not results:
                break

            for hit in results:
                citing_cid = hit.get("cluster_id") or hit.get("id")
                if str(citing_cid) == str(cluster_id):
                    continue
                from_doc_id = f"us:{citing_cid}"
                court_code = _normalize_us_court(hit.get("court_id"))
                cites = hit.get("citation") or []
                neutral = cites[0] if isinstance(cites, list) and cites else (hit.get("caseName") or from_doc_id)
                opinions = hit.get("opinions") or []
                snippet_raw = ""
                if opinions and isinstance(opinions[0], dict):
                    snippet_raw = opinions[0].get("snippet") or ""
                if not snippet_raw:
                    snippet_raw = hit.get("snippet") or ""
                context = _strip_html(snippet_raw)

                key = (from_doc_id, None, neutral)
                if key in seen:
                    continue
                seen.add(key)

                all_citations.append(
                    {
                        "from_document_id": from_doc_id,
                        "neutral_citation": neutral,
                        "title": hit.get("caseName"),
                        "court_code": court_code,
                        "decision_date": hit.get("dateFiled"),
                        "coram": [],
                        "para": None,
                        "raw": neutral,
                        "context": context,
                        "canonical_url": _full_web_url(hit.get("absolute_url")),
                    }
                )
                if len(all_citations) >= max_items:
                    break

            next_url = page.get("next")

        return {
            "status": "resolved",
            "document_id": doc_meta.get("id"),
            "document": doc_meta,
            "total": total or len(all_citations),
            "citations": all_citations,
        }
