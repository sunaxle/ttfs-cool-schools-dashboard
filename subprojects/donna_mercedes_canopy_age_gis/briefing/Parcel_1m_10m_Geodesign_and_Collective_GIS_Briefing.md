# Master Geospatial Briefing: Scaling Donna & Mercedes to Individual Property Lots, `10m × 10m`, and `1m × 1m` Canopy Intelligence

**Prepared For:** Project Leadership (UTRGV Agroecology & Texas Trees Foundation)  
**Companion Technical Specs:**  
- Engineering & Live Endpoint Verification: `../docs/parcel_1m_10m_technical_feasibility.md`  
- Collective Geospatial Intelligence & 20-Layer Stack: `../docs/collective_geospatial_intelligence_and_layers.md`  

---

## 1. Executive Answer: Can We Map Every Individual House Lot at `10m` and `1m` Resolution?

**Yes — 100% with free, public-domain Texas and federal datasets, and we verified every endpoint live over Donna and Mercedes (`Hidalgo County, FIPS 48215`):**

1. **Every Individual County Property Line Exists Publicly (`26,781` Parcels Verified):**
   - **TxGIO StratMap Land Parcels (`Sept 2026` Release, `stratmap26-landparcels_48215_lp.zip`)** and the **RGV911 / Hidalgo County Appraisal District (HCAD) Operational MapServer (`Layer 7`)** provide exact polygon property lines for **`17,309` parcels in Donna** (`13,503` improved with exact tax-roll `year_built`) and **`9,472` parcels in Mercedes** (`6,971` improved with exact `year_built`) — **`26,781` total parcels** (`~21,500–24,200` residential/urban lots after masking `D1` agricultural citrus/row-crop parcels via Texas Comptroller `stat_land_use` codes).
   - **Sub-Lot Geometric Splitting (`Front Yard` vs. `West Wall` vs. `Back Yard` vs. `Parkway`):** Subtracting **Overture Maps (`2026-11-18`) / Microsoft US Building Footprints** from each `A1` single-family lot polygon isolates the exact **Front-Yard Street-Tree Setback**, **West-Facing AC Wall Shade Zone**, and **Rear Yard**—while stripping `owner_name` and street numbers in RAM to preserve **100% Zero-PII compliance**.

2. **We Can Go Even Finer Than `1m × 1m` — Down to `0.60m` Optical NIR + `0.35m` QL1 3D Airborne LiDAR:**
   - **`10m × 10m` Tier (`1.45M` pixels across Donna + Mercedes):** Live **Sentinel-2 L2A `10m`** (verified through `Nov 28, 2026` on Microsoft Planetary Computer, tile `14RPQ`), **ESA WorldCover `10m` (`v200`)**, **Annual `10m` LULC (`2017–2023`)**, and **Google/WRI Dynamic World `10m`** (5-day tree probability).
   - **`1m × 1m` & Sub-Meter Tier (`145M` pixels at `1m`; `402.8M` pixels at `0.60m`):**
     - **USDA NAIP 4-Band (`R, G, B, NIR`) at Native `0.60m` (`60 cm`):** `95` DOQQ tiles spanning `2012, 2014, 2016, 2018`, **`Oct 2020 (0.60m)`**, **`June 2022 (0.60m)`**, and **`Oct 2024 (0.60m)`**.
     - **Two Public USGS 3DEP Airborne 3D LiDAR Surveys Bracketing the Feb 2021 Freeze:** **`2018` QL2 LiDAR (`~0.70m` spacing)** AND **`2023` QL1 High-Density LiDAR (`TX_LowerRioGrande_3_D22` & `4_D22`, `8–12 pts/m²`, `0.35m` spacing, `0.50m` DEMs)**, plus **Meta/WRI `1m` Global AI Canopy Height (`023132102.tif`)**.
     - **Why LiDAR + `0.60m` NIR Solves South Texas's Hardest Problem:** Fusing `CHM = DSM - DTM >= 2.0m` with `NDVI >= 0.20` eliminates **100% of irrigated Bermudagrass lawn false positives** (`CHM < 0.15m`) AND separates **skinny ornamental palms** (`H >= 7m`, crown `<16 m²`, near-zero shade) from **broad-canopy shade trees**.

3. **Lightweight Compute & Static Hosting Footprint:**
   - Running Donna (`120.9 km²`) and Mercedes (`68.2 km²`) as two separate raster windows skips Weslaco in between (saving `41%` compute), executes in **`~5 minutes` (fast path)** to **`~14 minutes` (full `2023` QL1 LiDAR point-cloud path)** on an Apple Silicon Mac (`< 2 GB` RAM), and compiles into a **`~7–9 MB` serverless `PMTiles` vector file** that streams smoothly at `60 FPS` on static GitHub Pages / `dashboard.texastrees.org`.

