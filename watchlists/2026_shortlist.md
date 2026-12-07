# 2026 Singapore Doctrine Volatility Shortlist

**Snapshot Cutoff:** `< 2026-12-07` (strict point-in-time freeze)  
**Engine:** [`src/doctrine_volatility.py`](../src/doctrine_volatility.py) (`2.3-stateless`)  
**Monitor Command:** `python src/check_watchlists.py --year 2026`  

> This file freezes all metrics, tier breakdowns, and verbatim trigger chunks as of the snapshot date above so future runs can track outcomes without recomputing historical states.

---

## Summary Table

| Rank | ID | Anchors | Raw Score | Level | Confidence (`on`/`off`) | Status | Doctrine |
|---:|---|---|---:|---|---|---|---|
| **1** | `sib_hsbc` | `[2022] UKSC 34` | **33.50** | L3 | `medium` (`3`/`7`) | OPEN | Net asset loss / Ponzi payments & Quincecare damages (SIB v HSBC) |
| **2** | `philipp_quincecare` | `[2024] SGHC 178, [2023] UKSC 25` | **31.50** | L3 | `low` (`2`/`5`) | OPEN | Quincecare duty & APP fraud customer mandate limits (Philipp v Barclays) |
| **3** | `unicredit_asi` | `[2024] UKSC 30` | **31.00** | L3 | `low` (`2`/`3`) | OPEN | Anti-suit injunctions in support of foreign-seated arbitrations (UniCredit) |
| **4** | `brownlie` | `[2021] UKSC 45` | **29.00** | L3 | `low` (`1`/`3`) | OPEN | Tort jurisdiction gateway & presumption of similarity of foreign law (Brownlie) |
| **5** | `hopcraft_fiduciary` | `[2025] UKSC 33` | **29.00** | L3 | `low` (`1`/`1`) | OPEN | Ad hoc fiduciary duty & secret commissions (Wrench v FirstRand / Hopcraft) |
| **6** | `cnx_sia` | `[2022] SGHC 53` | **18.00** | L4 | `low` (`2`/`2`) | OPEN | State Immunity Act s 14(2) two-month privilege on arbitral award leave orders (CNX v CNY) |
| **7** | `clm_crypto` | `[2022] SGHC 46` | **12.00** | L4 | `high` (`7`/`4`) | OPEN | Cryptocurrency as property & interim injunctions against persons unknown (CLM v CLN) |

---

## Shortlisted Issues, Trigger Chunks & Future Outcome Slots

### #1 — Net asset loss / Ponzi payments & Quincecare damages (SIB v HSBC)
- **ID:** `sib_hsbc` | **SG Anchors:** `[]` | **UK Anchors:** `['[2022] UKSC 34']`
- **Score:** **`33.50`** (**Level 3 (Moderate / Watchlist)**)
- **Tier Breakdown:** `explicit_doubt=0.0`, `uk_shock=21.0`, `soft_hesitation=0.0`, `distinguish=0.0`, `hierarchy=12.0`, `apex=0.5`
- **Deterministic Counts:** `total_spans=10`, `on_doctrine=3`, `off_doctrine=7`, `uk_sg=3`, `sgca=1`, `5J=0`, `max_date=2026-08-18`
- **Attribution Confidence:** `medium` — Based on 3 on-doctrine citation span(s); 7/10 unrelated citation(s) (70.0%) were filtered out upstream.
- **Snapshot Assessment Note:** SGCA citations ([2026] SGCA 32, [2025] SGCA 51) addressed liquidator directions and breach-date mitigation, leaving the core SIB net-asset-loss / Ponzi payment principle unresolved at SGCA level.

