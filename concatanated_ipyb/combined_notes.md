# Combined Project Notes

Each section is labeled with its source filename. The filename links to the original note.

## Source: [Round2_Glibble.md](Round2_Glibble.md)

### Phase 2 – Round 2 notes: Glibble Glorp (decision-maker)

Analysis notebook: `analysis/notebooks/round2_glibble.ipynb`
Charts: updated Round 1 charts in `analysis/figures/round1_corrected/` (from `round1_epa_briefing.ipynb`, re-run with corrected cleaning); Round 2 charts in `analysis/figures/round2_glibble/`
New data outputs: `data/archive_v1/epa_site_year_v1.csv`, `data/archive_v1/epa_cleaning_log_v1.csv`

---

#### 1. Glibble's Round 1 requests and their status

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

#### 2. Cleaning log additions (found while answering Round 1)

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

#### 3. Findings that changed

| Phase 1 / Round 1 claim | Revised | Why |
|---|---|---|
| U.S. CO "decreased 15.2% from 2015 to 2025" | **−12.9%** (all monitors, each counted once) and **−12.9%** (same 106 monitors every year) | Issues 1 & 4. The decline is real, not just from closing monitors, but it was overstated. |
| "Consistent decline" | "Overall downward trend with year-to-year fluctuations" | Glibble's challenge; the chart rises in 2020, 2021 and 2023. |
| Top-10 states (2025, single year) | Full ranking, 2023–25 average, with monitor counts | Single-year state means on 1–2 monitors are noisy (e.g., Arkansas ranks on 1 monitor). |
| (new) Virginia trend | −6% (all VA monitors) / **−11% (same 5 monitors)** vs U.S. −9% (2015–17 → 2023–25) | Virginia's network changed (Alexandria closed, high-reading Fairfax opened in 2016), which hides part of the improvement. |

**Datasheet updates:** (1) Pollutant is CO (parameter 42101), not CO₂ — file names are misleading. (2) Unit is monitor-day after de-duplication. (3) Coverage: 196–276 monitors nationally; only 7 in Virginia; many states 1–3. (4) Daily averages only; cannot evaluate the NAAQS standard.

---

#### 4. Notes for the requirements doc

- **Glibble's bar:** "If someone asked me which three Virginia counties deserve additional CO funding, could your dashboard give a defensible answer?" → the dashboard's real need is decision support at state/county level, not a national trend.
- **Glibble's priority order:** Q4 > Q1 > Q3 > Q2 (weather last: "I don't control the weather").
- **Must-haves from Glibble:** state selector + neighbor comparison on one chart with the same years; county drill-down; visible monitor counts; "No monitor" shown distinctly from low CO; explicit baseline/window on every % change; partial years marked.
- **Likely conflict to watch:** Glibble wants Virginia/state-first; Gork wants "find my county" first; Dr. Gooper will want uncertainty/coverage visible everywhere.

---

#### 5. Round 1 chart updates

| Round 1 chart | What changed | Why |
|---|---|---|
| Number of valid readings by year | Now **monitors with a full year of data** (276 → 196) | Row counts were doubled by the duplicate series; monitors answer Glibble's coverage question directly. |
| Average CO by year | Corrected averages; y-axis from 0; "same 106 monitors" line added; 2026 removed; caption −15.2% → −12.9% | Cleaning Issues 1, 3, 4 + Glibble's "looks dramatic" and "keep 2026 separate". |
| 10 places with highest mean CO (2025) | **All states**, 2023–25 average, Virginia highlighted, monitor count per bar | Glibble: "I need to know where Virginia ranks"; single-year, 1-monitor states were noisy. |
| Distribution (histogram) | Recomputed on de-duplicated monitor-days; median marked; caption notes negatives kept | Cleaning Issues 1 and 2. |
| U.S. population; 15 largest counties; temperature by month | Added the missing one-line captions (Bokeh, re-screenshot for slides) | Assignment requires a caption on every chart. Not re-sent to Glibble (judged not useful for this persona). |

---

#### 6. Round 2 message to paste into the Glibble chat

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

#### 7. Round 2 outcome: Glibble's needs (final statement)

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

---

## Source: [Round2_Gork.md](Round2_Gork.md)

### Phase 2 – Round 2 notes: Gork (end user, Oregon)

Analysis notebook: `analysis/notebooks/round2_gork.ipynb` (run `round2_glibble.ipynb` first — it writes `epa_site_year.csv`)
Charts: `analysis/figures/round2_gork/G1 … G5`
New data: `data/clean/county_land_area_2010.csv`

---

#### 1. Gork's Round 1 feedback, summarized

- **Priorities:** Q4 (is my county improving vs. neighbors) > Q3 (does crowding mean worse air) > Q1 (only if county-level). **Q2 weather: low priority** ("I'd rather understand whether our air is improving before looking into why").
- **Got stuck on:** "monitor-day", readings below zero, what 0.22 ppm means; the 50-state ranking (too much, and Virginia highlighted); population and temperature charts that don't connect to CO; had to re-read the "same 106 monitors" explanation several times.
- **Core unmet need:** "Is the air in my county getting better, and how does it compare with the counties around us?"
- **Wants:** a ready-to-use sentence for a letter: "Our county's CO fell X% over ten years, compared with Y% in neighboring counties."

#### 2. Gork's requests and their status

