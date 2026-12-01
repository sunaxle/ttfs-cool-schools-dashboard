# Geodesign Architecture, Collective Geospatial Intelligence, and the Multi-Layer RGV Urban Forestry Stack: Donna & Mercedes, Texas

**Study Module:** Multi-Scale Canopy Equity, Lot-Level Geodesign & Regional Spatial Intelligence Synthesis  
**Partnership:** UTRGV Agroecology & Resilient Urban Systems × Texas Trees Foundation (*Project Cool Schools*)  
**Geographic Scope:** City of Donna, City of Mercedes, Unincorporated Hidalgo County Precinct 1 ETJ & *Colonias*, and 500m Safe-Routes-to-School Walksheds across 14 Participating Campuses (`8` Donna ISD · `6` Mercedes ISD; `FIPS 48215`)  
**Spatial Grains:** `300m × 300m` Neighborhood Diagnostic Grid (`n = 621`) → `10m × 10m` Street-Corridor & Phenology Pixel → `Parcel / Sub-Parcel Yard Envelope` → `1m × 1m` Individual Crown & LiDAR Voxel  
**Target Production Architecture:** `dashboard.texastrees.org` (Portable Static `PMTiles` / `GeoParquet` / Client-Side JS · Zero-PII Compliant)

---

> [!IMPORTANT]
> **Privacy-First & Handoff Governance Mandate (COPPA / FERPA / TTFS Transfer):** All parcel-level, `10m × 10m`, and `1m × 1m` workflows specified in this synthesis strictly enforce **Zero Personally Identifiable Information (Zero-PII)**. Appraisal roll attributes (`yr_blt`, `land_sqft`, `imprv_sqft`, `prop_use_cd`) are stripped of taxpayer names, mailing addresses, and situs street numbers during offline ETL preprocessing prior to public static packaging. Public map tiles, interactive lot cards, and tree-voucher workflows expose only **anonymized `Parcel_UUID` hashes**, **Street-Block Corridors**, **`300m` Grid IDs (`DM-300M-xxxx`)**, and **500m Campus Walkshed Zones**, ensuring seamless, vendor-independent transfer to Texas Trees Foundation.

---

## Executive Synthesis

Our empirical baseline across **Donna** and **Mercedes** (`621` populated `300m × 300m` residential grids and `64` Census Block Groups covering `30,073` housing units) demonstrated two structural realities that conventional municipal forestry overlooks:

1. **Federal Coarse-Scale Maps Blind Local Planners:** Standard `30m` USGS NLCD Tree Canopy Cover reports a `0.0%` median (`1.01%` mean) across developed Mid-Valley blocks—missing **~89% of actual urban yard trees** (`12.87%` true mean recovered via `2.8m` 4-band NAIP Near-Infrared + crown-shadow modeling, validated within `0.55%` of 14-campus ground truth).
2. **Chronic Canopy Deserts Outnumber Young Sapling Lag 4-to-1:** Only `41` grids (`6.6%`) have low canopy because they are newly built post-2014 subdivisions waiting for saplings to mature (`3.09%` canopy). Over **one in four neighborhoods (`161` grids / `25.9%`, averaging `34.7` years old)** are locked in **Chronic Canopy Gaps (`3.91%` mean canopy)** caused by single-family residential exemptions in **Donna (`District R-1`)** and **Mercedes (`Ordinance No. 99-24, District A`)**, unincorporated Hidalgo County statutory limits (`Tex. Loc. Gov't Code Ch. 232` & `SB 2038`), `>=95%` Standard Proctor caliche pad compaction, and **February 2021 Winter Storm Uri** palm mortality.

Moving from **citywide diagnosis** (`300m` grids) to **precision site execution** (fixing specific school walksheds, drafting `Tex. Loc. Gov't Code § 212.905`-compliant front-yard ordinances, siting trees clear of overhead utilities and underground caliche pans, and issuing family sapling vouchers) requires three methodological upgrades detailed in this document:

1. **Operationalizing the 6-Stage GIS / Geodesign Cycle (`Measure → Visualize → Analyze → Design → Evaluate → Act`)** seamlessly across `Parcel`, `10m × 10m`, and `1m × 1m` spatial resolutions;
2. **Fusing Six Paradigms of Collective Geospatial Intelligence (CGI)** so satellite GeoAI, authoritative cadastres, classroom microclimate sensors, and local *colonia*/agroecological memory correct each other's blind spots; and
3. **Assembling a 20-Layer Lower Rio Grande Valley GIS Stack** tailored to semi-arid deltaic soils, irrigation/drainage districts, utility conflicts, disturbance history, and pediatric health equity.

---

## 1. Applying the 6-Stage GIS / Geodesign Framework (`Measure → Visualize → Analyze → Design → Evaluate → Act`) to Multi-Scale Canopy Assessment in Donna & Mercedes

### 1.1 Theoretical Lineage: Unifying Dangermond's Geographic Approach & Steinitz's Six-Model Geodesign Framework

Modern prescriptive urban forestry rests on the convergence of two foundational intellectual traditions in geographic science and environmental planning:

* **Ian McHarg & Jack Dangermond's *Geographic Approach* (`Measure → Visualize → Analyze → Plan/Design → Evaluate → Act`):** Extending Ian McHarg's seminal *Design with Nature* (1969)—which introduced multi-layer ecological suitability overlays to align human settlement with soils, hydrology, and microclimate—Jack Dangermond formalized the **Geographic Approach** as an iterative cybernetic loop. Rather than treating GIS as a static cartographic archive (*"where things are"*), the six-stage cycle turns spatial infrastructure into a continuous societal nervous system: empirically measuring biophysical reality, rendering hidden patterns visible, modeling underlying causal processes, designing spatial interventions, simulating multi-criteria impacts *in silico* before committing capital, and embedding decisions directly into operational governance.
* **Carl Steinitz's *Six-Model Framework for Geodesign* (Harvard GSD / *A Framework for Geodesign*, 2012):** Steinitz formalized the analytical mechanics connecting landscape science to democratic design negotiation through **six coupled question-driven models**, traversed across **three deliberate iterations**:
  1. **Representation Models** (*"How should the study area be described in content, space, and time?"*) → Anchors **Stage 1 (Measure)** & **Stage 2 (Visualize)**.
  2. **Process Models** (*"How does the study area operate?"*) → Anchors **Stage 3A (Analyze — Causal Biophysical & Legal Mechanics)**.
  3. **Evaluation Models** (*"Is the current study area working well?"*) → Anchors **Stage 3B (Analyze — Equity, Thermal & Canopy-Age Residual Diagnosis)**.
  4. **Change Models** (*"How might the study area be altered?"*) → Anchors **Stage 4 (Design — Parametric Ordinance & Planting Scenarios)**.
  5. **Impact Models** (*"What predictable differences might the changes cause?"*) → Anchors **Stage 5 (Evaluate — Deterministic i-Tree Eco & Radiative Transfer Simulation)**.
  6. **Decision Models** (*"How should the study area be changed, and by whom?"*) → Anchors **Stage 6 (Act — Permitting Gates, Utility Rebates & Civic Allocation)**.

Crucially, Steinitz demonstrated that successful regional Geodesign requires **three passes** across these six models:
* **Iteration 1 (`1 → 6`, Scoping *Why?*):** Conducted at the `300m` grid and Census Block Group scale (completed in our baseline study), proving *why* Mid-Valley canopy collapses in post-1990 subdivisions.
* **Iteration 2 (`6 → 1`, Reverse-Engineering *How?*):** Starting from the **Decision Model** (what exact evidence does a Donna building inspector, an HCDD1 drainage engineer, an MVEC energy-efficiency manager, or a *Ruben Hinojosa Elementary* parent actually need to say *"yes"*?) and working backward to specify exact `Parcel`, `10m`, and `1m` data tolerances.
* **Iteration 3 (`1 → 6`, Executing *What, Where, and When?*):** Running the high-resolution multi-scale pipeline forward to generate parcel-ready planting envelopes, P&Z ordinance crosswalks, and verifiable survival tracking.

```mermaid
flowchart TB
    subgraph Cycle["6-Stage Geographic Approach × Steinitz Geodesign Models"]
        direction LR
        S1["1. MEASURE\n(Steinitz Model 1:\nRepresentation Data)"] --> S2["2. VISUALIZE\n(Steinitz Model 1:\nMulti-Scale Cartography)"]
        S2 --> S3["3. ANALYZE\n(Steinitz Models 2 & 3:\nProcess & Evaluation)"]
        S3 --> S4["4. DESIGN\n(Steinitz Model 4:\nParametric Change Scenarios)"]
        S4 --> S5["5. EVALUATE\n(Steinitz Model 5:\ni-Tree + SOLWEIG Impacts)"]
        S5 --> S6["6. ACT\n(Steinitz Model 6:\nC.O. Gates, Rebates & Vouchers)"]
        S6 -. "Post-Planting Survival & Sentinel-2 Loop" .-> S1
    end

    subgraph Grains["Nested Spatial Resolution Hierarchy (Donna & Mercedes)"]
        G300["300m × 300m Grid (n = 621)\nNeighborhood Canopy-Age Cohorts & Gap Tiering"]
        GParcel["Parcel & Sub-Parcel Zones (~28,500 Residential Lots)\nFront Street-Yard · West Thermal Wall · Rear Yard"]
        G10["10m × 10m Pixel / Corridor Segment\nSentinel-2 Phenology & Safe-Routes Walksheds"]
        G1["1m × 1m Crown & LiDAR Voxel\nNAIP NIR + USGS 3DEP HAG >= 2.0m Individual Trees"]
        G300 --> GParcel --> G10 --> G1
    end

    Cycle --- Grains
```

---

### 1.2 Multi-Scale Spatial Grain Architecture (`300m` → `Parcel` → `10m` → `1m`)

Each spatial grain answers a distinct scientific and municipal question in Donna and Mercedes; conflating scales either hides *colonia* pockets (coarse aggregation error) or overwhelms static web browsers (unindexed raw voxel bloat):

