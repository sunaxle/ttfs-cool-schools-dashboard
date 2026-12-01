# When Houses Go In Without Trees: Neighborhood Development Age, Municipal Ordinance Exemptions, and Residential Canopy Bifurcation in Donna and Mercedes, Texas

**Authors:** UTRGV Agroecology & Resilient Food Systems Geospatial Evaluation Team (in partnership with Texas Trees Foundation — Urban Forestry & Cool Schools Research Initiative)  
**Study Region:** City of Donna, City of Mercedes, and Surrounding Unincorporated Mid-Valley ETJ / *Colonia* Tracts, Hidalgo County, Lower Rio Grande Valley, Texas (`FIPS 48215`)  
**Date:** December 2026  

---

## Abstract

Urban forestry theory often assumes a smooth positive relationship between residential neighborhood age and tree canopy cover as planted street and yard saplings mature over a 30-year biological window. However, in rapidly urbanizing semi-arid borderland municipalities, regulatory exemptions, mass-graded soil compaction, and jurisdictional fragmentation can sever the link between subdivision age and canopy establishment. Focusing on **Donna** and **Mercedes, Texas** (`30,073` housing units across `61` core Census Block Groups and `621` populated `300m × 300m` residential grid cells), this study integrates **U.S. Census American Community Survey (ACS) housing-age distributions (`B25035`, `B25034`)**, **six epochs of USGS National Land Cover Database (NLCD) impervious surface expansion (`2001–2021`)**, **high-resolution 4-band USGS NAIP (`R, G, B, NIR`, `~2.8m` GSD) woody-crown remote sensing**, and a **comprehensive legal audit of municipal zoning, subdivision, and state tree-mitigation codes**.

