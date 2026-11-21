# Phase 2 – Round 2 notes: Glibble Glorp (decision-maker)

Analysis notebook: `analysis/notebooks/round2_glibble.ipynb`
Charts: updated Round 1 charts in `analysis/figures/round1_corrected/` (from `round1_epa_briefing.ipynb`, re-run with corrected cleaning); Round 2 charts in `analysis/figures/round2_glibble/`
New data outputs: `data/archive_v1/epa_site_year_v1.csv`, `data/archive_v1/epa_cleaning_log_v1.csv`

---

## 1. Glibble's Round 1 requests and their status

| # | Request | Status | Reason / result |
|---|---|---|---|
| 1 | Top 5 Virginia counties by CO, and change since 2015 | **Partially answered** | Only 7 Virginia jurisdictions have an active CO monitor, so we rank all 7 (R2-5). Highest 2023–25: Fairfax County 0.348 ppm, Richmond city 0.320. |
| 2 | Virginia vs MD, NC, WV, TN and the U.S., same years | **Answered (with caveat)** | R2-2. Same windows for every place (2015–17 avg vs 2023–25 avg). Added KY and D.C. (also border VA). Neighbors have only 1–3 monitors each. |
| 3 | How much monitoring coverage Virginia has | **Answered** | R2-4. 8 of 133 counties/independent cities have ever had a CO monitor; 7 in 2025. |
| 4 | Are the highest-CO counties also improving slowest? | **Partially answered** | R2-6. Richmond city is high *and* rose 11%; Fairfax is highest but fell 8%. Only 7 points — a pattern, not a statistical result. |
| 5 | Are any counties approaching/exceeding the EPA CO standard? | **Not answerable with this data** | The standard (9 ppm 8-hr, 35 ppm 1-hr) is about peak values; we kept only daily averages. Need to re-pull raw EPA `1st Max Value` + `Sample Duration`. |
| — | Call it "overall downward trend with fluctuations", not "consistent decline" | **Answered** | Wording changed in updated Chart 2. |
| — | Keep 2026 (partial year) separate | **Answered** | Excluded from annual comparisons (Cleaning Issue 3a). |
| — | Where does Virginia rank? (Chart 3 didn't show VA) | **Answered** | Updated Chart 3: Virginia has the 24th-highest CO of 50 states/territories with data (2023–25 avg). |
| — | Y-axis on Chart 1 exaggerates change | **Answered** | Updated Chart 2 y-axis starts at 0. |
| — | Population charts (5, 6) not useful to Glibble | **Out of scope for this persona** | Kept for the population-density question (Q3), but not shown to Glibble. |

---

## 2. Cleaning log additions (found while answering Round 1)

| Issue | Rows affected | What we did | Alternative rejected (and why) |
|---|---|---|---|
| **1. Nearly every monitor-day appears twice.** The EPA file reports the 1-hour and 8-hour-running-average series (and sometimes a 2nd instrument) as separate rows; Phase 1 dropped `Sample Duration`/`POC`, so the copies were indistinguishable. | 1,002,181 of 1,003,950 monitor-days (99.8%) had >1 row; 2,023,812 → 1,003,950 rows | Averaged to one value per monitor per day. The two rows differ by only 0.013 ppm (median), 0.062 (95th pct). | *Keep first row*: arbitrary, can't tell which series. *Re-pull raw and filter by Sample Duration*: best fix, but raw files aren't in the repo → logged as to-do. |
| **2. Negative values and extreme highs.** | 8,869 negative monitor-days (0.88%, min −0.46 ppm); 297 above 2 ppm (max 18.96 ppm, mostly Puerto Rico) | Kept both. Negatives are instrument noise near detection limit; highs passed EPA QA. | Clipping negatives to 0 or capping highs: both bias averages. |
| **3a. Partial year 2026** (Jan 1–Jun 1). | 16,072 monitor-days | Kept in files, excluded from annual comparisons. | Including it: CO is seasonal, so a part-year mean isn't comparable. |
| **3b. Part-year monitors.** | 339 of 2,973 monitor-years dropped (<75% of days) | Keep a monitor-year only if ≥75% of days reported. | No threshold (part-year monitors skew results); 90% (drops too many monitors in states with 1–3). |
| **4. Averages weighted by row count; monitor network shrank** (276 → 196 monitors). | All annual averages | Built bottom-up: monitor-day → monitor-year → county/state/national, each monitor counted once. Added a "same monitors every year" trend (106 monitors). | Keeping the row average: over-weights monitors with more rows and mixes in network change. |
| **5. County names don't match EPA ↔ Census.** "Saint Clair" vs "St. Clair County"; "Baltimore (City)" vs "Baltimore city"; "District Of Columbia" casing; VA has same-name counties and cities (Roanoke, Fairfax, Richmond); Puerto Rico absent from Census file. | 7 of 197 EPA counties failed a naive join; after fix only 5 Puerto Rico remain (asserted) | Normalized names + assertion that only Puerto Rico is unmatched. Virginia FIPS verified from monitor coordinates. | Fuzzy matching: could silently pair Roanoke County with Roanoke city. Long-term: join on EPA State+County Code (FIPS). |

**Spot check (agent-written code):** 20 random processed monitor-days compared against the Phase 1 cleaned rows → **20/20 match** (table in notebook cell "Spot check").

**Pipeline checks added:** row count on load must equal 2,023,812; no missing values; one row per monitor-day after Issue 1; normalized census keys unique; only Puerto Rico unmatched; Virginia FIPS equal the verified list.

---

## 3. Findings that changed

| Phase 1 / Round 1 claim | Revised | Why |
|---|---|---|
| U.S. CO "decreased 15.2% from 2015 to 2025" | **−12.9%** (all monitors, each counted once) and **−12.9%** (same 106 monitors every year) | Issues 1 & 4. The decline is real, not just from closing monitors, but it was overstated. |
| "Consistent decline" | "Overall downward trend with year-to-year fluctuations" | Glibble's challenge; the chart rises in 2020, 2021 and 2023. |
| Top-10 states (2025, single year) | Full ranking, 2023–25 average, with monitor counts | Single-year state means on 1–2 monitors are noisy (e.g., Arkansas ranks on 1 monitor). |
| (new) Virginia trend | −6% (all VA monitors) / **−11% (same 5 monitors)** vs U.S. −9% (2015–17 → 2023–25) | Virginia's network changed (Alexandria closed, high-reading Fairfax opened in 2016), which hides part of the improvement. |

**Datasheet updates:** (1) Pollutant is CO (parameter 42101), not CO₂ — file names are misleading. (2) Unit is monitor-day after de-duplication. (3) Coverage: 196–276 monitors nationally; only 7 in Virginia; many states 1–3. (4) Daily averages only; cannot evaluate the NAAQS standard.

---

## 4. Notes for the requirements doc

- **Glibble's bar:** "If someone asked me which three Virginia counties deserve additional CO funding, could your dashboard give a defensible answer?" → the dashboard's real need is decision support at state/county level, not a national trend.
- **Glibble's priority order:** Q4 > Q1 > Q3 > Q2 (weather last: "I don't control the weather").
- **Must-haves from Glibble:** state selector + neighbor comparison on one chart with the same years; county drill-down; visible monitor counts; "No monitor" shown distinctly from low CO; explicit baseline/window on every % change; partial years marked.
- **Likely conflict to watch:** Glibble wants Virginia/state-first; Gork wants "find my county" first; Dr. Gooper will want uncertainty/coverage visible everywhere.

---

## 5. Round 1 chart updates

| Round 1 chart | What changed | Why |
|---|---|---|
| Number of valid readings by year | Now **monitors with a full year of data** (276 → 196) | Row counts were doubled by the duplicate series; monitors answer Glibble's coverage question directly. |
| Average CO by year | Corrected averages; y-axis from 0; "same 106 monitors" line added; 2026 removed; caption −15.2% → −12.9% | Cleaning Issues 1, 3, 4 + Glibble's "looks dramatic" and "keep 2026 separate". |
| 10 places with highest mean CO (2025) | **All states**, 2023–25 average, Virginia highlighted, monitor count per bar | Glibble: "I need to know where Virginia ranks"; single-year, 1-monitor states were noisy. |
| Distribution (histogram) | Recomputed on de-duplicated monitor-days; median marked; caption notes negatives kept | Cleaning Issues 1 and 2. |
| U.S. population; 15 largest counties; temperature by month | Added the missing one-line captions (Bokeh, re-screenshot for slides) | Assignment requires a caption on every chart. Not re-sent to Glibble (judged not useful for this persona). |

---

## 6. Round 2 message to paste into the Glibble chat

Attach these 8 images, in this order:
1. `analysis/figures/round1_corrected/1_monitors_per_year.png`
2. `analysis/figures/round1_corrected/2_average_co_by_year.png`
3. `analysis/figures/round1_corrected/3_state_ranking.png`
4. `analysis/figures/round1_corrected/4_distribution.png`
5. `analysis/figures/round2_glibble/R2-2_virginia_vs_neighbors.png`
6. `analysis/figures/round2_glibble/R2-4_virginia_coverage.png`
7. `analysis/figures/round2_glibble/R2-5_virginia_counties.png`
8. `analysis/figures/round2_glibble/R2-6_level_vs_change.png`

```
Glibble, thanks for the pushback in our last meeting. We acted on it, and it changed some of our numbers. Eight charts are attached: Charts 1–3 are corrected versions of what you saw last time, Chart 4 is new (how individual readings are spread out), and Charts 5–8 answer your follow-up requests.

WHAT WE CORRECTED (Charts 1–4)

Your question "are we seeing cleaner air, or measuring fewer places?" led us to a problem in our own cleaning. Almost every monitor reading was in our data twice, because EPA reports each monitor's day as both a 1-hour and an 8-hour series. We now count each monitor once per day and once per year, and only use a monitor's year if it reported on at least 75% of days.

- Chart 1 now counts monitors instead of rows: 276 monitors in 2015, 196 in 2025 (−29%).
- Chart 2: the U.S. decline from 2015 to 2025 is 12.9%, not the 15.2% we told you. The 106 monitors that reported every single year show the same 12.9%, so the drop is real and not just from closing monitors. We now call it "an overall downward trend with year-to-year ups and downs," the y-axis starts at zero, and 2026 (January–June 1 only) is left out.
- Chart 3 ranks every state on its 2023–2025 average, with Virginia highlighted and the number of monitors behind each bar. Virginia is 24th-highest of 50 states and territories with data.
- Chart 4 shows individual daily readings: half are below 0.22 ppm and 99% are below 0.82 ppm.
We dropped the population and temperature charts from this briefing, since you said they don't inform your decision.

YOUR FOLLOW-UP REQUESTS (Charts 5–8)

For every percent change we compare the same two windows: the 2015–2017 average vs. the 2023–2025 average, so one unusual year doesn't drive the result.

Request 1 – Virginia's highest-CO counties
Status: Partially answered. Only 7 Virginia counties/cities have a working CO monitor, so instead of a "top 5" we show all 7 (Chart 7). 2023–2025 averages:
- Fairfax County 0.348 ppm (−8% since 2017, when its monitor started)
- Richmond city 0.320 ppm (+11%)
- Norfolk city 0.248 ppm (+2%)
- Henrico County 0.224 ppm (−7%)
- Roanoke County 0.210 ppm (−14%)
- Arlington County 0.204 ppm (−27%)
- Hampton city 0.170 ppm (−20%)
The U.S. average for 2023–2025 is 0.271 ppm; Fairfax and Richmond are above it.

Request 2 – Virginia vs. neighbors and the U.S.
Status: Answered, with a caveat (Chart 5).
- U.S.: 0.296 → 0.271 ppm (−9%), 196 monitors
- Virginia, all monitors: 0.262 → 0.246 ppm (−6%), 7 monitors
- Virginia, the same 5 monitors throughout: 0.253 → 0.226 ppm (−11%). The all-monitors figure looks worse because a high-reading Fairfax monitor was added in 2016 and Alexandria's closed.
- Maryland −5% (2 monitors), West Virginia −19% (1), Kentucky +2% (2), Tennessee +1% (3), North Carolina +8% (3), D.C. −10% (2).
Caveat: each neighbor has only 1–3 monitors, so one station can move its whole state's number.

Request 3 – Monitoring coverage in Virginia
Status: Answered (Chart 6). Only 8 of Virginia's 133 counties and independent cities have ever had a CO monitor; 7 are active today (Alexandria's stopped in 2016). The other 125 have no CO data, and the dashboard will label them "No monitor," never show them as clean air.

Request 4 – Are the highest-CO places also improving slowest?
Status: Partially answered (Chart 8). Richmond city stands out: the second-highest CO in Virginia, and it went up 11%. Fairfax is highest but improved 8%. With only 7 places this is a pattern worth investigating, not a statistical finding.

Request 5 – Counties near or above the EPA CO standard
Status: Not answerable with our current data. The standard (9 ppm over 8 hours, 35 ppm over 1 hour) is about peak values, and we only kept daily averages. The highest daily average anywhere in Virginia in 2025 was 0.67 ppm (Arlington, January 19), but a daily average can hide a short spike, so that is not a compliance check. We would need to re-download the raw EPA files to get peak values.

Our questions for you:
1. Do these results change whether you'd expand, cut, or maintain Virginia's CO programs? Why or why not?
2. With only 7 monitored areas, could you defend a "top 3 counties for funding" answer at a legislative hearing? If not, what's missing?
3. If the dashboard opened on ONE view for you, what should it be?
```

---

## 7. Round 2 outcome: Glibble's needs (final statement)

**Decision after seeing the corrected results:** *Maintain* existing CO reduction programs; do not cut (Richmond rose 11%; 125 places unmeasured) and do not expand reduction programs yet (no evidence which programs caused the improvement). **Investigate Richmond city, Fairfax County, Norfolk city**, and **evaluate monitoring gaps**.

**Glibble's revised takeaway:** "Virginia's monitored areas generally show improvement, Richmond is an exception worth investigating, and our monitoring coverage leaves substantial uncertainty about the rest of the state."

**What Glibble needs from the dashboard:**
1. **Opening view = Virginia map**: monitored places colored by CO, unmonitored places neutral grey labeled "No monitor".
2. **Click a county** → average CO, trend over time, monitoring coverage.
3. **Small state comparison**: Virginia vs. U.S. and neighbors, monitor counts visible.
4. **Coverage summary** always visible ("7 of 133 places monitored").
5. **Separate two kinds of need:** places that need *pollution-reduction* money (measured, high or worsening) vs. places that need *monitoring* money (unknown air quality). Glibble's bar for defensibility at a legislative hearing.
6. National trend and distribution go on secondary pages, not the opening view.

**Chart feedback acted on:**
| Feedback | Change |
|---|---|
| Chart 8 said "slow improvement" for points that actually got worse | Caption now "high CO that is getting worse"; added "above this line = getting worse" label (R2-6). |
| Log-scale histogram would confuse legislators | Chart 4 redrawn on a normal scale, values above 1.2 ppm counted in a note instead of drawn (`round1_v2/4_distribution.png`). |
| Monitor counts on the ranking made Glibble appropriately cautious (e.g., Georgia ranks #1 on 2 monitors) | Keep monitor counts on every state/county comparison → requirement. |

**Glibble's new question — status: Partially answered** (last section of `round2_glibble.ipynb`):
- **72% of Virginians (6.4M of 8.9M) live in a county/city with no CO monitor in 2025**; only 7 of 133 places are measured.
- Most-populated unmonitored places: Prince William County (503k), Virginia Beach city (454k), Loudoun County (450k), Chesterfield County (397k), Chesapeake city (255k), Newport News city (183k), Stafford County (171k), Alexandria city (161k — monitor closed 2016).
- *Limit:* population is only a rough stand-in for exposure; we have no traffic or emissions-source data, so we can't say where unmonitored pollution is likely to be high. → Out of scope for this dataset; noted as a datasheet limitation.

**Where Glibble may conflict with other personas (to confirm in Gork / Dr. Gooper rounds):**
- Glibble opens on a **Virginia state map**; Gork (Oregon resident) needs to find *their own* county fast → default view / location selector conflict.
- Glibble accepts a "shortlist for investigation" from 7 monitors; Dr. Gooper is likely to argue one monitor can't represent a county at all.
