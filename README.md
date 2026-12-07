# Doctrine Volatility Scanner

A stateless, zero-dependency Python toolkit, **localhost HTML viewer**, and longitudinal empirical watchlist for detecting **common-law doctrinal volatility** in Singapore before a rule is formally overruled. It can be adapted to be applied for other jurisdictions as well, like the US or UK.

> **Prefer a visual view over raw `.md` files?** Run `python src/web_ui.py` to open the **localhost HTML interface** ([`src/ui/index.html`](src/ui/index.html)) in your browser—it lets you explore the 2024–2026 watchlists, score breakdowns, and verbatim case quotes cleanly without reading Markdown tables or JSON output.

![Doctrine Volatility Scanner — Localhost HTML Interface](docs/assets/ui-preview.png)

---

## Purpose

Judges rarely announce out loud that a settled precedent is about to fall. Long before a five-judge Court of Appeal formally overrules a doctrine, warning signals accumulate across the citation graph:
- **Cross-jurisdictional divergence shocks** where the UK Supreme Court (`UKSC`) departs from or criticizes a shared common-law rule that Singapore lower courts still apply.
- **Court-hierarchy ceilings** where a rule rests only on High Court (`SGHC` / `SGHC(A)`) authority or split local lines of authority rather than a settled Court of Appeal (`SGCA`) ruling.
- **Apex court attention & judicial hesitation** where `SGCA` benches (especially 5-judge corams) repeatedly cite a doctrine, flag "open questions", confine it to its facts, or express doubt.

This repository scores any Singapore legal doctrine on a deterministic + optional NLP scale from **Level 1 (Critical Volatility)** to **Level 5 (Settled / Stable)**, pairs every point awarded with **verbatim case snippets, pinpoints, and eLitigation/UKSC URLs**, reports an **`attribution_confidence`** metric for multi-holding judgments, and tracks frozen 2024–2026 watchlists forward over time.

This repository can be adapted to scan UK and US legal doctrines for volatility as well. See "Option B" below for some tips on how to do so. 

---

## How the Pipeline Works

The engine in [`src/doctrine_volatility.py`](src/doctrine_volatility.py) is **100% stateless** (no mutable module globals, no local database or disk cache) and separates deterministic citation-graph computation from an optional, isolated LLM/NLP gate:

```mermaid
flowchart TD
    Q["Query<br/>(sg_anchors, uk_anchors, cutoff_date,<br/>doctrine_keywords, anchor_para_ranges)"] --> R["1. Anchor Resolution<br/>resolve_case() -> court_code, decision_date"]
    R --> G["2. Inbound SG Citation Graph & Freeze<br/>fetch_all_inbound_citations()<br/>Filter: SG courts & decision_date < cutoff_date"]
    G --> D["3. Relevance Filter & Deterministic Signals<br/>- Tag spans: on_doctrine / off_doctrine / unverified<br/>- Exclude off-doctrine spans upstream<br/>- UKSC shock, hierarchy ceiling, SGCA & 5J coram counts<br/>- Build compact nlp_review_queue"]
    D --> N{"4. Optional Isolated NLP / LLM Gate"}
    N -- "Host LLM supplies NLPAssessment" --> L["LLM-Verified Tone & SGCA Resolution Gate<br/>(explicit doubt, soft hesitation, distinguish, uk_shock_status)"]
    N -- "No LLM (zero-token fallback)" --> F["Deterministic Regex & Pinpoint Fallback"]
    L --> S["5. 3-Tier Scorer & Attribution Confidence<br/>50 / 30 / 20 weighting -> Level 1–5 + Verbatim JSON"]
    F --> S
```