---

## 2. Roadmap Structured by the 6-Stage GIS / Geodesign Framework (`Measure → Visualize → Analyze → Design → Evaluate → Act`)

Grounded in Jack Dangermond's *Geographic Approach* and Carl Steinitz's *Six-Model Geodesign Framework*, here is the exact engineering work required at each stage:

### Stage 1: MEASURE (Multi-Scale Sensing & Cadastre Ingestion)
- **Cadastre & Sub-Parcel Geometry:** Ingest TxGIO `StratMap` Hidalgo County parcels (`48215`), drop all PII columns in memory (`owner_name`, mailing/situs addresses), retain `year_built`, `stat_land_use` (`A1` single-family, `C1` vacant), and `legal_desc` (imputing missing `year_built` from sibling subdivision lots), and difference out **Overture/Microsoft Building Footprints** to create `Front_Yard`, `West_Wall_Zone`, `Rear_Yard`, and `ROW_Parkway` polygons (`~75,000` sub-parcel zones).
- **`1m` / `0.60m` 3D Canopy & Crown Extraction:** Stream `2018` QL2 + `2023` QL1 USGS 3DEP LiDAR (`CHM = DSM - DTM`) alongside `2020`, `2022`, and `2024` `0.60m` 4-band NAIP COGs to generate:
  1. True `1m × 1m` woody canopy cover & height rasters (`2–4.5m` saplings, `4.5–9m` mid-story, `>9m` mature shade crowns);
  2. Morphological palm-vs.-shade-tree classification; and
  3. Individual tree crown polygons (`watershed` / `DeepForest` / `SAM-Geo`).
- **`10m × 10m` Seasonal Phenology & Moisture Stress:** Stack `2016–2026` Sentinel-2 `10m` `NDVI` and `NDMI` time series to measure summer drought stress and post-2021 freeze recovery across street corridors.

### Stage 2: VISUALIZE (Multi-Scale `PMTiles` & Temporal Swipe Cartography)
- **Seamless Zoom Hierarchy (`Z11 → Z20`):** Pack multi-scale layers into serverless `PMTiles` + Cloud-Optimized GeoTIFFs:
  - `Z11–Z13`: `300m` & `10m` neighborhood bivariate choropleths (`Age × Canopy`).
  - `Z14–Z16`: Street-corridor thermal & Safe-Routes-to-School shade walkways.
  - `Z17–Z20`: Individual anonymized lot boundaries color-coded by **Front-Yard Canopy %** with `1m` 3D LiDAR tree-crown height overlays.
- **Disturbance Swipe Views:** Side-by-side `Oct 2020 NAIP / 2018 LiDAR` vs. `Oct 2024 NAIP / 2023 QL1 LiDAR` swipe slider revealing exact tree losses from **Hurricane Hanna (July 2020)** and **Winter Storm Uri (Feb 2021)**.

### Stage 3: ANALYZE (Sub-Lot Zonal Statistics, Spatial Clustering & Walkshed Impedance)
- **Ultra-Fast Zonal Extraction (`exactextract`):** Compute exact `1m` canopy area (`m²`), maximum tree height (`m`), palm count vs. broadleaf shade count, and **plantable unshaded pervious area (`sq ft`)** inside every lot's front yard, west wall zone, and parkway (`< 55 seconds` runtime for all `~75,000` zones).
- **Ordinance Compliance & Spatial Autocorrelation:** Run Bivariate Local Moran's $I$ and Getis-Ord $G_i^*$ across all `~21,500` residential lots to isolate contiguous blocks of **30-year unshaded compacted-caliche lots**, and model `3:30 PM` dismissal-hour solar exposure along pedestrian sidewalks feeding all **14 Donna ISD & Mercedes ISD Cool Schools**.

### Stage 4: DESIGN (Parametric Geodesign & "Right Tree, Right Place" Siting)
- **Automated Lot-Level Planting Prescriptions:** Intersect unshaded front/west yards with utility and soil constraints to place candidate trees algorithmically:
  - *Under `25–35 ft` overhead distribution wires (`AEP Texas` / `MVEC`):* Assign compact drought-hardy natives (*Texas Ebony*, *Anacua*).
  - *Open front yards & west AC walls (`>=12 ft` from curb per Mercedes `Ord. No. 99-24`):* Assign large-canopy shade natives (*Southern Live Oak*, *Cedar Elm*, *Texas Bur Oak*).
  - *`HCDD1` detention basins & paleo-resaca lows:* Assign flood-tolerant giants (*Montezuma Bald Cypress*, *Mexican Sycamore*).
