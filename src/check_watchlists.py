"""Double-tap deterministic watchlist monitor (Azure OpenCourt MCP, zero LLM tokens).

Reads `watchlists/manifest.json` and checks OpenCourt for any NEW Singapore
judgments citing a shortlisted anchor strictly after its `snapshot_date`.
"""

from __future__ import annotations

import argparse
import json
from pathlib import Path
from typing import Any, Dict, List

from opencourt_client import OpenCourtClient

ROOT = Path(__file__).resolve().parent.parent
MANIFEST_PATH = ROOT / "watchlists" / "manifest.json"


def _is_sg_citation(cit: Dict[str, Any]) -> bool:
    doc_id = (cit.get("from_document_id") or "").lower()
    court = (cit.get("court_code") or "").upper()
    return doc_id.startswith("sg:") or court.startswith("SG")


def check_year_watchlist(client: OpenCourtClient, year: str, block: Dict[str, Any]) -> Dict[str, Any]:
    snapshot_date = block["snapshot_date"]
    items = block["items"]
    results: List[Dict[str, Any]] = []

    print(f"\n================ WATCHLIST {year} (snapshot_date = {snapshot_date}, file = {block['markdown_file']}) ================")
    for item in items:
        seen = set()
        new_cites: List[Dict[str, Any]] = []

        for jur, anchors in (("SG", item["sg_anchors"]), ("UK", item["uk_anchors"])):
            for cit in anchors:
                res = client.fetch_all_inbound_citations(cit, jurisdiction=jur, max_items=150)
                for c in res.get("citations") or []:
                    d = c.get("decision_date")
                    if not (_is_sg_citation(c) and d and d > snapshot_date):
                        continue
                    key = (c.get("from_document_id"), c.get("para"), c.get("raw"))
                    if key in seen:
                        continue
                    seen.add(key)
                    court = (c.get("court_code") or "").upper()
                    coram = c.get("coram") or []
                    new_cites.append(
                        {
                            "neutral_citation": c.get("neutral_citation") or c.get("from_document_id"),
                            "title": c.get("title"),
                            "decision_date": d,
                            "court_code": court,
                            "is_five_judge_coram": court in ("SGCA", "SGCA(I)") and len(coram) >= 5,
                            "para": c.get("para"),
                            "canonical_url": c.get("canonical_url"),
                            "anchor": cit,
                            "context": (c.get("context") or "").replace("\n", " "),
                        }
                    )

        new_cites.sort(key=lambda x: (x["decision_date"], x["neutral_citation"]), reverse=True)
        sgca_cites = [c for c in new_cites if c["court_code"] in ("SGCA", "SGCA(I)")]
        lower_cites = [c for c in new_cites if c["court_code"] not in ("SGCA", "SGCA(I)")]

        if sgca_cites:
            badge = "RED ALERT (New SGCA)"
        elif lower_cites:
            badge = "YELLOW ALERT (New Lower-Court)"
        else:
            badge = "NO CHANGE"

        print(
            f"  [{badge:30s}] {item['id']:18s} | base={item['baseline_raw_score']:5.2f} (L{item['baseline_level']}) "
            f"| new_sgca={len(sgca_cites)} new_lower={len(lower_cites)} | {item['doctrine_title'][:60]}"
        )
        for c in (sgca_cites + lower_cites)[:3]:
            five_tag = " [5-JUDGE SGCA]" if c["is_five_judge_coram"] else ""
            print(
                f"      -> {c['neutral_citation']} ({c['decision_date']}, {c['court_code']}{five_tag}, p.{c['para']}) "
                f"{c.get('canonical_url') or ''}"
            )
            print(f"         \"{c['context']}\"")

        results.append(
            {
                "id": item["id"],
                "badge": badge,
                "new_sgca_count": len(sgca_cites),
                "new_lower_count": len(lower_cites),
                "new_citations": new_cites,
            }
        )

    return {"year": year, "snapshot_date": snapshot_date, "results": results}


def main() -> None:
    parser = argparse.ArgumentParser(description="Deterministic double-tap watchlist monitor (Azure OpenCourt MCP).")
    parser.add_argument("--year", choices=["2024", "2025", "2026"], default=None, help="Specific watchlist year")
    parser.add_argument("--all", action="store_true", help="Check all watchlist years (default if --year omitted)")
    parser.add_argument("--url", default=None, help="Azure OpenCourt MCP HTTPS URL (overrides OPENCOURT_MCP_URL)")
    parser.add_argument("--json", action="store_true", help="Print JSON summary at the end")
    args = parser.parse_args()

    manifest = json.loads(MANIFEST_PATH.read_text(encoding="utf-8"))
    years = [args.year] if args.year else sorted(manifest.keys())

    client = OpenCourtClient(url=args.url, timeout=45)
    summary = [check_year_watchlist(client, y, manifest[y]) for y in years]

    if args.json:
        print("\n=== JSON SUMMARY ===")
        print(json.dumps(summary, indent=2, ensure_ascii=False))


if __name__ == "__main__":
    main()
