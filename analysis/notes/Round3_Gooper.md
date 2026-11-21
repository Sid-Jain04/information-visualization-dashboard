# Phase 2 – Round 3: Dr. Gooper (skeptical domain expert)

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

## After Dr. Gooper replies

For each challenge, record in the cleaning log or findings: **challenge → does it hold up? → what we changed (finding / cleaning / datasheet) → why**. The assignment asks for this explicitly.

Challenges we expect, and what we can already say:
- **Site ID vs. rounded coordinates; dropped POC / sample duration** → real limitation; strongest fix is re-pulling raw AQS data.
- **One monitor = one county?** → Agree. Every county value already shows its monitor count; Washington County, OR is near-road.
- **Detection limit / noise** → the ±5% "about the same" band is a judgment call; could test sensitivity at ±10%.
- **Density ≠ monitor surroundings** → Agree. Finding 3 is an association between county density and where monitors sit; not causal.
- **Multiple comparisons (Finding 2, Richmond)** → 122 counties tested; some "worse" counties are expected by chance. Treat Richmond as "investigate", not "proven".
- **Annual mean vs. health-relevant peaks** → we don't have peaks (no 1st max value); cannot assess the 9 ppm standard.

---

## Dr. Gooper's response (summary)

**Decision: "Major revisions required before citation."**
- Monitoring coverage (Finding 4): provisionally citable after verifying site IDs and population joins.
- National trend (Finding 1): promising; citation withheld until processing is corrected.
- County trends (2) and density association (3): exploratory only.
- Highlighted local findings (5): not ready for public-facing conclusions.
- **Non-negotiable:** fix the 1-hour/8-hour averaging and re-run everything.

## Challenge log (challenge → holds up? → what we change → why)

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

## Corrected results (v2) — what changed and why

New notebooks: `pipeline/01_epa_cleaning.ipynb` (rebuild from raw AQS), `round3_gooper.ipynb` (re-analysis). Charts: `analysis/figures/round3_gooper/R3-1 … R3-4`. Raw files: `data/raw/epa/daily_42101_2015–2026.csv`, row counts asserted equal to EPA's published counts.

### v2 cleaning log (raw → analysis)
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

### Findings: before (v1) and after (v2)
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

### Consequences for what stakeholders were told
- **Gork's meeting sentence (Washington Co. −35%) is no longer supported.** Replacement: "Washington County's only CO monitor sits beside I-5. Its readings have been roughly flat since 2021, and earlier years had too many gaps to compare."
- **Glibble's Richmond concern stands as an investigation priority**, not a proven increase. The 7/133 coverage finding is unchanged.
- **The U.S. figure becomes −8% (CI −12 to −3)** everywhere.

---

## Follow-up message to Dr. Gooper (answers the three questions)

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

## Round 3b — Dr. Gooper's third review and our answers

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

### Message to Dr. Gooper (answers to the third review)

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

## Final review — outcome (no reply sent)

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