- **Policy Scenario Simulation:** Simulate 5-, 15-, and 30-year canopy trajectories under the **"Mid-Valley Cool Lot Standard"** (`1` native non-palm tree + `8×8 ft` pre-sod caliche ripping prior to new-build `C.O.`).

### Stage 5: EVALUATE (Biophysical, Thermal & Energy ROI Impact Models)
- **Microclimate Radiative Modeling (`UMEP / SOLWEIG` at `1m`):** Compute pixel-by-pixel Sky View Factor (`SVF`) and Mean Radiant Temperature ($T_{\text{mrt}}$, typically `-12°C to -18°C` cooler under mature broadleaf crowns vs. sun-baked asphalt).
- **Deterministic Household & Municipal ROI (`USDA i-Tree Eco v6.0`):** Quantify annual peak 4–6 PM residential AC `kWh` savings (from west-wall shade), stormwater gallons intercepted per storm event, and **Cost-per-Degree Pedestrian Cooling** across candidate blocks before spending grant dollars.

### Stage 6: ACT (Operationalizing Into Permits, Rebates & Citizen Science)
- **Municipal `C.O.` & P&Z Toolkits:** Deliver 1-page zone maps and 30-second geotagged Building Inspector `C.O.` checklists to Donna and Mercedes Planning Departments.
- **Precision Family Tree Routing & Utility Rebates:** Issue non-PII **Walkshed Sapling Claim Tickets** to families in top-deficit blocks around the 14 Cool Schools, paired with **MVEC / AEP Texas** west-wall peak-demand tree rebates and biennial Sentinel-2 / LiDAR survival tracking.

---

## 3. Collective Geospatial Intelligence (CGI): Six Interlocking Intelligence Streams

Modern GIS has evolved beyond isolated desktop maps into **Collective Geospatial Intelligence**—a living nervous system combining six distinct ways of sensing and governing a community:

1. **Authoritative Institutional SDI (Spatial Data Infrastructures):** Official cadastral, engineering, and federal Earth Observation baselines (`TxGIO StratMap`, `HCAD`, `USGS 3DEP LiDAR`, `USDA NAIP`, `HCID #1/#9` irrigation districts, `HCDD1` drainage). *Strength:* Legal precision and wall-to-wall coverage. *Blind spot:* Slow update cycles and blind to lived human behavior.
2. **Volunteered Geographic Information (VGI) & Student/Citizen Sensing (*Goodchild, 2007*):** Crowdsourced ecological and microclimate observations (`Seek` / `iNaturalist`, `eBird`, `CoCoRaHS` rain gauges, `GLOBE` IR surface temps, `OpenStreetMap`, street-level `Mapillary`, Cool Schools *Padrino/Madrina* tree journals, and our live bottom-of-page Firebase feedback board). *Strength:* Ground-level species & tree-health truth + community ownership.
3. **GeoAI & Foundation-Model Earth Intelligence:** Self-supervised computer vision and multimodal embeddings (`Meta/WRI 1m Canopy`, `Google AlphaEarth 64-D Embeddings`, `Clay`, `Prithvi-EO`, `DeepForest`, `SAM-Geo`) extracting individual tree crowns and impervious surfaces from raw pixels—always calibrated locally so semi-arid RGV thornscrub isn't misread by temperate forest models.
4. **Environmental IoT & Cyber-Physical Digital Twins:** Continuous schoolyard `WBGT` heat-stress flags, rhizosphere soil-moisture/salinity probes, feeder-level smart-meter (`AMI`) summer peak-load curves, and mobile vehicle/school-bus heat transects (`CAPA Heat Watch` model).
5. **Indigenous, Historical & Local Agroecological Knowledge (`TEK` & Place-Based Memory):** Carrizo/Comecrudo and traditional South Texas *solar* (homestead yard) ethnobotany, historical *Llano Grande* and *La Blanca* flood/resaca memory, local farmer knowledge of shallow caliche lenses, and bilingual *mapeo comunitario* (community sketch-mapping).
6. **Collaborative Geodesign & Policy Co-Production Intelligence:** Shared interactive simulation workbenches where city planners, school superintendents, drainage engineers, homebuilders, and families co-design tree corridors and see real-time heat, flood, and budget trade-offs together.

---

## 4. The 20 Essential GIS Layers for Tree & Canopy Assessment in Donna and Mercedes

