# Phase 2 – Round 2 notes: Gork (end user, Oregon)

Analysis notebook: `analysis/notebooks/round2_gork.ipynb` (run `round2_glibble.ipynb` first — it writes `epa_site_year.csv`)
Charts: `analysis/figures/round2_gork/G1 … G5`
New data: `data/clean/county_land_area_2010.csv`

---

## 1. Gork's Round 1 feedback, summarized

- **Priorities:** Q4 (is my county improving vs. neighbors) > Q3 (does crowding mean worse air) > Q1 (only if county-level). **Q2 weather: low priority** ("I'd rather understand whether our air is improving before looking into why").
- **Got stuck on:** "monitor-day", readings below zero, what 0.22 ppm means; the 50-state ranking (too much, and Virginia highlighted); population and temperature charts that don't connect to CO; had to re-read the "same 106 monitors" explanation several times.
- **Core unmet need:** "Is the air in my county getting better, and how does it compare with the counties around us?"
- **Wants:** a ready-to-use sentence for a letter: "Our county's CO fell X% over ten years, compared with Y% in neighboring counties."

## 2. Gork's requests and their status

| # | Request | Status | Reason / result |
|---|---|---|---|
| 1 | Search for my Oregon county; compare with neighboring counties | **Partially answered** | Only **2 of 36** Oregon counties (Multnomah, Washington) have a CO monitor. G3 compares them with each other, nearby states, and the U.S. No county-to-county comparison is possible for the other 34. |
| 2 | Is 0.26 ppm good or bad? What is ppm? | **Answered** | G1: plain-language scale against the EPA limit (9 ppm, 8-hour). Caveat: our values are daily averages, so this shows scale, not compliance. |
| 3 | How would I know if my county has no monitor? | **Answered** | G2: Oregon's 15 most-populated counties, labeled "CO monitor" / "No monitor". ~33% of Oregonians live in a monitored county. |
| 4 | Are some counties getting worse while the U.S. improves? | **Answered** | G4: of 122 U.S. counties with data in both periods, 64 (52%) improved, 20 (16%) about the same (±5%), 38 (31%) got worse. |
| 5 | A one-sentence statement for a meeting | **Answered (Multnomah, Washington only)** | See message. Window and monitor count are stated in the sentence. |
| 6 | Population density compared directly with CO (Q3) | **Answered, with caveats** | G5: average CO rises from 0.16 ppm (rural) to 0.30 ppm (dense urban); Spearman ρ = 0.52 across 143 monitored counties. County density ≠ density around the monitor; groups are our definition. |
| — | Weather (Q2) | **Out of scope for Gork** | Gork deprioritized it; kept for Dr. Gooper / researchers. |

## 3. Data and cleaning additions

| Issue | Rows affected | What we did | Rejected alternative |
|---|---|---|---|
| **Q3 needs land area; Census population file has none.** | All counties | Added `county_land_area_2010.csv` (3,221 counties, `CENSUSAREA` = land sq mi, U.S. Census 2010 cartographic boundary file, via `github.com/plotly/datasets/geojson-counties-fips.json`). Density = 2025 population ÷ land area. | Census.gov Gazetteer (preferred source) was blocked from our environment. Computing area from shapefiles: same result, more work. |
| **Connecticut planning regions have no FIPS in our census file** (2020–2025 file has no codes). | 9 CT planning-region rows | Excluded from the FIPS lookup (asserted FIPS unique). EPA CT monitors use old county names → matched to old CT counties with **2019 population**. | Mapping old counties to new planning regions: boundaries don't nest cleanly. |
| **Puerto Rico** has no census row or land area. | 5 municipalities | Dropped from density analysis (still in national CO averages). | — |
| **"About the same" threshold for G4.** | 122 counties | ±5% counted as "about the same", since small changes at ~0.2 ppm can be measurement noise. | 0% cutoff: would call tiny noise "worse". |
| **County window rule.** | — | A county needs ≥2 of 3 years in **both** 2015–17 and 2023–25 to be compared. | Requiring all 3 years: drops Multnomah (missing 2017). |

**Datasheet updates:** add land-area source and limits; note that density uses 2025 population and 2010 boundaries; urban/rural groups (<100, 100–1,000, 1,000–5,000, 5,000+ people/sq mi) are our own definition, not Census urban/rural.

## 4. Notes for the requirements doc

- **Gork's must-haves:** county search box; "No monitor" shown explicitly (never 0 or blank); plain-language meaning of ppm with a good/bad reference; one screenshot-ready statement per county with window + monitor count; few controls before seeing something.
- **Shared with Glibble (strongest evidence):** county-level view, explicit "No monitor" state, monitor counts, explicit comparison window, neighbor comparison.
- **Conflict:** Glibble wants a **Virginia map** as the opening view; Gork wants to **search their own county**. Possible resolution: open on a U.S./state map with a prominent county search box that jumps to the county card.
- **Conflict:** Glibble is comfortable with 3-year windows and ppm; Gork needs plain language and a reference line. → Two layers: plain summary card on top, details below.

---

## 5. Round 2 message to paste into the Gork chat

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

## 6. Round 2 outcome: Gork's needs (final statement)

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