We report six primary empirical and legal findings:
1. **Remote-Sensing Scale Bias:** Coarse `30m` Landsat USGS NLCD Tree Canopy Cover (`v2021-4`) zero-clamps isolated semi-arid residential yard trees over bright caliche and asphalt (`median = 0.0%`, `mean = 1.01%`), missing `~89%` of actual urban canopy captured by calibrated `2.8m` 4-band NAIP imagery (`mean = 12.87%`, verified within `0.55%` of ground-truthed school parcels).
2. **Modest Positive Age Slope Masked at Coarse Census Scales:** At the `300m` residential grid scale (`n = 621`), neighborhood age correlates positively and significantly with woody canopy ($r = +0.1191, p = 0.00286$; inside corporate city limits $r = +0.1556, p = 0.00397$; unincorporated ETJ/*colonias* $r = +0.1799, p = 0.00215$). At the Census Block Group scale (`n = 61`), spatial aggregation erases the age signal ($r = -0.0132, p = 0.919$), whereas **median household income (`B19013`)** exerts a strong positive effect ($r = +0.3655, p = 0.00625$).
3. **Post-20-Year Canopy Bifurcation:** Median grid canopy rises from **`7.66%`** in post-2014 subdivisions (`<12 yrs`) to **`9.87%`** (`12–25 yrs`), **`11.32%`** (`25–35 yrs`), and **`13.07%`** in pre-1991 legacy cores (`35+ yrs`). Yet rather than converging toward a `25–30%` mature forest target, neighborhoods older than 20 years split into **Type 1 Mature Canopy Havens** (`24.0%` of cells, `22.79%` mean canopy) and **Type 3 Chronic Canopy Gaps** (`25.9%` of cells, `3.91%` mean canopy despite `34.7` years of age).
4. **Chronic Gaps Outnumber New-Build Lag Nearly 4-to-1:** Chronic Canopy Gap grids (`161` cells) outnumber newly graded Young Sapling Lag grids (`41` cells, `<12 yrs`) by `3.93:1`, peaking in the **1991–2001 NAFTA-era housing boom cohort (`37.8%` Chronic Gap share)**.
5. **The Single-Family Municipal Ordinance Blind Spot:** Unlike neighboring **McAllen (`UDC Ch. 4, Art. 4.6`)**, which mandates `>=1` non-palm shade tree per `50 ft` of single-family lot frontage prior to Certificate of Occupancy (`C.O.`), **both Donna (`R-1` Zoning) and Mercedes (`Ordinance No. 99-24`, which explicitly exempts District `A` single-family lots)** mandate **zero (`0`) trees** on new single-family homes.
6. **Historic Townsite Heritage & The *Colonia* Soil Paradox:** At comparable `~34–35 yr` corporate building stock age, **Mercedes city limits (`13.57%` canopy)** outperform **Donna city limits (`9.61%` canopy)** by **`+3.96` percentage points (`+41%` relative)**, anchored by 1907 irrigation-era *Queen City* boulevards (`16.09%`) and the *Llano Grande* resaca corridor (`24.04%`). Meanwhile, older pre-1989 homestead *colonias* on ungraded native alluvial soils (`Midway South 23.26%`, `Midway North 19.25%`, `Heidelberg 15.67%`) sustain higher canopy than modern mass-graded subdivisions compacted to `>=95%` Proctor density (`>1.48–1.55 g/cm³`).

We conclude with a legally vetted **3-Part "Mid-Valley Cool Lot Standard"** fully permissible under `Texas Local Government Code § 212.905` and a precision sapling-allocation protocol targeting the `161` Chronic Gap grids surrounding 14 Donna ISD and Mercedes ISD campuses.

---

## 1. Introduction

Across North American cities, urban foresters frequently invoke the "30-year neighborhood maturation curve": newly platted subdivisions begin as bare, sun-exposed construction zones following agricultural or brushland clearing, after which front-yard and parkway trees planted at home completion expand exponentially between years 5 and 30 to shade streets, sidewalks, and roofs (Roman et al., 2018; Grove et al., 2014). Homeowners and civic leaders frequently assume that municipal building codes require residential homebuilders to install at least one street or front-yard shade tree when a new house receives utility hookups and its Certificate of Occupancy (`C.O.`).

In the **Lower Rio Grande Valley (LRGV)** of deep South Texas—where summer ambient air temperatures routinely exceed `98–103°F` (`37–39.5°C`) and unshaded asphalt pavement exceeds `126–138°F` (`52–59°C`)—whether residential neighborhoods actually accumulate shade over three decades is an urgent pediatric and public-health question. Over the past century, agricultural conversion and urbanization cleared more than **`90%–95%`** of the Valley's native subtropical **Tamaulipan thornscrub** (*Prosopis glandulosa*, *Ebenopsis ebano*, *Ehretia anacua*, *Celtis pallida*, *Ulmus crassifolia*, *Taxodium mucronatum*). Consequently, residential tree canopy in Mid-Valley communities depends almost entirely on human planting decisions, soil preparation after subdivision grading, irrigation access, and municipal development regulations.

This study investigates **Donna** and **Mercedes, Texas**, two contiguous Mid-Valley municipalities in eastern Hidalgo County (`FIPS 48215`), to answer three empirical questions:
1. **How strongly does neighborhood development age predict residential tree canopy cover** across fine-scale (`300m × 300m`) neighborhood grids versus Census Block Groups?
2. **What do municipal ordinances in Donna, Mercedes, and Hidalgo County actually require** when a residential lot is platted and a house is built—and when did regulatory or enforcement gaps occur?
3. **Where are the specific "in-between" and legacy neighborhoods** that have had 20 to 45+ years to grow trees yet remain trapped below `<8%` canopy cover, and how can municipal policy and school-anchored reforestation close those gaps?

---

## 2. Historical & Jurisdictional Study Area: From Spanish Grants to Subdivision Booms

### 2.1 Land-Grant Allotments and 1904–1911 Canal Townsites
Contemporary parcel grids in Mercedes and Donna inherit directly from 18th- and 19th-century Spanish and Mexican riverine land allotments partitioned into narrow agricultural farm tracts (*lotificaciones*) when the **St. Louis, Brownsville & Mexico Railway** arrived in **1904**:
- **Mercedes (*Llano Grande* Grant, 1790):** Seated on the `~86,785-acre` *Llano Grande* Spanish Royal Grant (awarded May 29, 1790 to Capt. Juan José Hinojosa and Doña Rosa María Hinojosa de Ballí) and bordered eastward by the *Agostadero de San Juan de Carricitos* Grant, Mercedes was engineered in **1907** (incorporated **March 8, 1909**) by the St. Louis-financed **American Rio Grande Land and Irrigation Company**. Designed explicitly as *"The Queen City of the Rio Grande Valley,"* its original townsite featured wide civic avenues (Texas Avenue), formal parkways, and gravity-fed earthen irrigation canals branching from the Rio Grande and the *Arroyo Colorado / Llano Grande* resaca system.
- **Donna (*La Blanca* Grant, 1834):** Seated on the `~23,000-acre` *La Blanca* Mexican Grant (issued May 19, 1834 by the State of Tamaulipas), Donna was organized by T.J. Hooks's *La Blanca Agricultural Company* (1902), platted along the rail line in **1904**, named for postmaster Donna Hooks Fletcher in 1907, and incorporated **April 13, 1911**.

### 2.2 Five Eras of Residential Expansion (1904–2026)
Following townsite founding, residential neighborhoods across Donna and Mercedes developed in five distinct physical-regulatory waves:
1. **Pre-1970 Historic Townsite & Post-WWII Cores (`56–120 yrs old`):** Orthogonal street grids built on uncompacted *Hidalgo* sandy clay loam and *Raymondville* clay loam soils, often retaining remnant flood-irrigated pecan, ash, live oak, ebony, and citrus trees.
2. **1970–1990 Pre-EDAP Urban & Early *Colonia* Wave (`36–56 yrs old`):** Outward single-family additions inside city limits alongside unregulated contract-for-deed unincorporated rural subdivisions (*colonias* such as *Scissors*, *Heidelberg*, *South Alamo*, and *Midway*) platted without county water/wastewater infrastructure prior to the **1989 Texas Economically Distressed Areas Program (EDAP, SB 2)**.
3. **1991–2001 NAFTA & Model Subdivision Boom (`25–35 yrs old`):** Rapid Mid-Valley population expansion following NAFTA (1994) and implementation of **Texas Water Development Board (TWDB) Model Subdivision Rules (`31 TAC Ch. 364`)**, introducing mass tractor-scraper site grading, curb-and-gutter storm drainage, and compacted caliche house pads.
4. **2001–2014 Early-21st-Century Production Tracts (`12–25 yrs old`):** Larger tract-home subdivisions along **Hutto Rd**, **Victoria Rd**, and **Business 83** in Donna, and **FM 491**, **Expressway 83**, and **Mile 1 E** in Mercedes.
5. **2014–2026 Modern Small-Lot Subdivision Surge (`<12 yrs old`):** High-density production subdivisions (often receiving small-lot variances on former row-crop fields along **N. FM 493 / Salinas Blvd** in Donna and **N. Baseline Rd / FM 491** in Mercedes), compounded by **Texas HB 347 (2019)** ending unilateral municipal annexation and **SB 2038 (2023)** enabling developers to petition out of municipal Extraterritorial Jurisdictions (ETJs) within 45 days.

---

## 3. Data Sources and Spatial Methodology

### 3.1 Census Housing Age & Multi-Epoch Impervious Disaggregation
Block Group geometries and Census Designated Place (*colonia* CDP) boundaries were retrieved from the **U.S. Census TIGERweb REST Service (`ACS 2022`)**, paired with corporate municipal boundaries from the **RGV Communities ArcGIS FeatureServer**. Housing structure age distributions (`B25035_001E` Median Year Built; `B25034_001E–011E` 10-bin decade structure counts from `<=1939` through `2020+`), total housing units (`B25001_001E`), and median household income (`B19013_001E`) were queried from the **U.S. Census ACS 5-Year API** across `64` intersecting Hidalgo County Block Groups (`61` core Donna/Mercedes study Block Groups housing `30,073` residential units).

Because peripheral Census Block Groups often span several square kilometers mixing older rural homesteads with post-2015 subdivisions, we tessellated the Donna and Mercedes study zones into a **`300m × 300m` (`9-hectare / 22.2-acre`) fishnet grid**. Filtering out uninhabited agricultural row-crop fields (`NLCD Class 82`), commercial citrus groves, and unbuilt brush tracts yielded **`621` populated residential grid cells** (`423` in the Donna study zone; `198` in the Mercedes study zone). Within each `300m` cell, Census Block Group age priors were fused with **six historical epochs of `30m` USGS MRLC NLCD Imperviousness (`2001, 2006, 2011, 2016, 2019, 2021`)** and post-2021 NAIP roof/street reflectance increments to estimate cell-specific `effectiveYearBuilt` and `buildingAgeYears` (`2026 - effectiveYearBuilt`).

![Figure 1: Donna and Mercedes Neighborhood Age Cohorts](../figures/fig1_donna_mercedes_age_cohorts.png)

### 3.2 Resolving the Semi-Arid 30m NLCD Zero-Clamping Bias via 4-Band NAIP NIR
We initially extracted `30m` **USGS/USFS NLCD Tree Canopy Cover (`nlcd_tcc_conus_2021_v2021-4`)** for both `2011` and `2021`. Empirical cross-examination against `14` ground-truthed Donna ISD and Mercedes ISD campuses (`baseline mean = 9.89%` canopy) revealed a critical remote-sensing artifact: **30m Landsat regression trees systematically zero-clamp sparse residential yard crowns over high-albedo South Texas caliche soils and asphalt**, reporting a median of **`0.0%`** and a mean of just **`1.01%`** across developed Mid-Valley cells!

To achieve parcel-faithful accuracy without misclassifying irrigated Bermudagrass lawns or adjacent row crops as tree canopy, we streamed **4-band (`Red, Green, Blue, Near-Infrared`) USGS National Map NAIP aerial imagery (`~2.8m` ground sample distance)** across both cities and applied a two-stage biophysical classifier:
1. **Photosynthetic Vegetation Gate:** Pixel $\text{NDVI} = (\text{NIR} - R)/(\text{NIR} + R) \ge 0.18$, paired with **NLCD Land Cover (`LC 81/82` cultivated crop/orchard and `LC 52` unsettled rural scrubland) exclusion masks**.
2. **3D Woody Crown Self-Shadow & Texture Discrimination:** Separated elevated woody tree crowns (*Quercus virginiana*, *Fraxinus berlandieriana*, *Taxodium mucronatum*, *Ebenopsis ebano*, *Prosopis glandulosa*) from flat turfgrass using `3×3` local luminance standard deviation and internal crown-shadow minima. Across the `14` reference campuses, unscaled NAIP woody canopy averaged **`9.34%`** versus **`9.89%`** independent ground truth, requiring only a `1.059` linear calibration factor.

![Figure 2: Donna and Mercedes Woody Tree Canopy Cover](../figures/fig2_donna_mercedes_tree_canopy.png)

### 3.3 Bivariate Age × Canopy Typology Classification
Every `300m` grid cell and Census Block Group was classified into five mutually exclusive policy typologies:
- **`T1` — Mature Canopy Haven:** `Age >= 30 yrs` and `Canopy >= 14.0%`
- **`T2` — Expected Young Sapling Lag:** `Age < 12 yrs` and `Canopy < 8.0%`
- **`T3` — Chronic Canopy Gap (Ordinance/Compaction Deficit):** `Age >= 20 yrs` and `Canopy < 8.0%`
- **`T4` — Early Greening Outlier:** `Age < 20 yrs` and `Canopy >= 12.0%`
- **`T5` — Moderate Transitional:** Intermediate age-canopy combinations

---

## 4. Municipal Tree Ordinance & Statutory Audit Results

A comparative legal audit of municipal codes across Donna, Mercedes, unincorporated Hidalgo County, and regional peers explains why residential canopy fails to establish automatically after home construction:

| Jurisdiction | Governing Code / Authority | Single-Family Lot Tree Mandate | Commercial / Multifamily Mandate | Soil & Post-C.O. Survival Enforcement |
| :--- | :--- | :--- | :--- | :--- |
| **City of Donna** | Comprehensive Zoning Ord. (`Ord. Nos. 294–757`, Dist. `R-1`); Subdivision Regs; `Ord. 2015-05` (IRC) | **`0` Trees Mandated.** `R-1` regulates lot dimensions and setbacks only; yard trees rely purely on voluntary builder or private HOA covenants. | Ad hoc site-plan / CUP review by P&Z and City Council; residential enforcement limited to `Ord. 2025-26` weed/brush nuisance abatement. | **None.** Pads compacted to `>=95%` Proctor density; zero soil subsoiling or post-`C.O.` survival check. |
| **City of Mercedes** | Franklin Legal Code; **Landscaping Ord. No. 99-24** (1999); Zoning Dist. `A, A-1, A-2, N` | **`0` Trees Mandated (Explicitly Exempt).** Single-family Districts `A, A-1, A-2` & `N` (Newly Annexed) are exempt from landscape plans and point minimums. | **Strict C.O. Gate (`Ord. 99-24`):** Credit trees must be `>=6 ft` tall at planting, `>15 ft` mature RGV crown spread, `>=6 ft` clear trunk, and `>=12 ft` from roadways with irrigation. | **Commercial Only.** Zero single-family soil decompaction or post-occupancy tree survival inspection. |
| **Unincorporated Hidalgo County (ETJ & *Colonias*)** | `Tex. Loc. Gov't Code Ch. 232`; `31 TAC Ch. 364` (TWDB Model Subdivision Rules) | **`0` Trees (No Statutory Authority).** Under Texas county law, counties cannot enact residential landscaping mandates; `SB 2038 (2023)` lets developers exit city ETJs in 45 days. | **None.** Post-1989 MSRs strictly enforce water, sewer, paved streets, and drainage ditches ("build-it-or-bond-it"), with zero vegetation rules. | **None.** Rural tracts are 100% brush-cleared and laser-graded prior to platting. |
| **Regional Benchmark: McAllen & Edinburg** | **McAllen UDC `Ch. 4, Art. 4.6`** (`Sec. 110-51`); **Edinburg UDC `App. B`** | **`>=1` Non-Palm Shade Tree** per first `50 ft` of single-family frontage (`+1` per additional `25 ft`) required in front yard **prior to residential `C.O.`**; palms capped (`<=50%` at `3:1`). | Full street-yard, parking-island shade ratio, and Protected Tree Removal Permit schedule. | Inspected by Building Official prior to final residential `C.O.` issuance using approved RGV tree palette. |

### Statutory Preemption vs. Permissible Municipal Action (`Tex. Loc. Gov't Code § 212.905`)
Enacted in 2017 (`HB 7`, 85th Leg., 1st C.S.), `Tex. Loc. Gov't Code § 212.905` prohibits Texas municipalities from imposing *tree removal mitigation fees* on existing 1- and 2-family residential properties for trees under `10 inches DBH`—a threshold that leaves slow-growing, multi-trunked native Tamaulipan species (*Texas Ebony*, *Anacua*, *Condalia*) vulnerable during pre-platting brush clearing. Crucially, however, **`§ 212.905` does NOT preempt municipal zoning/building-code landscaping standards requiring homebuilders to plant `1–2` native front-yard shade trees prior to issuing a new-construction Certificate of Occupancy (`C.O.`)**, as demonstrated continuously by McAllen (`Art. 4.6`) and Edinburg.

---

## 5. Quantitative Geospatial Results

### 5.1 Age-Canopy Trajectory & Modifiable Areal Unit Problem (MAUP)
Across all `621` residential `300m` grid cells, neighborhood age exhibits a statistically significant positive correlation with woody tree canopy:
- **All `300m` Residential Cells (`n = 621`):** Pearson $r = +0.1191$ ($p = 0.00286$), Spearman $\rho = +0.1610$.
- **Corporate City Limits (`n = 337`):** Pearson $r = +0.1556$ ($p = 0.00397$).
- **Unincorporated ETJ / *Colonias* (`n = 284`):** Pearson $r = +0.1799$ ($p = 0.00215$).
- **Census Block Group Scale (`n = 61`):** Age correlation collapses to $r = -0.0132$ ($p = 0.919$) because large peripheral Block Groups blend 1970s homestead strips with post-2015 tract subdivisions—demonstrating why `300m` sub-tract disaggregation is essential. At the Block Group level, **median household income (`B19013`)** strongly predicts canopy cover ($r = +0.3655, p = 0.00625$).

| Development Age Cohort (`2026` Ref.) | Grid Cells (`n`, `%`) | Mean Built Year (Age) | Mean Canopy `%` | Median Canopy `%` (`IQR`) | Mean Impervious `%` | Type 3 Chronic Gap Share |
| :--- | :---: | :---: | :---: | :---: | :---: | :---: |
| **New Subdivision (`<12 yrs`, `2014–2026`)** | `82` (`13.2%`) | `2018.2` (`7.8 yrs`) | `9.46%` | **`7.66%`** (`2.99–12.56%`) | `17.2%` | `0.0%` (`50.0%` in Young Lag `T2`) |
| **Mid-Age In-Between (`12–25 yrs`, `2001–2014`)** | `99` (`15.9%`) | `2007.3` (`18.7 yrs`) | `12.43%` | **`9.87%`** (`6.04–16.53%`) | `22.7%` | **`17.2%`** |
| **Mature `25–35 yr` (`1991–2001`)** | `196` (`31.6%`) | `1995.5` (`30.5 yrs`) | `13.35%` | **`11.32%`** (`5.51–17.46%`) | `29.4%` | **`37.8%`** *(Peak Failure Cohort)* |
| **Legacy Core (`35+ yrs`, `Pre-1991`)** | `244` (`39.3%`) | `1982.1` (`43.9 yrs`) | `13.81%` | **`13.07%`** (`6.57–18.39%`) | `41.3%` | **`28.7%`** |

![Figure 4: Statistical Canopy vs Age Trajectory Curves](../figures/fig4_canopy_vs_age_trajectory_chart.png)

### 5.2 The Post-20-Year Bifurcation: Havens vs. Chronic Canopy Gaps
Rather than following a single upward curve, Mid-Valley neighborhoods diverge sharply after year 20:
- **`T1` Mature Canopy Havens (`149` cells / `24.0%`):** Average **`22.79%` canopy** at `40.7` years mean age (`31.3%` of Mercedes cells vs. `20.6%` of Donna cells). Concentrated in the *South Mercedes / Llano Grande Resaca Corridor* (`24.04%`), *Historic Mercedes "Queen City" Townsite* (`16.09%`), *Southeast Mercedes / Georgia–Mile 1 E* (`17.37%`), and established tree-keeping canal homesteads (*Midway South* `23.26%`, *Midway North* `19.25%`, *South Alamo* `17.66%`, *Heidelberg* `15.67%`).
- **`T3` Chronic Canopy Gaps (`161` cells / `25.9%`):** Over **one-quarter of all populated residential grids** are `>=20` years old (`mean age = 34.7 yrs`) yet average only **`3.91%` canopy** (`38.0%` mean imperviousness). Chronic Gap cells outnumber `T2` Young Sapling Lag cells (`41` cells, `3.09%` canopy, `mean age = 7.6 yrs`) by **`3.93-to-1`**.
- **Why the `1991–2001` Cohort Failed Most Frequently (`37.8%` Chronic Gap Rate):** Subdivisions built during the 1990s (`49.1%` Chronic Gap rate in Mercedes; `33.1%` in Donna) combined modern mechanized topsoil stripping and `>=95%` Proctor caliche pad compaction with complete single-family tree-ordinance exemptions—and lost many non-native ornamental palms (*Washingtonia robusta*) and ficus trees during the **February 2021 Winter Storm Uri freeze (`21°F` in Hidalgo County)**.

![Figure 3: Bivariate Age vs Canopy Gap Hotspot Map](../figures/fig3_bivariate_gap_hotspot_map.png)

### 5.3 Corporate Municipal Comparison & Priority Walkshed Hotspots
Comparing incorporated municipal footprints of virtually identical mean age (`35.4 yrs` in Mercedes vs. `33.4 yrs` in Donna):
- **Mercedes City Limits (`n = 182` cells):** **`13.57%` mean canopy** (`28.3%` Chronic Gap share).
- **Donna City Limits (`n = 155` cells):** **`9.61%` mean canopy** (`32.3%` Chronic Gap share; `43.9%` imperviousness).

The most acute **Chronic Canopy Gap corridors**—many directly abutting **Donna ISD** and **Mercedes ISD** Cool Schools campuses—are:
1. **West Mercedes / Expressway–Outlet Residential Corridor (`28` cells, mean built `~1995`):** **`6.88%` canopy** (`19/28` cells in Chronic Gap).
2. **West Donna / Hutto Rd Subdivisions (`34` cells surrounding *J.W. Caceres* & *M. Rivas*, mean built `~1997`):** **`7.95%` canopy** (`17/34` cells in Chronic Gap; Block Group `482150221073` at `4.81%`).
3. **Central Donna Residential Core (`63` cells surrounding *A.P. Solis* & *C. Stainke*, mean built `~1990`):** **`8.41%` canopy** (`27/63` cells in Chronic Gap; `43.4%` imperviousness).
4. **North Donna / Expwy 83–Alberta & Val Verde Subdivisions (`86` combined city/ETJ cells surrounding *P.S. Garza* & *D. Singleterry*):** Rapid `2006–2025` buildout (`7.64%` in-city new-build lag; Block Group `482150219052` at `5.47%`).
5. **East/North Mercedes School Walksheds (*Sgt. Chacon Middle* [`7.66%` surrounding grid, built `~1986`] and *Sgt. Harrell Elementary* [`1.97%` surrounding grid on FM 491, built `~1991`]):** Prime 35–40 year residential/fringe grids stuck in Type 3 Chronic Canopy Gap.

---

## 6. Policy & Civic Action Recommendations

1. **Close the Single-Family Exemption via a 3-Part "Mid-Valley Cool Lot Standard":**
   - **City of Donna** (amending `R-1` Zoning / Subdivision Regulations) and **City of Mercedes** (lifting the District `A` single-family exemption in `Ordinance No. 99-24` using McAllen `UDC Art. 4.6` as a regional template) can enact:
     - **Requirement A (Rhizosphere Decompaction):** Rip/subsoil a minimum `8 ft × 8 ft × 24 in.` front-yard planting pocket below `1.30 g/cm³` bulk density *after* house-pad compaction and *before* sod installation, topped with a `3-inch` woodchip mulch ring.
     - **Requirement B (Native Non-Palm Shade Requirement):** Install `>=1` freeze- and drought-hardy native RGV shade tree (`>=6 ft` height / `1.5-in.` caliper; e.g., *Quercus virginiana*, *Taxodium mucronatum*, *Ebenopsis ebano*, *Ehretia anacua*, *Ulmus crassifolia*) per `50 ft` of lot frontage, barring ornamental palms from substituting for baseline shade credit.
     - **Requirement C (Geotagged C.O. Verification):** Require a single geotagged photo upload at Building Final / Certificate of Occupancy inspection.
2. **Precision Sapling Routing into the `161` Type 3 Chronic Gap Grids:**
   - Rather than untargeted first-come giveaways, route `>=75%` of residential native tree distributions from **Texas Trees Foundation**, **Texas A&M Forest Service**, **American Forests**, and **USFWS** into the `161` verified Chronic Gap `300m` grids—starting with the `500m` pedestrian walksheds of *Sgt. Harrell*, *Sgt. Chacon*, *A.P. Solis*, *C. Stainke*, *J.W. Caceres / M. Rivas*, and *Capt. D. Salinas II*.
3. **County/ETJ & Electric Utility Co-Investment:**
   - Partner with **Hidalgo County Precinct 1** (greening stormwater detention basins in ETJ/*colonia* subdivisions where county lot mandates are preempted) and **Magic Valley Electric Co-op (MVEC) / AEP Texas** (west-wall shade-tree peak-demand rebates cutting residential summer cooling loads by `8–12%`).

---

## References & Primary Data Sources

1. **U.S. Census Bureau.** (2024). *American Community Survey (ACS) 5-Year Estimates, Tables B25035 (Median Year Structure Built), B25034 (Year Structure Built), B25001, and B19013 — Hidalgo County, TX Block Groups (`FIPS 48215`) & TIGERweb Geometries.*
2. **U.S. Geological Survey (USGS) & Multi-Resolution Land Characteristics (MRLC) Consortium.** (2023). *National Land Cover Database (NLCD) v2021-4 Imperviousness (`2001–2021`), Land Cover (`2021`), and USFS Tree Canopy Cover (`2011, 2021`).*
3. **USDA Farm Production and Conservation / USGS National Map.** (2024). *National Agriculture Imagery Program (NAIP) 4-Band (`RGB + NIR`) Digital Orthoimagery, Hidalgo County, TX.*
4. **City of Mercedes, Texas.** *Code of Ordinances (Franklin Legal Publishing): Ordinance No. 99-24 (Landscaping Ordinance) & Comprehensive Zoning Ordinance (Districts A, A-1, A-2, N).*
5. **City of Donna, Texas.** *Compiled Comprehensive Zoning Ordinance (`Ord. Nos. 294–757`, District `R-1`), Subdivision Platting Regulations, and Public Nuisance Ord. No. 2025-26.*
6. **City of McAllen, Texas.** *Unified Development Code, Chapter 4, Article 4.6 — Landscaping & Single-Family Residential Shade Tree Requirements.*
7. **State of Texas.** *Texas Local Government Code § 212.905 (Regulation of Tree Removal; HB 7, 85th Leg., 1st C.S., 2017); Ch. 232 Subch. B & 31 TAC Ch. 364 (Model Subdivision Rules); Ch. 43 (HB 347, 2019); Ch. 42 Subch. D–E (SB 2038, 2023).*
8. **Roman, L. A., et al.** (2018). Human and biophysical legacies shape contemporary urban forests: A literature synthesis. *Urban Forestry & Urban Greening*, 31, 157–168.