1. **Anchor Resolution:** Resolves each Singapore (`--sg`) and optional UK (`--uk`) anchor citation to its court level (`SGCA`, `SGHC(A)`, `SGHC`, `UKSC`, etc.) and decision date.
2. **Inbound SG Citation Graph & Temporal Freeze:** Fetches all inbound citations to the anchors, deduplicates by `(from_document_id, para, raw)`, keeps Singapore courts only, and applies a strict `< cutoff_date` bound for point-in-time historical backtesting.
3. **Multi-Holding Relevance Filtering & Structural Signals:** When `--keywords` and/or `--para` pinpoint ranges are provided, off-doctrine citations (for example, citing a multi-holding landmark case on a separate procedural issue) are excluded upstream before computing UKSC shock counts, hierarchy ceiling risk, and SGCA / 5-judge coram attention.
4. **Optional Isolated NLP / LLM Gate:** A host LLM can review the compact `nlp_review_queue` (typically 0–5 snippets) to judge judicial doubt, hesitation, distinguishing/confinement, and whether the SGCA has already resolved a UK divergence (`uk_shock_status`). When run standalone from the CLI without an LLM, a deterministic regex fallback runs with zero LLM tokens.
5. **3-Tier Composite Score & Attribution Confidence:** Combines Tier 1 (Explicit Doubt & Unsettled UK Shock, 50 pts max), Tier 2 (Soft Hesitation & Distinguishing/Confinement, 30 pts max), and Tier 3 (Hierarchy Ceiling & Apex Attention, 20 pts max) into **Volatility Levels 1–5**, alongside `attribution_confidence` (`high`, `medium`, `low`, or `unverified`) and verbatim explainability evidence.

For the full schema and formulas, see [Data Pipeline & MCP Spec](docs/data_pipeline.md) and [Metrics Reference](docs/metrics_reference.md).

---

## Prerequisites & Data Backend

### Option A (Recommended): Hosted OpenCourt MCP
Out of the box, [`src/opencourt_client.py`](src/opencourt_client.py) connects over HTTPS to the Azure-hosted **OpenCourt MCP** access point:
- **Endpoint:** `https://opencourt.isaaclu.com/mcp`
- **Requirement:** Access to OpenCourt MCP and a valid `OPENCOURT_API_KEY`.

### Option B (Included Experimental Adapters): US CourtListener & UK TNA Find Case Law
If you want to apply this scoring framework outside Singapore—or experiment without OpenCourt MCP—the repository also includes stdlib-only adapters in [`src/adapters/`](src/adapters/__init__.py) implementing the same `CaseLawBackend` interface (`resolve_case`, `fetch_all_inbound_citations`):

| Capability | OpenCourt MCP (SG + UK) | US CourtListener API v4 (`--backend courtlistener`) | UK TNA Find Case Law (`--backend tna`) |
|---|---|---|---|
| **Jurisdiction Covered** | Singapore + UKSC | United States (Federal & State) | United Kingdom (UKSC, EWCA, EWHC, Tribunals) |
| **Auth / Key** | `OPENCOURT_API_KEY` | Free `COURTLISTENER_API_TOKEN` | No key (Open Justice Licence; 1,000 req / 5 min) |
| **Inbound Citation Graph** | Native indexed graph + exact spans | Eyecite cluster lookup + `cites:(<cluster_id>)` search | Atom full-text query (`atom.xml`) + `/data.xml` match |
| **Paragraph Pinpoints (`--para`)** | Yes (`para` per citing span) | No (`para: None`; uses search snippet) | Yes when `/data.xml` is fetched (capped by `max_xml_fetches`) |
| **5-Judge Coram Detection** | Yes (`coram` array) | No (`coram: []`) | No (`coram: []`) |
| **Singapore Watchlists Support** | **Full** | None (US corpus only) | None (UK corpus only) |

```bash
# US example (requires COURTLISTENER_API_TOKEN in .env or environment)
python src/doctrine_volatility.py --backend courtlistener --primary "576 U.S. 644" --cutoff 2025-01-01

# UK example (no API key required; polite rate-limited XML fetches)
python src/doctrine_volatility.py --backend tna --primary "[2022] UKSC 34" --cutoff 2026-12-07
```

### Option C (Alternative): Build Your Own SG & UK Retrieval Layer
This repository is a scoring and monitoring client—it does **not** bundle a local corpus of judgments. If you want Singapore coverage without OpenCourt MCP, you will need to build or connect an alternative retrieval layer covering **both Singapore (`SGCA`, `SGHC(A)`, `SGHC`, etc.) and UK (`UKSC` / `UKHL`) case law**—for example:
- A web scraper + citation parser indexing Singapore judgments (e.g. eLitigation) and UK Supreme Court judgments, **or**
- A custom SQL / vector / graph legal database exposing citation resolution and inbound citation lookup.

