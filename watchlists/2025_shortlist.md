# 2025 Singapore Doctrine Volatility Shortlist

**Snapshot Cutoff:** `< 2025-12-31` (strict point-in-time freeze)  
**Engine:** [`src/doctrine_volatility.py`](../src/doctrine_volatility.py) (`2.3-stateless`)  
**Monitor Command:** `python src/check_watchlists.py --year 2025`  

> This file freezes all metrics, tier breakdowns, and verbatim trigger chunks as of the snapshot date above so future runs can track outcomes without recomputing historical states.

---

## Summary Table

| Rank | ID | Anchors | Raw Score | Level | Confidence (`on`/`off`) | Status | Doctrine |
|---:|---|---|---:|---|---|---|---|
| **1** | `philipp_quincecare` | `[2024] SGHC 178, [2023] UKSC 25` | **31.50** | L3 | `low` (`2`/`3`) | OPEN — NEW LOWER-COURT ACTIVITY ONLY | Quincecare duty & APP fraud customer mandate limits (Philipp v Barclays) |
| **2** | `sib_hsbc` | `[2022] UKSC 34` | **31.00** | L3 | `low` (`2`/`5`) | OPEN — NEW SGCA ACTIVITY (NOT YET SETTLED ON THIS ISSUE) | Net asset loss / Ponzi payments & Quincecare damages (SIB v HSBC) |
| **3** | `unicredit_asi` | `[2024] UKSC 30` | **31.00** | L3 | `low` (`2`/`3`) | OPEN — NO NEW SG CITATIONS YET | Anti-suit injunctions in support of foreign-seated arbitrations (UniCredit) |
| **4** | `brownlie` | `[2021] UKSC 45` | **29.00** | L3 | `low` (`1`/`2`) | OPEN — NEW LOWER-COURT ACTIVITY ONLY | Tort jurisdiction gateway & presumption of similarity of foreign law (FS Cairo v Brownlie) |
| **5** | `halliburton` | `[2020] UKSC 48` | **29.00** | L3 | `low` (`1`/`0`) | OPEN — NO NEW SG CITATIONS YET | Arbitrator disclosure duty & apparent bias in overlapping appointments (Halliburton) |
| **6** | `times_travel` | `[2021] UKSC 40` | **29.00** | L3 | `low` (`1`/`0`) | OPEN — NEW LOWER-COURT ACTIVITY ONLY | Lawful-act economic duress: bad-faith demand threshold (Times Travel) |
| **7** | `triple_point` | `[2021] UKSC 29` | **29.00** | L3 | `low` (`1`/`0`) | OPEN — NO NEW SG CITATIONS YET | Liquidated damages surviving contract termination (Triple Point v PTT) |
| **8** | `chiu_teng` | `[2013] SGHC 262` | **26.00** | L3 | `high` (`12`/`0`) | OPEN — NO NEW SG CITATIONS YET | Substantive legitimate expectation as standalone head of judicial review (Chiu Teng) |
| **9** | `cnx_sia` | `[2022] SGHC 53` | **18.00** | L4 | `low` (`2`/`2`) | OPEN — NO NEW SG CITATIONS YET | State Immunity Act s 14(2) two-month privilege on arbitral award leave orders (CNX v CNY) |
| **10** | `clm_crypto` | `[2022] SGHC 46` | **12.00** | L4 | `low` (`2`/`3`) | OPEN — NEW LOWER-COURT ACTIVITY ONLY | Cryptocurrency as property & interim injunctions against persons unknown (CLM v CLN) |

---

## Shortlisted Issues, Trigger Chunks & Future Outcome Slots

### #1 — Quincecare duty & APP fraud customer mandate limits (Philipp v Barclays)
- **ID:** `philipp_quincecare` | **SG Anchors:** `['[2024] SGHC 178']` | **UK Anchors:** `['[2023] UKSC 25']`
- **Score:** **`31.50`** (**Level 3 (Moderate / Watchlist)**)
- **Tier Breakdown:** `explicit_doubt=0.0`, `uk_shock=19.0`, `soft_hesitation=0.0`, `distinguish=0.0`, `hierarchy=12.0`, `apex=0.5`
- **Deterministic Counts:** `total_spans=5`, `on_doctrine=2`, `off_doctrine=3`, `uk_sg=2`, `sgca=1`, `5J=0`, `max_date=2025-06-05`
- **Attribution Confidence:** `low` — Based on 2 on-doctrine citation span(s); 3/5 unrelated citation(s) (60.0%) were filtered out upstream.
- **Snapshot Assessment Note:** [2025] SGCA 20 at [142] cited Philipp [30] on T&Cs/mandate compliance without SGCA settling APP-fraud Quincecare scope.

