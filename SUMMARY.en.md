# AidPage Atlas — one-page summary

Site: https://5-jihwan.github.io/aidpage-atlas/ (Korean and English) · Types v1.5.0 (2026-12-28) · How to cite: `CITATION.cff`

## What it is

A profile card for each of the 256 municipal display units of South Korea (227 basic local governments; the 39 non-autonomous districts of 13 large cities, Sejong and Jeju's two administrative cities are shown as separate cards). Each card states which hazards, population traits and institutions stand out in that district, by fixed rules. The Atlas produces no composite score and no ranking.

## What a card contains

| Lens | Rule | Result (256 units) |
|---|---|---|
| Natural hazard (main type) | **Water**: share of grid cells with a flood record ≥ national 75th percentile (9.4%), or flood-risk improvement zones per 100 km² ≥ 75th percentile. **Mountain**: landslide-record cells ≥ 75th percentile (1.8%), or mean slope ≥ 80th percentile (18.2°), or collapse-risk zones. **Sea**: coastal contact. | Water 80 · Mountain 94 · Sea 33 · none established 49 (shown as *near* or *faint* with the closest hazard) |
| Social hazard | Road deaths and serious injuries per 100,000 ≥ 75th percentile within the same class (gun / si / gu) | Traffic 65 |
| Traits (unordered) | Elderly, Solo, Foreign, Care, Low-income, Urban: each ≥ 75th percentile (Solo: 80th). Rural: gun-class district | 52 to 82 units per trait |
| Tag | Drought: at least one designated drought-prone zone. Not used for the main type | 19 |
| National support threshold | Damage amount from which central subsidy starts, set by the district's three-year fiscal capacity index (five bands, KRW 2.6 to 5.7 billion; a special disaster area may be declared above 2.5 times the threshold, or above one quarter of it at the eup/myeon/dong level) | 184 units (see limits) |
| Recorded outcomes | Central subsidy events and special disaster area declarations printed in the Disaster Yearbook, 2012–2024 | 377 and 389 rows |
| Evacuation access | Share of residents whose shortest walking path to designated temporary housing passes a deep (≥ 0.5 m) flood record or an underpass, and share more than 60 minutes away at 48 m/min (OSM network, H3 cells, population-weighted) | 256 units |
| Ordinances | Disaster and safety ordinances held by the district, by theme | 254 units |

## Robustness

Alternative specifications ship with the data: 70th and 80th percentile thresholds (21 and 26 units change against the baseline), and aggregation to 230 and 227 units (16 and 15 change). `scripts/typology_sensitivity.py` recomputes thresholds in 200 bootstrap resamples and reports how stable each type is. Drought was a main type up to v1.4 with only four units; it is a tag from v1.5.

## Limits

- No record does not mean safe. Flood and landslide histories contain only what was surveyed and recorded.
- Seoul uses the city's own flood-trace map, which is denser than the national map used elsewhere, and the landslide-history source has no Seoul points. All 25 Seoul districts therefore come out as Water.
- The index the regulation prescribes for autonomous districts (from each city's district fiscal-adjustment grant) and for Jeju (province-wide) has not been obtained, so 72 cards show no threshold.
- Sea is a contact rule only; storm-surge and typhoon intensity are not yet included. Fire is not yet included as a social hazard.
- "Top 25%" is a position in the national distribution, not a safety standard. Only two indicators have an official threshold that applies to municipal values (ageing stages and the foreign-resident concentration rule); each bar on a card cites what it rests on.

## Data and code

The page reads the files under `data/`. The scripts under `scripts/` rebuild them from public sources held in the AidPage repository (github.com/5-Jihwan/aidpage). Processed data are provided on request under a data-use agreement.