| Spatial Grain | Geometric Unit in Donna & Mercedes | Primary Biophysical / Policy Signal Captured | Target Decision-Maker |
| :--- | :--- | :--- | :--- |
| **Tier 1: `300m × 300m` Grid** | `621` populated residential cells (`423` Donna · `198` Mercedes) | Neighborhood vintage cohort vs. observed canopy residual; zero-PII public lookup & voucher routing | P&Z Boards, Grant Writers, Community WhatsApp / QR Users |
| **Tier 2: `Parcel` & Sub-Parcel Envelopes** | ~`28,500` HCAD/TxGIO residential & institutional parcels split into `Front Yard`, `West/South Wall Buffer`, `Rear Yard`, and `Impervious Pad` | Legal ordinance jurisdiction (`R-1`, `Dist. A`, `ETJ`), `yr_blt`, front-yard compliance (`1 tree / 50 ft`), and net plantable pervious area | Municipal Building Inspectors, Homebuilders, Electric Utilities |
| **Tier 3: `10m × 10m` Pixel & Walkshed Link** | ~`1.15 million` `10m` cells across city + ETJ study envelope; `10m`-segmented school walk networks | Seasonal evergreen vs. deciduous leaf-area phenology (Sentinel-2); continuous pedestrian thermal impedance along school routes | Donna ISD & Mercedes ISD Safety/Facilities, TxDOT SRTS Planners |
| **Tier 4: `1m × 1m` Crown & 3D Voxel** | `0.6m–1.0m` NAIP + USGS 3DEP LiDAR Canopy Height Model (`CHM`) pixels (`HAG >= 2.0m`) | Individual tree crown delineation, palm-vs.-broadleaf geometry separation, overhead wire clearance, and 3D shadow casting ($T_{\text{mrt}}$) | Urban Foresters, Arborists, UTRGV Agroecology Modelers |

---

### 1.3 Concrete Six-Stage Work Plan for Donna & Mercedes

#### Stage 1: MEASURE (*Empirical Multi-Sensor & Cadastre Ingestion*)
1. **Anonymized Cadastre & Tax-Roll Assembly (`Parcel` Grain):**
   * Ingest **TxGIO Strategic Mapping Program (`StratMap`) Land Parcels** merged with **Hidalgo County Appraisal District (`HCAD`) Certified CAMA Appraisal Export** for Donna, Mercedes, and surrounding Precinct 1 tracts.
   * Retain strictly structural and morphological fields: `prop_id` (hashed immediately via salted SHA-256 to `Parcel_UUID`), `yr_blt` (effective and actual structure build year), `state_cd` / land-use classification (`A1` single-family, `B1` multifamily, `C1` vacant lot, `F1` commercial), `land_sqft`, `imprv_sqft` (foundation slab proxy), and street frontage length derived geometrically from parcel-roadway shared boundary topology. Drop all owner names, mailing strings, and street house numbers prior to staging.
2. **True 3D Woody Canopy Extraction (`1m × 1m` Grain — NAIP + USGS 3DEP LiDAR Fusion):**
   * Pair **USDA NAIP `0.6m` 4-band aerial orthoimagery (`Red, Green, Blue, Near-Infrared`)** (resampled cleanly to an aligned `1.0m × 1.0m` UTM Zone 14N `EPSG:32614` grid) with **USGS 3DEP Quality Level 2 (`QL2`, `>=2 pts/m²`, `<10 cm` vertical RMSE) Airborne LiDAR** covering the Lower Rio Grande Valley (`Lower Rio Grande Valley / Hidalgo County 3DEP` lidar collections).
   * Compute bare-earth **Digital Terrain Model (`DTM`)** from ground-classified returns (`ASPRS Class 2`) and **Digital Surface Model (`DSM`)** from first returns, subtracting `CHM = DSM - DTM` to obtain **Height Above Ground (`HAG`)**.
   * **Solving the Irrigated Lawn & Palm Pitfalls:** Define true woody canopy strictly where **`NDVI >= 0.28` AND `HAG >= 2.0m` (outside building footprints)**. In semi-arid Hidalgo County, optical `NDVI` alone misclassifies heavily irrigated Bermuda/St. Augustine residential lawns, citrus rows, and adjacent sugarcane fields as "canopy," while pure LiDAR `HAG` without `NDVI` captures carport awnings and utility poles. Furthermore, apply a **Crown Allometric Shape Filter** (`Crown_Radius_m / HAG_m < 0.18` coupled with `HAG > 6.5m` and local `CHM` variance) to flag tall, slender ornamental palms (*Washingtonia robusta*) separately from broad-crowned native shade trees (*Quercus virginiana*, *Ebenopsis ebano*, *Ulmus crassifolia*)—quantifying the exact **"palm loophole"** in 1995–2015 subdivisions.
3. **Multi-Temporal Phenology & Drought Resilience (`10m × 10m` Grain — Sentinel-2):**
   * Stack cloud-free **ESA Sentinel-2 L2A (`10m` Bands `B02, B03, B04, B08` + `20m` pansharpened Red-Edge `B05–B07` and SWIR `B11–B12`)** across four seasonal phenophases: *Peak Winter Dormancy* (January), *Spring Flush* (April), *Late-Summer Thermal/Drought Stress* (August, `>38°C`), and *Autumn Post-Storm* (October).
   * Calculate seasonal amplitude ($\Delta \text{NDVI}_{\text{Aug}-\text{Jan}}$ and Normalized Difference Moisture Index $\text{NDMI}$) at `10m × 10m` to distinguish evergreen/drought-persistent native Tamaulipan canopy (*Texas Ebony*, *Anacua*, *Live Oak*) from winter-deciduous canopy (*Texas Pecan*, *Cedar Elm*, *Montezuma Bald Cypress*) and ephemeral summer-browned turfgrass.
4. **Field Biometric & Radiometric Ground-Truthing (`<1m` Calibration):**
   * Anchor remote-sensing regressions against *Project Cool Schools* field inventories across all **14 Donna & Mercedes ISD campuses** (`QA_Checklist.md` protocol: `<5m` differential GPS crown center, north-south/east-west drip-line crown diameter, stem DBH at `1.37m / 4.5 ft` with root-collar equivalent $\text{DBH}_{\text{eq}} = \sqrt{\sum d_i^2}$ for multi-stem native RGV species, and paired shaded vs. unshaded handheld infrared surface temperatures + `1.1m` aspirated ambient WBGT).
5. **Codified Regulatory & Easement Geometry:**
   * Digitize exact polygon boundaries for Donna `District R-1` vs. commercial corridors, Mercedes `Ordinance No. 99-24` (`District A` single-family carve-out + `12-ft` public-works root setback buffer), municipal Extraterritorial Jurisdictions (`1-mile` / `2-mile` statutory rings), recorded post-2023 `SB 2038` ETJ release tracts, and `HCID #1` / `HCID #9` / `HCDD1` channel rights-of-way.