| # | Request | Status | Reason / result |
|---|---|---|---|
| 1 | Search for my Oregon county; compare with neighboring counties | **Partially answered** | Only **2 of 36** Oregon counties (Multnomah, Washington) have a CO monitor. G3 compares them with each other, nearby states, and the U.S. No county-to-county comparison is possible for the other 34. |
| 2 | Is 0.26 ppm good or bad? What is ppm? | **Answered** | G1: plain-language scale against the EPA limit (9 ppm, 8-hour). Caveat: our values are daily averages, so this shows scale, not compliance. |
| 3 | How would I know if my county has no monitor? | **Answered** | G2: Oregon's 15 most-populated counties, labeled "CO monitor" / "No monitor". ~33% of Oregonians live in a monitored county. |
| 4 | Are some counties getting worse while the U.S. improves? | **Answered** | G4: of 122 U.S. counties with data in both periods, 64 (52%) improved, 20 (16%) about the same (±5%), 38 (31%) got worse. |
| 5 | A one-sentence statement for a meeting | **Answered (Multnomah, Washington only)** | See message. Window and monitor count are stated in the sentence. |
| 6 | Population density compared directly with CO (Q3) | **Answered, with caveats** | G5: average CO rises from 0.16 ppm (rural) to 0.30 ppm (dense urban); Spearman ρ = 0.52 across 143 monitored counties. County density ≠ density around the monitor; groups are our definition. |
| — | Weather (Q2) | **Out of scope for Gork** | Gork deprioritized it; kept for Dr. Gooper / researchers. |

#### 3. Data and cleaning additions

| Issue | Rows affected | What we did | Rejected alternative |
|---|---|---|---|
| **Q3 needs land area; Census population file has none.** | All counties | Added `county_land_area_2010.csv` (3,221 counties, `CENSUSAREA` = land sq mi, U.S. Census 2010 cartographic boundary file, via `github.com/plotly/datasets/geojson-counties-fips.json`). Density = 2025 population ÷ land area. | Census.gov Gazetteer (preferred source) was blocked from our environment. Computing area from shapefiles: same result, more work. |
| **Connecticut planning regions have no FIPS in our census file** (2020–2025 file has no codes). | 9 CT planning-region rows | Excluded from the FIPS lookup (asserted FIPS unique). EPA CT monitors use old county names → matched to old CT counties with **2019 population**. | Mapping old counties to new planning regions: boundaries don't nest cleanly. |
| **Puerto Rico** has no census row or land area. | 5 municipalities | Dropped from density analysis (still in national CO averages). | — |
| **"About the same" threshold for G4.** | 122 counties | ±5% counted as "about the same", since small changes at ~0.2 ppm can be measurement noise. | 0% cutoff: would call tiny noise "worse". |
| **County window rule.** | — | A county needs ≥2 of 3 years in **both** 2015–17 and 2023–25 to be compared. | Requiring all 3 years: drops Multnomah (missing 2017). |

**Datasheet updates:** add land-area source and limits; note that density uses 2025 population and 2010 boundaries; urban/rural groups (<100, 100–1,000, 1,000–5,000, 5,000+ people/sq mi) are our own definition, not Census urban/rural.

#### 4. Notes for the requirements doc

- **Gork's must-haves:** county search box; "No monitor" shown explicitly (never 0 or blank); plain-language meaning of ppm with a good/bad reference; one screenshot-ready statement per county with window + monitor count; few controls before seeing something.
- **Shared with Glibble (strongest evidence):** county-level view, explicit "No monitor" state, monitor counts, explicit comparison window, neighbor comparison.
- **Conflict:** Glibble wants a **Virginia map** as the opening view; Gork wants to **search their own county**. Possible resolution: open on a U.S./state map with a prominent county search box that jumps to the county card.
- **Conflict:** Glibble is comfortable with 3-year windows and ppm; Gork needs plain language and a reference line. → Two layers: plain summary card on top, details below.

---

#### 5. Round 2 message to paste into the Gork chat

Attach these 5 images in order:
1. `analysis/figures/round2_gork/G1_what_ppm_means.png`
2. `analysis/figures/round2_gork/G2_oregon_coverage.png`
3. `analysis/figures/round2_gork/G3_oregon_vs_neighbors.png`
4. `analysis/figures/round2_gork/G4_counties_better_worse.png`
5. `analysis/figures/round2_gork/G5_density_vs_co.png`

```
Hi Gork, thanks for being honest about where you got stuck. We took your questions back to the data and made five simpler charts focused on Oregon and on the questions you said matter most. We dropped the 50-state ranking, the daily-readings chart, and the separate population and temperature charts.

A few plain-language definitions first:
- CO (carbon monoxide) is a gas that comes mostly from car exhaust and burning fuel.
- ppm means "parts per million": how many CO molecules there are in every million molecules of air.
- A "monitor" is an air-testing station that measures CO every day at one spot, usually near a busy road or downtown.
- Some readings were slightly below zero because the instruments have tiny errors when there's very little CO; that's normal and we no longer show that chart.

For "change over time" we compare the average for 2015–2017 with the average for 2023–2025. Using three-year averages keeps one unusual year from skewing the result.

YOUR QUESTIONS

1. Is 0.26 ppm good or bad? (Chart 1)
The EPA's health limit for CO is 9 ppm averaged over 8 hours. Typical levels are around 0.2–0.3 ppm, far below that. One caution: our numbers are daily averages, and the limit is about the worst 8 hours, so this shows the scale, not whether a place officially passes.

2. How would I know if my county has no monitor? (Chart 2)
Only 2 of Oregon's 36 counties have a CO monitor: Multnomah and Washington. That covers about a third of Oregonians. Clackamas, Lane, Marion and the other 31 counties have no CO data at all. The dashboard will say "No monitor" for those counties, never show them as zero or as clean air.

3. Is my county improving compared with nearby places? (Chart 3)
Partially answered, because only two Oregon counties are measured.
- Multnomah County: 0.26 → 0.16 ppm, 38% lower
- Washington County: 0.35 → 0.23 ppm, 35% lower
- Nearby states: Washington 41% lower, Idaho 31% lower, California 10% lower, Nevada 11% lower
- U.S. overall: 9% lower
Each Oregon county's number comes from a single monitor, so it describes that spot, not every street.

4. Are some counties getting worse while the U.S. improves? (Chart 4)
Yes. Of 122 U.S. counties with data in both periods, 64 (52%) improved, 20 (16%) stayed about the same, and 38 (31%) got worse. So the national average hides real differences.

5. Do more crowded places have worse air? (Chart 5)
We added land-area data so we could compare people per square mile with CO. On average, CO goes up as counties get more crowded: about 0.16 ppm in rural counties, 0.23 in suburban, 0.29 in urban, and 0.30 in the densest. Washington County, OR (suburban) is right at its group's average; Multnomah (urban) is well below its group. Two cautions: this only covers the 143 counties that have a monitor, and a monitor's spot (often near a road) may not match the whole county.

SENTENCES YOU COULD USE
If you live in Multnomah or Washington County:
- "Multnomah County's carbon monoxide level fell 38% between 2015–2017 and 2023–2025 (from 0.26 to 0.16 ppm), compared with a 9% drop for the U.S. as a whole. This is based on one air-quality monitor in the county."
- "Washington County's carbon monoxide level fell 35% between 2015–2017 and 2023–2025 (from 0.35 to 0.23 ppm), compared with a 9% drop for the U.S. as a whole. This is based on one air-quality monitor in the county."
If you live in any other Oregon county, the honest sentence is: "Our county has no carbon monoxide monitor, so nobody is publicly measuring CO here."

Our questions for you:
1. Which Oregon county does your group live in?
2. Does any of this change what you'd say at your meeting or put in your letter? What would you say now?
3. Which of these five charts could you screenshot and explain to a room of neighbors as-is? Which couldn't you?
4. What do you still need that's missing?
```

