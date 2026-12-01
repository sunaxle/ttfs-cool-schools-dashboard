# Executive Briefing & Key Discoveries
## Donna & Mercedes Neighborhood Age × Tree Ordinances × Canopy GIS Study

**Prepared For:** Project Leadership & Regional Partners (UTRGV Agroecology & Texas Trees Foundation)  
**Interactive GIS Web App:** `donna_mercedes_canopy_age_gis.html`  
**Study Footprint:** `621` Populated `300m × 300m` Residential Grids (`423` Donna • `198` Mercedes) & `64` Census Block Groups (`30,073` Housing Units)  

---

## 1. Bottom-Line Answer to Your Hypothesis

Your hypothesis was spot-on—and mapping the real numbers across **Donna** and **Mercedes** uncovered an even bigger story than expected:

1. **You assumed builders have to put a tree in when a new house goes up—in McAllen they do, but in Donna and Mercedes they DO NOT!**
   - **McAllen (`UDC Art. 4.6`)** legally requires builders to plant **`>=1` non-palm shade tree per 50 ft of frontage** in the front yard before a new home can get its Certificate of Occupancy (`C.O.`).
   - **City of Donna (`R-1` Single-Family Zoning):** Requires **`0` trees** on single-family lots.
   - **City of Mercedes (`Ordinance No. 99-24`, enacted 1999):** Enforces strict tree rules on *commercial* buildings and parking lots (`>=6 ft` height, `>15 ft` mature crown), **but explicitly exempted District `A` (`A, A-1, A-2`) single-family residential lots!**
   - **Unincorporated Hidalgo County (*Colonias* & ETJ Subdivisions):** Under Texas county law (`Ch. 232`), counties have **zero legal authority** to require residential landscaping, and `SB 2038 (2023)` now allows rural tract developers to opt out of municipal ETJs in 45 days.

2. **What happens over 30+ years? Neighborhoods split into two totally different worlds after Year 20:**
   - Across all `621` residential `300m` grids, median tree canopy rises from **`7.66%`** in brand-new subdivisions (`<12 yrs`) to **`9.87%`** (`12–25 yrs`), **`11.32%`** (`25–35 yrs`), and **`13.07%`** in `35+ yr` legacy cores ($r = +0.119, p = 0.0029$).
   - **The Shocking Gap:** Only **`41` grid cells (`6.6%`)** are low-canopy because they are brand-new post-2014 subdivisions waiting for young saplings to grow (`3.09%` canopy). Over **1 in 4 neighborhoods (`161` grid cells / `25.9%`)** are **Chronic Canopy Gaps**—neighborhoods averaging **`34.7 years old`** that are still stuck at **`3.91%` canopy**!
   - **The Worst Era ("What Fell In Between"):** The **1991–2001 NAFTA-era housing boom** suffered the highest Chronic Gap rate (**`37.8%`** overall; **`49.1%`** in Mercedes and **`33.1%`** in Donna). That was the exact decade builders shifted to mechanized brush-clearing and `>=95%` Proctor caliche pad compaction without single-family tree ordinances—and many ornamental palms planted instead of native shade trees died in the **February 2021 freeze**.

---

## 2. Six Standout Discoveries at a Glance