#### Stage 2: VISUALIZE (*Multi-Scale Slippy Vector/Raster Cartography & Historical Swipe*)
1. **Serverless Multi-Scale Tile Pyramid (`PMTiles` + `COG`):**
   * Compile vector geometries via `Tippecanoe` into single-file static HTTP Range-Request archives (`.pmtiles`) and raster `1m` `CHM`/thermal surfaces into **Cloud-Optimized GeoTIFFs (`COGs`)**, served directly from static hosting (`dashboard.texastrees.org`) via `MapLibre GL JS` with zero proprietary map-server licensing:
     * **Zoom `11–13` (Regional Mid-Valley Overview):** `621` `300m × 300m` grid cells and `64` Block Groups styled as **3×3 Bivariate Choropleths** (*Neighborhood Structure Age* × *Observed Woody Canopy %*), highlighting the `161` crimson **Chronic Gap Grids** (`>=20 yrs old`, `<8% canopy`) alongside the 14 school campus pins.
     * **Zoom `14–15` (Neighborhood & Walkshed Scale):** `10m × 10m` street-corridor thermal impedance ribbons, `500m` and `800m` Safe-Routes-to-School walkshed isochrones, and canal/*resaca* ecological corridors.
     * **Zoom `16–18` (Block & Individual Tree Crown Scale):** `1m × 1m` delineated tree crowns extruded in 2.5D/3D proportional to USGS 3DEP LiDAR `HAG` (`2m` saplings to `18m+` historic pecans/oaks), color-coded by *Broadleaf Shade Crown* vs. *Ornamental Palm Crown*, overlaid with overhead power-line buffers.
     * **Zoom `18–20` (Anonymized Front-Yard vs. Back-Yard Lot Cards):** Clicking any anonymized residential parcel polygon renders a split-screen **Human-Analog Lot Diagnostic Card** (zero street address or owner name displayed) contrasting **Front-Yard Public-Realm Canopy %** (shade cast onto sidewalks and street asphalt), **West/South Wall Building Shade %** (home AC load reduction), **Back-Yard Private Canopy %**, and **Plantable Unshaded Pervious Area (`sq ft`)**.
2. **Historical Disturbance & Urbanization Swipe Views:**
   * Implement dual-map synchronized curtain sliders comparing:
     * **Freeze Mortality Chronosequence:** `Summer 2020 NAIP` (*Pre-Winter Storm Uri*) vs. `Summer 2022 / 2024 NAIP` (*Post-Uri*), visually exposing dead palm trunks and canopy loss across 1990s–2000s subdivisions; and
     * **Subdivision Clearing Chronosequence:** `1995/1996 TxGIO TOP / DOQQ Aerials` vs. `Current 1m Canopy`, showing where agricultural windbreaks and remnant thornscrub hedgerows were scraped bare along `FM 493` (Donna) and `FM 491` / `Expressway 83` (Mercedes).

#### Stage 3: ANALYZE (*Sub-Parcel Geometry, Spatial Econometrics, Survival Hazard & Walkshed Heat*)
1. **Geometric Sub-Parcel Decomposition & Zonal Lot Statistics:**
   * Partition every residential parcel polygon $P_i$ around building footprint $B_i$ and street right-of-way edge $E_{\text{street}}$ into four functional zones:
     * **Front Street-Yard ($Y_{\text{front}}$):** Polygon area between $E_{\text{street}}$ and the front facade plane of $B_i$ (the exact legal domain governed by McAllen-style front-yard ordinances and street-walkway cooling).
     * **West/South-Southwest Solar Envelope ($Z_{\text{west}}$):** Sector extending `3m` to `12m` from building walls oriented `180°–295°` azimuth (governing 2:00–6:30 PM summer conductive/radiative heat gain).
     * **Rear Private Yard ($Y_{\text{rear}}$):** Area behind the rear building plane.
     * **Constrained / Unplantable Exclusion Mask ($M_{\text{excl}}$):** Union of building slab $B_i$, concrete driveways/sidewalks (`1m` NAIP impervious classifier), `4.5m` (`15-ft`) lateral offset from overhead primary utility conductors (for large-stature trees), `3.66m` (`12-ft`) Mercedes public-works curb setback where applicable, and `1.5m` utility service-line corridors.
   * Compute parcel-level metrics: `% Front-Yard Canopy`, `% West-Wall Shade Coverage`, and **Net Plantable Unshaded Pervious Area**:
     $$A_{\text{plantable}}(P_i) = \text{Area}\!\left((P_i \setminus M_{\text{excl}}) \setminus C_{\text{existing}}\right)$$
     flagging every single-family lot with `Frontage >= 50 ft`, `Front-Yard Broadleaf Trees == 0`, and $A_{\text{plantable, front}} \ge 64\text{ sq ft}$ (`8 ft × 8 ft` minimum root zone).
2. **Spatial Autocorrelation (`Local Moran's I` & `Getis-Ord Gi*`):**
   * Compute Queen-contiguity and `250m` inverse-distance spatial weights across parcels and `10m` street blocks to evaluate **Univariate Getis-Ord $G_i^*$** hot/cold spots of canopy cover and **Bivariate Local Moran's $I$ (`LISA`)** pairing *Structure Age (`2026 - yr_blt`)* against *Front-Yard Canopy %*:
     * **`High-Age / Low-Canopy` (`HL`) Statistically Significant Clusters ($p < 0.01$):** Pinpoints structural **Chronic Canopy Deserts** where decades of occupancy failed to produce shade (e.g., *West Mercedes Outlet Corridor* at `6.88%`, *West Donna / Hutto Rd* at `7.95%`, and *Central Donna Solis/Stainke Walkshed* at `8.41%`).
     * **`High-Age / High-Canopy` (`HH`) Reference Cores ($p < 0.01$):** Isolates positive deviance benchmarks (*1907 Mercedes Queen City Townsite* `16.1%–36.9%`, *Llano Grande Resaca*, and *Midway / Heidelberg* uncompacted homestead lots `15.7%–23.3%`).
3. **Edaphic & Compaction Survival Hazard Modeling:**
   * Fit a spatially explicit **Weibull Accelerated Failure Time (AFT) / Cox Proportional-Hazards Survival Model** for juvenile tree establishment (`Years 1–10`):
     $$h_s(t \mid \mathbf{x}_i) = h_{0,s}(t)\,\exp\!\left(\beta_1 \rho_{\text{bulk},i} + \beta_2 D_{\text{caliche},i}^{-1} + \beta_3 \text{EC}_{e,i} + \beta_4 \text{pH}_i + \beta_5 I_{\text{irrig},i}\right)$$
     where species-specific baseline hazard $h_{0,s}(t)$ is modulated by estimated pad bulk density $\rho_{\text{bulk},i}$ (`1.30 g/cm³` native ungraded loam vs. `1.48 g/cm³` standard schoolyard vs. `1.68 g/cm³` post-1995 `95%` Proctor compacted clay-caliche subdivision pad), inverse depth to cemented `Bkm` caliche $D_{\text{caliche},i}$, soil salinity $\text{EC}_{e,i}$, alkalinity $\text{pH}_i$, and presence of establishment irrigation/rainwater harvesting $I_{\text{irrig},i}$. This quantifies the exact survival jump achieved by pre-sod mechanical ripping (`~62%` 5-year survival in unripped Proctor clay vs. `~94%–95%` in ripped, mulched native-adapted pits).
4. **Safe-Routes-to-School (`SRTS`) Pedestrian Thermal Impedance Routing:**
   * Construct a `10m`-discretized pedestrian network graph $G = (V, E)$ radiating `500m` and `800m` from all **14 Cool Schools campus gates** (`8` Donna ISD, `6` Mercedes ISD). Weight each `10m` walkway edge $e$ by **Dismissal-Hour (`15:30 CDT` September/May) Thermal Exposure Cost**:
     $$W_{\text{heat}}(e) = L_e \cdot \left(1 + \gamma \max\!\left(0, \frac{T_{\text{mrt}}(e) - 35^\circ\text{C}}{25^\circ\text{C}}\right)\right) \cdot \phi_{\text{sidewalk}}(e)$$
     where $T_{\text{mrt}}(e)$ is `1m` unshaded vs. shaded Mean Radiant Temperature and $\phi_{\text{sidewalk}}(e)$ penalizes unpaved roadside shoulders next to high-speed arterial traffic (`FM 493`, `FM 491`, `Bus. 83`). Rank every street segment by `Student-Meters of Unshaded Extreme Heat Exposure` (`T_mrt > 55°C`).

#### Stage 4: DESIGN (*Parametric Geodesign Scenarios & Species-to-Site Matching*)
Using interactive parameter sliders and deterministic spatial placement rules, stakeholders test three synergistic **Change Models**:

1. **Scenario 1 — The "Mid-Valley Cool Lot Standard" (Prospective New Builds, 2026–2040):**
   * Simulates closing the `R-1` (Donna) and `District A` (Mercedes `Ord. No. 99-24`) single-family exemptions by mandating **`>=1` non-palm RGV native broadleaf shade tree (`>=2-inch` caliper, `>=6 ft` height) per `50 ft` of lot frontage** + **`8 ft × 8 ft × 18 in` (`64–150 sq ft`) front-yard caliche/clay subsoiling** prior to `C.O.` across active growth corridors (*North FM 493 / Agaves / White Hill Estates* in Donna; *North FM 491 / Valley Ranch Estates / Baseline Rd* in Mercedes). Fully compliant with `Tex. Loc. Gov't Code § 212.905` because it regulates affirmative new-build site landscaping rather than tree-removal mitigation fees.
2. **Scenario 2 — Precision Residential Yard & Walkshed Retrofit (`Cohort B` Chronic Gaps):**
   * Automatically sites **1,000–2,500 residential front- and west-yard trees** across the `161` Chronic Gap grids (`>=20 yrs old`, `<8%` canopy) surrounding the 14 Cool Schools campuses using a deterministic **RGV Right-Tree-Right-Place Constraint Matrix**:

| Micro-Site Lot Envelope (`Parcel` + `1m` GIS Rules) | Soil / Hydrologic Regime | Prescribed Native RGV Species (*Cool Schools* Palette) | Mature Crown Width & Clearance Logic |
| :--- | :--- | :--- | :--- |
| **Compact Front Yard or Near Overhead Wires** (`<15 ft` lateral offset to MVEC/AEP primary lines; yard depth `15–25 ft`) | Alkaline clay-loam or shallow caliche (`pH 7.8–8.4`, `ECe <= 6 dS/m`) | **Texas Ebony** (*Ebenopsis ebano*) or **Anacua** (*Ehretia anacua*) | `18–28 ft` dense evergreen/semi-evergreen crown; `20–25 ft` mature height stays safely below primary conductors without V-topping. |
| **Deep Open Front or West-Wall Yard** (`>=15 ft` clear of overhead lines & `>=12 ft` from curb/utilities; `240°–290°` wall azimuth) | Deep *Hidalgo* or ripped *Raymondville* sandy-clay loam (`caliche > 100 cm`) | **Live Oak** (*Quercus virginiana*), **Cedar Elm** (*Ulmus crassifolia*), or **Bur Oak** (*Quercus macrocarpa*) | `35–50 ft` broad high-albedo shade umbrella maximizing afternoon west-wall AC savings and sidewalk shadow cast. |
| **Harsh Compacted / Xeric Caliche Fringe Lots** (`ECe 4–8 dS/m`, zero irrigation system, high heat island) | Shallow petrocalcic *Randado* / scraped caliche pad (post-ripping) | **Texas Ebony** (*Ebenopsis ebano*) or **Honey Mesquite** (*Prosopis glandulosa*, thornless/managed cultivar) | Deep nitrogen-fixing root architecture capable of penetrating fractured caliche with minimal supplemental water after Year 2. |
| **HCDD1 Detention Basins, Roadside Swales & Resaca Margins** (Scenario 3 Blue-Green Public Land) | Periodic inundation (`FEMA Zone AH/AE`), vertic *Harlingen* clay or canal seepage | **Montezuma Bald Cypress** (*Taxodium mucronatum*), **Mexican Sycamore** (*Platanus mexicana*), or **Texas Pecan** (*Carya illinoinensis* on deep non-saline levees) | `40–60 ft` rapid-growing hydrophilic canopy turning barren stormwater pits into cooled neighborhood park micro-oases. |

#### Stage 5: EVALUATE (*Pre-Planting Deterministic Biophysical, Thermal & Fiscal Simulation*)
Before purchasing nursery stock or adopting code amendments, every Design Scenario is scored across 5-, 10-, 20-, and 30-year horizons using four coupled **Impact Models**:

1. **Deterministic Allometric & Ecosystem Services Engine (`USDA i-Tree Eco v6.0` RGV Calibration):**
   * Projects stem DBH, height, leaf area (`m²`), crown projection (`sq ft`), carbon sequestration (`kg CO2e/yr`), criteria air-pollutant removal (`PM2.5`, `O3`, `NO2` in `g/yr`, vital along `I-2 / US-83`), and avoided stormwater runoff (`gallons/yr` intercepted by leaf area index during intense RGV convective storms), explicitly applying the Cool Schools `1.48 g/cm³` semi-urban establishment curve (and `1.68 g/cm³` penalty for unripped scenarios).
2. **Microclimate Radiative Transfer (`UMEP / SOLWEIG` at `1m × 1m`):**
   * Injects simulated 3D tree crowns (parameterized by species crown height, radius, and seasonal transmissivity $\tau \approx 0.05\text{–}0.12$ for dense *Ebenopsis*/*Quercus*) into the `1m` LiDAR DSM to recompute hemispherical **Sky View Factor ($\text{SVF}$)** and shortwave/longwave 3D radiant flux, outputting **Mean Radiant Temperature ($T_{\text{mrt}}$)** at `1.1m` child pedestrian height. Quantifies the expected **`12°C–18°C` (`22°F–32°F`) drop in $T_{\text{mrt}}$** and **`15°C–20°C` (`27°F–36°F`) drop in asphalt surface temperature** along shaded school walksheds.
3. **Residential Peak-Load & Household Energy Savings (`kWh` & `$`):**
   * Couples i-Tree Eco building-energy distance/azimuth shade factors (`3m–15m` west `270°` and south-southwest `210°` wall envelopes) with **ERCOT South Load Zone / Hidalgo County cooling degree days (`CDD > 3,800/yr`)**, estimating **`180–340 kWh/yr` (`$28–$55/yr` at Year 10; `$110–$185/yr` at maturity)** in avoided air-conditioning load per strategically sited west-wall native shade tree, plus coincident peak-demand (`kW` at 4:30 PM August) relief on local distribution feeders.
4. **Multi-Criteria Cost-Effectiveness Ranking (`ROI`):**
   * Ranks every candidate parcel, street corridor, and detention basin by **Cost-per-Degree-Pedestrian-Cooling (`$ / [°C ΔT_mrt × Daily Student Walkers]`)** and **Benefit-Cost Ratio (`BCR`)** combining avoided household electricity, municipal stormwater detention equivalence (`$/gallon`), and heat-illness risk reduction against total establishment cost (`sapling + soil ripping + 24-month mulch/watering`).

