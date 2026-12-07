"""Remote HTTPS Azure OpenCourt MCP client using Python stdlib only."""

from __future__ import annotations

import ipaddress
import json
import os
import urllib.parse
import urllib.request
from pathlib import Path
from typing import Any, Dict, List, Optional

DEFAULT_OPENCOURT_MCP_URL: str = "https://opencourt.isaaclu.com/mcp"


def load_env(env_path: Optional[Path] = None) -> Dict[str, str]:
    """Load key-value pairs from .env in the repository root without printing secrets."""
    if env_path is None:
        env_path = Path(__file__).resolve().parent.parent / ".env"
    env_vars: Dict[str, str] = {}
    if env_path.exists():
        for raw_line in env_path.read_text(encoding="utf-8").splitlines():
            line = raw_line.strip()
            if not line or line.startswith("#") or "=" not in line:
                continue
            key, val = line.split("=", 1)
            env_vars[key.strip()] = v_clean(val)
    return env_vars


def v_clean(val: str) -> str:
    return val.strip().strip('"').strip("'")


def _is_public_host(host: str) -> bool:
    """Return True only for public hostnames or globally routable IP addresses."""
    if not host:
        return False
    try:
        return ipaddress.ip_address(host).is_global
    except ValueError:
        labels = host.rstrip(".").split(".")
        return len(labels) >= 2 and all(labels) and labels[-1] not in {"local", "internal", "arpa"}


def validate_azure_mcp_url(raw_url: Optional[str]) -> str:
    """Validate that the configured OpenCourt MCP endpoint is a public remote HTTPS URL."""
    if not raw_url or not raw_url.strip():
        raise ValueError(
            "Missing OpenCourt Azure MCP URL. Set OPENCOURT_MCP_URL=https://opencourt.isaaclu.com/mcp "
            "or pass --url."
        )
    normalized = raw_url.strip().rstrip("/")
    if not normalized.endswith("/mcp"):
        normalized = f"{normalized}/mcp"

    parsed = urllib.parse.urlparse(normalized)
    if parsed.scheme.lower() != "https":
        raise ValueError(
            f"OpenCourt MCP URL must use HTTPS (got {parsed.scheme!r}). "
            "Set OPENCOURT_MCP_URL=https://opencourt.isaaclu.com/mcp."
        )
    host = (parsed.hostname or "").lower()
    if not _is_public_host(host):
        raise ValueError(
            f"OpenCourt MCP URL must point to a public remote host (got host={host!r}). "
            "Set OPENCOURT_MCP_URL=https://opencourt.isaaclu.com/mcp."
        )
    return normalized


class OpenCourtClient:
    """Stateless JSON-RPC 2.0 client requiring a remote HTTPS Azure OpenCourt MCP endpoint."""

    def __init__(
        self,
        url: Optional[str] = None,
        api_key: Optional[str] = None,
        timeout: int = 45,
        env_path: Optional[Path] = None,
    ):
        env_vars = load_env(env_path)
        raw_url = (
            url
            or os.environ.get("OPENCOURT_MCP_URL")
            or env_vars.get("OPENCOURT_MCP_URL")
            or os.environ.get("OPENCOURT_BASE_URL")
            or env_vars.get("OPENCOURT_BASE_URL")
            or DEFAULT_OPENCOURT_MCP_URL
        )
        self.url = validate_azure_mcp_url(raw_url)
        self.api_key = api_key or os.environ.get("OPENCOURT_API_KEY") or env_vars.get("OPENCOURT_API_KEY")
        if not self.api_key:
            raise RuntimeError("OPENCOURT_API_KEY not found in environment or .env")
        self.timeout = timeout
        self._req_id = 0

    def _headers(self) -> Dict[str, str]:
        return {
            "Content-Type": "application/json",
            "Accept": "application/json, text/event-stream",
            "Authorization": f"Bearer {self.api_key}",
        }

    def _parse_response(self, raw_body: str) -> Dict[str, Any]:
        text = raw_body.strip()
        if text.startswith("{"):
            return json.loads(text)
        last_payload: Optional[Dict[str, Any]] = None
        for line in text.splitlines():
            if line.startswith("data: "):
                last_payload = json.loads(line[6:])
        if last_payload is not None:
            return last_payload
        raise ValueError(f"Unrecognized MCP response format: {text[:200]}")

    def call_tool(self, name: str, arguments: Dict[str, Any]) -> Dict[str, Any]:
        """Call an OpenCourt MCP tool and parse its JSON text payload."""
        self._req_id += 1
        payload = json.dumps(
            {
                "jsonrpc": "2.0",
                "id": self._req_id,
                "method": "tools/call",
                "params": {"name": name, "arguments": arguments},
            }
        ).encode("utf-8")
        req = urllib.request.Request(self.url, data=payload, headers=self._headers(), method="POST")
        with urllib.request.urlopen(req, timeout=self.timeout) as resp:
            rpc = self._parse_response(resp.read().decode("utf-8", errors="replace"))
        if "error" in rpc:
            raise RuntimeError(f"MCP error for {name}: {rpc['error']}")
        content = rpc.get("result", {}).get("content", [])
        if not content:
            return {}
        text = content[0].get("text", "")
        if not text:
            return {}
        try:
            return json.loads(text)
        except json.JSONDecodeError:
            return {"raw_text": text}

    def resolve_case(self, citation: str, jurisdiction: str = "SG") -> Dict[str, Any]:
        """Resolve a citation or case name via resolve_citation."""
        return self.call_tool("resolve_citation", {"citation": citation, "jurisdiction": jurisdiction})

    def fetch_all_inbound_citations(
        self, citation: str, jurisdiction: str = "SG", max_items: int = 150
    ) -> Dict[str, Any]:
        """Paginate get_case_citations(direction='in') and deduplicate citing spans."""
        page_size = 50
        offset = 0
        all_citations: List[Dict[str, Any]] = []
        seen = set()
        meta: Dict[str, Any] = {}

        while len(all_citations) < max_items:
            res = self.call_tool(
                "get_case_citations",
                {
                    "citation": citation,
                    "direction": "in",
                    "limit": min(page_size, max_items - len(all_citations)),
                    "offset": offset,
                    "jurisdiction": jurisdiction,
                },
            )
            if not meta:
                meta = {
                    "status": res.get("status"),
                    "document_id": res.get("document_id"),
                    "document": res.get("document"),
                    "total": res.get("total", 0),
                }
            batch = res.get("citations") or []
            if not batch:
                break
            for item in batch:
                key = (
                    item.get("from_document_id"),
                    item.get("para"),
                    item.get("raw"),
                )
                if key not in seen:
                    seen.add(key)
                    all_citations.append(item)
            offset += len(batch)
            total = res.get("total", 0)
            if offset >= total or len(batch) < page_size:
                break

        meta["citations"] = all_citations
        return meta