| # | Discovery | Key Metric / Proof |
| :--- | :--- | :--- |
| **1** | **Single-Family Ordinance Blind Spot** | `0` trees mandated per new home in **Donna (`R-1`)**, **Mercedes (`Ord. 99-24 Dist. A Exempt`)**, and **Hidalgo Co. ETJ**, vs. `>=1` non-palm shade tree in **McAllen (`Art. 4.6`)**. |
| **2** | **Chronic Gaps Outnumber Young Lag 4-to-1** | `161` Chronic Gap grids (`>=20 yrs old, <8% canopy`) vs. `41` Young Sapling Lag grids (`<12 yrs old, <8% canopy`). Waiting 30 years does not fix compacted, unplanted subdivisions. |
| **3** | **"Queen City" Heritage Dividend** | At identical `~34–35 yr` corporate building age, **Mercedes city limits (`13.57%` canopy)** beat **Donna city limits (`9.61%` canopy)** by **`+41%` relative**, led by the 1907 *Queen City Townsite (`16.09%`)* and *Llano Grande Resaca Corridor (`24.04%`)*. |
| **4** | **The Pre-1989 *Colonia* Soil Paradox** | Older homestead *colonias* on ungraded native canal soils (*Midway South `23.3%`*, *Midway North `19.3%`*, *Heidelberg `15.7%`*) have **2×–3× more tree canopy** than 1990s–2010s mass-scraped urban subdivisions (*West Mercedes `6.88%`*, *West Donna/Hutto Rd `7.95%`*). |
| **5** | **Income Drives Canopy 3× Stronger Than Age** | At the Census Block Group scale (`n = 61`), median household income (`B19013`) correlates with tree canopy at **$r = +0.366$ ($p = 0.006$)**, whereas raw Block Group age averages out ($r = -0.013$) without `300m` grid disaggregation. |
| **6** | **Federal 30m Satellite Maps Under-Count RGV Yard Trees by ~89%** | Standard `30m` Landsat USGS NLCD Tree Canopy Cover reports **`0.0%` median (`1.01%` mean)** across developed Donna & Mercedes blocks! Our `2.8m` 4-band NAIP Near-Infrared + crown-shadow model recovered the true **`12.87%` mean** (validated within `0.55%` of the 14 Cool Schools ground truth). |

---

## 3. Priority Action Map: Top Neighborhoods That Fell Into the Gap

1. **West Mercedes / Expressway–Outlet Residential Corridor:** `6.88%` mean canopy (`~31.3 yrs old`, `19/28` grids in Chronic Gap).
2. **West Donna / Hutto Rd Subdivisions (Walkshed of *J.W. Caceres* & *M. Rivas*):** `7.95%` mean canopy (`~29.3 yrs old`, `17/34` grids in Chronic Gap; `BG 482150221073` at `4.81%`).
3. **Central Donna Residential Core (Walkshed of *A.P. Solis* & *C. Stainke*):** `8.41%` mean canopy (`~35.7 yrs old`, `27/63` grids in Chronic Gap; `43.4%` impervious asphalt/roofs).
4. **North Mercedes FM 491 Walkshed (*Sgt. Harrell Elementary*) & East Corridor (*Sgt. Chacon Middle*):** `1.97%` to `7.66%` surrounding grid canopy despite `35–40 yr` neighborhood age.
5. **North Donna / Val Verde–Alberta–FM 493 Growth Front (*P.S. Garza* & *D. Singleterry*):** `5.22%–7.64%` canopy in post-2010 subdivisions—prime window to intervene *now* before today's `Young Sapling Lag` hardens into tomorrow's 30-year `Chronic Gap`!

---

## 4. Goals, Datasets & Traffic Strategies Ready to Deploy

- **3 Project Goals:**
  1. *Diagnose* natural sapling lag vs. chronic 20–40 yr ordinance/compaction gaps;
  2. *Modernize* Donna & Mercedes codes with a 100% Texas `§ 212.905`-compliant **"Mid-Valley Cool Lot Standard"** (`8×8 ft` pre-sod caliche ripping + `1` native non-palm shade tree per `50 ft` frontage + geotagged `C.O.` check);
  3. *Route* `>=75%` of TTFS, American Forests, and USFWS residential tree giveaways into the `161` verified Type 3 Gap Grids around our 14 Cool Schools campuses.
- **4 Traffic & Adoption Channels (`docs/traffic_and_civic_engagement_strategies.md`):**
  - **Channel A:** *"Check Your Block's Shade & Age Score"* viral zero-PII grid lookup for Mid-Valley Facebook/WhatsApp groups & realtors.
  - **Channel B:** *14-Campus Backpack QR "Walk-Home Shade Tickets"* pairing student IR heat labs with Saturday family native tree pickup codes.
  - **Channel C:** `8.5" × 11"` printable GIS Briefs for Donna & Mercedes P&Z Commissions, Hidalgo County Precinct 1, and MVEC / AEP Texas west-wall shade rebates.
  - **Channel D:** Open-Data GeoJSON/CSV downloads (`621` 300m grids, `64` Block Groups, Municipal Ordinance JSON) for researchers, grant writers, and journalists.