#### Stage 6: ACT (*Operationalizing Geodesign into Permits, Vouchers, Rebates & Survival Loops*)
1. **Frictionless Municipal Permitting & `C.O.` Checklists:**
   * Export 1-page P&Z ordinance amendments and digital/printable **Building Inspector `C.O.` Sign-Off Checklists** for Donna (`R-1`) and Mercedes (`Ord. No. 99-24 Dist. A`): inspector verifies `8×8 ft` ripped soil bed ticket, `>=2"` caliper approved non-palm RGV native tree, `3"` mulch ring, and utility clearance via a 30-second geotagged photo prior to issuing the Certificate of Occupancy.
2. **Zero-PII Precision Sapling Claim Tickets:**
   * Residents in verified `Cohort B` Gap Grids tap their cross-street or scan their child's **Cool Schools Walk-Home Shade Ticket QR code** to generate a non-PII **Grid + Lot-Envelope Claim Code** (e.g., `DONNA-SALINAS-G14-EBONY` if overhead wires are detected in that block, or `MERCEDES-CHACON-G09-LIVEOAK` for open yards), redeemable at Saturday campus drive-thru tree hubs.
3. **Electric Utility Demand-Side Management (`DSM`) Shade Rebates:**
   * Deliver feeder-level peak-shaving maps to **Magic Valley Electric Cooperative (`MVEC`)** and **AEP Texas** to underwrite `$50–$75` **"West-Wall Peak-Saver Native Tree Vouchers"** targeted specifically to west-exposed single-family walls in overloaded Mid-Valley substations.
4. **Closing the Post-Planting Survival Cliff (Continuous Feedback Loop back to `Stage 1: MEASURE`):**
   * Replace "plant-and-forget" giveaways with two zero-PII monitoring loops: (a) annual classroom **TEKS 3.9A / 4.9A / 5.9A `Padrino/Madrina` Survival & Canopy Width Checks** on campus and anonymized grid tallies, and (b) automated biennial `10m` Sentinel-2 / `0.6m` NAIP crown-emergence audits flagging blocks where Year-3 sapling survival drops below `85%` for soil/irrigation technical assistance.

---

## 2. Taxonomy of "Collective Geospatial Intelligences" (CGI) in Modern GIS

### 2.1 Why Single-Source GIS Fails in the Lower Rio Grande Valley

A central epistemological lesson of modern geographic information science is that **every spatial sensing modality has a structural blind spot**. In Donna and Mercedes:
* **Federal satellites (`30m` NLCD)** miss `89%` of fragmented yard canopy;
* **High-resolution GeoAI (`1m` optical foundation models)** sees tree crowns but cannot see a cemented `Bkm` caliche pan `40 cm` underground or distinguish a neighborhood opting out of municipal ETJ oversight under `SB 2038`;
* **Appraisal cadastres (`HCAD`)** record when a house was built (`yr_blt`) but know nothing about whether its trees froze in February 2021; and
* **Engineering drainage models** map concrete channels while missing generational neighborhood knowledge of which *colonia* street corners stay ankle-deep in salty water for five days after a tropical depression.

**Collective Geospatial Intelligence (CGI)** is the deliberate socio-technical architecture that fuses **institutional spatial data infrastructures, citizen/student sensing, self-supervised GeoAI, cyber-physical IoT telemetry, place-based agroecological memory, and multi-stakeholder Geodesign negotiation** into a self-correcting, Zero-PII regional intelligence commons.

```mermaid
flowchart TD
    Center(("Donna & Mercedes\nCollective Geospatial\nIntelligence Commons\n(Zero-PII · Static Open Stack)"))

    CGI1["1. Authoritative SDI\nTxGIO · HCAD · HCID #1/#9\nHCDD1 · USGS 3DEP · Census"]
    CGI2["2. VGI & Student Sensing\niNaturalist/Seek · GLOBE · OSM\nMapillary · Cool Schools Labs"]
    CGI3["3. GeoAI & Foundation Models\nMeta/WRI 1m · AlphaEarth\nClay/Prithvi · DeepForest/SAM"]
    CGI4["4. Environmental IoT & Twins\nCampus WBGT · Soil EC Probes\nMobile Bus Heat · AMI Feeders"]
    CGI5["5. Place-Based TEK & History\nPorcion/Resaca Memory · Caliche\nEthnobotany · Bilingual Sketch Maps"]
    CGI6["6. Collaborative Geodesign\nP&Z · ISDs · HCDD1 · Builders\nMVEC/AEP · PTA Co-Design"]

    CGI1 --> Center
    CGI2 --> Center
    CGI3 --> Center
    CGI4 --> Center
    CGI5 --> Center
    CGI6 --> Center
```

---

### 2.2 Six Paradigms of Collective Geospatial Intelligence for Urban Ecology & Regional Governance

#### 1. Authoritative & Institutional Spatial Data Infrastructures (`SDI`)
* **Theoretical Foundation:** Conceived through the U.S. National Spatial Data Infrastructure (`OMB Circular A-16` / `FGDC`, 1994) and European `INSPIRE` directives, authoritative SDIs assemble legally surveyed, standardized, metadata-governed datasets across federated federal, state, county, and special-district agencies.
* **Donna & Mercedes Ecosystem:**
  * **State & Federal Clearinghouses:** **Texas Geographic Information Office (`TxGIO`, formerly TNRIS)** `StratMap` parcels and `3DEP` LiDAR; **USDA** `NAIP` & `NRCS SSURGO`; **USGS / NASA** `Landsat` & `ECOSTRESS`; **NOAA** regional climate normals; **U.S. Census Bureau** `TIGER/Line` & `ACS` 5-year socioeconomic tables; **FEMA** `NFHL`.
  * **Hyper-Local Special Districts (The Hidden Backbone of Hidalgo County):** In South Texas, urban tree survival is governed as much by special districts as by city halls—specifically **Hidalgo County Appraisal District (`HCAD`)**, **Hidalgo County Drainage District No. 1 (`HCDD1`)**, **Hidalgo County Irrigation District No. 1 (`HCID #1` — Donna)**, **Hidalgo County Irrigation District No. 9 (`HCID #9` — Mercedes)**, **North Alamo Water Supply Corporation (`NAWSC`)** rural `CCN` service areas, and **TxDOT Pharr District**.
* **Strengths & Blind Spot:** Unmatched legal authority, geometric survey precision, and longitudinal continuity—but slow update cycles (`2–5 yrs`), siloed agency formats (PDF ordinances or unindexed CAD files), and coarse federal thematic generalizations (`30m` NLCD).

#### 2. Volunteered Geographic Information (`VGI`) & Citizen/Student Sensing (*Goodchild, 2007; Haklay, 2013*)
* **Theoretical Foundation:** Coined by Michael Goodchild (*Citizens as Sensors*, 2007), VGI treats millions of residents, students, and naturalists equipped with mobile devices and local familiarity as an intelligent distributed sensor network capable of observing semantic nuances invisible from orbit.
* **Donna & Mercedes Ecosystem:**
  * **Biodiversity & Phenology Networks:** **`iNaturalist`** (research-grade adult/educator observations of native pollinators, *Ebenopsis* seed pods, and pest/scale outbreaks), **`Seek by iNaturalist`** (strictly zero-registration, offline on-device computer vision ideal for COPPA-compliant elementary schoolyard biodiversity blitzes!), and **`eBird`** (tracking migratory Rio Grande Valley Flyway bird guilds—Green Jays, Great Kiskadees, Altamira Orioles—responding to native multi-story canopy vs. sterile turf).
  * **Hydro-Meteorological & Canopy Citizen Science:** **`CoCoRaHS`** (Community Collaborative Rain, Hail and Snow Network backyard precipitation gauges capturing hyper-localized RGV convective downpours that miss airport ASOS stations) and **`NASA GLOBE Observer`** (*GLOBE Trees* clinometer height & *Land Cover / Surface Temperature* classroom protocols).
  * **Open Infrastructure & Street-Level Vision:** **`OpenStreetMap (OSM)`** (mapping informal pedestrian desire lines, missing *colonia* footpaths, and school park gates absent from TxDOT centerlines) and **`Mapillary`** (open-licensed street-level dashcam imagery used to audit *Washingtonia* palms vs. broadleaf shade trees and verify low-hanging utility wires without sending surveyors down every street).
  * **Cool Schools Classroom `Padrino/Madrina` Journals & Civic Feedback Loops:** Student stewardship teams logging campus tree health, drip-line growth, and handheld IR thermal differentials (`QA_Checklist.md`), paired with zero-PII bottom-of-page **300m Grid Ground-Truth Cards** where residents report *"Tree cover lost since 2021 freeze"* or *"Street floods >6 inches during storms"* keyed solely to `Grid_ID`.
* **Governance Guardrail:** Participatory bias (wealthier towns upload more `iNaturalist` points unless intentionally anchored through Title I public schools like Donna & Mercedes ISDs!) and strict **COPPA/FERPA campus/grid aggregation** (zero student accounts, zero home GPS pins).

#### 3. GeoAI & Self-Supervised Foundation-Model Earth Intelligence
* **Theoretical Foundation:** Moving beyond hand-crafted spectral indices (`NDVI`), geospatial Artificial Intelligence (**GeoAI**) leverages Vision Transformers (`ViTs`), masked autoencoders, and multimodal self-supervised learning trained on petabytes of unlabeled optical, SAR, and LiDAR Earth Observation archives to learn universal spatial-spectral representations.
* **Donna & Mercedes Ecosystem:**
  * **Global/Continental Canopy & Crown Models:** **`Meta × World Resources Institute (WRI) 1m High-Resolution Canopy Height Maps`** (self-supervised `DINOv2` vision backbone predicting single-tree `1m` height from optical imagery), **`DeepForest`** (RetinaNet/PyTorch individual tree-crown bounding-box detector), and **`SAM-Geo`** (*Segment Anything Model* adapted for geospatial orthoimagery to delineate irregular, coalescing multi-stem *Texas Ebony* and *Live Oak* crowns).
  * **Multi-Sensor Geospatial Foundation Models:** **`Google AlphaEarth Foundations / Satellite Embedding`** (`10m` annual `64-dimensional` latent vector embeddings fusing Sentinel-1 radar, Sentinel-2 optical, Landsat thermal, and GEDI height structure into compact representations for rapid canopy-change, moisture-stress, and imperviousness classification with minimal local training labels), **`Clay Foundation Model`** (open-source ViT geospatial embedding model), and **`NASA–IBM Prithvi-EO`** (multi-temporal HLS transformer adept at disturbance scar and flood-inundation mapping).
