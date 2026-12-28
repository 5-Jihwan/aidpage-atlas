# AidPage Atlas — one-page summary

Site: https://5-jihwan.github.io/aidpage-atlas/ (Korean and English) · Types v1.6.0 (2026-12-29) · How to cite: `CITATION.cff`

## What it is

A profile card for each of the 256 municipal display units of South Korea (227 basic local governments; the 39 non-autonomous districts of 13 large cities, Sejong and Jeju's two administrative cities are shown as separate cards). Each card states which hazards, population traits and institutions stand out in that district, by fixed rules. The Atlas produces no composite score and no ranking.

## What a card contains

| Lens | Rule | Result (256 units) |
|---|---|---|
| Natural hazard (main type) | **Water**: share of grid cells with a flood record ≥ national 75th percentile (9.4%), or currently designated flood-risk zones per 100 km² ≥ 75th percentile (1.97). **Mountain**: landslide-record cells (2020–2023) ≥ 75th percentile (1.8%), or mean slope ≥ 75th percentile (17.1°), or collapse-risk zone density in the top quarter of districts that have such zones. **Sea**: has a coastline in the national coastline survey (KHOA, end of 2025). A rule holds when any one of its indicators passes. | Rules hold in: Water 107 · Mountain 102 · Sea 78. Main type: Water 78 · Mountain 92 · Sea 35 · none established 51 (shown as *near* or *faint* with the closest hazard) |
| Social hazard | Road deaths and serious injuries per 100,000 ≥ 75th percentile within the same class (gun / si / gu). Districts of the 13 large cities carry the city-wide figure and are compared with cities | Traffic 58 |
| Traits (unordered) | Elderly, Solo, Foreign, Care, Low-income, Urban: each ≥ 75th percentile. Rural: gun-class district | 58 to 82 units per trait |
| Tag | Drought: at least one currently designated drought-prone zone. Not used for the main type | 17 |
| National support threshold | Damage amount from which central subsidy starts, set by the district's three-year fiscal capacity index (five bands, KRW 2.6 to 5.7 billion; a special disaster area may be declared above 2.5 times the threshold, or above one quarter of it at the eup/myeon/dong level) | 184 units (see limits) |
| Recorded outcomes | Central subsidy events and special disaster area declarations printed in the Disaster Yearbook, 2012–2024 | 377 and 389 rows |
| Evacuation access | Share of residents whose shortest walking path to designated temporary housing passes a deep (≥ 0.5 m) flood record or an underpass, and share more than 60 minutes away at 48 m/min (OSM network, H3 cells, population-weighted) | 256 units |
| Ordinances | Disaster and safety ordinances held by the district, by theme | 254 units |

## Robustness

Alternative specifications ship with the data: 70th and 80th percentile thresholds (30 and 21 units change against the baseline), and aggregation to 230 and 227 units (18 and 18 change). `scripts/typology_sensitivity.py` recomputes thresholds in 200 bootstrap resamples and reports how stable each type is. Drought was a main type up to v1.4 with only four units; it is a tag from v1.5.

## Limits

- No record does not mean safe. Flood and landslide histories contain only what was surveyed and recorded.
- Seoul uses the city's own flood-trace map (2010–2025), which is denser than the national map used elsewhere, and of the national map only 17,000 of 38,003 records have been collected so far. The collected records date from 2002 to 2022, with none after 2022; half of them are from Chungbuk and Gyeonggi and none are filed under Daegu. Places hit by recent floods may therefore not show as Water, and the thresholds and types will change once the rest is collected. All 25 Seoul districts come out as Water, and values are not comparable between Seoul and other provinces: the flood-record threshold of 9.42% includes Seoul, and for the 231 districts outside Seoul alone it would be 5.02%.
- The landslide records cover 2020–2023 (83% of the points are from 2020) and have no points for Seoul, Busan or Incheon.
- Risk zones are counted only while designated; zones released after works are listed separately. Zone density divides by the whole district area, so it runs high in small urban districts and low in large rural ones.
- The index the regulation prescribes for autonomous districts (from each city's district fiscal-adjustment grant) and for Jeju (province-wide) has not been obtained, so 72 cards show no threshold.
- Sea only records whether a district has a coastline; storm-surge and typhoon intensity are not included. Strong wind, heavy snow, heat, cold, earthquake, wildfire and fire are not typed.
- The main type is the hazard that exceeds its threshold by the widest margin. It can differ from the hazard that has caused the most damage, and it changes when a threshold or a zone count moves slightly. *Near* and *faint* state how far an indicator is from its threshold; they are not risk grades.
- Only traffic is compared within the same administrative class. Water, Mountain and the traits are judged across all 256 districts together, so zone density and record shares run high in small urban districts.
- "Top 25%" is a position in the national distribution chosen by the Atlas, not a safety standard. Water and Mountain hold when any one indicator passes, so each covers about 40% of districts. Only two indicators have an official threshold that applies to municipal values (ageing stages and the foreign-resident concentration rule); each bar on a card cites what it rests on.

## Data and code

The page reads the files under `data/`. The scripts under `scripts/` rebuild them from public sources held in the AidPage repository (github.com/5-Jihwan/aidpage). Processed data are provided on request under a data-use agreement.
