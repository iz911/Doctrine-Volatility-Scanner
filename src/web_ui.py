"""Minimal, zero-dependency local web viewer for Doctrine Volatility Scanner.

Serves a lean progressive-disclosure UI on 127.0.0.1 for browsing frozen
2024-2026 watchlists offline and running live assessments / watchlist refreshes
against the remote Azure OpenCourt MCP endpoint (https://opencourt.isaaclu.com/mcp).
"""

from __future__ import annotations

import argparse
import io
import json
import os
import re
import threading
import webbrowser
from contextlib import redirect_stdout
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path
from typing import Any, Dict, List, Optional, Tuple
from urllib.parse import urlparse

from check_watchlists import check_year_watchlist
from doctrine_volatility import assess_doctrine_volatility
from opencourt_client import DEFAULT_OPENCOURT_MCP_URL, OpenCourtClient, load_env, validate_azure_mcp_url

ROOT = Path(__file__).resolve().parent.parent
WATCHLISTS_DIR = ROOT / "watchlists"
MANIFEST_PATH = WATCHLISTS_DIR / "manifest.json"
INDEX_HTML_PATH = Path(__file__).resolve().parent / "ui" / "index.html"

SECTION_RE = re.compile(r"^###\s+#(\d+)\s+[—\-]\s+(.+?)\s*$")
CIT_BULLET_RE = re.compile(
    r"^\s*-\s+`([^`]+)`\s+at\s+`([^`]+)`\s+\(([^,]+),\s+`([^`]+)`(?:\s+\[([^\]]+)\])?\)\s+\[link\]\(([^)]+)\):\s+\"(.*)\"\s*$"
)
TIER_HEADER_RE = re.compile(r"^-\s+\*\*([^*]+?)\s+\(`([^`]+)`\):\*\*\s*(.*)$")


def _level_label(level: int) -> str:
    labels = {
        1: "Critical Volatility",
        2: "High Volatility",
        3: "Moderate / Watchlist",
        4: "Low Volatility",
        5: "Settled / Stable",
    }
    return labels.get(level, f"Level {level}")


def _parse_kv_backticks(raw: str) -> Dict[str, Any]:
    out: Dict[str, Any] = {}
    for k, v in re.findall(r"([A-Za-z0-9_]+)=([^,\s`]+)", raw):
        try:
            out[k] = float(v) if "." in v else int(v)
        except ValueError:
            out[k] = v
    return out


def _parse_citation_line(line: str) -> Optional[Dict[str, Any]]:
    m = CIT_BULLET_RE.match(line)
    if not m:
        return None
    neutral, para, date_str, court, badge_extra, url, quote = m.groups()
    return {
        "neutral_citation": neutral.strip(),
        "para": None if para.strip() == "None" else para.strip(),
        "date": date_str.strip(),
        "court": court.strip(),
        "five_judge": bool(badge_extra and "5-judge" in badge_extra.lower()),
        "url": url.strip(),
        "quote": quote.strip(),
    }