* **Critical RGV Calibration Caveat (Domain-Shift Risk):** Out-of-the-box global GeoAI models trained predominantly on closed-canopy temperate or humid-tropical forests systematically **under-predict height and crown edges on xeric, multi-stemmed Tamaulipan thornscrub** (`3m–7m` height with fine bipinnate leaves like *Prosopis* and *Ebenopsis*) and **confuse commercial citrus groves with residential shade canopy**. Local fine-tuning against **USGS 3DEP QL2 LiDAR** and **14-campus Cool Schools ground-truth polygons** (human-in-the-loop oversight per UTRGV AI Governance Rules) is non-negotiable.

#### 4. Environmental IoT & Cyber-Physical Sensor Networks (*"Urban Ecological Digital Twins"*)
* **Theoretical Foundation:** Continuous, high-frequency telemetry linking physical microclimates, soil physics, and infrastructure loads into dynamic spatial process models—capturing diurnal cycles that sun-synchronous satellites (`10:30 AM` overpass) miss completely.
* **Donna & Mercedes Ecosystem:**
  * **Schoolyard WBGT & Radiative Stations:** Campus weather stations measuring **Wet-Bulb Globe Temperature (`WBGT`)**—integrating ambient air temperature, relative humidity, wind speed, and black-globe solar radiation (the mandatory **Texas UIL** heat-stress metric for student athletics and recess safety!)—alongside shaded vs. unshaded surface IR sensors.
  * **Subsurface Edaphic Telemetry:** Low-power LoRaWAN / cellular capacitive **soil volumetric water content (`VWC`), soil temperature, and bulk electrical conductivity (`EC`) probes** buried at `15 cm` and `45 cm` in ripped vs. compacted schoolyard tree pits to calibrate establishment irrigation schedules during `40°C` August droughts.
  * **Mobile Fleet & School-Bus Heat Watch Transects:** Inspired by **NOAA / CAPA Strategies Urban Heat Watch**, mounting calibrated fast-response aspirated thermistors + GPS loggers onto **Donna ISD / Mercedes ISD school buses or municipal public-works trucks** during pre-dawn (`06:00`), school dismissal (`15:30`), and evening (`19:30`) windows to map true **2-meter Canopy-Layer Air Temperature Urban Heat Islands (`UHI`)** across every neighborhood and *colonia*.
  * **Aggregated Smart-Grid Feeder Telemetry (`AMI`):** Anonymized transformer- or feeder-level `15-minute` kW demand curves from **AEP Texas** and **MVEC**, empirically validating the afternoon peak-load spread between high-canopy historic feeders (*Central Mercedes*) and unshaded post-2000 subdivision feeders (*North FM 493 / West Mercedes*).