To plug in your own backend, implement `CaseLawBackend` (same two methods as `OpenCourtClient` in [`src/opencourt_client.py`](src/opencourt_client.py)):
1. `resolve_case(citation: str, jurisdiction: str = "SG") -> dict` — returning `document_id`, `court_code`, `decision_date`, `neutral_citation`, and `canonical_url`.
2. `fetch_all_inbound_citations(citation: str, jurisdiction: str = "SG", max_items: int = 150) -> dict` — returning `citations` with `from_document_id`, `neutral_citation`, `court_code`, `decision_date`, `coram`, `para`, `raw`, `context`, and `canonical_url`.

---

## Setup & Quickstart

Requires **Python 3.9+** and **zero third-party Python packages** (stdlib only).

### 1. Clone and Configure `.env`
```bash
git clone <your-repo-url>
cd "Doctrine Volatility Scanner"
cp .env.example .env
```

Edit `.env` and add your OpenCourt API key (`OPENCOURT_MCP_URL` defaults automatically to `https://opencourt.isaaclu.com/mcp` if omitted, or can be overridden via `.env`, environment variables, or `--url`):
```env
OPENCOURT_MCP_URL=https://opencourt.isaaclu.com/mcp
OPENCOURT_API_KEY=<your-opencourt-api-key>
```
> **Note:** [`src/opencourt_client.py`](src/opencourt_client.py) requires a public `https://` OpenCourt MCP endpoint.

### 2. Assess Any Singapore Doctrine (Stateless JSON Output)
```bash
python src/doctrine_volatility.py \
  --sg "[2013] SGHC 262" \
  --cutoff 2026-12-07
```

Filter multi-holding landmark judgments to a specific doctrine using `--keywords` and `--para`:
```bash
python src/doctrine_volatility.py \
  --sg "[2013] 4 SLR 308" \
  --uk "[2013] UKSC 34" \
  --keywords "veil" "alter ego" "evasion" "pierc" \
  --para "[2013] 4 SLR 308:90-105"
```

### 3. Double-Tap Longitudinal Watchlist Monitor
Check whether any new Singapore Court of Appeal (`RED ALERT`) or lower-court (`YELLOW ALERT`) judgments have cited a shortlisted doctrine since its frozen snapshot date:
```bash
python src/check_watchlists.py --year 2026
# or check all snapshots (2024, 2025, 2026):
python src/check_watchlists.py --all
```

### 4. Localhost HTML Interface (Visual Explorer)
If you are not comfortable reading raw Markdown (`.md`) watchlists or JSON CLI output, launch the built-in **localhost HTML interface** ([`src/web_ui.py`](src/web_ui.py) + [`src/ui/index.html`](src/ui/index.html)):
```bash
python src/web_ui.py
```
This opens a clean, low-stimulation viewer at `http://127.0.0.1:8765` in your browser so you can visually browse the 2024–2026 watchlists, click any doctrine to inspect its Tier 1/2/3 breakdown and verbatim case quotes, and optionally run live assessments or watchlist checks via `https://opencourt.isaaclu.com/mcp` once your `OPENCOURT_API_KEY` is configured (browsing frozen watchlists works completely offline without an API key).

---

## Included Watchlists, Documentation & License

* **Longitudinal Watchlists (Frozen Metrics, Verbatim Trigger Chunks & Outcome Slots):**
  * [2026 Shortlist](watchlists/2026_shortlist.md) — 7 active 2026 doctrines (`< 2026-12-07`), with empty `Resolving Case / Future Outcome` slots for 2027+.
  * [2025 Shortlist](watchlists/2025_shortlist.md) — 10 active 2025 doctrines (`< 2025-12-31`), forward-checked through `2026-12-07`.
  * [2024 Shortlist](watchlists/2024_shortlist.md) — 10 active 2024 doctrines (`< 2024-12-31`), forward-checked through `2026-12-07`.
  * [Manifest JSON](watchlists/manifest.json) — Machine-readable index used by `src/check_watchlists.py`.
* **Architecture & Metrics Documentation:**
  * [Data Pipeline & MCP Spec](docs/data_pipeline.md) — Two-stage deterministic + optional host-LLM architecture.
  * [Metrics Reference](docs/metrics_reference.md) — Legal rationale, formulas, and `attribution_confidence` methodology.
* **License & Attribution:** Copyright © 2026 Isaac Lu. Created and owned by Isaac Lu. Licensed under the [Apache License 2.0](LICENSE); retain [NOTICE](NOTICE) on redistribution.
* **How to Cite / Credit:** `Isaac Lu (2026), Doctrine Volatility Scanner`