#### Chunks & Signals That Triggered the Metrics
- **Tier 1 — UK Divergence Shock (`+21.0 pts`):**
  - `[2026] SGCA 32` at `[6]` (2026-07-16, `SGCA`) [link](https://www.elitigation.sg/gd/s/2026_SGCA_32): "NV v TT International Ltd [2012] 2 SLR 213 at [76]; Stanford International Bank Ltd v HSBC Bank plc [2023] AC 761 at [105]). In the absence of any controversy or requirement, it is inappropriate for liquidators to seek cou"
  - `[2024] SGHC 52` at `[29]` (2024-02-26, `SGHC`) [link](https://www.elitigation.sg/gd/s/2024_SGHC_52): "emaining unsecured creditors (see, eg, Stanford International Bank (in liquidation) v HSBC Bank plc [2023] AC 761 at [48])."
  - `[2024] SGHC 46` at `[76]` (2024-02-21, `SGHC`) [link](https://www.elitigation.sg/gd/s/2024_SGHC_46): ", the UK Supreme Court decision of Stanford International Bank Ltd (in liquidation) v HSBC Bank plc [2023] AC 761 (“SIB v HSBC”) would seem, at first blush, to suggest that payments out of a Ponzi scheme are in th"
- **Tier 3 — Hierarchy Ceiling (`+12.0 pts`):** Highest resolved SG anchor court = `none` (`has_local_split=False`).
- **Tier 3 — Apex Attention (`+0.5 pts`):**
  - `[2026] SGCA 32` at `[6]` (2026-07-16, `SGCA`) [link](https://www.elitigation.sg/gd/s/2026_SGCA_32): "NV v TT International Ltd [2012] 2 SLR 213 at [76]; Stanford International Bank Ltd v HSBC Bank plc [2023] AC 761 at [105]). In the absence of any controversy or requirement, it is inappropriate for liquidators to seek cou"

#### Resolving Case / Future Outcome
- **Status:** `OPEN`
- **Resolving Case:** `[TBD]`
- **Decision Date:** `[TBD]`
- **Outcome (Overturned / Departed / Affirmed / Clarified):** `[TBD]`
- **Notes:** `[Leave blank until detected by python src/check_watchlists.py --year 2026]`

---

### #2 — Quincecare duty & APP fraud customer mandate limits (Philipp v Barclays)
- **ID:** `philipp_quincecare` | **SG Anchors:** `['[2024] SGHC 178']` | **UK Anchors:** `['[2023] UKSC 25']`
- **Score:** **`31.50`** (**Level 3 (Moderate / Watchlist)**)
- **Tier Breakdown:** `explicit_doubt=0.0`, `uk_shock=19.0`, `soft_hesitation=0.0`, `distinguish=0.0`, `hierarchy=12.0`, `apex=0.5`
- **Deterministic Counts:** `total_spans=7`, `on_doctrine=2`, `off_doctrine=5`, `uk_sg=2`, `sgca=1`, `5J=0`, `max_date=2026-07-14`
- **Attribution Confidence:** `low` — Based on 2 on-doctrine citation span(s); 5/7 unrelated citation(s) (71.4%) were filtered out upstream.
- **Snapshot Assessment Note:** Philipp was adopted at High Court level in Inter-Pacific [2024] SGHC 178 at [284]-[298]; [2025] SGCA 20 cited Philipp [30] only on contractual T&Cs/mandate compliance without SGCA squarely settling APP-fraud Quincecare scope.

#### Chunks & Signals That Triggered the Metrics
- **Tier 1 — UK Divergence Shock (`+19.0 pts`):**
  - `[2025] SGCA 20` at `[142]` (2025-04-30, `SGCA`) [link](https://www.elitigation.sg/gd/s/2025_SGCA_20): "g their duty of strict compliance with their customer’s mandate (see Philipp v Barclays Bank UK plc [2024] AC 346 at [30]). The T&Cs did this by stipulating clearly that the bank was authorised to act on the instructions "
  - `[2024] SGHC 178` at `[287]` (2024-07-11, `SGHC`) [link](https://www.elitigation.sg/gd/s/2024_SGHC_178): "mer. Subsequently, in the recent decision of the UK Supreme Court in Philipp v Barclays Bank UK plc [2024] AC 346 (“Philipp”), the court had occasion to reconsider the juridical basis of the Quincecare duty, and t"
- **Tier 3 — Hierarchy Ceiling (`+12.0 pts`):** Highest resolved SG anchor court = `SGHC` (`has_local_split=False`).
- **Tier 3 — Apex Attention (`+0.5 pts`):**
  - `[2025] SGCA 20` at `[142]` (2025-04-30, `SGCA`) [link](https://www.elitigation.sg/gd/s/2025_SGCA_20): "g their duty of strict compliance with their customer’s mandate (see Philipp v Barclays Bank UK plc [2024] AC 346 at [30]). The T&Cs did this by stipulating clearly that the bank was authorised to act on the instructions "

#### Resolving Case / Future Outcome
- **Status:** `OPEN`
- **Resolving Case:** `[TBD]`
- **Decision Date:** `[TBD]`
- **Outcome (Overturned / Departed / Affirmed / Clarified):** `[TBD]`
- **Notes:** `[Leave blank until detected by python src/check_watchlists.py --year 2026]`

---

### #3 — Anti-suit injunctions in support of foreign-seated arbitrations (UniCredit)
- **ID:** `unicredit_asi` | **SG Anchors:** `[]` | **UK Anchors:** `['[2024] UKSC 30']`
- **Score:** **`31.00`** (**Level 3 (Moderate / Watchlist)**)
- **Tier Breakdown:** `explicit_doubt=0.0`, `uk_shock=19.0`, `soft_hesitation=0.0`, `distinguish=0.0`, `hierarchy=12.0`, `apex=0.0`
- **Deterministic Counts:** `total_spans=5`, `on_doctrine=2`, `off_doctrine=3`, `uk_sg=2`, `sgca=0`, `5J=0`, `max_date=2025-06-25`
- **Attribution Confidence:** `low` — Based on 2 on-doctrine citation span(s); 3/5 unrelated citation(s) (60.0%) were filtered out upstream.
- **Snapshot Assessment Note:** Substantively raised in [2024] SGHC(I) 31 at [19] and [2025] SGHC(I) 16 at [24]; both SGCA citations ([2025] SGCA 11, [2025] SGCA 29) cited UniCredit [38] purely for the generic maxim that judgments are not statutes.

#### Chunks & Signals That Triggered the Metrics
- **Tier 1 — UK Divergence Shock (`+19.0 pts`):**
  - `[2025] SGHC(I) 16` at `[24]` (2025-06-25, `SGHC(I)`) [link](https://www.elitigation.sg/gd/s/2025_SGHCI_16): "im”: Turner v Grovit and others [2002] 1 WLR 107 at [25]; UniCredit Bank GmbH v RusChemAlliance LLC [2024] 3 WLR 659 at [66]. Consequently, “[i]t should take more to convince a court to sanction a breach of agreement than it"
  - `[2024] SGHC(I) 31` at `[19]` (2024-10-25, `SGHC(I)`) [link](https://www.elitigation.sg/gd/s/2024_SGHCI_31): "he decision of the United Kingdom of the Supreme Court in UniCredit Bank GmbH v RusChemAlliance LLC [2024] UKSC 30, a judgment it submitted considered and applied Enka Insaat Ve Sanayi AS v OOO Insurance Company Ch"
- **Tier 3 — Hierarchy Ceiling (`+12.0 pts`):** Highest resolved SG anchor court = `none` (`has_local_split=False`).

#### Resolving Case / Future Outcome
- **Status:** `OPEN`
- **Resolving Case:** `[TBD]`
- **Decision Date:** `[TBD]`
- **Outcome (Overturned / Departed / Affirmed / Clarified):** `[TBD]`
- **Notes:** `[Leave blank until detected by python src/check_watchlists.py --year 2026]`

---

### #4 — Tort jurisdiction gateway & presumption of similarity of foreign law (Brownlie)
- **ID:** `brownlie` | **SG Anchors:** `[]` | **UK Anchors:** `['[2021] UKSC 45']`
- **Score:** **`29.00`** (**Level 3 (Moderate / Watchlist)**)
- **Tier Breakdown:** `explicit_doubt=0.0`, `uk_shock=17.0`, `soft_hesitation=0.0`, `distinguish=0.0`, `hierarchy=12.0`, `apex=0.0`
- **Deterministic Counts:** `total_spans=4`, `on_doctrine=1`, `off_doctrine=3`, `uk_sg=1`, `sgca=0`, `5J=0`, `max_date=2026-04-06`
- **Attribution Confidence:** `low` — Based on 1 on-doctrine citation span(s); 3/4 unrelated citation(s) (25.0%) were filtered out upstream.
- **Snapshot Assessment Note:** Applied by Appellate Division and High Court ([2024] SGHC(A) 8, [2024] SGHC 92, [2026] SGHCR 10); [2025] SGCA 11 cited Brownlie only by analogy to forum non conveniens / COMI without resolving the foreign-law presumption rule.

#### Chunks & Signals That Triggered the Metrics
- **Tier 1 — UK Divergence Shock (`+17.0 pts`):**
  - `[2026] SGHCR 10` at `[92]` (2026-04-06, `SGHCR`) [link](https://www.elitigation.sg/gd/s/2026_SGHCR_10): "ver the defendant who is outside its territorial jurisdiction: Brownlie v FS Cairo (Nile Plaza) LLC [2022] AC 995 at [192]–[193]. Put another way, the Nexus Requirement “define[s] the maximum extent of the jurisdiction which the"
- **Tier 3 — Hierarchy Ceiling (`+12.0 pts`):** Highest resolved SG anchor court = `none` (`has_local_split=False`).

#### Resolving Case / Future Outcome
- **Status:** `OPEN`
- **Resolving Case:** `[TBD]`
- **Decision Date:** `[TBD]`
- **Outcome (Overturned / Departed / Affirmed / Clarified):** `[TBD]`
- **Notes:** `[Leave blank until detected by python src/check_watchlists.py --year 2026]`

---

### #5 — Ad hoc fiduciary duty & secret commissions (Wrench v FirstRand / Hopcraft)
- **ID:** `hopcraft_fiduciary` | **SG Anchors:** `[]` | **UK Anchors:** `['[2025] UKSC 33']`
- **Score:** **`29.00`** (**Level 3 (Moderate / Watchlist)**)
- **Tier Breakdown:** `explicit_doubt=0.0`, `uk_shock=17.0`, `soft_hesitation=0.0`, `distinguish=0.0`, `hierarchy=12.0`, `apex=0.0`
- **Deterministic Counts:** `total_spans=2`, `on_doctrine=1`, `off_doctrine=1`, `uk_sg=1`, `sgca=0`, `5J=0`, `max_date=2026-09-01`
- **Attribution Confidence:** `low` — Based on 1 on-doctrine citation span(s); 1/2 unrelated citation(s) (50.0%) were filtered out upstream.
- **Snapshot Assessment Note:** [2026] SGHC 178 at [113] engaged Hopcraft [100],[109] on single-minded loyalty for ad hoc fiduciary duties, whereas 5-judge [2026] SGCA 34 at [77]/[144] cited Hopcraft only incidentally on common-law vs equitable rescission.

#### Chunks & Signals That Triggered the Metrics
- **Tier 1 — UK Divergence Shock (`+17.0 pts`):**
  - `[2026] SGHC 178` at `[113]` (2026-09-01, `SGHC`) [link](https://www.elitigation.sg/gd/s/2026_SGHC_178): "e court to identify such an undertaking (see Tan Teck Kee at [76] and Hopcraft v Close Brothers Ltd [2025] 3 WLR 423 (“Close Brothers”) at [100] and [109]). This is consistent with Millett LJ’s classic definition of "
- **Tier 3 — Hierarchy Ceiling (`+12.0 pts`):** Highest resolved SG anchor court = `none` (`has_local_split=False`).

#### Resolving Case / Future Outcome
- **Status:** `OPEN`
- **Resolving Case:** `[TBD]`
- **Decision Date:** `[TBD]`
- **Outcome (Overturned / Departed / Affirmed / Clarified):** `[TBD]`
- **Notes:** `[Leave blank until detected by python src/check_watchlists.py --year 2026]`

---

### #6 — State Immunity Act s 14(2) two-month privilege on arbitral award leave orders (CNX v CNY)
- **ID:** `cnx_sia` | **SG Anchors:** `['[2022] SGHC 53']` | **UK Anchors:** `[]`
- **Score:** **`18.00`** (**Level 4 (Low Volatility)**)
- **Tier Breakdown:** `explicit_doubt=0.0`, `uk_shock=0.0`, `soft_hesitation=6.0`, `distinguish=0.0`, `hierarchy=12.0`, `apex=0.0`
- **Deterministic Counts:** `total_spans=4`, `on_doctrine=2`, `off_doctrine=2`, `uk_sg=0`, `sgca=0`, `5J=0`, `max_date=2025-05-09`
- **Attribution Confidence:** `low` — Based on 2 on-doctrine citation span(s); 2/4 unrelated citation(s) (50.0%) were filtered out upstream.
- **Snapshot Assessment Note:** [2022] SGHC 53 explicitly flagged at [37] that s 14(2) SIA on award leave orders 'has not been considered at any length by our courts' and noted conflicting English authorities (Norsk Hydro vs AIC) at [43]-[47]; later cited in [2024] SGHC(I) 10 at [79].

#### Chunks & Signals That Triggered the Metrics
- **Tier 2 — Soft Hesitation (`+6.0 pts`):**
  - *(No verbatim snippets stored.)*
- **Tier 3 — Hierarchy Ceiling (`+12.0 pts`):** Highest resolved SG anchor court = `SGHC` (`has_local_split=False`).

#### Resolving Case / Future Outcome
- **Status:** `OPEN`
- **Resolving Case:** `[TBD]`
- **Decision Date:** `[TBD]`
- **Outcome (Overturned / Departed / Affirmed / Clarified):** `[TBD]`
- **Notes:** `[Leave blank until detected by python src/check_watchlists.py --year 2026]`

---

### #7 — Cryptocurrency as property & interim injunctions against persons unknown (CLM v CLN)
- **ID:** `clm_crypto` | **SG Anchors:** `['[2022] SGHC 46']` | **UK Anchors:** `[]`
- **Score:** **`12.00`** (**Level 4 (Low Volatility)**)
- **Tier Breakdown:** `explicit_doubt=0.0`, `uk_shock=0.0`, `soft_hesitation=0.0`, `distinguish=0.0`, `hierarchy=12.0`, `apex=0.0`
- **Deterministic Counts:** `total_spans=11`, `on_doctrine=7`, `off_doctrine=4`, `uk_sg=0`, `sgca=0`, `5J=0`, `max_date=2026-09-10`
- **Attribution Confidence:** `high` — Based on 7 on-doctrine citation span(s); 4/11 unrelated citation(s) (36.4%) were filtered out upstream.
- **Snapshot Assessment Note:** 11 SG citations through Sep 2026 across SGHC, SGHC(A), SGHCR, SGSCT, and SGDC, yet no SGCA ruling has squarely settled the principles.

#### Chunks & Signals That Triggered the Metrics
- **Tier 3 — Hierarchy Ceiling (`+12.0 pts`):** Highest resolved SG anchor court = `SGHC` (`has_local_split=False`).

#### Resolving Case / Future Outcome
- **Status:** `OPEN`
- **Resolving Case:** `[TBD]`
- **Decision Date:** `[TBD]`
- **Outcome (Overturned / Departed / Affirmed / Clarified):** `[TBD]`
- **Notes:** `[Leave blank until detected by python src/check_watchlists.py --year 2026]`

---
