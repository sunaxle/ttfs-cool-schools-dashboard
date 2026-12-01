# Donna & Mercedes Neighborhood Age × Tree Ordinances × Canopy GIS Subproject

Standalone urban forestry, municipal legal-policy, and fine-scale remote-sensing GIS study hyper-focused on **Donna, TX** and **Mercedes, TX** (`Hidalgo County, FIPS 48215`).

## Directory Contents

- **Interactive Web GIS Application (Root):** `../../donna_mercedes_canopy_age_gis.html` (`.css`, `.js`)
- **Research Paper (`paper/`):**
  - `Donna_Mercedes_Neighborhood_Age_Ordinance_Canopy_Paper.md`
- **Executive Briefing (`briefing/`):**
  - `Executive_Briefing_and_Discoveries.md`
- **Legal & Traffic Playbooks (`docs/`):**
  - `ordinance_legal_synthesis.md` — Full legal and historical synthesis (Spanish/Mexican grants, Donna `R-1` & Mercedes `Ord. No. 99-24` audit, Hidalgo County MSRs, McAllen `UDC Art. 4.6`, and `Tex. Loc. Gov't Code § 212.905`).
  - `traffic_and_civic_engagement_strategies.md` — 3 core goals, 4 Mid-Valley traffic/adoption channels, and 90-day rollout KPIs.
- **Empirical Datasets (`data/` — 100% Zero-PII Verified):**
  - `donna_mercedes_grid_cells.geojson` — `621` populated `300m × 300m` residential grid cells (`423` Donna, `198` Mercedes).
  - `donna_mercedes_canopy_age_clusters.csv` — Tabular `621 × 27` CSV export.
  - `donna_mercedes_blockgroups.geojson` — `64` intersecting TIGERweb Census Block Groups (`30,073` core housing units).
  - `donna_mercedes_ordinance_matrix.json` — Structured municipal ordinance & era dataset.
  - `neighborhood_summary_stats.json` — Correlations, cohort IQRs, typology counts, and hotspot rankings.
  - `donna_mercedes_canopy_age_data.js` — Self-contained synchronous JS bundle for offline/online GIS rendering.
- **300-DPI Publication Figures (`figures/`):**
  - `fig1_donna_mercedes_age_cohorts.png`
  - `fig2_donna_mercedes_tree_canopy.png`
  - `fig3_bivariate_gap_hotspot_map.png`
  - `fig4_canopy_vs_age_trajectory_chart.png`
- **Reproducible Pipeline (`scripts/`):**
  - `build_canopy_age_gis.py`