#### 5. Indigenous, Historical & Local Agroecological Knowledge (`TEK` & Place-Based Participatory GIS)
* **Theoretical Foundation:** Rooted in Critical GIS, Counter-Mapping (*Peluso, 1995; Elwood, 2006*), and Traditional Ecological Knowledge (*Berkes, 2012*), this intelligence recognizes that landscapes carry deep cultural, hydrological, and edaphic memory held by multi-generational inhabitants that instrumental databases erase.
* **Donna & Mercedes Ecosystem:**
  * **Indigenous & Traditional South Texas Ethnobotany:** Carrizo/Comecrudo (*Esto'k Gna*) ancestral riverine stewardship of *Somi Se'k* (the Lower Rio Grande delta) and multi-generational Mexican-American *monte* / *solar* (homestead yard) agroecology recognize native trees not merely as carbon cylinders, but as drought-famine food, shade, medicinal, and pollinator anchors—*Texas Ebony* (*mahuacata* roasted seeds), *Honey Mesquite* (*péchita* flour pods & nitrogen-fixing nurse canopy), *Anacua* (*manzanita* bird-attracting berries), *Retama*, and *Texas Sabal Palm* (*Sabal mexicana*). Honoring culturally resonant backyard trees (*árboles del solar*) dramatically boosts family stewardship compared to unfamiliar nursery cultivars.
  * **Historical *Porción*, Land-Grant & *Resaca* Hydro-Memory:** Understanding how 1790 *Llano Grande* and 1834 *La Blanca* grant lines, 1904–1908 gravity irrigation laterals, and subtle *resaca* natural levees still dictate where sweet alluvial silt sits versus salty clay flats.
  * **Farmer & *Colonia* Resident Subsurface Memory:** Longtime Mid-Valley irrigators, municipal backhoe crews, and *colonia* homeowners (*Scissors, Midway, Heidelberg, Muniz*) know from digging fenceposts exactly which blocks hit hard white **caliche (`tosca`)** at `18 inches` and which unpaved corners pond stagnant brackish water after `2-inch` rains.
  * **Analog Bilingual Sketch-Mapping (*Mapeo Comunitario*):** Conducting tactile paper-trace overlay workshops at PTA family nights and parish halls—digitized afterward at the `300m` grid or street-corridor scale—so Spanish-speaking elders and non-smartphone users co-author priority shade corridors alongside satellite scientists.

#### 6. Collaborative Geodesign & Policy Co-Production Intelligence (*Steinitz, 2012; Nyerges et al., 2016*)
* **Theoretical Foundation:** Spatial decisions in fragmented metropolitan regions rarely fail for lack of pixels; they fail because municipal planners (`zoning`), school districts (`student safety`), drainage districts (`flood conveyance`), homebuilders (`lot yield & pad cost`), and electric utilities (`line clearance & peak kW`) optimize competing single-purpose mandates in isolation. Collaborative Geodesign creates a shared **negotiation intelligence** where actors manipulate live spatial rules together and immediately observe cross-sector trade-offs.
* **Donna & Mercedes Ecosystem:**
  * Convening a **Mid-Valley Cool Corridors Geodesign Table** uniting City of Donna & Mercedes P&Z staff, Donna ISD & Mercedes ISD facilities/safety leads, Hidalgo County Precinct 1, **HCDD1**, **HCID #1 & #9**, local Rio Grande Valley homebuilders, and **MVEC / AEP Texas**.
  * Example Co-Production Breakthrough: When builders object that mandatory `3-inch` nursery caliper trees raise starter-home prices, the live Geodesign evaluator proves that pairing a lower-cost **`1.5–2.0 inch` container native *Texas Ebony* or *Cedar Elm* (`~$65`)** with **`$150` pre-sod mechanical caliche ripping** outperforms an unripped `$450` `3.5-inch` balled-and-burlapped tree by Year 5—forging an instant pro-housing, pro-canopy ordinance consensus!

---

### 2.3 Comparative Matrix of the Six Collective Geospatial Intelligences

| CGI Paradigm | Primary Spatial & Temporal Grain | Unique Strength for Donna & Mercedes | Failure Mode if Used in Isolation | Zero-PII & Governance Protocol |
| :--- | :--- | :--- | :--- | :--- |
| **1. Authoritative SDI** | Parcel / Canal / Tract; Annual to 5-Yr | Legally binding boundaries (`yr_blt`, zoning, `HCDD1` ROWs, `SSURGO` soils) | Outdated canopy (`30m` NLCD misses `89%`), blind to post-2021 freeze mortality | Strip HCAD owner names/addresses offline; retain `Parcel_UUID` + structural traits |
| **2. VGI & Student Sensing** | Point / Campus / `300m` Grid; Daily–Seasonal | Species-level biodiversity (`Seek`), real student heat labs, street wire verification | Socioeconomic upload bias toward wealthier cities unless anchored in ISD schools | Strictly zero student accounts (`Seek` offline); aggregate all public inputs to `300m` Grid ID |
| **3. GeoAI & Foundation Models** | `0.6m–10m` Pixel / Crown; Annual–Monthly | Wall-to-wall individual crown detection (`SAM-Geo`, `Meta 1m`, `AlphaEarth`) | Semi-arid domain shift; confuses palms/citrus with shade canopy; blind to soil/law | Mandatory human validation against `3DEP` LiDAR & 14-campus ground truth |
| **4. Environmental IoT & Twins** | Station / Bus Route / Feeder; `1–15 min` | True diurnal `WBGT` heat stress, soil moisture/`EC`, and 4 PM utility peak kW | Sparse point footprint without spatial co-kriging across satellite/LiDAR covariates | Fixed sensors on public campuses only; utility AMI aggregated strictly at feeder/substation level |
| **5. Place-Based TEK & History** | Homestead / *Resaca* / Corridor; Multi-Decadal | Micro-scale caliche/flood memory & culturally cherished RGV native yard trees | Qualitative/non-uniform coverage unless systematically digitized into GIS overlays | Bilingual workshop consent; digitize shared community polygons only (zero household attribution) |
| **6. Collaborative Geodesign** | Parcel-to-City Scenario; Real-Time Workshop | Resolves builder, drainage (`HCDD1`), utility (`MVEC/AEP`), and city (`C.O.`) deadlocks | Empty negotiation if not grounded in accurate empirical layers (CGI 1–5) | Public static scenario exports (`GeoJSON`/`PDF`) documented in `governance_and_compliance.md` |

---

## 3. The Essential Multi-Layer GIS Stack for Understanding Donna & Mercedes (20 Specific Layers Across 5 Domains)

Planting trees across the Lower Rio Grande Valley delta without consulting subsurface edaphic, irrigation/drainage, utility, disturbance, and jurisdictional layers guarantees high sapling mortality, infrastructure damage, and legal preemption. Below is the **definitive 20-layer geospatial stack** required to assess canopy and site trees accurately at `Parcel`, `10m × 10m`, and `1m × 1m` scales in **Donna** and **Mercedes**.

---

### Domain A: Edaphic & Subsurface Regimes (*Why Soil Physics Dictates Canopy Fate*)

#### Layer 1 — Petrocalcic (`Caliche`) Restrictive Horizon Depth (`resdept_r`)
* **Public Source & Grain:** **USDA NRCS Web Soil Survey (`SSURGO` / `gSSURGO` `10m` raster + Soil Data Access SQL API)** (`component` & `corestrictions` tables: `reskind = 'Petrocalcic'`, `resdept_r` in cm), refined locally with municipal borehole/trench logs.
* **Why It Matters in Donna & Mercedes:** Across upland terraces and graded ridges in Hidalgo County (e.g., *Randado*, *McAllen*, and shallow-phase *Raymondville*/*Hidalgo* associations), indurated calcium carbonate (**caliche / `Bkm` horizon**) forms rock-hard pans `35–100 cm` below grade that block root penetration and vertical drainage.
* **Analytical Pitfall It Solves:** Prevents prescribing deep tap-rooted species (*Texas Pecan* [`Carya illinoinensis`] or *Bur Oak* [`Quercus macrocarpa`]) onto unripped shallow caliche lots where trees grow normally for 3 years, hit the petrocalcic plate, and suffer summer windthrow or terminal drought stunting.

#### Layer 2 — Calcareous Soil Reaction (`pH 7.8–8.4`) & Calcium Carbonate Equivalent (`CaCO3 %`)
* **Public Source & Grain:** **USDA NRCS `SSURGO`** (`chorizon` table: `ph1to1h2o_r` and `caco3_r` weighted across `0–100 cm` root zone).
* **Why It Matters in Donna & Mercedes:** Deltaic and eolian-alluvial soils across Donna and Mercedes (*Hidalgo sandy clay loam*, *Raymondville clay loam*, *Mercedes clay*) are strongly alkaline (`pH 7.8–8.4`) with high free `CaCO3` (`5%–25%+`), chemically locking up soluble iron (`Fe`) and zinc (`Zn`).
* **Analytical Pitfall It Solves:** Eliminates the **#1 nursery-import failure mode in South Texas—lime-induced iron chlorosis**—which kills or severely stunts Central/East Texas acid-loving imports (*Shumard Oak*, *Pin Oak*, *Red Maple*, *Sweetgum*), enforcing selection of calciphilic RGV natives (*Texas Ebony*, *Anacua*, *Live Oak*, *Cedar Elm*, *Montezuma Bald Cypress*).

#### Layer 3 — Root-Zone Soil Salinity (`ECe`, dS/m) & Sodium Adsorption Ratio (`SAR`)
* **Public Source & Grain:** **USDA NRCS `SSURGO`** (`chorizon` table: `ec_r` electrical conductivity in `dS/m` and `sar_r`), augmented by **USDA-ARS / UTRGV electromagnetic induction (`EM38`)** salinity surveys where available.
* **Why It Matters in Donna & Mercedes:** Centuries of evaporative concentration in low-relief deltaic basins plus historic brackish irrigation seepage create localized saline-sodic soil pockets (`ECe 4–12+ dS/m`, `SAR > 13`) across southern and eastern tracts of Donna and Mercedes.
* **Analytical Pitfall It Solves:** Prevents planting salt-intolerant riparian trees (*Mexican Sycamore* or *Texas Pecan*, which suffer severe marginal leaf scorch and osmotic drought above `ECe ~ 3–4 dS/m`) in saline depressions, routing salt-tolerant *Texas Ebony*, *Honey Mesquite*, and *Anacua* into high-`ECe` zones instead.

#### Layer 4 — Clay Shrink-Swell (`LEP`), Hydrologic Soil Group (`HSG C/D`) & Compacted Pad Bulk-Density Proxy
* **Public Source & Grain:** **USDA NRCS `SSURGO`** (`lep_r` linear extensibility %, `hydgrp`, `dbthirdbar_r` bulk density) crossed with **`HCAD yr_blt >= 1995` × Cut/Fill Subdivision Grading Polygons**.
* **Why It Matters in Donna & Mercedes:** Heavy vertic clays (*Mercedes clay*, *Harlingen clay*, `HSG D`) swell impervious when wet (causing anaerobic root suffocation) and crack violently when dry (shearing fine feeder roots). Worse, post-1995 tract subdivisions compact imported clay-caliche fill to `>=95%` Standard Proctor (`1.65–1.80 g/cm³`).
* **Analytical Pitfall It Solves:** Stops modelers from applying idealized `1.25 g/cm³` park growth curves to modern subdivisions—triggering mandatory `8×8 ft × 18 in` mechanical decompaction/compost incorporation in `Design` scenarios and realistic `1.48–1.68 g/cm³` establishment curves in `itree_engine.js`.

---

### Domain B: Hydrology, Resacas & Irrigation Infrastructure (*The Engineered Delta*)

#### Layer 5 — Irrigation District Canals, Laterals & Piped Easements (`HCID #1` Donna & `HCID #9` Mercedes)
* **Public Source & Grain:** **Texas Water Development Board (`TWDB`) Irrigation District Boundaries & Canal Centerlines**, **TCEQ Water Rights GIS**, and **`HCID #1` (Donna Irrigation District) / `HCID #9` (Mercedes Irrigation District) Engineering Plats** (`1m` NAIP/LiDAR-verified channel & standpipe alignments).
* **Why It Matters in Donna & Mercedes:** Since 1902–1908, gravity canals pumped from the Rio Grande have formed the artificial river system of Donna (`HCID #1`) and Mercedes (`HCID #9`). Seepage from unlined earthen laterals historically sustained lush `25%–37%` linear ribbons of pecan, ash, sycamore, and ebony.
* **Analytical Pitfall It Solves:** Solves **two critical operational pitfalls**: (1) **Canal Lining/Piping Canopy Shock**—identifying legacy tree corridors whose hidden groundwater subsidy disappears when districts line or pipe open canals under federal water-conservation grants (requiring supplemental irrigation transition plans), and (2) **Easement Encroachment**—preventing volunteer plantings inside `30–60 ft` district maintenance/dragline rights-of-way where crews legally bulldoze obstructing trees.

#### Layer 6 — Regional Flood Drains, Roadside Swales & Detention Basins (`HCDD1` & Municipal Stormwater)
* **Public Source & Grain:** **Hidalgo County Drainage District No. 1 (`HCDD1`) Master Drainage GIS Network**, **TxGIO / USGS NHDPlus HR**, and **Subdivision Plat Detention Basin Polygons** extracted via `1m` LiDAR topographic depression (`sink`) detection (`depth >= 0.6m`).
* **Why It Matters in Donna & Mercedes:** In flat Hidalgo County (`<0.05%` regional slope), virtually every post-1995 subdivision in Donna and Mercedes dedicates `5%–10%` of its land area to bare, sun-baked turf/caliche stormwater detention basins managed by the city, HOA, or `HCDD1`.
* **Analytical Pitfall It Solves:** Unlocks the single largest **zero-land-acquisition public planting bank** in both cities—retrofitting detention basin rims and upper benches with flood-tolerant *Montezuma Bald Cypress* and *Cedar Elm*—while keeping main low-flow channel inverts clear so hydraulic Manning's $n$ roughness does not violate `HCDD1` flood-conveyance rules.

#### Layer 7 — Paleo-*Resaca*, Oxbow & Natural Levee Geomorphology (`1m` LiDAR `REM`)
* **Public Source & Grain:** Derived **Relative Elevation Model (`REM` / Height Above Nearest Drainage)** computed from **USGS 3DEP `1m` Bare-Earth `DTM`** + georeferenced **1930s USDA Tobin Aerial Mosaics / 1950s USGS Topographic Quadrangles** (`TxGIO` Historical Imagery Archive).
* **Why It Matters in Donna & Mercedes:** Sinuous ancestral Rio Grande distributaries (*resacas* and *esteros*, such as the *Llano Grande* / *Campacuas* chain) left subtle `0.5m–1.8m` well-drained silty-loam natural levees flanking clay-filled oxbow channels—explaining why the *Llano Grande Resaca Corridor* averages `24.04%` canopy today.
* **Analytical Pitfall It Solves:** Explains micro-topographic tree vigor anomalies across seemingly "flat" neighborhoods and guides ecological corridor restoration linking schoolyards to regional birding/greenway trails without fighting natural deltaic geomorphology.

#### Layer 8 — FEMA Flood Hazard Zones (`NFHL`) & Base Level Engineering (`BLE`) Sheet-Flow Depths
* **Public Source & Grain:** **FEMA National Flood Hazard Layer (`NFHL` Effective Polygons: `Zone AE`, `AH`, `AO`, `Shaded X`)** and **TWDB / FEMA Region 6 `1m–3m` Base Level Engineering (`BLE`) Pluvial 10-Yr & 100-Yr Inundation Grids**.
* **Why It Matters in Donna & Mercedes:** Unlike riverine canyon floods elsewhere in Texas, Mid-Valley floods (e.g., **June 2018 Great RGV Flood** and **July 2020 Hurricane Hanna**, dropping `12–16 inches` in 36 hours) produce multi-day stagnant sheet ponding across poorly drained `AH`/`AO` residential blocks.
* **Analytical Pitfall It Solves:** Prevents **anoxic root-rot mortality** caused by planting upland xeric trees (*Honey Mesquite* or *Anacua* in deep poorly drained sumps) inside `48-hour+` ponding zones, matching inundation depth directly to root-aeration tolerance (*Taxodium mucronatum* > *Ulmus crassifolia*).

#### Layer 9 — Shallow Perched Water-Table Depth & Brackish Groundwater (`TDS`) Plumes
* **Public Source & Grain:** **Texas Water Development Board (`TWDB`) Groundwater Database (`GWDB`) & Brackish Resources Aquifer Characterization System (`BRACS`)** shallow Gulf Coast Aquifer / Rio Grande Alluvium observation wells (`depth_to_water`, `TDS mg/L`, `chloride`).
* **Why It Matters in Donna & Mercedes:** Across portions of southeastern Hidalgo County, perched saline groundwater sits just `1.5m–4.0m` (`5–13 ft`) beneath the surface (`TDS 2,500–8,000+ mg/L`).
* **Analytical Pitfall It Solves:** Solves the baffling **"Year-6 Delayed Dieback" mystery**, where newly planted `Pecan` or `Sycamore` trees thrive in shallow rain-flushed topsoil (`0–1m`) for five years and abruptly dieback at Year 6 when sinker roots tap the rising brackish capillary fringe.

---

### Domain C: Built Form & Infrastructure Conflicts (*"Right Tree, Right Place" at `1m` Precision*)

#### Layer 10 — Overhead Electric Distribution Lines & Utility Territory Split (`AEP Texas` vs. `MVEC`)
* **Public Source & Grain:** **Public Utility Commission of Texas (`PUCT`) Retail Electric Service Area Boundaries**, **HIFLD Transmission Lines**, and **`1m` USGS 3DEP LiDAR Wire-Return Classification (`ASPRS Class 14`, `HAG 6m–14m`)** cross-checked via **Mapillary** street-level vision.
* **Why It Matters in Donna & Mercedes:** Donna and Mercedes straddle a dual electric-utility geography: **AEP Texas** serves core municipal blocks while **Magic Valley Electric Cooperative (`MVEC`)** serves large surrounding residential subdivisions, *colonias*, and campus corridors. Overhead primary lines typically run `25–35 ft` above front street-yards or rear alleys.
* **Analytical Pitfall It Solves:** Prevents **two expensive failures**: (1) siting `50-ft` *Live Oaks* directly beneath `28-ft` primary conductors—resulting in ugly utility V-topping, storm power outages, and line-clearance budgets wasted—and (2) routing a homeowner an `AEP Texas` tree rebate voucher when their parcel actually sits inside `MVEC` cooperative territory!

#### Layer 11 — Underground Water, Sewer, Gas & Municipal Root-Setback Buffers (`12-ft` Mercedes Rule)
* **Public Source & Grain:** **City of Donna & City of Mercedes Public Works Water/Wastewater GIS**, **North Alamo Water Supply Corp (`NAWSC`) / PUCT Water `CCN` Service Maps**, **Railroad Commission of Texas (`RRC`) Pipeline Viewer**, and **Geometric `12-ft` Roadway/Public-Works Buffer (`Mercedes Ord. No. 99-24`)**.
* **Why It Matters in Donna & Mercedes:** Narrow `50 ft × 100 ft` modern residential lots pack PVC domestic water meters, sanitary sewer cleanouts, gas service laterals, fiber-optic trenches, and Mercedes's codified **12-foot public-works root-damage setback** into tight front yards.
* **Analytical Pitfall It Solves:** Corrects **naive remote-sensing "plantable turf" overestimates**—showing why up to `45%–60%` of apparent green front-yard lawn on an aerial photo cannot legally or safely host a large-caliper tree, plus flagging mandatory **Texas811 (`Call 811 Before You Dig`)** verification zones on every family tree voucher.

#### Layer 12 — 3D Building Footprints, Roof Albedo & West/South-Southwest Wall Solar Envelopes
* **Public Source & Grain:** **Overture Maps Foundation / Microsoft Global ML Building Footprints** fused with **USGS 3DEP `1m` LiDAR Building Height (`HAG`)** and **`0.6m` NAIP broadband roof reflectance**.
* **Why It Matters in Donna & Mercedes:** In Hidalgo County (`26.2° N` latitude), June–September afternoon solar altitude drops straight onto **West (`240°–300°`) and South-Southwest (`195°–240°`) vertical walls** between `14:30` and `19:00 CDT`—precisely when families return from school/work and residential AC compressors hit peak load, especially in older *colonia* and `1970–1994` homes with dark shingle roofs and minimal wall insulation.
* **Analytical Pitfall It Solves:** Prevents **thermally wasted tree siting** (e.g., planting a shade tree `20 ft` north of a house where shadows fall away from the building all summer, delivering `~0 kWh` direct structural cooling) by isolating the exact `3m–12m` west-wall target arc on every residential parcel.

#### Layer 13 — Sidewalk Completeness Network, Unpaved Bar-Ditch Shoulders & 14-Campus `SRTS` Walksheds
* **Public Source & Grain:** **TxDOT Roadway Inventory**, **OpenStreetMap Pedestrian Graph**, and **`1m` NAIP/LiDAR Sidewalk & Curb Extraction** within `500m` and `800m` network walksheds of all **8 Donna ISD** and **6 Mercedes ISD** participating campuses.
* **Why It Matters in Donna & Mercedes:** Across older central blocks and Precinct 1 *colonias* bordering schools (*J.W. Caceres*, *M. Rivas*, *A.P. Solis*, *Sgt. Chacon*, *Sgt. Harrell*), formal concrete sidewalks are discontinuous; elementary students walk along exposed asphalt edges or grassy drainage bar-ditches with zero overhead canopy.
* **Analytical Pitfall It Solves:** Stops tree programs from planting median boulevards where nobody walks while leaving high-volume pediatric foot corridors exposed to `50°C+` (`122°F+`) afternoon radiant surfaces—simultaneously generating shovel-ready spatial evidence for **TxDOT Safe Routes to School (`SRTS`) & Transportation Alternatives (`TA`)** capital grants.

#### Layer 14 — Highway Freight Traffic (`AADT`), Diesel Truck Corridors & `PM2.5` Dispersion Buffers
* **Public Source & Grain:** **TxDOT Statewide Traffic Analysis and Reporting System (`StARS` `AADT` & Commercial Truck %)** along **`I-2 / US-83`**, **`Bus. 83`**, **`FM 493`**, **`FM 491`**, and **`FM 1015` (Progreso International Bridge freight artery)** + **U.S. EPA `EJScreen` Diesel Particulate Matter (`PM2.5`) & Traffic Proximity Indicators**.
* **Why It Matters in Donna & Mercedes:** International produce/freight trucks traversing the Donna-Rio Bravo International Bridge (`FM 493` corridor) and Progreso International Bridge (`FM 1015` / `Expressway 83` corridor through Mercedes) emit concentrated diesel `PM2.5`, black carbon, and `NOx` adjacent to schools and neighborhoods.
* **Analytical Pitfall It Solves:** Guides **aerodynamically sound vegetative bio-barrier design**—siting dense, rough/pubescent-leaved native evergreens (*Ehretia anacua* sandpaper foliage and *Ebenopsis ebano*) as multi-tiered particulate capture screens along open highway-adjacent school perimeters while avoiding closed high-aspect-ratio "tunnel" canopies over narrow congested streets that could trap tailpipe exhaust at breathing height.

---

### Domain D: Thermal, Radiative & Disturbance Chronosequence (*Space-Time Physics*)

#### Layer 15 — Diurnal Land Surface Temperature (`LST`) & Evaporative Stress Index (`ESI`)
* **Public Source & Grain:** **USGS Landsat 8/9 Collection 2 Level-2 Surface Temperature (`30m` grid from `100m` TIRS `B10`)** paired with **NASA ISS `ECOSTRESS` (`70m` `L2_LSTE` & `L4_ESI`)** multi-hour diurnal acquisitions (`NASA AppEEARS`).
* **Why It Matters in Donna & Mercedes:** Polar-orbiting Landsat satellites cross Hidalgo County at **~`10:35 AM` local solar time**, hours before bare caliche pads and dark asphalt peak (`15:30–17:00`) and completely missing **nocturnal heat retention (`22:00–05:00`)** that prevents unshaded low-income homes from cooling down overnight. NASA `ECOSTRESS`'s precessing ISS orbit captures afternoon peak `LST`, nighttime thermal inertia, and canopy **Evaporative Stress Index (`ESI`)** (detecting drought-stressed trees closing their stomata *weeks* before leaves brown!).
* **Analytical Pitfall It Solves:** Eliminates morning-overpass thermal underestimation and provides early-warning canopy drought stress flags across all `621` Donna & Mercedes grid cells.

#### Layer 16 — `1m` Hemispherical Sky View Factor (`SVF`), Solar Insolation & Pediatric $T_{\text{mrt}}$
* **Public Source & Grain:** Computed locally via **`UMEP / SOLWEIG` (Urban Multi-scale Environmental Predictor)** from **USGS 3DEP `1m` `DSM` + `CHM`** and local **NOAA / UTRGV Mesonet** global/diffuse radiation forcing.
* **Why It Matters in Donna & Mercedes:** Satellite `LST` measures *roof and pavement skin temperature* viewed from space, whereas human pediatric heat exhaustion is governed by **Mean Radiant Temperature ($T_{\text{mrt}}$)**—the integrated 3D sphere of direct solar beam, diffuse sky radiation ($\text{SVF}$), hot asphalt upwelling longwave radiation, and shaded tree-crown attenuation experienced by a `1.1m`-tall child's body.
* **Analytical Pitfall It Solves:** Bridges the physical gap between remote-sensing skin temperature (`LST`) and physiological human heat stress (`WBGT` / `UTCI`), proving why a single broad-crowned *Live Oak* (`SVF < 0.15` beneath crown) drops pedestrian $T_{\text{mrt}}$ by `15°C+` even when ambient neighborhood air temperature changes by only `1.5°C`.

#### Layer 17 — Multi-Date Disturbance Chronosequence (`Hurricane Hanna 2020` + `Winter Storm Uri Feb 2021`)
* **Public Source & Grain:** Bi-annual **USDA NAIP `0.6m` 4-band orthoimagery (`2018`, `2020`, `2022`, `2024`)** via `TxGIO` / `USGS EarthExplorer` + monthly **Sentinel-2 `10m` `NDVI` anomaly break-point detection (`BFAST` / `LandTrendr`)**.
* **Why It Matters in Donna & Mercedes:** Between July 2020 and February 2021, Donna and Mercedes suffered a back-to-back compound climate shock: **Hurricane Hanna (July 25–26, 2020)** saturated clay soils and toppled shallow-rooted exotics (*Ficus*, *Ash*, *Eucalyptus*), followed seven months later by **Winter Storm Uri (Feb 14–19, 2021)**, which plunged Mid-Valley temperatures to `17°F–21°F (-8°C to -6°C)` with freezing rain, killing tens of thousands of non-native *Washingtonia robusta* palms, *Royal Poincianas* (*Delonix regia*), *Moringas*, and commercial/backyard citrus while native *Live Oaks*, *Cedar Elms*, *Anacuas*, and *Texas Ebonies* (resprouting rapidly after foliar burn) survived!
* **Analytical Pitfall It Solves:** Prevents misclassifying freeze-devastated 1990s–2000s neighborhoods as "historically unplanted" and provides **irrefutable empirical visual proof** for Donna & Mercedes City Councils on why municipal tree codes must ban freeze-vulnerable ornamental palms/exotics from satisfying residential shade mandates.

---

### Domain E: Public Health, Environmental Equity & Jurisdictional Governance (*Turning Pixels into Policy*)

#### Layer 18 — Neighborhood Chronic Health & Heat-Sensitivity Burden (`CDC PLACES`)
* **Public Source & Grain:** **CDC `PLACES` Local Data for Better Health (Census Tract & ZCTA small-area estimations)** + **Texas DSHS Health Service Region 11 Heat-Related Illness (`HRI`) hospitalization context**.
* **Why It Matters in Donna & Mercedes:** Donna and Mercedes Census tracts carry disproportionately high burdens of **pediatric and adult asthma, type-2 diabetes, hypertension/cardiovascular disease, physical inactivity, and lack of health insurance**—conditions where extreme heat (`>38°C`), diesel `PM2.5`, and unshaded walkable streets directly trigger acute emergency-room visits and suppress outdoor childhood play.
* **Analytical Pitfall It Solves:** Moves urban forestry out of the "beautification/parks" budget silo and unlocks **public health, Medicaid social-determinants, EPA Environmental Justice, and philanthropic health-foundation funding** by quantifying exact health-vulnerability exposure per planted tree.

#### Layer 19 — Social Vulnerability (`CDC SVI`), Disadvantaged Tracts (`CEJST`) & Official *Colonia* Status
* **Public Source & Grain:** **CDC/ATSDR Social Vulnerability Index (`SVI`)**, **Federal Climate and Economic Justice Screening Tool (`CEJST` archive)**, and **Texas Office of the Attorney General (`OAG`) / Texas Water Development Board (`TWDB`) `EDAP` & Secretary of State *Colonia* Geographic Database** (`Green / Yellow / Red` plat & infrastructure classifications).
* **Why It Matters in Donna & Mercedes:** Hidalgo County contains more *colonias* than any county in the United States. Crucially, our empirical `300m` analysis revealed the **Pre-1989 *Colonia* Soil Paradox**: older ungraded *colonias* (*Midway `19%–23%`*, *Heidelberg `15.7%`*) often hold more volunteer native canopy than scraped 1990s city subdivisions, whereas newer post-1989 `MSR` rural subdivisions have `<4%` canopy alongside acute poverty and drainage deficits.
* **Analytical Pitfall It Solves:** Defeats the **Modifiable Areal Unit Problem (`MAUP`)**—where coarse `Census Tract` averages blend rural citrus estates with high-need *colonias*—and ensures grant eligibility compliance (`TWDB EDAP`, `HUD CDBG-Colonias`, `USFS Urban & Community Forestry Justice40` benchmarks).

#### Layer 20 — Municipal Corporate Limits, Zoning Exemptions, ETJ Rings & `SB 2038` Opt-Out Tracking
* **Public Source & Grain:** **City of Donna Zoning Map (`R-1`–`B-2`)**, **City of Mercedes Zoning & `Ord. No. 99-24` Map (`District A` vs. Commercial)**, **TxGIO Municipal & Extraterritorial Jurisdiction (`ETJ`) Boundaries**, **City Secretary Recorded `SB 2038` (`Tex. Loc. Gov't Code Ch. 42 Subch. D`) ETJ Release Petitions**, and **PUCT Retail Water/Sewer `CCN` + `MUD`/`PID` District Boundaries**.
* **Why It Matters in Donna & Mercedes:** Under Texas law, which policy tool works on a given parcel changes completely across invisible statutory lines: inside city limits, Donna and Mercedes can amend `R-1` and `District A` codes tomorrow (`§ 212.905`-compliant front-yard mandates); outside city limits, `HB 347 (2019)` blocks forced annexation and `SB 2038 (2023)` lets ETJ developers exit city platting rules in 45 days—leaving **utility tap / `CCN` development agreements (`§ 212.172`)**, **Hidalgo County Precinct 1 / `HCDD1` drainage basin partnerships**, and **direct family school-hub vouchers** as the only viable levers.
* **Analytical Pitfall It Solves:** Prevents policy teams from recommending legally unenforceable city ordinances in unincorporated or `SB 2038`-released fringe subdivisions, matching **every single parcel in the Mid-Valley to its exact legally valid implementation mechanism**.

---

### 3.1 Master Reference Summary of the 20-Layer Donna & Mercedes GIS Stack

| # | Domain | Layer Name | Native Grain | Primary Public Source | Core Pitfall Solved |
| :-: | :--- | :--- | :--- | :--- | :--- |
| **1** | **Edaphic** | Petrocalcic (`Caliche`) Depth (`resdept_r`) | `10m` / Poly | USDA NRCS `SSURGO` | Tap-root stunting & windthrow over shallow cemented caliche pans |
| **2** | **Edaphic** | Soil `pH (7.8–8.4)` & `CaCO3 %` | `10m` / Poly | USDA NRCS `SSURGO` | Fatal lime-induced iron chlorosis on non-adapted acid-soil oak/maple imports |
| **3** | **Edaphic** | Soil Salinity (`ECe`) & `SAR` | `10m` / Poly | USDA NRCS `SSURGO` / ARS | Osmotic root burn of salt-sensitive species (*Pecan*, *Sycamore*) in saline basins |
| **4** | **Edaphic** | Shrink-Swell (`LEP`), `HSG` & Proctor Pad Proxy | `Parcel` / `10m` | `SSURGO` × `HCAD yr_blt` | Over-optimistic growth curves on unripped `>=95%` Proctor compacted clay pads |
| **5** | **Hydrology** | `HCID #1` (Donna) & `HCID #9` (Mercedes) Canals | Vector Line/Poly | TWDB / Irrigation Districts | Canal-piping drought shock to legacy trees & illegal planting in dragline ROWs |
| **6** | **Hydrology** | `HCDD1` Drains & Subdivision Detention Basins | Vector + `1m` Sink | `HCDD1` / `3DEP` LiDAR | Unlocks public stormwater basins for *Cypress*/*Cedar Elm* without blocking flow |
| **7** | **Hydrology** | Paleo-*Resaca* & Natural Levee `REM` | `1m` Raster | USGS `3DEP` DTM + 1930s Air | Explains `2×–3×` tree survival along ancestral silty levees vs. clay backswamps |
| **8** | **Hydrology** | FEMA `NFHL` (`AE/AH/AO`) & `BLE` Ponding | Poly + `3m` Grid | FEMA MSC / TWDB `BLE` | Root asphyxiation of upland xeric species in `48-hr+` sheet-flood depressions |
| **9** | **Hydrology** | Shallow Water Table & Brackish `TDS` Plumes | Point / Kriged | TWDB `GWDB` / `BRACS` | Delayed Year-6 crown dieback when deep roots hit perched saline groundwater |
| **10** | **Built Form** | Overhead Power Lines & `AEP` vs. `MVEC` Split | `1m` Wire + Poly | PUCT / `3DEP` Class 14 / Mapillary | Utility V-topping under `28-ft` wires & misrouted utility-territory tree rebates |
| **11** | **Built Form** | Underground Utilities & `12-ft` Curb Setbacks | Vector Buffer | Cities / `NAWSC` / `Ord. 99-24` | Overestimating plantable front-yard grass where buried lines/setbacks prohibit trees |
| **12** | **Built Form** | 3D Buildings, Roof Albedo & West-Wall Azimuth | `1m` / Footprint | Overture + `3DEP` + `NAIP` | Planting on north walls (`~0 kWh` saved) instead of `240°–300°` 4 PM AC load arcs |
| **13** | **Built Form** | Sidewalk Gaps & 14-Campus `SRTS` Walksheds | `10m` Network | TxDOT / OSM / `1m` NAIP | Planting empty medians while children walk unshaded `50°C+` bar-ditch shoulders |
| **14** | **Built Form** | `I-2 / FM 493 / FM 1015` Freight `AADT` & `PM2.5` | Corridor Buffer | TxDOT `StARS` / EPA `EJScreen` | Targets waxy/rough-leaved native `PM2.5` bio-buffers along diesel school edges |
| **15** | **Thermal** | Diurnal `LST` & Evaporative Stress (`ESI`) | `30m`–`70m` | `Landsat 8/9` + NASA `ECOSTRESS` | Fixes `10:30 AM` satellite bias by capturing 4 PM peak heat, night heat & early drought |
| **16** | **Thermal** | `1m` Sky View Factor (`SVF`) & Pediatric $T_{\text{mrt}}$ | `1m` Raster | `UMEP/SOLWEIG` (`3DEP` DSM) | Translates roof skin temperature (`LST`) into actual `1.1m` child radiative heat load |
| **17** | **Disturbance**| `2018–2024` Freeze (`Uri`) & Storm (`Hanna`) | `0.6m` / `10m` | USDA `NAIP` + `Sentinel-2` | Isolates 2021 ornamental palm/exotic freeze dieback vs. resilient native survival |
| **18** | **Equity/Gov** | Chronic Health & Asthma Burden (`CDC PLACES`) | Census Tract | CDC `PLACES` / TX DSHS | Quantifies clinical heat/asthma vulnerability to unlock health & EJ capital grants |
| **19** | **Equity/Gov** | `CDC SVI`, `CEJST` & Official *Colonia* Status | Tract + *Colonia* | CDC / TWDB `EDAP` / TX SOS | Eliminates tract-averaging (`MAUP`) and isolates *colonia* soil vs. drainage needs |
| **20** | **Equity/Gov** | Zoning (`R-1`/`Dist A`), ETJ & `SB 2038` Releases| Legal Polygon | Donna/Mercedes / PUCT `CCN` | Matches each parcel to enforceable city `C.O.` rules vs. ETJ utility/voucher tools |

---

## 4. Portable Zero-PII Synthesis Pipeline for TTFS Handoff (`dashboard.texastrees.org`)

To satisfy the **TTFS Handoff Mandate** (zero recurring cloud database fees, zero proprietary GIS server lock-in, and 100% COPPA/FERPA privacy safety), all six Collective Geospatial Intelligences and 20 spatial layers compile offline via reproducible open-source Python (`GeoPandas`, `Rasterio`, `PDAL`, `PySAL`, `Tippecanoe`) into a **static 4-artifact client bundle**:

1. **`donna_mercedes_multiscale_canopy.pmtiles` (`Vector Tile Pyramid, Z10–Z20`):** Hosts `300m` diagnostic grids (`Z10–Z13`), `10m` Safe-Routes-to-School thermal corridors (`Z14–Z16`), anonymized `Parcel_UUID` front/west/rear yard envelopes (`Z16–Z20`), and `1m` delineated broadleaf vs. palm tree crowns (`Z16–Z20`)—streamed directly via HTTP byte-range requests in `MapLibre GL JS`.
2. **`donna_mercedes_chm_tmrt_1m.tif` (`Cloud-Optimized GeoTIFF`):** Stores `1m × 1m` USGS 3DEP LiDAR Canopy Height (`HAG`) and `SOLWEIG` afternoon Mean Radiant Temperature ($T_{\text{mrt}}$) for instant pixel inspection and Pre-2021 vs. Post-2021 visual swipe comparisons.
3. **`donna_mercedes_lot_geodesign_summary.parquet` / `.json` (`Zero-PII Static Lookup Index`):** Pre-computed species suitability, soil ripping requirement, overhead wire flag, and 10-/20-/30-year **USDA i-Tree Eco v6.0** (`itree_engine.js`) shade/kWh/stormwater payoffs keyed strictly by `300m Grid ID` and `Cross-Street Intersection`—powering offline-capable Saturday sapling pickups, P&Z ordinance scenario sliders, and `8.5" × 11"` printable municipal policy briefs.
4. **Governance & Audit Trail (`governance_and_compliance.md` & `QA_Checklist.md`):** Automated `validator_gate.py` pre-build verification confirming zero owner strings, zero street house numbers, zero student PII, and deterministic alignment with the 14 Donna & Mercedes ISD campus baselines.