---

#### 6. Round 2 outcome: Gork's needs (final statement)

**Gork's county:** Washington County, OR. Wants to compare with Multnomah and Clackamas.

**What Gork would now say at the meeting:** "The air-testing station in Washington County recorded 35% less carbon monoxide in 2023–2025 than in 2015–2017, a bigger improvement than the 9% national decline. But this is one testing location, so we don't know if every neighborhood saw the same improvement." Plus: only 2 of 36 Oregon counties have CO monitors → ask officials whether enough places are measured.

**Charts Gork would screenshot:** G2 (coverage — "most eye-opening"), G3 (vs. neighbors — "most useful"), G4 (31% of counties got worse). **Would not:** G1 (empty space made the county's value invisible), G5 (Multnomah reads lower than Washington, so it might be misread as disproving the pattern).

**Gork's follow-up requests and status** (notebook section "Follow-up after Gork's Round 2 reply"):

| Request | Status | Result |
|---|---|---|
| Where is Washington County's monitor — highway, neighborhood, downtown? | **Answered (outside source)** | Coordinates (45.399, −122.746) place it in Tualatin beside I-5. Oregon DEQ describes its Tualatin I-5 station as 25 m from the freeway, measuring CO (DEQ 2018, *Location Selection for Six New Air Toxics Trends Monitoring Stations*). It is a **near-road** site, so it shows air beside a freeway, not a typical neighborhood. Multnomah's is in SE Portland. |
| Compare with Clackamas | **Not answerable with this data** | No CO monitor in Clackamas. |
| Simple Oregon map of monitored counties | **Answered** | New chart G6 (statewide + Portland-area zoom, monitor locations marked). |
| Why 13% before and 9% now? | **Answered → finding revised** | See below. |

**Chart changes:**
| Chart | Change | Why |
|---|---|---|
| G1 | Zoomed to 0–0.6 ppm with bars; the 9 ppm limit described in text ("about 40× Washington County's level") instead of drawn | Gork: county value invisible in empty space. |
| G3 | Legend spelled out ("open circle = before, filled = now"); caption says the line runs before → now | Gork: circles took a moment to understand. |
| G5 | Caption explains Washington County's monitor is 25 m from I-5 | Gork worried the chart would be misread. Monitor siting, not county density, explains Washington > Multnomah. |
| G6 | New Oregon map | Gork: "easier to show at a meeting than a population chart." |

**Finding revised: one standard for percent change.** The national decline was reported as −12.9% (single years 2015 vs 2025) and −8.6% (3-year averages 2015–17 vs 2023–25). Both are correct, but 2015 is the highest year in the series and 2025 the lowest, so the single-year comparison picks the extremes. **Decision: all percent changes now use 3-year windows (U.S. −9%).** The single-year figure is kept only for the same-monitor check. Updated: Chart 2 caption in `round1_epa_briefing.ipynb`. Note: the Glibble Round 2 message quoted −12.9%; the cleaning log now records why we moved to −9%.

**Data gap logged:** the cleaned EPA files dropped `Local Site Name` / `Address`; re-pulling them would let the dashboard describe every monitor's surroundings (near-road, neighborhood, downtown) without outside lookups.

**New requirements evidence:**
- **"What kind of place is this monitor?"** shown with every county value (Gork; ties to Dr. Gooper's representativeness concern).
- **Map of monitored vs. unmonitored counties**: now requested by **both** Glibble (Virginia) and Gork (Oregon), making it the strongest must-have.
- **One consistent comparison window** across every view.

Sources: Oregon DEQ, *Location Selection for Six New Air Toxics Trends Air Monitoring Stations* (2018), https://cms.oregon.gov/deq/FilterDocs/aqmlocasixmon.pdf

---

## Source: [Round3_Gooper.md](Round3_Gooper.md)

### Phase 2 – Round 3: Dr. Gooper (skeptical domain expert)

Paste the Dr. Gooper persona prompt first (new ChatGPT chat), then the message below.

Attach these 7 images in order:
1. `analysis/figures/round1_corrected/1_monitors_per_year.png`
2. `analysis/figures/round1_corrected/2_average_co_by_year.png`
3. `analysis/figures/round2_gork/G4_counties_better_worse.png`
4. `analysis/figures/round2_gork/G5_density_vs_co.png`
5. `analysis/figures/round2_glibble/R2-4_virginia_coverage.png`
6. `analysis/figures/round2_glibble/R2-5_virginia_counties.png`
7. `analysis/figures/round2_gork/G3_oregon_vs_neighbors.png`

```
Dr. Gooper, we'd like you to challenge our strongest findings before we build a dashboard on them. For each finding, please tell us (a) your specific concern, (b) what evidence would resolve it, and (c) whether you'd trust the finding as currently stated. Seven charts are attached.

=== DATA ===
- EPA AQS daily summary files for carbon monoxide (parameter 42101), 2015 to June 1, 2026. Fields kept: state, county, latitude, longitude, local date, daily arithmetic mean (ppm). We did NOT keep site ID, POC, sample duration, 1st max value, site name/address, or method code.
- U.S. Census county population estimates 2010–2025.
- County land area (sq mi) from the Census 2010 cartographic boundary file, used for population density.
- NOAA daily weather (2010–2025), aggregated to county-month. Not used in the findings below; both stakeholders ranked weather lowest.

=== CLEANING LOG (what we did, rows affected, what we rejected) ===
1. Duplicate rows per monitor-day. 99.8% of monitor-days had 2+ rows (EPA lists the 1-hour and 8-hour running-average series separately; some sites have 2 instruments). Because we dropped sample duration and POC we can't tell them apart, so we averaged them: 2,023,812 rows → 1,003,950 monitor-days. The paired values differ by a median of 0.013 ppm (95th percentile 0.062). Rejected: keeping the first row (arbitrary). Preferred fix not yet done: re-pull raw data and keep one sample duration.
2. Monitors identified by rounded latitude/longitude, not AQS site ID.
3. Negative daily values (8,869 monitor-days, 0.9%, min −0.46 ppm) kept as instrument noise near the detection limit. Values above 2 ppm (297 monitor-days, max 18.96 ppm, mostly Puerto Rico) kept.
4. 2026 (partial year) excluded from all year-to-year comparisons.
5. A monitor-year counts only if ≥75% of days are reported. 339 of 2,973 monitor-years dropped.
6. Averages built bottom-up (monitor-day → monitor-year → county/state/national), so each monitor counts once per year. A county with several monitors is the simple mean of its monitors.
7. EPA vs Census county-name mismatches (e.g., "Saint Clair" vs "St. Clair", "Baltimore (City)", Virginia's same-name counties and independent cities) fixed by normalized names, with an assertion that only Puerto Rico fails to join. Virginia FIPS verified from coordinates.
8. All percent changes compare the 2015–2017 average with the 2023–2025 average. A county or state needs ≥2 of 3 years in BOTH windows to be compared. We switched to this after noticing that single years (2015 vs 2025) give −12.9% for the U.S., because 2015 is the highest year and 2025 the lowest in the series.
9. Spot check: 20 random processed monitor-days compared with the input rows, 20/20 match.

=== FINDINGS ===

Finding 1 – U.S. CO declined, and not just because monitors closed. (Charts 1, 2)
- Monitors meeting the 75% rule fell from 276 (2015) to 196 (2025).
- U.S. average: 0.296 ppm (2015–17) → 0.271 ppm (2023–25), −9%.
- Using only the 119 monitors with full data in all six window years: −8%. The 106 monitors reporting every year 2015–2025 show the same single-year change as all monitors (−12.9%).
- The decline is not steady: the annual average rises in 2020, 2021 and 2023.

Finding 2 – The national decline hides very different local trends. (Chart 3)
- Of 122 counties with data in both windows: 64 (52%) fell by 5% or more, 20 (16%) changed less than 5%, 38 (31%) rose by 5% or more.
- We treat ±5% as "about the same" because small changes at ~0.2 ppm may be measurement noise. Most of these counties have 1–2 monitors.

Finding 3 – More densely populated counties have higher average CO. (Chart 4)
- 2023–25 average by county population density: <100 people/sq mi 0.16 ppm (22 counties), 100–1,000 0.23 ppm (51), 1,000–5,000 0.29 ppm (59), 5,000+ 0.30 ppm (11).
- Spearman rank correlation between density and CO: 0.52, n = 143 monitored counties.
- Density = 2025 population / 2010 land area. Density groups are our own definition, not Census urban/rural.

Finding 4 – Large populations live where CO isn't measured at all. (Chart 5)
- Virginia: 7 of 133 counties and independent cities had a CO monitor in 2025. 72% of Virginians (6.4M) live in an unmonitored county/city.
- Oregon: 2 of 36 counties have a CO monitor; about two-thirds of Oregonians live in unmonitored counties.

Finding 5 – Local trends we plan to highlight to stakeholders. (Charts 6, 7)
- Richmond city, VA: 0.289 → 0.320 ppm (+11%), the second-highest in Virginia. One monitor.
- Fairfax County, VA: highest in Virginia, 0.380 (2017–19) → 0.348 ppm (−8%). One monitor, opened 2016.
- Washington County, OR: 0.346 → 0.225 ppm (−35%), vs. U.S. −9%. One monitor, which Oregon DEQ documents as a near-road site 25 m from I-5 in Tualatin.
- Virginia overall: −6% using all its monitors, −11% using the same 5 monitors throughout (Alexandria closed in 2016; Fairfax opened in 2016).

=== WHAT THE DASHBOARD WILL CLAIM ===
- Show CO level and trend for every monitored county, with monitor count and the comparison window.
- Label unmonitored counties "No monitor", never as zero or clean air.
- Compare a state with its neighbors and the U.S.
- Show CO by population-density group.

Would you cite this work as it stands? What would need to change first?
```

#### After Dr. Gooper replies

For each challenge, record in the cleaning log or findings: **challenge → does it hold up? → what we changed (finding / cleaning / datasheet) → why**. The assignment asks for this explicitly.

Challenges we expect, and what we can already say:
- **Site ID vs. rounded coordinates; dropped POC / sample duration** → real limitation; strongest fix is re-pulling raw AQS data.
- **One monitor = one county?** → Agree. Every county value already shows its monitor count; Washington County, OR is near-road.
- **Detection limit / noise** → the ±5% "about the same" band is a judgment call; could test sensitivity at ±10%.
- **Density ≠ monitor surroundings** → Agree. Finding 3 is an association between county density and where monitors sit; not causal.
- **Multiple comparisons (Finding 2, Richmond)** → 122 counties tested; some "worse" counties are expected by chance. Treat Richmond as "investigate", not "proven".
- **Annual mean vs. health-relevant peaks** → we don't have peaks (no 1st max value); cannot assess the 9 ppm standard.

---

#### Dr. Gooper's response (summary)

**Decision: "Major revisions required before citation."**
- Monitoring coverage (Finding 4): provisionally citable after verifying site IDs and population joins.
- National trend (Finding 1): promising; citation withheld until processing is corrected.
- County trends (2) and density association (3): exploratory only.
- Highlighted local findings (5): not ready for public-facing conclusions.
- **Non-negotiable:** fix the 1-hour/8-hour averaging and re-run everything.

#### Challenge log (challenge → holds up? → what we change → why)

| # | Challenge | Holds up? | Change | Status |
|---|---|---|---|---|
| C1 | Averaging the 1-hour and 8-hour-running-average series (and separate instruments) is not valid deduplication; the 20-row spot check only verifies our procedure, not its validity. | **Yes.** They are different measurement products; a 0.013 ppm median gap is not negligible next to 5–11% changes at ~0.25 ppm. | Re-download raw AQS daily files; keep site ID, POC, sample duration, method, units, event type, observation %, 1st max value, site name/address. Use **one series (1-hour)** and **one instrument per site** before aggregating. Recompute everything; publish an old-vs-new comparison. | **Done** (`pipeline/01_epa_cleaning.ipynb`) |
| C2 | Monitors identified by rounded coordinates, not AQS site IDs. | **Yes.** | Site ID = State Code + County Code + Site Num. | **Done** (`round3_gooper.ipynb`) |
| C3 | "U.S. average" implies geographic/population representativeness; it is an equal-weight average of reporting monitors. | **Yes.** | Rename to "average at reporting U.S. monitors". Add bootstrap uncertainty intervals (resampling monitors). Show site-type/geography of the consistent panel. | **Done** (`round3_gooper.ipynb`) |
| C4 | 75% completeness can miss a whole winter; CO is seasonal. | **Yes.** | Add a seasonal-coverage rule (each quarter ≥ 75% of days, EPA-style) and test whether the trend persists. | **Done** (`round3_gooper.ipynb`) |
| C5 | ±5% "about the same" band is arbitrary; 122-county comparisons invite chance outliers. | **Yes.** | Show absolute ppm change + monitor count; sensitivity at ±5/10/15%; consistent-monitor restriction; uncertainty per county. Retitle as "monitored counties with lower monitor-based averages". | **Done** (`round3_gooper.ipynb`) |
| C6 | Density chart hides individual counties; site type (near-road vs other) may drive the pattern. | **Yes.** | Scatter of individual counties with trend line + within-group spread; test with near-road/traffic sites separated (site names / AQS site metadata). Keep wording as association only. | **Done** (`round3_gooper.ipynb`) |
| C7 | Coverage % must be tied to a year and a clear definition; a monitor across a county line may still be informative. | **Partly.** Year (2025) and join were stated; the "no information" implication is a fair warning. | Definition text: "residents of counties/independent cities without an active CO site in 2025". List Virginia's 2025 sites with AQS IDs and populations. | **Done** |
| C8 | Local findings (Richmond +11%, Washington Co. −35%, Fairfax) are single sites; "faster than the U.S." isn't established by differing percentages. | **Yes.** | Present as "candidates for investigation". Add per-site history, completeness, method changes, seasonal profile, uncertainty. Fairfax's different baseline made explicit. | **Done** (`round3_gooper.ipynb`) |
| C9 | −0.46 ppm and 18.96 ppm need investigation, not automatic retention. | **Yes.** | Check method codes, event flags and observation % for extreme values before deciding. | **Done** (`round3_gooper.ipynb`) |
| C10 | Different monitor denominators (106, 119, 196, 234) unexplained. | **Yes.** | Glossary of panels in notebook + dashboard tooltip. | **Done** |
| C11 | Chart titles overstate evidence. | **Yes.** | Adopt Dr. Gooper's wording table for all titles. | With C1 re-render |
| C12 | What does a user see for a one-monitor county? | Design question | Requirements doc: county card states "1 monitor — describes this location (site name), not the whole county", with site type and map pin. | Requirements doc |

**Datasheet updates:** measurement definition (1-hour series, one POC per site), site identity by AQS ID, completeness rules (daily ≥75% of hours; quarterly ≥75% of days), equal-weight monitor averages are not population-weighted, coverage figure definition.

---

#### Corrected results (v2) — what changed and why

New notebooks: `pipeline/01_epa_cleaning.ipynb` (rebuild from raw AQS), `round3_gooper.ipynb` (re-analysis). Charts: `analysis/figures/round3_gooper/R3-1 … R3-4`. Raw files: `data/raw/epa/daily_42101_2015–2026.csv`, row counts asserted equal to EPA's published counts.

##### v2 cleaning log (raw → analysis)
| Step | Rows | Note |
|---|---|---|
| Raw rows (12 files, all match EPA's published counts) | 2,023,812 | |
| Keep 1-hour series | → 1,011,914 | 8-hr rows kept only for the daily 8-hr max. The 8-hr minus 1-hr daily mean averaged +0.0017 ppm (5–95%: −0.040 to +0.046). |
| Drop "Excluded" event twin | → 1,011,795 (−119) | Keep what was measured. |
| Days with ≥75% of hours | → 989,367 (−22,428) | |
| Drop daily means < −0.2 ppm (zero drift) | → 988,614 (−753) | Worst: Lompoc H Street, CA (241 days). 7,777 small negatives (−0.2 to 0) kept. |
| One POC per site-year | → 979,972 (−8,642) | 8,296 site-days had 2 instruments. |
| Site-years complete (every quarter ≥75%) | 2,225 of 2,586 annual-complete | **361 (14%) passed the old annual rule but had a seasonal gap.** |
| Spot check vs raw | 20/20 | |

**Kept extremes:** Oregon (both sites) ≈ 10 ppm daily means on Sept 13–14, 2020 (Labor Day wildfire smoke; not EPA-flagged); Puerto Rico Bayamón/Ponce spikes Feb 2021 (17.6 ppm). Real events; outside the comparison windows.

##### Findings: before (v1) and after (v2)
| Finding | v1 (presented to stakeholders) | v2 (corrected) | Verdict |
|---|---|---|---|
| 1. Average at reporting U.S. monitors, 2015–17 → 2023–25 | −8.6% | **−7.6% (95% CI −12 to −3)**; same 60 monitors: −9.3% (−15 to −4); same 39 monitors every year: −10.0% (−17 to −3) | **Holds**, slightly smaller. Decline not explained by network change. |
| Monitors per year (complete) | 276 → 196 | 238 → 159 (stricter seasonal rule) | Denominators now defined (glossary). |
| 2. Counties lower / same / higher (±5%) | 64 / 20 / 38 of 122 | 50 / 15 / 30 of 95 | **Revised.** With 95% intervals: **15 clearly lower, 8 clearly higher, 72 unclear.** "31% got worse" is withdrawn. Thresholds ±10%: 39/33/23; ±15%: 34/40/21. |
| 3. Density vs CO | ρ = 0.52 (n=143) | **ρ = 0.47 (n=133); excluding near-road monitors ρ = 0.44 (n=120)** | **Holds as association.** Not driven by near-road sites. |
| 4. Coverage (2025) | VA 7/133, 72%; OR 2/36, ~67% | **VA 7/133, 72.3% (6.42M); OR 2/36, 67.1% (2.87M)**, AQS IDs listed | **Holds.** Definition: residents of counties/cities without an active CO site in 2025. |
| 5a. Richmond city, VA (Bryan Park, 517600025) | +11% | **+17%** (2023–24 only; 2025 fails Q-completeness); interval −140% to +174% | **Candidate for investigation only.** Direction consistent, size uncertain. |
| 5b. Fairfax Co., VA (Springfield **Near Road** Site, 510590031) | −8% (base 2017–19) | −8% (base 2017–19); not comparable on standard window | Near-road site; different baseline must be labeled. |
| 5c. Washington Co., OR (Tualatin – Bradbury Court, 410670005) | −35% | **Not comparable**: no seasonally complete year 2015–19 (lowest quarter 26–74%); **5 method codes** over the period. Annual-75% rule: −35% (−98 to +29). Since 2020–22: −12%. | **Withdrawn** as a headline. |
| 5d. Multnomah Co., OR (SE Lafayette, 410510080) | −38% | Not comparable on standard window; first 3 complete years (2015, 2018, 2019) → 2023–25: −32% | Sensitivity only. |
| Virginia overall | −6% / −11% (same 5) | −6.8% / −14.1% (same 3 monitors) | Directionally holds; wide intervals. |
| Glibble Request 5 (EPA 8-hr standard) | Not answerable | **Answerable now.** 0 U.S. site-years 2023–25 with 2nd-highest 8-hr max > 9 ppm; Virginia max 1.3 ppm (Richmond). | **Answered.** |

##### Consequences for what stakeholders were told
- **Gork's meeting sentence (Washington Co. −35%) is no longer supported.** Replacement: "Washington County's only CO monitor sits beside I-5. Its readings have been roughly flat since 2021, and earlier years had too many gaps to compare."
- **Glibble's Richmond concern stands as an investigation priority**, not a proven increase. The 7/133 coverage finding is unchanged.
- **The U.S. figure becomes −8% (CI −12 to −3)** everywhere.

---

#### Follow-up message to Dr. Gooper (answers the three questions)

Attach: `analysis/figures/round3_gooper/R3-1_national_trend_ci.png`, `R3-2_county_changes_ci.png`, `R3-3_density_scatter.png`, `R3-4_focus_sites.png`.

```
Dr. Gooper, we rebuilt the dataset from the raw AQS daily files (all 12 files match EPA's published row counts) and re-ran every finding. Four charts are attached.

NEW PROCESSING
- 1-hour series only for concentrations (its Arithmetic Mean is the daily mean of hourly values). 8-hour rows used only for their daily max, for the 8-hour standard. For reference, the 8-hr minus 1-hr daily means averaged +0.0017 ppm (5–95%: −0.040 to +0.046).
- AQS site IDs. One POC per site-year (most valid days; 8,296 site-days had two instruments).
- Days need ≥75% of hours. Where a day had both "Included" and "Excluded" event rows (119 cases), we kept "Included".
- Daily means below −0.2 ppm dropped as zero drift (753 days; worst site Lompoc H Street, CA, 241 days). Smaller negatives kept.
- A site-year counts only if every quarter has ≥75% of days. 2026 excluded.
- Extremes kept but documented: both Oregon sites ≈10 ppm on Sept 13–14, 2020 (Labor Day wildfire smoke); Puerto Rico spikes in Feb 2021.
- Spot check now compares 20 processed rows with the raw files: 20/20.

YOUR QUESTION 1: How much do the findings change?
- U.S. (equal-weight average of reporting monitors), 2015–17 → 2023–25: −7.6%, 95% bootstrap CI −12 to −3 (was −8.6%). Same 60 monitors in all six window years: −9.3% (−15 to −4). Same 39 monitors every year: −10.0% (−17 to −3). Near-road sites are 20% of 2025 monitors and 15% of the 39-site panel.
- Counties: 95 now comparable (was 122). Using 95% intervals from year-to-year variation, 15 are clearly lower, 8 clearly higher and 72 unclear. We are withdrawing "31% of counties got worse." With ±5/10/15% thresholds the "higher" count is 30/23/21.
- Density: Spearman ρ = 0.47 (n=133), and 0.44 (n=120) after excluding counties with near-road monitors. We describe it only as an association.
- Coverage: unchanged. Virginia 7 of 133 counties/cities had an active CO site in 2025, and 72.3% of residents live outside them; Oregon 2 of 36, 67.1%. Site IDs are listed in the notebook.
- Richmond (Bryan Park, 517600025): +17%, but 2025 fails the seasonal rule, so the late window has only 2023–24 and the interval runs from −140% to +174%. We treat it as a candidate for investigation.
- Washington County, OR (Tualatin – Bradbury Court, 410670005): no seasonally complete year before 2020 (lowest quarter 26–74%) and five method codes over the period. The −35% is withdrawn. Since 2020–22 it is −12%.
- Fairfax (Springfield Near Road Site, 510590031): opened 2016, so its −8% uses a 2017–19 baseline, which is now labeled.
- New: no U.S. site-year in 2023–25 had a 2nd-highest daily 8-hour max above 9 ppm. Virginia's highest was 1.3 ppm.

YOUR QUESTION 2: Seasonal gaps
361 of 2,586 site-years (14%) passed the old annual 75% rule but had a quarter below 75%. With the every-quarter rule, the trend is −7.6% (−8.9% under the annual rule), so the decline persists.

YOUR QUESTION 3: What a user sees for a one-monitor county
The county card will lead with "1 monitor — this value describes one location, not the whole county", the site name and type (for example "Springfield Near Road Site, beside a road"), a map pin, the years with complete data, the comparison window, and the 95% interval. If the interval includes zero, the card says "no clear change". Chart titles follow your suggested wording, e.g. "Average CO at reporting U.S. monitors declined."

Would you now consider citing any of the concentration findings? Which, if any, still need more work?
```

---

#### Round 3b — Dr. Gooper's third review and our answers

**Verdict:** national trend *conditionally citable*; coverage *citable after source audit*; density association *citable after fixing sample counts*; county classifications and local site changes *not yet*. Remaining asks: county interval method + multiple comparisons; the 96-vs-120 density count; a reproducible national interval; careful regulatory labelling; and a dashboard that separates **measured values / statistically supported trends / exploratory associations**.

| # | Challenge | Holds up? | What we did | Result |
|---|---|---|---|---|
| G1 | County intervals from 2–3 annual means are unstable; 95 simultaneous tests. | **Yes.** v2 used a Welch t-interval (1–4 degrees of freedom) with no correction. | Replaced with deseasonalized monthly values (≈36 months per window), a 6-month moving-block bootstrap (2,000 reps), and Benjamini–Hochberg FDR 5% and Bonferroni corrections. | Lower / higher / inconclusive: annual Welch 15/8/72; monthly uncorrected 32/21/42; **FDR 30/17/48**; Bonferroni 19/9/67. **The classification depends on the method**, so it stays exploratory. Caveat: 6-month blocks may not fully capture year-to-year variation. |
| G2 | Density: 96 + 37 = 133, yet n = 120 after "excluding near-road". | **Yes, labelling error.** We excluded near-road *monitors*; 24 of the 37 near-road counties also have other monitors and stayed in. | Report both versions. | All counties ρ = 0.47 (n=133); near-road monitors removed ρ = 0.44 (n=120); **near-road counties removed ρ = 0.48 (n=96)**. |
| G3 | National bootstrap may ignore dependence among nearby monitors; panels differ in composition. | **Yes.** | Documented the recipe (resample whole sites; equal-weight years). Added a **state-cluster bootstrap** and a composition table. | All monitors −7.6%: site bootstrap −12 to −3, **state-cluster −13 to +1**. 60-site panel −9.3%: −15 to −4 → **−15 to +3**. Panels over-represent the West (45–49% vs 39–42%) and under-represent the South (13–15% vs 26–27%). |
| G4 | Regulatory check needs the standard's definition and event handling; don't compare an annual mean with the 8-hr standard. | **Yes.** | Relabelled as a **screening check**: we use the 2nd-highest *daily* 8-hr max (can overlap → ≥ the official non-overlapping value) with event days included, so it errs high. Separate labels and axes for annual mean vs 8-hr max. | "No site-year above 9 ppm in 2023–25" kept only as a conservative screen, not a compliance finding. |
| G5 | Dashboard should separate evidence types. | **Yes.** | → Requirements doc: three badges (*Measured* / *Supported trend* / *Exploratory*). | — |

**Revised citation language for the national trend:**
> Average CO concentrations at reporting U.S. monitoring sites (1-hour series, sites with every quarter ≥75% complete) were about 8% lower in 2023–2025 than in 2015–2017. The decline persisted among consistently reporting sites. Its 95% interval excludes zero when resampling sites (−12% to −3%) but not when allowing for correlation among sites in the same state (−13% to +1%).

##### Message to Dr. Gooper (answers to the third review)

Attach `analysis/figures/round3_gooper/R3-2b_county_changes_fdr.png`.

```
Dr. Gooper, thank you. Answers to your remaining questions:

1. HOW THE COUNTY INTERVALS WERE CALCULATED, AND MULTIPLE COMPARISONS
You were right to be suspicious. The previous intervals were Welch t-intervals on 2–3 annual means per window (1–4 degrees of freedom), with no multiple-comparison correction.
We replaced them. For each county we now use monthly means (about 36 months per window) minus that county's own month-of-year average, so seasonality is removed. We test the window difference with a 6-month moving-block bootstrap (2,000 reps) inside each window and correct p-values across all 95 counties.
Results (lower / higher / inconclusive):
- Old annual-mean method: 15 / 8 / 72
- Monthly method, uncorrected: 32 / 21 / 42
- With Benjamini–Hochberg FDR 5%: 30 / 17 / 48 (chart attached)
- With Bonferroni: 19 / 9 / 67
Because the counts depend this much on the method, and 6-month blocks may not fully capture year-to-year variation, we will present county changes as exploratory. We'll show each county's interval and say "statistically inconclusive" rather than "no change". We are not citing a county count as a result.

2. DENSITY SAMPLE COUNTS
A labelling error on our part. The n=120 analysis removed near-road MONITORS, so 24 of the 37 counties with a near-road site stayed in through their other monitors. Removing every county with any near-road site gives n=96, ρ = 0.48. All counties: n=133, ρ = 0.47. Both are now labelled.

3. REPRODUCIBLE NATIONAL INTERVAL
Recipe: the unit is the AQS site. Draw sites with replacement (unstratified, 2,000 reps, fixed seed). Keep each drawn site's complete years together. Average across drawn sites by year, average each window's three years equally, and take late/early − 1.
Allowing for dependence by resampling whole states widens the interval. All monitors −7.6%: site bootstrap −12% to −3%, state-cluster −13% to +1%. 60-site panel −9.3%: −15% to −4% becomes −15% to +3%. So the decline is consistent across every analysis, but under state-level clustering we can't exclude zero at 95%.
The consistent panels also over-represent the West (45–49% vs 39–42% of all sites) and under-represent the South (13–15% vs 26–27%), which may explain their slightly larger decline.
Proposed citation: "Average CO at reporting U.S. monitoring sites was about 8% lower in 2023–2025 than in 2015–2017 (1-hour series; sites with every quarter ≥75% complete). The decline persisted among consistently reporting sites; its 95% interval excludes zero when resampling sites (−12% to −3%) but not when allowing for correlation within states (−13% to +1%)."

4. REGULATORY COMPARISON
Now labelled a screening check, not a compliance finding. We use the 2nd-highest DAILY max of 8-hour running averages, which can include overlapping periods and so can only be higher than the official non-overlapping value. Wildfire and other event days are included. Annual means and 8-hour maxima get separate labels and are never on the same axis.

5. DASHBOARD
Every number will carry one of three badges: Measured (a site's values), Supported trend (interval excludes zero after correction), or Exploratory (associations and inconclusive changes). Single-monitor counties always show the site name and type.

Is the national statement above one you'd cite? Is there anything else before you'd endorse the dashboard?
```

---

#### Final review — outcome (no reply sent)

**Decision: conditional endorsement for public dashboard release.**

| Finding | Dr. Gooper's final decision |
|---|---|
| National monitoring-site CO decline (~8%) | **Cite with qualifications**, using the approved wording below. Not "U.S. CO significantly decreased." |
| Monitoring coverage (VA 7/133, 72.3%; OR 2/36, 67.1%) | **Cite after source audit** (AQS site list + Census aggregation) |
| Population-density association (ρ 0.47 / 0.44 / 0.48) | **Cite descriptively**; not causal, not generalized to unmonitored counties |
| County trend classifications | **Exploratory only** |
| Individual local trends (Richmond, Fairfax, Tualatin) | **Site-level descriptions only** |
| 8-hr standard check | **Screening only**, not a compliance determination |

**Approved national wording:**
> Average CO at reporting U.S. monitoring sites was approximately 8% lower in 2023–2025 than in 2015–2017. This decline was observed in both the full monitoring network and consistent-site panels. However, uncertainty estimates depend on the treatment of spatial dependence: the 95% confidence interval excludes zero when resampling individual sites (−12% to −3%) but includes zero when clustering by state (−13% to +1%). These estimates describe reporting monitoring locations, not population-weighted U.S. exposure.

**Small fixes made after the final review**
| Feedback | Change |
|---|---|
| "Significant after FDR" overstates certainty; explain what FDR controls | Legend now "FDR-flagged decrease / increase"; caption notes method sensitivity (Bonferroni 19/9) and "exploratory". |
| Document the p-value procedure and seasonal adjustment | Added step-by-step recipe to `round3_gooper.ipynb`; p-value now uses the standard (count + 1)/(B + 1) form (counts unchanged: 30/17/48). |
| Don't say the overlapping 8-hr value "can only be higher" | Reworded to "may include overlapping periods and differs from EPA's regulatory calculation" → screening check only. |

**Requirements handed to the dashboard spec (Step 3):**
1. **Reproducibility page:** measurement-selection rules, seasonal completeness, bootstrap procedures, all exclusions.
2. **Explicit evidence-category rules** (Dr. Gooper's definitions): *Measured* = observed value at a site under stated completeness rules; *Supported trend* = direction holds under **all** prespecified uncertainty and sensitivity analyses (so the national decline is **not** "supported" because state clustering includes zero; it is a *measured decline with uncertainty*); *Exploratory* = associations, tentative or method-sensitive results (density, county classifications).
3. **Denominators and periods on every view:** number of monitoring locations, analysis window, monitored vs. all jurisdictions.
4. **Drill-down to site-level annual values and completeness** (Dr. Gooper's final question): users can open any county/state number and see the sites behind it, each site's annual values, completeness by quarter, method changes, and site type.

---