def _parse_shortlist_markdown(md_path: Path) -> Dict[str, Dict[str, Any]]:
    """Parse watchlists/{year}_shortlist.md keyed by doctrine id."""
    if not md_path.exists():
        return {}

    lines = md_path.read_text(encoding="utf-8").splitlines()
    sections: List[Tuple[int, str, List[str]]] = []
    cur_rank: Optional[int] = None
    cur_title = ""
    cur_lines: List[str] = []

    for line in lines:
        m = SECTION_RE.match(line)
        if m:
            if cur_rank is not None:
                sections.append((cur_rank, cur_title, cur_lines))
            cur_rank = int(m.group(1))
            cur_title = m.group(2).strip()
            cur_lines = []
        elif cur_rank is not None:
            cur_lines.append(line)
    if cur_rank is not None:
        sections.append((cur_rank, cur_title, cur_lines))

    parsed: Dict[str, Dict[str, Any]] = {}
    for rank, title, sec_lines in sections:
        item_id = ""
        score_label = ""
        tier_breakdown: Dict[str, float] = {}
        counts: Dict[str, Any] = {}
        confidence_level = "unverified"
        confidence_note = ""
        assessment_note = ""
        signals: List[Dict[str, Any]] = []
        outcome: Dict[str, Any] = {
            "status": "OPEN",
            "forward_window": None,
            "new_sgca": 0,
            "new_lower": 0,
            "resolving_case": None,
            "outcome_notes": None,
            "subsequent_citations": [],
        }

        mode = "meta"
        current_signal: Optional[Dict[str, Any]] = None
        in_subseq = False

        for line in sec_lines:
            stripped = line.strip()
            if not stripped or stripped == "---":
                continue

            if stripped.startswith("#### Chunks & Signals"):
                mode = "signals"
                in_subseq = False
                continue
            if stripped.startswith("#### Resolving Case"):
                mode = "outcome"
                current_signal = None
                in_subseq = False
                continue

            if mode == "meta":
                if stripped.startswith("- **ID:**"):
                    m_id = re.search(r"\*\*ID:\*\*\s*`([^`]+)`", stripped)
                    if m_id:
                        item_id = m_id.group(1).strip()
                elif stripped.startswith("- **Score:**"):
                    m_lbl = re.search(r"\*\*(Level\s+\d+[^*]*)\*\*", stripped)
                    if m_lbl:
                        score_label = m_lbl.group(1).strip()
                elif stripped.startswith("- **Tier Breakdown:**"):
                    tier_breakdown = _parse_kv_backticks(stripped)
                elif stripped.startswith("- **Deterministic Counts:**"):
                    counts = _parse_kv_backticks(stripped)
                elif stripped.startswith("- **Attribution Confidence:**"):
                    m_conf = re.search(r"\*\*Attribution Confidence:\*\*\s*`([^`]+)`\s*[—\-]?\s*(.*)$", stripped)
                    if m_conf:
                        confidence_level = m_conf.group(1).strip()
                        confidence_note = m_conf.group(2).strip()
                elif stripped.startswith("- **Snapshot Assessment Note:**"):
                    assessment_note = stripped.split(":**", 1)[1].strip()

            elif mode == "signals":
                tm = TIER_HEADER_RE.match(stripped)
                if tm:
                    label, pts, summary = tm.groups()
                    current_signal = {
                        "label": label.strip(),
                        "points": pts.strip(),
                        "summary": summary.strip(),
                        "citations": [],
                    }
                    signals.append(current_signal)
                    continue
                cit = _parse_citation_line(line)
                if cit and current_signal is not None:
                    current_signal["citations"].append(cit)

            elif mode == "outcome":
                if stripped.startswith("- **Status:**"):
                    outcome["status"] = stripped.split(":**", 1)[1].strip().strip("`")
                elif stripped.startswith("- **Forward Window Checked:**"):
                    outcome["forward_window"] = stripped.split(":**", 1)[1].strip().strip("`")
                elif stripped.startswith("- **New SGCA Citations:**"):
                    m_sgca = re.search(r"\*\*New SGCA Citations:\*\*\s*`(\d+)`", stripped)
                    m_low = re.search(r"\*\*New Lower-Court Citations:\*\*\s*`(\d+)`", stripped)
                    if m_sgca:
                        outcome["new_sgca"] = int(m_sgca.group(1))
                    if m_low:
                        outcome["new_lower"] = int(m_low.group(1))
                elif stripped.startswith("- **Resolving Case:**"):
                    val = stripped.split(":**", 1)[1].strip()
                    outcome["resolving_case"] = val
                elif stripped.startswith("- **Outcome Notes:**") or stripped.startswith("- **Notes:**"):
                    val = stripped.split(":**", 1)[1].strip()
                    outcome["outcome_notes"] = val
                elif stripped.startswith("- **New Subsequent Citations Observed:**"):
                    in_subseq = True
                elif in_subseq:
                    cit = _parse_citation_line(line)
                    if cit:
                        outcome["subsequent_citations"].append(cit)

        if item_id:
            parsed[item_id] = {
                "rank": rank,
                "section_title": title,
                "score_label": score_label,
                "tier_breakdown": tier_breakdown,
                "counts": counts,
                "attribution_confidence": {
                    "confidence_level": confidence_level,
                    "note": confidence_note,
                },
                "assessment_note": assessment_note,
                "signals": signals,
                "outcome": outcome,
            }
    return parsed