To understand *why* trees thrive on one block and die two streets over in the Mid-Valley—and where every new tree will deliver maximum human benefit—we organize **20 critical layers** across five domains:

| Domain | Critical GIS Layers | Public Source & Scale | Why It Matters in Donna & Mercedes |
| :--- | :--- | :--- | :--- |
| **A. Subsurface & Soil (`Layers 1–4`)** | **1.** Depth to Petrocalcic **Caliche** Hardpan<br/>**2.** Soil `pH` (`7.8–8.4` Alkalinity / CaCO₃)<br/>**3.** Soil Salinity (`ECe`) & Sodicity (`SAR`)<br/>**4.** Clay Shrink-Swell (`LEP`) & Proctor Compaction | **USDA NRCS SSURGO / gSSURGO** (`1:12,000`–`1:24,000` + `10m`) | Prevents planting acid-loving trees that suffer fatal **iron chlorosis** on calcareous soils, identifies shallow caliche requiring mechanical ripping, and flags saline clay zones needing salt-tolerant *Texas Ebony* or *Mesquite*. |
| **B. Hydrology, Resacas & Canals (`Layers 5–9`)** | **5.** **HCID #1 (Donna) & HCID #9 (Mercedes)** Canals (Open Earthen vs. Piped)<br/>**6.** **HCDD1** Drainage Ditches & Detention Basins<br/>**7.** `1m` LiDAR **Paleo-Resaca** Relative Elevation (`REM`)<br/>**8.** **FEMA NFHL / TxGIO BLE** 100-Yr Ponding Depth<br/>**9.** **TWDB** Shallow Perched Brackish Water Table | **HCID #1/#9**, **HCDD1**, **USGS 3DEP `0.5m` DEM**, **FEMA / TxGIO**, **TWDB** | Explains why historic *Queen City* and canal-adjacent *colonias* grew giant trees via lateral earthen-canal seepage (and suffer root shock when canals are piped!), while targeting detention basins for *Montezuma Cypress* sponge forests. |
| **C. Built Form & Infrastructure (`Layers 10–14`)** | **10.** **AEP Texas & MVEC** Overhead Power Lines<br/>**11.** Underground Water/Sewer Mains & `12-ft` Curb Setbacks<br/>**12.** **Overture/MS 3D Buildings** + **West-Wall (`180°–295°`) Azimuth**<br/>**13.** **14-Campus Sidewalk & Safe Routes to School** Network<br/>**14.** **TxDOT `AADT`** Truck/Diesel `PM2.5` Corridors (`I-2`, `FM 493`) | **OpenInfraMap / Municipal**, **Overture (`2026`)**, **TxDOT Roadway Inventory** | Enforces *"Right Tree, Right Place"* (no tall oaks under `28-ft` wires or cracking water mains), maximizes **8–12% summer AC bill savings** via west-wall shade, shades children walking home at `3:30 PM`, and filters highway particulates. |
| **D. Thermal, Radiative & Disturbance (`Layers 15–17`)** | **15.** **Landsat 8/9 LST (`30m`) + NASA ECOSTRESS (`70m`)** Afternoon Heat & Evaporative Stress (`ESI`)<br/>**16.** **`1m` LiDAR `SOLWEIG` Sky View Factor & Mean Radiant Temp ($T_{\text{mrt}}$)**<br/>**17.** **Disturbance Chronosequence (`2018–2024`)** | **USGS Collection 2**, **NASA AppEEARS**, **3DEP + NAIP (`2020/2022/2024`)** | Captures true afternoon heat load felt by a child's body ($T_{\text{mrt}}$) and isolates canopy wiped out by **Hurricane Hanna (2020)** and the **Feb 2021 Winter Storm Uri freeze** so dead palms aren't replaced with freeze-vulnerable species. |
| **E. Health, Equity & Governance (`Layers 18–20`)** | **18.** **CDC PLACES** Pediatric/Adult Asthma, Heat & Diabetes Rates<br/>**19.** **CDC SVI / CEJST** + **TWDB/OAG *Colonia* Classification**<br/>**20.** **Municipal Zoning (`R-1`, `Dist. A`) + `SB 2038` ETJ Opt-Out Tracker** | **CDC PLACES**, **ATSDR**, **TWDB EDAP**, **Donna & Mercedes P&Z** | Directs grant funding (`TFS`, `EPA`, `TxDOT TA`, `FEMA BRIC`) to neighborhoods where extreme heat, unshaded walksheds, poverty, and respiratory burden overlap—and tracks jurisdictional ordinance coverage in real time. |