#### Chunks & Signals That Triggered the Metrics
- **Tier 1 — UK Divergence Shock (`+19.0 pts`):**
  - `[2025] SGCA 20` at `[142]` (2025-04-30, `SGCA`) [link](https://www.elitigation.sg/gd/s/2025_SGCA_20): "g their duty of strict compliance with their customer’s mandate (see Philipp v Barclays Bank UK plc [2024] AC 346 at [30]). The T&Cs did this by stipulating clearly that the bank was authorised to act on the instructions "
  - `[2024] SGHC 178` at `[287]` (2024-07-11, `SGHC`) [link](https://www.elitigation.sg/gd/s/2024_SGHC_178): "mer. Subsequently, in the recent decision of the UK Supreme Court in Philipp v Barclays Bank UK plc [2024] AC 346 (“Philipp”), the court had occasion to reconsider the juridical basis of the Quincecare duty, and t"
- **Tier 3 — Hierarchy Ceiling (`+12.0 pts`):** Highest resolved SG anchor court = `SGHC` (`has_local_split=False`).
- **Tier 3 — Apex Attention (`+0.5 pts`):**
  - `[2025] SGCA 20` at `[142]` (2025-04-30, `SGCA`) [link](https://www.elitigation.sg/gd/s/2025_SGCA_20): "g their duty of strict compliance with their customer’s mandate (see Philipp v Barclays Bank UK plc [2024] AC 346 at [30]). The T&Cs did this by stipulating clearly that the bank was authorised to act on the instructions "

#### Resolving Case / Future Outcome
- **Status:** `OPEN — NEW LOWER-COURT ACTIVITY ONLY`
- **Forward Window Checked:** `2025-12-31 < date <= 2026-12-07`
- **New SGCA Citations:** `0` | **New Lower-Court Citations:** `2`
- **Resolving Case:** `[TBD — SGCA still pending]`
- **Outcome Notes:** Cited 2 time(s) in SGHC/SGHCR/SGDC after `2025-12-31` with no SGCA ruling yet.
- **New Subsequent Citations Observed:**
  - `[2026] SGHC 148` at `[17]` (2026-07-14, `SGHC`) [link](https://www.elitigation.sg/gd/s/2026_SGHC_148): "sts assessed on the standard basis: Inter-Pacific Petroleum Pte Ltd (in liquidation) v Goh Jin Hian [2024] SGHC 178 at [383]. From these two premises, she concludes that the defendant is seeking an award of costs on the inde"
  - `[2026] SGHC(A) 19` at `[182]` (2026-06-29, `SGHC(A)`) [link](https://www.elitigation.sg/gd/s/2026_SGHCA_19): "neral Insurance Bhd [2018] 4 SLR 882 at [123]–[125]; Inter-Pacific Petroleum Pte Ltd v Goh Jin Hian [2024] SGHC 178 at [314]–[322]). Given this, in so far as Mr Tan may be suggesting that SGI had not established that such a liabil"

---

### #2 — Net asset loss / Ponzi payments & Quincecare damages (SIB v HSBC)
- **ID:** `sib_hsbc` | **SG Anchors:** `[]` | **UK Anchors:** `['[2022] UKSC 34']`
- **Score:** **`31.00`** (**Level 3 (Moderate / Watchlist)**)
- **Tier Breakdown:** `explicit_doubt=0.0`, `uk_shock=19.0`, `soft_hesitation=0.0`, `distinguish=0.0`, `hierarchy=12.0`, `apex=0.0`
- **Deterministic Counts:** `total_spans=7`, `on_doctrine=2`, `off_doctrine=5`, `uk_sg=2`, `sgca=0`, `5J=0`, `max_date=2025-10-16`
- **Attribution Confidence:** `low` — Based on 2 on-doctrine citation span(s); 5/7 unrelated citation(s) (71.4%) were filtered out upstream.
- **Snapshot Assessment Note:** First SGCA citation appeared in [2025] SGCA 51 at [63] on breach-date mitigation; Ponzi net-asset-loss holding remained unsettled at SGCA level.

#### Chunks & Signals That Triggered the Metrics
- **Tier 1 — UK Divergence Shock (`+19.0 pts`):**
  - `[2024] SGHC 52` at `[29]` (2024-02-26, `SGHC`) [link](https://www.elitigation.sg/gd/s/2024_SGHC_52): "emaining unsecured creditors (see, eg, Stanford International Bank (in liquidation) v HSBC Bank plc [2023] AC 761 at [48])."
  - `[2024] SGHC 46` at `[76]` (2024-02-21, `SGHC`) [link](https://www.elitigation.sg/gd/s/2024_SGHC_46): ", the UK Supreme Court decision of Stanford International Bank Ltd (in liquidation) v HSBC Bank plc [2023] AC 761 (“SIB v HSBC”) would seem, at first blush, to suggest that payments out of a Ponzi scheme are in th"
- **Tier 3 — Hierarchy Ceiling (`+12.0 pts`):** Highest resolved SG anchor court = `none` (`has_local_split=False`).

#### Resolving Case / Future Outcome
- **Status:** `OPEN — NEW SGCA ACTIVITY (NOT YET SETTLED ON THIS ISSUE)`
- **Forward Window Checked:** `2025-12-31 < date <= 2026-12-07`
- **New SGCA Citations:** `1` | **New Lower-Court Citations:** `2`
- **Resolving Case:** `[2026] SGCA 32`
- **Outcome Notes:** Cited by SGCA after `2025-12-31` ([2026] SGCA 32), but Stage 2 audit through 2026-12-07 confirms the core doctrinal point remains unresolved (still appears on the 2026 shortlist).
- **New Subsequent Citations Observed:**
  - `[2026] SGHC 169` at `[106]` (2026-08-18, `SGHC`) [link](https://www.elitigation.sg/gd/s/2026_SGHC_169): "dings Co Ltd [2016] 1 All ER (Comm) 675 at [34] and Stanford International Bank Ltd v HSBC Bank plc [2023] AC 761 at [42]–[43]). Accordingly, the breach date rule will be displaced if the claimant was either: (a) unaware of th"
  - `[2026] SGCA 32` at `[6]` (2026-07-16, `SGCA`) [link](https://www.elitigation.sg/gd/s/2026_SGCA_32): "NV v TT International Ltd [2012] 2 SLR 213 at [76]; Stanford International Bank Ltd v HSBC Bank plc [2023] AC 761 at [105]). In the absence of any controversy or requirement, it is inappropriate for liquidators to seek cou"
  - `[2026] SGHC 31` at `[29]` (2026-02-09, `SGHC`) [link](https://www.elitigation.sg/gd/s/2026_SGHC_31): "2016] 1 All ER (Comm) 675 at [34]; Stanford International Bank Ltd (in liquidation) v HSBC Bank plc [2023] AC 761 at [42]–[43]). … Turning to the cryptocurrency context, Judicial Commissioner Mohamed Faizal made obiter dicta r"

---

### #3 — Anti-suit injunctions in support of foreign-seated arbitrations (UniCredit)
- **ID:** `unicredit_asi` | **SG Anchors:** `[]` | **UK Anchors:** `['[2024] UKSC 30']`
- **Score:** **`31.00`** (**Level 3 (Moderate / Watchlist)**)
- **Tier Breakdown:** `explicit_doubt=0.0`, `uk_shock=19.0`, `soft_hesitation=0.0`, `distinguish=0.0`, `hierarchy=12.0`, `apex=0.0`
- **Deterministic Counts:** `total_spans=5`, `on_doctrine=2`, `off_doctrine=3`, `uk_sg=2`, `sgca=0`, `5J=0`, `max_date=2025-06-25`
- **Attribution Confidence:** `low` — Based on 2 on-doctrine citation span(s); 3/5 unrelated citation(s) (60.0%) were filtered out upstream.
- **Snapshot Assessment Note:** Further cited in [2025] SGHC(I) 16 at [24]; two 2025 SGCA citations ([2025] SGCA 11, [2025] SGCA 29) cited only para [38] statutory-maxim dictum.

#### Chunks & Signals That Triggered the Metrics
- **Tier 1 — UK Divergence Shock (`+19.0 pts`):**
  - `[2025] SGHC(I) 16` at `[24]` (2025-06-25, `SGHC(I)`) [link](https://www.elitigation.sg/gd/s/2025_SGHCI_16): "im”: Turner v Grovit and others [2002] 1 WLR 107 at [25]; UniCredit Bank GmbH v RusChemAlliance LLC [2024] 3 WLR 659 at [66]. Consequently, “[i]t should take more to convince a court to sanction a breach of agreement than it"
  - `[2024] SGHC(I) 31` at `[19]` (2024-10-25, `SGHC(I)`) [link](https://www.elitigation.sg/gd/s/2024_SGHCI_31): "he decision of the United Kingdom of the Supreme Court in UniCredit Bank GmbH v RusChemAlliance LLC [2024] UKSC 30, a judgment it submitted considered and applied Enka Insaat Ve Sanayi AS v OOO Insurance Company Ch"
- **Tier 3 — Hierarchy Ceiling (`+12.0 pts`):** Highest resolved SG anchor court = `none` (`has_local_split=False`).

#### Resolving Case / Future Outcome
- **Status:** `OPEN — NO NEW SG CITATIONS YET`
- **Forward Window Checked:** `2025-12-31 < date <= 2026-12-07`
- **New SGCA Citations:** `0` | **New Lower-Court Citations:** `0`
- **Resolving Case:** `[TBD]`
- **Outcome Notes:** Zero new Singapore citations detected between `2025-12-31` and `2026-12-07`.

---

### #4 — Tort jurisdiction gateway & presumption of similarity of foreign law (FS Cairo v Brownlie)
- **ID:** `brownlie` | **SG Anchors:** `[]` | **UK Anchors:** `['[2021] UKSC 45']`
- **Score:** **`29.00`** (**Level 3 (Moderate / Watchlist)**)
- **Tier Breakdown:** `explicit_doubt=0.0`, `uk_shock=17.0`, `soft_hesitation=0.0`, `distinguish=0.0`, `hierarchy=12.0`, `apex=0.0`
- **Deterministic Counts:** `total_spans=3`, `on_doctrine=1`, `off_doctrine=2`, `uk_sg=1`, `sgca=0`, `5J=0`, `max_date=2025-03-13`
- **Attribution Confidence:** `low` — Based on 1 on-doctrine citation span(s); 2/3 unrelated citation(s) (33.3%) were filtered out upstream.
- **Snapshot Assessment Note:** [2025] SGCA 11 at [70] cited Brownlie only analogically for COMI / forum non conveniens; foreign-law presumption rule remained unresolved at SGCA.

#### Chunks & Signals That Triggered the Metrics
- **Tier 1 — UK Divergence Shock (`+17.0 pts`):**
  - `[2024] SGHC(A) 8` at `[51]` (2024-03-12, `SGHC(A)`) [link](https://www.elitigation.sg/gd/s/2024_SGHCA_8): "ant) v Lady Brownlie (as Dependant and Executrix of Professor Sir Ian Brownlie CBE QC) (Respondent) [2021] UKSC 45 (“Brownlie”), the UK Supreme Court clarified that there were two rules at play: (a) the default rul"
- **Tier 3 — Hierarchy Ceiling (`+12.0 pts`):** Highest resolved SG anchor court = `none` (`has_local_split=False`).

#### Resolving Case / Future Outcome
- **Status:** `OPEN — NEW LOWER-COURT ACTIVITY ONLY`
- **Forward Window Checked:** `2025-12-31 < date <= 2026-12-07`
- **New SGCA Citations:** `0` | **New Lower-Court Citations:** `1`
- **Resolving Case:** `[TBD — SGCA still pending]`
- **Outcome Notes:** Cited 1 time(s) in SGHC/SGHCR/SGDC after `2025-12-31` with no SGCA ruling yet.
- **New Subsequent Citations Observed:**
  - `[2026] SGHCR 10` at `[92]` (2026-04-06, `SGHCR`) [link](https://www.elitigation.sg/gd/s/2026_SGHCR_10): "ver the defendant who is outside its territorial jurisdiction: Brownlie v FS Cairo (Nile Plaza) LLC [2022] AC 995 at [192]–[193]. Put another way, the Nexus Requirement “define[s] the maximum extent of the jurisdiction which the"

---

### #5 — Arbitrator disclosure duty & apparent bias in overlapping appointments (Halliburton)
- **ID:** `halliburton` | **SG Anchors:** `[]` | **UK Anchors:** `['[2020] UKSC 48']`
- **Score:** **`29.00`** (**Level 3 (Moderate / Watchlist)**)
- **Tier Breakdown:** `explicit_doubt=0.0`, `uk_shock=17.0`, `soft_hesitation=0.0`, `distinguish=0.0`, `hierarchy=12.0`, `apex=0.0`
- **Deterministic Counts:** `total_spans=1`, `on_doctrine=1`, `off_doctrine=0`, `uk_sg=1`, `sgca=0`, `5J=0`, `max_date=2023-01-31`
- **Attribution Confidence:** `low` — Based on 1 on-doctrine citation span(s); 0/1 unrelated citation(s) (0.0%) were filtered out upstream.
- **Snapshot Assessment Note:** No SGCA ruling by end-2025.

#### Chunks & Signals That Triggered the Metrics
- **Tier 1 — UK Divergence Shock (`+17.0 pts`):**
  - `[2023] SGHC(I) 1` at `[72]` (2023-01-31, `SGHC(I)`) [link](https://www.elitigation.sg/gd/s/2023_SGHCI_1): "rtiality.” This, of course, is an objective test: Halliburton Company v Chubb Bermuda Insurance Ltd [2020] UKSC 48 (“Halliburton”) at [116]. Thus, the test for apparent bias and disclosure are the same – what the f"
- **Tier 3 — Hierarchy Ceiling (`+12.0 pts`):** Highest resolved SG anchor court = `none` (`has_local_split=False`).

#### Resolving Case / Future Outcome
- **Status:** `OPEN — NO NEW SG CITATIONS YET`
- **Forward Window Checked:** `2025-12-31 < date <= 2026-12-07`
- **New SGCA Citations:** `0` | **New Lower-Court Citations:** `0`
- **Resolving Case:** `[TBD]`
- **Outcome Notes:** Zero new Singapore citations detected between `2025-12-31` and `2026-12-07`.

---

### #6 — Lawful-act economic duress: bad-faith demand threshold (Times Travel)
- **ID:** `times_travel` | **SG Anchors:** `[]` | **UK Anchors:** `['[2021] UKSC 40']`
- **Score:** **`29.00`** (**Level 3 (Moderate / Watchlist)**)
- **Tier Breakdown:** `explicit_doubt=0.0`, `uk_shock=17.0`, `soft_hesitation=0.0`, `distinguish=0.0`, `hierarchy=12.0`, `apex=0.0`
- **Deterministic Counts:** `total_spans=1`, `on_doctrine=1`, `off_doctrine=0`, `uk_sg=1`, `sgca=0`, `5J=0`, `max_date=2024-10-16`
- **Attribution Confidence:** `low` — Based on 1 on-doctrine citation span(s); 0/1 unrelated citation(s) (0.0%) were filtered out upstream.
- **Snapshot Assessment Note:** Remained unaddressed by SGCA at end-2025.

#### Chunks & Signals That Triggered the Metrics
- **Tier 1 — UK Divergence Shock (`+17.0 pts`):**
  - `[2024] SGHC 261` at `[60]` (2024-10-16, `SGHC`) [link](https://www.elitigation.sg/gd/s/2024_SGHC_261): "Supreme Court decision of Times Travel (UK) Ltd and another v Pakistan International Airlines Corpn [2023] AC 101 at [5]–[9]). She clearly believed in the merits of her complaint and filed the complaint not to extort the def"
- **Tier 3 — Hierarchy Ceiling (`+12.0 pts`):** Highest resolved SG anchor court = `none` (`has_local_split=False`).

#### Resolving Case / Future Outcome
- **Status:** `OPEN — NEW LOWER-COURT ACTIVITY ONLY`
- **Forward Window Checked:** `2025-12-31 < date <= 2026-12-07`
- **New SGCA Citations:** `0` | **New Lower-Court Citations:** `1`
- **Resolving Case:** `[TBD — SGCA still pending]`
- **Outcome Notes:** Cited 1 time(s) in SGHC/SGHCR/SGDC after `2025-12-31` with no SGCA ruling yet.
- **New Subsequent Citations Observed:**
  - `[2026] SGSCT 2` at `[13]` (2026-04-13, `SGSCT`) [link](https://www.elitigation.sg/gd/s/2026_SGSCT_2): "UK Supreme Court in Times Travel (UK) Ltd and another v Pakistan International Airlines Corporation [2023] AC 101 (“Times Travel”) at [79] held that it was a requirement that a victim must not have had any reasona"

---

### #7 — Liquidated damages surviving contract termination (Triple Point v PTT)
- **ID:** `triple_point` | **SG Anchors:** `[]` | **UK Anchors:** `['[2021] UKSC 29']`
- **Score:** **`29.00`** (**Level 3 (Moderate / Watchlist)**)
- **Tier Breakdown:** `explicit_doubt=0.0`, `uk_shock=17.0`, `soft_hesitation=0.0`, `distinguish=0.0`, `hierarchy=12.0`, `apex=0.0`
- **Deterministic Counts:** `total_spans=1`, `on_doctrine=1`, `off_doctrine=0`, `uk_sg=1`, `sgca=0`, `5J=0`, `max_date=2022-12-23`
- **Attribution Confidence:** `low` — Based on 1 on-doctrine citation span(s); 0/1 unrelated citation(s) (0.0%) were filtered out upstream.
- **Snapshot Assessment Note:** No SGCA ruling by end-2025.

#### Chunks & Signals That Triggered the Metrics
- **Tier 1 — UK Divergence Shock (`+17.0 pts`):**
  - `[2022] SGHC(A) 44` at `[56]` (2022-12-23, `SGHC(A)`) [link](https://www.elitigation.sg/gd/s/2022_SGHCA_44): "cture”) and the decision of the UK Supreme Court in Triple Point Technology Inc v PTT Public Co Ltd [2021] AC 1148 (“Triple Point”). In LW Infrastructure, the court stated as follows at [14] and [18]:"
- **Tier 3 — Hierarchy Ceiling (`+12.0 pts`):** Highest resolved SG anchor court = `none` (`has_local_split=False`).

#### Resolving Case / Future Outcome
- **Status:** `OPEN — NO NEW SG CITATIONS YET`
- **Forward Window Checked:** `2025-12-31 < date <= 2026-12-07`
- **New SGCA Citations:** `0` | **New Lower-Court Citations:** `0`
- **Resolving Case:** `[TBD]`
- **Outcome Notes:** Zero new Singapore citations detected between `2025-12-31` and `2026-12-07`.

---

### #8 — Substantive legitimate expectation as standalone head of judicial review (Chiu Teng)
- **ID:** `chiu_teng` | **SG Anchors:** `['[2013] SGHC 262']` | **UK Anchors:** `[]`
- **Score:** **`26.00`** (**Level 3 (Moderate / Watchlist)**)
- **Tier Breakdown:** `explicit_doubt=0.0`, `uk_shock=0.0`, `soft_hesitation=6.0`, `distinguish=0.0`, `hierarchy=12.0`, `apex=8.0`
- **Deterministic Counts:** `total_spans=12`, `on_doctrine=12`, `off_doctrine=0`, `uk_sg=0`, `sgca=6`, `5J=2`, `max_date=2025-09-05`
- **Attribution Confidence:** `high` — Based on 12 on-doctrine citation span(s); 0/12 unrelated citation(s) (0.0%) were filtered out upstream.
- **Snapshot Assessment Note:** Cited again by a second 5-judge SGCA bench in [2025] SGCA 43 at [51] (Sep 2025), still leaving standalone SGCA recognition unresolved.

#### Chunks & Signals That Triggered the Metrics
- **Tier 2 — Soft Hesitation (`+6.0 pts`):**
  - `[2021] SGHC 285` at `[47]` (2021-12-16, `SGHC`) [link](https://www.elitigation.sg/gd/s/2021_SGHC_285): " as a stand-alone head of judicial review in Chiu Teng @ Kallang Pte Ltd v Singapore Land Authority [2014] 1 SLR 1047 (“Chiu Teng”) at [119], the legal status of this doctrine in Singapore is an open question followin"
- **Tier 3 — Hierarchy Ceiling (`+12.0 pts`):** Highest resolved SG anchor court = `SGHC` (`has_local_split=False`).
- **Tier 3 — Apex Attention (`+8.0 pts`):**
  - `[2025] SGCA 43` at `[51]` (2025-09-05, `SGCA` [5-judge SGCA]) [link](https://www.elitigation.sg/gd/s/2025_SGCA_43): "er a legitimate expectation on his part (see Chiu Teng @ Kallang Pte Ltd v Singapore Land Authority [2014] 1 SLR 1047 at [119(a)]). Mr Ng rightly did not pursue this argument further when we put these observations to "
  - `[2022] SGCA 16` at `[123]` (2022-02-28, `SGCA` [5-judge SGCA]) [link](https://www.elitigation.sg/gd/s/2022_SGCA_16): "l. The first is the High Court’s decision in Chiu Teng @ Kallang Pte Ltd v Singapore Land Authority [2014] 1 SLR 1047 (“Chiu Teng”), in which it was held for the first time that the doctrine applied in Singapore. The "
  - `[2020] SGCA 92` at `[56]` (2020-09-22, `SGCA`) [link](https://www.elitigation.sg/gd/s/2020_SGCA_92): "doctrine was recognised by the High Court in Chiu Teng @ Kallang Pte Ltd v Singapore Land Authority [2014] 1 SLR 1047 (“Chiu Teng”), Foot Note 59 × Appellant’s Bundle of Authorities at Tab 13. we decided in SGB Starks"
  - `[2017] SGCA 43` at `[23]` (2017-07-13, `SGCA`) [link](https://www.elitigation.sg/gd/s/2017_SGCA_43): "t in the Singapore High Court’s decisions in Chiu Teng @ Kallang Pte Ltd v Singapore Land Authority [2014] 1 SLR 1047 and AXY & others v Comptroller of Income Tax (Attorney-General, intervener) [2017] SGHC 42, no rati"
  - `[2016] SGCA 27` at `[39]` (2016-04-21, `SGCA`) [link](https://www.elitigation.sg/gd/s/2016_SGCA_27): " Singapore. Until the High Court decision in Chiu Teng @ Kallang Pte Ltd v Singapore Land Authority [2014] 1 SLR 1047 (“Chiu Teng”), the Singapore courts had not definitively pronounced on the issue of whether the doc"

#### Resolving Case / Future Outcome
- **Status:** `OPEN — NO NEW SG CITATIONS YET`
- **Forward Window Checked:** `2025-12-31 < date <= 2026-12-07`
- **New SGCA Citations:** `0` | **New Lower-Court Citations:** `0`
- **Resolving Case:** `[TBD]`
- **Outcome Notes:** Zero new Singapore citations detected between `2025-12-31` and `2026-12-07`.

---

### #9 — State Immunity Act s 14(2) two-month privilege on arbitral award leave orders (CNX v CNY)
- **ID:** `cnx_sia` | **SG Anchors:** `['[2022] SGHC 53']` | **UK Anchors:** `[]`
- **Score:** **`18.00`** (**Level 4 (Low Volatility)**)
- **Tier Breakdown:** `explicit_doubt=0.0`, `uk_shock=0.0`, `soft_hesitation=6.0`, `distinguish=0.0`, `hierarchy=12.0`, `apex=0.0`
- **Deterministic Counts:** `total_spans=4`, `on_doctrine=2`, `off_doctrine=2`, `uk_sg=0`, `sgca=0`, `5J=0`, `max_date=2025-05-09`
- **Attribution Confidence:** `low` — Based on 2 on-doctrine citation span(s); 2/4 unrelated citation(s) (50.0%) were filtered out upstream.
- **Snapshot Assessment Note:** Further cited in [2025] SGHC 87 at [63]; no SGCA decision resolving the s 14(2) conflict.

#### Chunks & Signals That Triggered the Metrics
- **Tier 2 — Soft Hesitation (`+6.0 pts`):**
  - *(No verbatim snippets stored.)*
- **Tier 3 — Hierarchy Ceiling (`+12.0 pts`):** Highest resolved SG anchor court = `SGHC` (`has_local_split=False`).

#### Resolving Case / Future Outcome
- **Status:** `OPEN — NO NEW SG CITATIONS YET`
- **Forward Window Checked:** `2025-12-31 < date <= 2026-12-07`
- **New SGCA Citations:** `0` | **New Lower-Court Citations:** `0`
- **Resolving Case:** `[TBD]`
- **Outcome Notes:** Zero new Singapore citations detected between `2025-12-31` and `2026-12-07`.

---

### #10 — Cryptocurrency as property & interim injunctions against persons unknown (CLM v CLN)
- **ID:** `clm_crypto` | **SG Anchors:** `['[2022] SGHC 46']` | **UK Anchors:** `[]`
- **Score:** **`12.00`** (**Level 4 (Low Volatility)**)
- **Tier Breakdown:** `explicit_doubt=0.0`, `uk_shock=0.0`, `soft_hesitation=0.0`, `distinguish=0.0`, `hierarchy=12.0`, `apex=0.0`
- **Deterministic Counts:** `total_spans=5`, `on_doctrine=2`, `off_doctrine=3`, `uk_sg=0`, `sgca=0`, `5J=0`, `max_date=2025-10-21`
- **Attribution Confidence:** `low` — Based on 2 on-doctrine citation span(s); 3/5 unrelated citation(s) (60.0%) were filtered out upstream.
- **Snapshot Assessment Note:** Further lower-court adoption ([2025] SGDC 267) with zero SGCA ruling by end-2025.

#### Chunks & Signals That Triggered the Metrics
- **Tier 3 — Hierarchy Ceiling (`+12.0 pts`):** Highest resolved SG anchor court = `SGHC` (`has_local_split=False`).

#### Resolving Case / Future Outcome
- **Status:** `OPEN — NEW LOWER-COURT ACTIVITY ONLY`
- **Forward Window Checked:** `2025-12-31 < date <= 2026-12-07`
- **New SGCA Citations:** `0` | **New Lower-Court Citations:** `6`
- **Resolving Case:** `[TBD — SGCA still pending]`
- **Outcome Notes:** Cited 6 time(s) in SGHC/SGHCR/SGDC after `2025-12-31` with no SGCA ruling yet.
- **New Subsequent Citations Observed:**
  - `[2026] SGHC 183` at `[None]` (2026-09-10, `SGHC`) [link](https://www.elitigation.sg/gd/s/2026_SGHC_183): "ompletely anonymous and untraceable to the owner and can be easily dissipated and hidden (CLM v CLN [2022] 5 SLR 273 at [54]). This case illustrates the seriousness of money mule offences and the mischief that Parliament sou"
  - `[2026] SGHC 161` at `[59]` (2026-07-31, `SGHC`) [link](https://www.elitigation.sg/gd/s/2026_SGHC_161): "tangible assets: ByBit Fintech Ltd v Ho Kai Xin [2023] 5 SLR 1748 (“ByBit”) at [34]–[36]; CLM v CLN [2022] 5 SLR 273 at [45]–[46], applying the description of a right of property given by Lord Wilberforce in National Provincial B"
  - `[2026] SGHC(A) 11` at `[25]` (2026-04-21, `SGHC(A)`) [link](https://www.elitigation.sg/gd/s/2026_SGHCA_11): "ether in or out of Singapore, was the impracticability of effecting personal service: see CLM v CLN [2022] 5 SLR 273 (“CLM v CLN”) at [77]–[82]; Petroval SA v Stainby Overseas Ltd [2008] 3 SLR(R) 856 at [26]."
  - `[2026] SGSCT 1` at `[17]` (2026-04-07, `SGSCT`) [link](https://www.elitigation.sg/gd/s/2026_SGSCT_1): "mption by third parties, and have some degree of permanence or stability” (see CLM v CLN and Others [2022] 5 SLR 273 at [46], AA v Persons Unknown and Others [2020] 2 All ER (Comm) 704 at [59] and Ruscoe and another v Crypto"
  - `[2026] SGHCR 10` at `[None]` (2026-04-06, `SGHCR`) [link](https://www.elitigation.sg/gd/s/2026_SGHCR_10): "known defendant (to get around the difficulty of personal service): see, in this context, CLM v CLN [2022] 5 SLR 273 (“CLM v CLN”). The requirement that two reasonable attempts at personal service be made before an a"

---