def load_watchlists_payload() -> Dict[str, Any]:
    """Load manifest.json enriched with parsed markdown metadata and trigger snippets."""
    manifest = json.loads(MANIFEST_PATH.read_text(encoding="utf-8"))
    out: Dict[str, Any] = {}
    for year, block in manifest.items():
        md_rel = block.get("markdown_file", "")
        md_details = _parse_shortlist_markdown(ROOT / md_rel) if md_rel else {}
        enriched_items: List[Dict[str, Any]] = []
        for idx, item in enumerate(block.get("items", []), start=1):
            extra = md_details.get(item["id"], {})
            level = int(item.get("baseline_level", 5))
            enriched_items.append(
                {
                    "id": item["id"],
                    "rank": extra.get("rank", idx),
                    "doctrine_title": item["doctrine_title"],
                    "sg_anchors": item.get("sg_anchors", []),
                    "uk_anchors": item.get("uk_anchors", []),
                    "baseline_raw_score": item.get("baseline_raw_score", 0.0),
                    "baseline_level": level,
                    "level_label": _level_label(level),
                    "tier_breakdown": extra.get("tier_breakdown", {}),
                    "counts": extra.get("counts", {}),
                    "attribution_confidence": extra.get(
                        "attribution_confidence",
                        {"confidence_level": "unverified", "note": ""},
                    ),
                    "assessment_note": extra.get("assessment_note", ""),
                    "signals": extra.get("signals", []),
                    "outcome": extra.get("outcome", {"status": "OPEN", "subsequent_citations": []}),
                }
            )
        out[year] = {
            "snapshot_date": block["snapshot_date"],
            "markdown_file": block["markdown_file"],
            "items": enriched_items,
        }
    return out


def _get_connection_status() -> Dict[str, Any]:
    env_vars = load_env(ROOT / ".env")
    raw_url = (
        os.environ.get("OPENCOURT_MCP_URL")
        or env_vars.get("OPENCOURT_MCP_URL")
        or os.environ.get("OPENCOURT_BASE_URL")
        or env_vars.get("OPENCOURT_BASE_URL")
        or DEFAULT_OPENCOURT_MCP_URL
    )
    try:
        mcp_url = validate_azure_mcp_url(raw_url)
    except ValueError:
        mcp_url = DEFAULT_OPENCOURT_MCP_URL
    api_key = os.environ.get("OPENCOURT_API_KEY") or env_vars.get("OPENCOURT_API_KEY")
    return {
        "mcp_url": mcp_url,
        "api_key_configured": bool(api_key and not api_key.startswith("<your-")),
        "years": sorted(json.loads(MANIFEST_PATH.read_text(encoding="utf-8")).keys(), reverse=True),
    }


def _parse_para_ranges_payload(raw_ranges: Any) -> Optional[Dict[str, Tuple[int, int]]]:
    if not raw_ranges:
        return None
    if isinstance(raw_ranges, dict):
        parsed: Dict[str, Tuple[int, int]] = {}
        for anchor, bounds in raw_ranges.items():
            if isinstance(bounds, (list, tuple)) and len(bounds) == 2:
                parsed[str(anchor).strip()] = (int(bounds[0]), int(bounds[1]))
        return parsed or None
    if isinstance(raw_ranges, str):
        parsed = {}
        for entry in [x.strip() for x in raw_ranges.split(",") if x.strip()]:
            if ":" not in entry:
                raise ValueError(f"Invalid paragraph range {entry!r}; expected 'CITATION:START-END'.")
            anchor, span = entry.rsplit(":", 1)
            parts = span.split("-", 1)
            start = int(parts[0].strip())
            end = int(parts[1].strip()) if len(parts) > 1 else start
            parsed[anchor.strip()] = (min(start, end), max(start, end))
        return parsed or None
    return None


class DoctrineUIHandler(BaseHTTPRequestHandler):
    """HTTP handler serving the minimal progressive-disclosure UI and JSON APIs."""

    server_version = "DoctrineVolatilityUI/1.0"

    def log_message(self, format: str, *args: Any) -> None:
        return

    def _send_json(self, status: int, payload: Any) -> None:
        body = json.dumps(payload, ensure_ascii=False).encode("utf-8")
        self.send_response(status)
        self.send_header("Content-Type", "application/json; charset=utf-8")
        self.send_header("Content-Length", str(len(body)))
        self.send_header("Cache-Control", "no-store")
        self.end_headers()
        self.wfile.write(body)

    def _send_html(self, html_path: Path) -> None:
        if not html_path.exists():
            self._send_json(404, {"error": "UI template not found."})
            return
        body = html_path.read_bytes()
        self.send_response(200)
        self.send_header("Content-Type", "text/html; charset=utf-8")
        self.send_header("Content-Length", str(len(body)))
        self.send_header("Cache-Control", "no-store")
        self.end_headers()
        self.wfile.write(body)

    def _read_json_body(self) -> Dict[str, Any]:
        length = int(self.headers.get("Content-Length") or 0)
        if length <= 0 or length > 1_000_000:
            return {}
        raw = self.rfile.read(length).decode("utf-8", errors="replace")
        return json.loads(raw) if raw.strip() else {}

    def do_GET(self) -> None:
        path = urlparse(self.path).path
        if path in ("/", "/index.html"):
            self._send_html(INDEX_HTML_PATH)
        elif path == "/api/status":
            self._send_json(200, _get_connection_status())
        elif path == "/api/watchlists":
            try:
                self._send_json(200, load_watchlists_payload())
            except Exception as exc:
                self._send_json(500, {"error": str(exc)})
        else:
            self._send_json(404, {"error": f"Unknown route: {path}"})

    def do_POST(self) -> None:
        path = urlparse(self.path).path
        try:
            body = self._read_json_body()
        except Exception as exc:
            self._send_json(400, {"error": f"Invalid JSON request: {exc}"})
            return

        if path == "/api/assess":
            sg = [str(x).strip() for x in (body.get("sg_anchors") or []) if str(x).strip()]
            uk = [str(x).strip() for x in (body.get("uk_anchors") or []) if str(x).strip()]
            if not sg and not uk:
                self._send_json(400, {"error": "Provide at least one Singapore or UK anchor citation."})
                return
            cutoff = (body.get("cutoff_date") or "").strip() or None
            has_local_split = bool(body.get("has_local_split"))
            keywords = [str(x).strip() for x in (body.get("doctrine_keywords") or []) if str(x).strip()] or None
            try:
                para_ranges = _parse_para_ranges_payload(body.get("anchor_para_ranges"))
            except ValueError as exc:
                self._send_json(400, {"error": str(exc)})
                return

            status = _get_connection_status()
            if not status["api_key_configured"]:
                self._send_json(
                    400,
                    {
                        "error": (
                            "OPENCOURT_API_KEY is not configured in .env or environment. "
                            "Add it to run live assessments against https://opencourt.isaaclu.com/mcp."
                        )
                    },
                )
                return

            try:
                client = OpenCourtClient(env_path=ROOT / ".env")
                result = assess_doctrine_volatility(
                    sg_anchors=sg,
                    uk_anchors=uk,
                    cutoff_date=cutoff,
                    has_local_split=has_local_split,
                    doctrine_keywords=keywords,
                    anchor_para_ranges=para_ranges,
                    client=client,
                )
                self._send_json(200, result)
            except Exception as exc:
                self._send_json(502, {"error": f"OpenCourt MCP request failed: {exc}"})

        elif path == "/api/check-watchlist":
            year = str(body.get("year") or "").strip()
            manifest = json.loads(MANIFEST_PATH.read_text(encoding="utf-8"))
            if year not in manifest:
                self._send_json(400, {"error": f"Unknown watchlist year: {year!r}"})
                return
            status = _get_connection_status()
            if not status["api_key_configured"]:
                self._send_json(
                    400,
                    {
                        "error": (
                            "OPENCOURT_API_KEY is not configured in .env or environment. "
                            "Add it to check live updates from https://opencourt.isaaclu.com/mcp."
                        )
                    },
                )
                return
            try:
                client = OpenCourtClient(env_path=ROOT / ".env")
                buf = io.StringIO()
                with redirect_stdout(buf):
                    res = check_year_watchlist(client, year, manifest[year])
                self._send_json(200, res)
            except Exception as exc:
                self._send_json(502, {"error": f"OpenCourt MCP watchlist check failed: {exc}"})

        else:
            self._send_json(404, {"error": f"Unknown route: {path}"})


def main() -> None:
    parser = argparse.ArgumentParser(description="Launch the minimal local Doctrine Volatility Scanner UI.")
    parser.add_argument("--host", default="127.0.0.1", help="Local bind host (default: 127.0.0.1)")
    parser.add_argument("--port", type=int, default=8765, help="Local bind port (default: 8765)")
    parser.add_argument("--no-open", action="store_true", help="Do not open the browser automatically")
    args = parser.parse_args()

    server = ThreadingHTTPServer((args.host, args.port), DoctrineUIHandler)
    url = f"http://{args.host}:{args.port}"
    print(f"Doctrine Volatility Scanner UI running at {url} (Ctrl+C to stop)")

    if not args.no_open:
        threading.Timer(0.4, lambda: webbrowser.open(url)).start()

    try:
        server.serve_forever()
    except KeyboardInterrupt:
        print("\nShutting down.")
    finally:
        server.server_close()


if __name__ == "__main__":
    main()
