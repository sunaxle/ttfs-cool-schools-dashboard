# Governance & Compliance Log

## TTFS UTRGV Cool Schools Project

This document tracks all privacy, compliance, and governance audits to ensure strict adherence to FERPA, COPPA, and the Global Project Rules (Privacy-First Architecture).

### Audit Logs

#### [2026-06-19] Prototype B (Verified Volunteer Scanner)
*   **Location**: `/portfolio/volunteer_scanner/prototype_b_verified/`
*   **Auditor**: Privacy & Compliance Officer Agent
*   **Status**: **FAILED - HIGH RISK (PII VIOLATION)**
*   **Findings**:
    *   **FERPA/COPPA Violation**: The application directly requests, captures, and displays a "Student ID Number" (`#student-id` in `index.html` and `currentStudentId` in `app.js`). 
    *   **Rule Conflict**: Global Project Rule 1 states "Absolutely no Personally Identifiable Information (names, exact student locations, specific student photos without waivers) can be required or stored by default in any user-facing module."
    *   **Anonymization Failure**: The receipt process is tied to an individual student identifier rather than being aggregated at the campus level.
*   **Action Required**:
    *   Remove the "Student ID Number" input field and internal logic.
    *   Refactor the verification process to use a non-PII, anonymized method (e.g., a generic "Campus/Class Group Code" or anonymous hash) or drop the requirement entirely to strictly aggregate hours at the campus/homeroom level without individual tracking.

---

#### [2026-08-21] Full Codebase Compliance Audit & Remediation
*   **Auditor**: Antigravity AI Agent (Claude Opus 4.6) + Human Review
*   **Scope**: All 99 HTML files, 176+ total files, 14 campus profiles, all data structures
*   **Status**: **REMEDIATED — 3 Critical Issues Fixed**

##### Finding 1: `data/mock_students.json` — CRITICAL (FIXED)
*   **Severity**: 🔴 HIGH RISK (COPPA/FERPA VIOLATION)
*   **Finding**: File contained **3,065 individual student movement records** with fields: `student_id: "Student_1"`, exact GPS coordinates `[-98.07006, 26.16716]`, timestamps, zone descriptions, and hour-of-day tracking. Also duplicated in `TTFS_Deliverables_Submission/04_Dashboard_Prototype/data/mock_students.json`.
*   **Rule Violated**: Global Project Rule 1 — "Absolutely no Personally Identifiable Information (names, exact student locations) can be required or stored."
*   **Remediation**: Both files replaced with COPPA/FERPA-compliant aggregated zone-level GeoJSON containing only campus zone names, average students per hour, peak hours, and departmental breakdowns. Zero individual student records remain.
*   **Verification**: Project-wide search confirmed no other files referenced `mock_students.json`.

##### Finding 2: `field_survey.html` — HIGH (FIXED)
*   **Severity**: 🟡 HIGH RISK (PII Ingestion Vector)
*   **Finding**: Free-text `<input type="text" id="observerName">` field allowed students to type their real names, which would then be stored in `localStorage` as PII.
*   **Rule Violated**: Global Project Rule 1 — No PII collection.
*   **Remediation**: Replaced free-text input with anonymous team/group code `<select>` dropdown (Team Falcon, Team Ocelot, Team Monarch, Homeroom 3A–5A, UTRGV Research, TTF Staff). Updated `field_survey.js` to store `team_code` instead of `observerName`.

##### Finding 3: `school.js` Runtime Error — MEDIUM (FIXED)
*   **Severity**: 🟢 MEDIUM (Functional Defect)
*   **Finding**: `school.js` queried for DOM elements (`profileCanopy`, `saveProfile`, `schoolMap`) that do not exist in `school.html`, causing `TypeError: Cannot read properties of null`.
*   **Remediation**: All DOM queries wrapped in defensive null checks. No functional changes to existing behavior.

##### Additional Fixes (Navigation & Broken Links)
*   **21 portfolio mini-apps**: Added back-navigation bars to prevent one-way navigation traps.
*   **`portfolio/teks_curriculum/index.html`**: Created missing hub page linking to 5 TEKS curriculum sub-apps.
*   **`rivas_tree_roster.html`**: Added back-navigation to dashboard.

##### Remaining Compliance Notes
*   `schoolyard_planner.html` (BloomsEye-Grade 3D Microforest & Landscape Studio): **FULLY COMPLIANT** — Zero student PII collected or stored. Uses anonymous classroom team selections (`Team Monarch`, `Team Ocelot`), client-side only browser memory/localStorage, and open standard client-side WebGL (Three.js r128). Fully portable for Texas Trees Foundation packaging, self-hosting, and static deployment.
*   `survey.html` (Biometeorological Kiosk): **FULLY COMPLIANT** — Zero PII, anonymous emoji-button clicks aggregated at zone level.
*   `student_tracking.html`: **FULLY COMPLIANT** — Displays only aggregated class/department metrics, no individual student data.
*   `photo_data.js`: **FULLY COMPLIANT** — Uses anonymous Teacher IDs (e.g., "Teacher ID: 492"), no student names or faces.
*   `donors_data.js`: **LOW RISK** — Contains simulated donor data with `@example.com` emails and `555` phone numbers. Acceptable for demo purposes but should be replaced with real anonymized data before production.

---

#### [2026-09-15] Dashboard v2 Core Modules & Offline Service Worker PWA Audit
*   **Auditor**: Antigravity AI Agent + Lead Systems Architect
*   **Scope**: `sw.js`, `sw-register.js`, `teks_lesson_plans.html/js/css`, `sponsorship_portal.html/js/css`
*   **Status**: **APPROVED — FULLY COMPLIANT**

##### 1. `sw.js` & `sw-register.js` (PWA Offline Field Architecture)
*   **Portability & Zero Lock-in**: Uses standard W3C Service Worker APIs without proprietary cloud dependencies. Implements cache-first / stale-while-revalidate for static assets, local datasets (GeoJSON/CSV), and pre-caches CDN dependencies (Leaflet, D3, Chart.js, Three.js, ArcGIS JS API).
*   **Resilience**: Operates 100% offline on rural schoolyard tablets with `IndexedDB` sync queues and connection diagnostic pills.
*   **Handoff**: Client can package and deploy to any standard HTTPS static host (GitHub Pages, Netlify, Apache, NGINX, Firebase Hosting).

##### 2. `teks_lesson_plans.html`, `.js`, `.css` (Elementary Science Standards Portal)
*   **Curriculum Standards**: Aligned to TEA Elementary Science TEKS 3.9A, 4.9A, and 5.9A.
*   **COPPA/FERPA Compliance**: Zero individual student PII collected or stored. Field worksheets and reflection forms utilize anonymous team codes (`Team Monarch`, `Homeroom 3A`) and anonymous feedback logs.
*   **Dual-Platform Layout**: Supports desktop/tablet interactive thermal and transpiration simulators alongside `@media print` 8.5" × 11" printable field worksheets.
*   **Human-Analog Aesthetic**: Tactile paper palette (`#FBFBF9`, `#1B4D3E`, `#F05023`, `#ECA100`), accessible ARIA tab patterns, and strict zero-inline-scripts modular JavaScript.

##### 3. `sponsorship_portal.html`, `.js`, `.css` (Campus Tree Adoption & Environmental ROI)
*   **USDA i-Tree Eco v6.0 Integration**: Client-side mathematical calculation of stormwater interception, carbon sequestration, direct cooling shade ($ft^2$), classroom energy savings ($/kWh), and CTLA tree replacement asset value.
*   **Zero PII Community Sponsorship**: Dedications restricted to family/organization/classroom names (`The Treviño Family`, `Room 4B Monarchs`, `RGV Wildlife Alliance`).
*   **Printable Certificate**: 8.5" × 11" Certificate of Environmental Stewardship formatted with official Texas Trees Foundation and UTRGV Agroecology seals for physical donor presentation.

---

#### [2026-09-18] TTFS Education Department Curriculum Integration Audit
*   **Auditor**: Multi-Agent Working Group (Chief of Staff, Pedagogy Specialist, Environmental Educator, Senior Developer) + Human Review
*   **Scope**: `tree_stewardship.html/.css/.js`, `birding_biodiversity.html/.css/.js`, and `docs/curriculum_inputs/`
*   **Status**: **APPROVED — FULLY COMPLIANT**

##### 1. `tree_stewardship.html`, `.css`, `.js` (Tree Stewardship & Health Tracking)
*   **Source Fidelity**: Implements 100% of the verbatim lesson structure from TTFS Education Department Word documents (`Tree Stewardship Brainstorming.docx` and `Tree Stewardship Tracking.docx`).
*   **Dual-Mode Architecture**: Provides a persistent top switcher between the verbatim official TTFS lesson/tracking sheet and the enhanced "Interactive Digital Field Lab".
*   **COPPA/FERPA Compliance**: Zero individual student PII collected. Tree tracking is strictly organized by `Classroom Nickname` (e.g., `Room 301 — Tree Rangers`), `Campus Tree Tag #`, and `Tree Nickname`. Local observations are stored in browser `localStorage` and aggregated at the campus level.
*   **Field Usability & Print Optimization**: Features an 8.5" × 11" `@media print` optimized field sheet with blank rows for outdoor clipboards when tablets are unavailable.

##### 2. `birding_biodiversity.html`, `.css`, `.js` (Birding & Biodiversity Field Lab)
*   **Source Fidelity**: Implements 100% of the verbatim curriculum from TTFS Education Department Word documents (`Birding and Biodiversity Brainstorming.docx` and `Birding and Biodiversity Tracking.docx`).
*   **Pedagogical Innovations ("Parts of a Cowboy" & "Chachalaca & Friends")**:
    *   *Parts of a Cowboy*: Visual inquiry diagram connecting cowboy hat ➔ crown/crest, bandana ➔ throat gorget, lasso ➔ beak adaptations, boots/spurs ➔ perching talons.
    *   *Birding by Ear (Web Audio API)*: Zero-dependency sound synthesis allowing students to listen to calls of signature RGV species (Plain Chachalaca, Great Kiskadee, Green Jay, Golden-fronted Woodpecker).
*   **Zero Vendor Lock-in & Portability**: 100% vanilla ES6 JavaScript, zero backend API locks, client-side synthesized audio, and static asset portability ready for immediate Texas Trees Foundation hosting handoff.

---

#### [2026-10-27] TTFS October 2026 Dashboard Simplification & Feature Consolidation (`v2-simplified`)
*   **Auditor**: Antigravity AI Agent + Lead Systems Architect
*   **Scope**: `albedo.html/js/css`, `index.html/js`, `canopy.html/js`, `itree_ledger.html`, `dashboard_map.html`, `main.js`, `biodiversity.html`, `rivas_tree_roster.html`, `sponsorship_portal.html`, `campuses.html`, `style.css`
*   **Status**: **APPROVED — FULLY COMPLIANT**

##### 1. Version Control & Handoff Preservation
*   **Full v1 Snapshot Frozen**: Tagged the complete 49-page exploratory suite as `v1.0-full-archive` on branch `archive/v1-full-suite` (and `main`), and created independent branch `v2-simplified` for the streamlined district-facing delivery.
*   **Navigation Pruning**: Removed the 6 secondary modules (`Site Zoning`, `Economics/ROI`, `Trails`, `Wind`, `Water Table`, `Soils/Moisture`) and 3 standalone absorbed tabs (`Surface Breakdown`, `3D Shade Models`, `Temp`) from the core navigation bar across all retained pages.

##### 2. Consolidated Albedo, Surface Breakdown, 3D Shade & Temperature Module (`albedo.html`, `albedo.js`, `albedo.css`)
*   **Unified Architecture**: Consolidates `surface_area.html`, `tree_3d.html`, and `temperature.html` directly into `albedo.html` using a Human-Analog 50/50 split-screen layout:
    *   *Left Persistent Viewport*: Switches cleanly between the 2D FLIR Smooth Thermal Heatmap, 2D Digitized Surface Zone Polygons (Leaflet), and the 360° 3D Orbital Shade & Canopy Simulator (Three.js WebGL), complete with an 8:00 AM – 6:00 PM diurnal solar scrubber and live solar/thermal KPI strip.
    *   *Right Scrollable Analytical Pane*: Houses the Pre/Post-to-Mature Tree Impact Comparison Report, Surface Breakdown Doughnut Chart & Land Cover Proportions Table (with optional custom `*_Zones.json` drag-and-drop), 2025–2040 Microclimate Temperature Trajectory Chart, and Zone-by-Zone Hourly Surface Temperature Matrix.
*   **Representative District Campuses**: Configured with a one-click switcher between one representative campus from each partner school district:
    *   *Donna ISD*: **J.W. Caceres Discovery Intermediate Academy** (`donna_jw_caceres`, 154 trees planted, 450,000 sq ft footprint, 5% baseline $\rightarrow$ 30% mature target).
    *   *Mercedes ISD*: **Ruben Hinojosa Elementary School** (`mercedes_hinojosa`, 142 trees planted, 418,000 sq ft footprint, 4% baseline $\rightarrow$ 30% mature target).

##### 3. Pre/Post Planting-to-Mature Tree Impact Reports & Live District Feeds
*   **Pre/Post-to-Mature Reports**: Standardized 3-stage lifecycle toggles and side-by-side comparison tables (`1. Pre-Planting Baseline` $\rightarrow$ `2. Initial Planting (Yr 1)` $\rightarrow$ `3. Mature Tree Canopy (10–15 Yr)`) across `dashboard_map.html`, `canopy.html`, `albedo.html`, `index.html`, and `itree_ledger.html`.
*   **Live District Upload Exceptions**: Preserved `biodiversity.html` and `rivas_tree_roster.html` (`sponsorship_portal.html`) as live district-updated feeds with zero individual student PII (COPPA/FERPA compliant).

##### 4. Semi-Urban Schoolyard Soil & Construction Sub-Base Crown Modeling (`config.js`, `itree_engine.js`, `canopy.js`, `itree_ledger.js`, `albedo.js`, `data/mock_trees.json`)
*   **Allometric & Soil Calibration**: Replaced idealized botanical park growth rates with semi-urban Rio Grande Valley schoolyard growth curves across all 9 native tree species (*Bur Oak, Live Oak, Montezuma Bald Cypress, Texas Pecan, Mexican Sycamore, Cedar Elm, Texas Ebony, Honey Mesquite, Anacua*).
*   **3-Tier Schoolyard Soil Regimes**:
    *   *Unamended Compacted Construction Fill*: Models `1.72 g/cm³` bulk density, `0.6%` organic matter, stratified imported caliche/clay sub-base pan (`14–24 in`), 3-year transplant root shock lag, `88%` survival (`12%` sapling mortality), and a `0.52×` growth multiplier (stalling at `16.4%` canopy cover in 2040).
    *   *Realistic Semi-Urban Schoolyard Planting (Default)*: Models `1.48 g/cm³` bulk density, `1.8%` organic matter, 3× rootball pit excavation through the construction fill layer, 1.5-year establishment lag, `95%` survival, and a `0.76×` growth multiplier (reaching `28.1%` canopy in Year 15 and `29.9%` by Year 20).
    *   *UTRGV Agroecology Soil Remediation*: Models `1.28 g/cm³` bulk density, `4.2%` organic matter, deep pneumatic radial trenching (`36 in` sub-soiling fracturing the construction pan), mycorrhizal biochar amendment, 0.5-year lag, `98%` survival, and a `0.93×` growth multiplier (exceeding the `30.0%` Cool Schools shade target by 2040).
*   **Client Portability**: 100% deterministic client-side math in `ITreeEngine` (`itree_engine.js`) and `config.js` with zero external API dependencies.

---

#### [2026-11-08] Gamification Intro Bubbles, Ecological Services Digestibility & Progressive Disclosure (`eco_guide_bubbles.js`, `eco_guide_bubbles.css`, `itree_ledger.html/js`, `index.html/js`)
*   **Auditor**: Antigravity AI Agent + Human Review
*   **Scope**: `eco_guide_bubbles.js`, `eco_guide_bubbles.css`, `itree_ledger.html`, `itree_ledger.js`, `index.html`, `index.js`, `canopy.html`, `albedo.html`
*   **Status**: **APPROVED — FULLY COMPLIANT**

##### 1. Gamification Intro Bubbles & Spotlight Guided Tour (`eco_guide_bubbles.js`, `eco_guide_bubbles.css`)
*   **Ecological Services Onboarding ("Ranger Rio's Field Guide")**: Introduces an interactive speech-bubble hero section and 4 clickable "Tree Superpower Bubbles" (*1. Giant Green Umbrella*, *2. Thirsty Root Sponge*, *3. Living Air Filter*, *4. School Power Saver / Wildlife Hotel*) that explain what ecological services are in plain, student- and community-friendly language.
*   **Superpower Discovery Quest & Spotlight Coach-Mark Tour**: Tracks which superpower bubbles have been explored (`ttfs_eco_bubbles_explored_v1` in `localStorage`) and includes a 4-step interactive Spotlight Bubble Tour (`🎯 Take 30-Second Bubble Tour`) that highlights page controls and cards step-by-step.
*   **COPPA/FERPA Compliance**: Stores only a boolean array of 4 explored bubble IDs in local browser storage; zero student PII or tracking identifiers are collected or transmitted.

##### 2. Real-Life Equivalency Bubbles & Progressive Disclosure (`itree_ledger.html/js`, `index.html/js`)
*   **Tangible Real-Life Comparisons**: Translates abstract scientific metrics (`gallons`, `lbs CO₂`, `kWh`, `sq ft`, `°F`) into relatable schoolyard equivalents inside yellow Real-Life Picture bubbles: full bathtubs of rainwater soaked up, party balloons of CO₂ captured, cups of dust filtered near bus lanes, classroom A/C units powered, and basketball courts of shade.
*   **Cards-First Hierarchy & Everyday vs. Scientist Mode**: Reorders `itree_ledger.html` and `index.html` so visual superpower/impact cards appear above dense comparison spreadsheets, adds a `🎒 Everyday View` vs. `🔬 Scientist View` toggle, and collapses `🚧 UNDER CONSTRUCTION` navigation pills behind a clean `+In-Progress Pages` toggle button.

##### 3. Standalone Clean Kiosk Conversion (`cool_schools_clean.html`, `cool_schools_clean.css`, `cool_schools_clean.js`)
*   **Single-Focus Left-Sidebar Architecture**: Provides a separate, self-contained conversion of the Cool Schools dashboard modeled after minimalist agricultural telemetry kiosks (left vertical icon sidebar, campus dropdown switcher, slim solid top bar with 3-stage lifecycle pills, and a single spacious data table or map viewport per tab).
*   **Embedded Gamification & Kid-Friendly Equivalents**: Pairs telemetry-style status badges (`SAFE & COOL`, `SPONGE ACTIVE`, `PUDDLE WARNING`) with a purple-tinted right-hand column translating every metric into kid-friendly pictures (`🛁 Bathtubs`, `🏀 Basketball Courts`, `🎈 Party Balloons`, `❄️ Classroom A/Cs`, `🍪 Cracker vs. Sponge`), clickable `ⓘ` column explainers, interactive Care Quests, and a bottom-right floating Ecological Services bubble guide.







---

#### [2026-11-12] Chief of Staff (COS) Mission Control, Multi-Agent Skill Roster & Functional/QA Prompt Studio
*   **Auditor**: Antigravity AI Agent (`cos-chief-of-staff` + `privacy-compliance-auditor`) + Human Oversight
*   **Scope**: `cos_mission_control.html`, `cos_mission_control.css`, `cos_mission_control.js`, `00-system/cos_cli.py`, `data/cos_seed_data.js`, `data/cos_audit_report.js`, `docs/COS_OPERATING_MANUAL.md`, `.agents/skills/*/SKILL.md`
*   **Status**: **APPROVED — FULLY COMPLIANT**

##### 1. Human-Analog Loop-Closure & Handoff Command Center (`cos_mission_control.html`, `.css`, `.js`)
*   **4-Gate Loop-Closure Enforcement**: Prevents premature sign-off on tasks and Exhibit D contract deliverables by locking task closure until all four verification gates (*1. Functional & Wired*, *2. Usable & Tested*, *3. Zero-PII & Governance Logged*, *4. TTFS Handoff Ready*) are checked.
*   **TTFS Product Transfer Checklist**: Tracks 16 concrete handoff milestones across 5 operational tracks (*Codebase Portability*, *Hosting & Domain Cutover to `dashboard.texastrees.org`*, *District Live Data SOPs*, *COPPA/FERPA & IP Sign-Off*, and *Educator Training & 10-Year Sustainability*).
*   **Context-Engineered Prompt Studio**: Generates copy-ready execution prompts (supporting `/plan`, `/goal`, `/teamwork`, and `/boost`) to make modules functional, usable, and tested, auto-injecting live findings from `00-system/cos_cli.py`.
*   **Dual-Platform & Human-Analog Design**: Implements a calm 41/59 split-screen dossier layout, strict IIFE external JavaScript isolation, zero inline `<script>` tags, explicit `type="button"` attributes, `sw-register.js` offline PWA support, and an 8.5" × 11" Letter `@media print` executive brief layout.

##### 2. COPPA/FERPA Privacy & Client Portability
*   **Zero PII**: Stores only anonymous task/checklist boolean states and prompt playbooks in local browser `localStorage` (`ttfs_cos_mission_control_v1`) with optional client-side JSON export/import. Zero student, teacher, or donor PII is requested, processed, or transmitted.
*   **Zero Vendor Lock-In**: 100% static HTML5/CSS3/ES6 JavaScript and standard Python 3 standard-library CLI (`00-system/cos_cli.py`), fully portable for Texas Trees Foundation IT handoff.

---

#### [2026-11-12] Dashboard v2 100% Site Graduation, Universal Offline/Print Hardening & Month 6 ($7,500.00) Deliverable Suite
*   **Auditor**: Multi-Agent COS Swarm (`cos-chief-of-staff`, `qa-usability-tester`, `cto-handoff-architect`, `print-dossier-publisher`, `grants-billing-controller`, `privacy-compliance-auditor`) + Human Oversight
*   **Scope**: `style.css`, `schoolyard_planner.css`, `campuses.css`, `sw-register.js`, `campuses.html/js`, `dashboard_map.html`, `main.js`, `biodiversity.html/js`, `rivas_tree_roster.html/js`, `teks_lesson_plans.html/js`, `sponsorship_portal.html/js`, 14 root campus HTML profiles, `docs/Master_Figure_Index_2026.md`, `docs/Model_Consolidation_and_Visual_Alignment_v2.md`, `docs/Training_Materials_v1.0_Session_1_Final_and_Logistics.md`, `docs/Month_6_Progress_Report.md`, `invoices/Invoice_006_November_2026_TTFS_UTRGV.html/md`, and October/November One-Pagers
*   **Status**: **APPROVED — 100.0% SITE READINESS CERTIFIED**

##### 1. Functional Graduation & Zero-PII District Upload Validation (`FIND-01` & `FIND-05`)
*   **Graduated Modules**: Completed end-to-end DOM null-safety checks, fixed a JavaScript variable syntax defect in `sponsorship_portal.js` (`tenYrBenefits`), added semantic `<main>` landmarks, enforced explicit `type="button"` across all non-submit buttons, and graduated all 6 `UNDER CONSTRUCTION` modules (`campuses.html`, `dashboard_map.html`, `biodiversity.html`, `rivas_tree_roster.html`, `teks_lesson_plans.html`, `sponsorship_portal.html`) to live district status.
*   **COPPA/FERPA Upload Guardrails**: Client-side CSV and GeoJSON ingestion handlers in `biodiversity.js` and `main.js` automatically screen incoming district datasets and block any file containing student ID columns, SSNs, or personal email addresses before rendering campus-aggregated records; `rivas_tree_roster.js` uses strictly anonymized classroom/community group labels.

##### 2. Universal Rural Schoolyard Offline PWA & 8.5" × 11" Print Readiness (`FIND-02` & `FIND-03`)
*   **Offline Field Resilience**: Registered `sw-register.js` across 18/18 public core and outdoor field-lab entry pages so `sw.js` v3.0.0 activates regardless of which page an educator bookmarks on a schoolyard tablet.
*   **Dual-Platform Print Compliance**: Added `@page { size: letter; margin: 0.5in; }` and `@media print` rules across `style.css`, `schoolyard_planner.css`, and `campuses.css`, bringing all 32 audited pages (18 core/labs + 14 Donna & Mercedes ISD campus profiles) to 100% print readiness for Texas Trees Foundation grant binders and outdoor clipboards.

##### 3. Month 6 (November 2026 — $7,500.00) Contract Deliverables
*   **MSA Exhibit D Alignment**: Packaged `docs/Master_Figure_Index_2026.md` ($2,415.00 Deliv A), `docs/Training_Materials_v1.0_Session_1_Final_and_Logistics.md` ($1,695.00 Deliv B), and `docs/Model_Consolidation_and_Visual_Alignment_v2.md` ($3,390.00 Deliv C), supported by `docs/Month_6_Progress_Report.md`, `docs/Description_of_deliverables_November_2026.docx`, and `invoices/Invoice_006_November_2026_TTFS_UTRGV.html` (cumulative $104,835.00 / 66.5% of $157,625.00).


### Phase 13: Human-Analog Anti-AI-Slop Visual Architecture Studies (`redesigns/`)
*   **Global Rule 1 & 4 Compliance**: Created an additive `redesigns/` showcase (`redesigns/index.html`, `redesigns/redesigns.css`) with three zero-PII, 100% static ES6 IIFE prototypes replacing emoji clutter, rounded shadow bento cards, and gradient banners with cotton-paper typography, hairline `1px` rules, and 50/50 split-screen layouts:
    1.  **Study 01 (`redesigns/impact_editorial.html` + `.js`)**: Editorial Field Monograph redesign of `index.html` with campus/horizon/register toggles, radiometric thermal comparison scale, and native RGV leaf specimen plates.
    2.  **Study 02 (`redesigns/campuses_atlas.html` + `.js`)**: 50/50 Cartographic Site Atlas redesign of `campuses.html` indexing all 14 MSA Exhibit E campuses alongside a persistent Leaflet map and architectural title-block sheet.
    3.  **Study 03 (`redesigns/itree_field_ledger.html` + `.js`)**: USDA i-Tree Eco v6.0 Forestry Appraisal & Benefit Schedule redesign of `itree_ledger.html` with soil bulk density calibration (`1.72`, `1.48`, `1.28 g/cm³`), 9-species native allometric schedule, CSV export, and 8.5"×11" print layout.
*   **Portability & Handoff**: Zero build tools or proprietary dependencies; verified 140/140 clean HTML pages via `scripts/e2e_crawler.py` and 36/36 nodes via `00-system/validator_gate.py --all`.


### Phase 14: Zero-Backend iNaturalist & Seek Campus Activation Brief & Multi-Agent Sprint Spec
*   **COPPA / FERPA Privacy Architecture**: Established the Two-Tier K–12 Citizen Science Model across all 14 Donna ISD and Mercedes ISD campuses—Pre-K through Grade 8 students use unlinked **Seek by iNaturalist** on classroom tablets (zero login, zero email, zero PII, zero cloud tracking), while **1 Adult Campus Eco-Steward Account** per school/classroom uploads curated wild pollinator, bird, and insect observations to public iNaturalist using anonymous schoolyard handles.
*   **Zero-Backend Portability (UTRGV Exemplar)**: Modeled directly on UTRGV Edinburg & Brownsville campuses, the static dashboard queries `https://api.inaturalist.org/v1` client-side by GPS radius/bounding-box (requiring zero backend servers, zero API keys, and bypassing iNaturalist's 50-observation custom KML Place threshold).
*   **Deliverables Packaged**: `print_media/iNaturalist_Campus_Activation_One_Pager.html` (`+ inaturalist_one_pager.js`), `docs/iNaturalist_Campus_Activation_One_Pager.md`, `docs/iNaturalist_Campus_Activation_One_Pager.docx`, and `docs/MULTI_AGENT_INAT_SPRINT_PROMPT.md`.


### Phase 15: Live Zero-Backend iNaturalist API v1 Wiring & District Meeting Readiness
*   **Technical Portability & Zero-Backend Integration**: Wired headerless CORS-safe `GET https://api.inaturalist.org/v1/observations` and `/v1/observations/species_counts` across all 14 MSA Exhibit E campuses + 2 UTRGV exemplar campuses (`utrgv_edinburg`, `utrgv_brownsville`) in `biodiversity.html` / `biodiversity.js` and `utrgv_campus.html` / `utrgv_campus.js`, protected by a 30-minute `localStorage` NAT rate-limit cache, a `0.4 km` vs. `1.5 km` cold-start radius toggle, and automatic offline RGV fallback.
*   **COPPA/FERPA Sanitization & Curriculum Alignment**: `sanitizeInatData()` strips all `obs.user` handles/names in client memory prior to DOM/ArcGIS/Leaflet rendering; cross-linked `print_media/iNaturalist_Campus_Activation_One_Pager.html`, `print_media/educator_outdoor_lab_field_guide.html`, and `birding_biodiversity_bulletin.html`, and documented district IT/COPPA FAQs in `docs/District_TTFS_iNat_Meeting_Brief.md`.

---

#### [2026-11-23] City of Donna Green-Space Transformation Layer & Cartographic Atlas (10 → 17 Parks / 500m Walkable Access Zones)
*   **Auditor**: Multi-Agent Loop-Closure Audit (`qa-usability-tester`, `cto-handoff-architect`, `privacy-compliance-auditor`) + Human Oversight
*   **Scope**: `dashboard_map.html`, `main.js`, `config.js`, `style.css`, `sw.js`, `data/donna_greenspace_10_to_17.geojson`, `data/donna_greenspace_10_to_17_data.js`, `print_media/donna_10_to_17_greenspace_atlas.html`, `print_media/donna_10_to_17_greenspace_atlas.js`, `print_media/donna_10_to_17_greenspace_atlas.pdf`, `docs/Master_Figure_Index_2026.md`
*   **Status**: **APPROVED — 4-GATE LOOP CLOSED & FULLY COMPLIANT**

##### 1. Interactive GIS Story Layer & 500m Access Zone Synthesis (`dashboard_map.html`, `main.js`, `config.js`, `data/donna_greenspace_10_to_17.*`)
*   **Analytical Architecture**: Models how bringing **8 Donna ISD Cool Schools online across 7 physical campus sites** (*J.W. Caceres & M. Rivas Shared Super-Campus, P.S. Garza, A.M. Ochoa, Capt. D. Salinas II, C. Stainke, D. Singleterry, A.P. Solis*) transforms the City of Donna from **10 municipal parks** into **17 community-accessible green spaces (+70.0% expansion)**, adding **2,457,564–2,467,564 sq ft (~56.4–56.65 acres)** of plantable schoolyard forest green space and lifting 500-meter (`1,640 ft` / ~5-minute pediatric walk) residential green-space reach from **48.2% to 86.4% (+38.2%)**.
*   **Interactive Map Controls**: Adds a dedicated `"🌳 Donna Green-Space Story (10 → 17 Parks)"` control card in `dashboard_map.html` with one-click camera framing (`Focus City of Donna: 10 → 17 Green Spaces`), 3-state layer filtering (*1. Baseline: 10 Parks Only*, *2. Cool Schools Online: 17 Green Spaces*, *Toggle 500m Access Rings*), and client-side GeoJSON + synchronous JS bundle rendering in `main.js`.

##### 2. Dual-Platform 8.5" × 11" Cartographic Story Atlas & PDF Export (`print_media/donna_10_to_17_greenspace_atlas.html`, `.js`, `.pdf`)
*   **Publication-Grade Layout (`FIG-A09` / `PLATE-DISD-ATLAS`)**: Provides a 2-page 8.5" × 11" US Letter (`@media print`) executive cartographic dossier pairing high-contrast side-by-side SVG vector maps (*Map A: Baseline Today — 10 Municipal Parks & 500m Deficit Zones* vs. *Map B: With Donna ISD Cool Schools — 17 Community Green Spaces & 500m Shaded Walk Zones*) on Page 1 with the 7-Site / 8-School Canopy & Thermal Impact Matrix, 10-Park Municipal Baseline Directory, and i-Tree Eco v6.0 Equity Ledger on Page 2.
*   **Pre-Rendered PDF Companion**: Bundled with a direct-download `print_media/donna_10_to_17_greenspace_atlas.pdf` for school board packets, grant reporting binders, and municipal partnership briefings.

##### 3. COPPA/FERPA Zero-PII Compliance, Offline Portability & UTRGV AI Governance
*   **Zero-PII Certification (Global Rule 1)**: All spatial polygons, 500m buffer rings, and equity statistics represent municipal park parcels, school parcel footprints, and census block-group aggregates (`N >= 10`). Zero student names, IDs, individual student GPS locations, or non-approved emails exist across any dataset or script.
*   **Offline Portability & Zero Vendor Lock-In (Global Rule 2)**: Paired `data/donna_greenspace_10_to_17.geojson` with synchronous `data/donna_greenspace_10_to_17_data.js` (`window.DONNA_GREENSPACE_STORY`) and registered all assets in `sw.js` (`PRECACHED_ASSETS`) so the 10→17 story layer and printable atlas function 100% offline or over `file://` and static hosting (`dashboard.texastrees.org`).
*   **UTRGV AI Compliance (Global Rule 3)**: All spatial buffers, i-Tree Eco v6.0 allometric metrics, and MSA Exhibit E campus coordinates were cross-verified against `data/campus_summaries.csv` and `docs/Master_Figure_Index_2026.md` under human scientific oversight.


---

#### [2026-11-23] Finalized TTFS K–12 Stewardship Curriculum Integration (Tracking Tree Health / Quinceañera of a Tree & RGV Birding and Biodiversity)
*   **Auditor**: `pedagogy-teks-trainer`, `privacy-compliance-auditor`, `frontend-analog-builder`, `qa-usability-tester` + Human Oversight
*   **Scope**: `docs/curriculum_inputs/1_RGV_Tracking_Tree_Health.pdf`, `docs/curriculum_inputs/2_RGV_Birding_and_Biodiversity.pdf`, `tree_stewardship_journal.html`, `tree_stewardship_journal.js`, `tree_stewardship_journal.css`, `birding_biodiversity_bulletin.html`, `birding_biodiversity_bulletin.js`, `teks_lesson_plans.html`, `tree_stewardship.html`, `birding_biodiversity.html`, `subprojects/teks_forest_literacy/README.md`
*   **Status**: **APPROVED — 100% TTFS CURRICULUM FIDELITY & ZERO-PII COMPLIANT**

##### 1. Verbatim Integration of Finalized 9-Page TTFS Lesson Packets
*   **Lesson 1 (`1_RGV_Tracking_Tree_Health.pdf` — Grades K–12)**: Integrated the RGV cultural stewardship framework (*"Quinceañera of a Tree"* and student/teacher *padrinos* and *madrinas* across the 6 milestone checks: `Birthday/Baseline`, `1 Month`, `6 Months`, `1 Year + Padrino Hand-Off Note`, `18 Months`, `2 Years Quinceañera & Brindis Water Toast`), the dual 3-face visual rubric (`😊 Good / 😐 Medium / ☹️ Needs Improvement`) for both Tree Health and Soil Moisture, built-in student calculators for DBH ($\text{Circumference} \div 3.14$ at $4.5\text{ ft}$) and 6-step Pencil Method Height, the K–12 Modifications & Extensions matrix, and full Science/ELAR K–12 TEKS alignment tables.
*   **Lesson 2 (`2_RGV_Birding_and_Biodiversity.pdf` — Grades K–12)**: Integrated the official 10 RGV Bird Species Tally list (*Green Jay, Great-tailed Grackle, Cardinal, Plain Chachalaca, Great Kiskadee, White-winged Dove, Northern Mockingbird, Loggerhead Shrike, Buff-bellied Hummingbird, Ruby-throated Hummingbird* + *Mourning Dove*), the 8-part Bird Anatomy & *"Parts of a Cowboy"* field guide cards (`Crest, Beak, Neck & Throat, Wings, Belly, Tail, Legs, Feet`), the `Location (Tree Species)` column, and the High School `Relationship to Tree` ecological role tag (`Food, Shelter, Pollinator, Herbivore`).

##### 2. COPPA/FERPA Privacy & Client Portability
*   **Zero PII (Global Rule 1)**: All observations, *Padrino/Madrina* hand-off letters, and *Brindis* wishes are logged strictly at the classroom/team and tree-nickname level (`Rm 102 Padrinos`, `Live Oak (Bud)`) in client-side `localStorage` (`ttfs_tree_observations`, `ttfs_quinceanera_handoffs`, `ttfs_bulletin_logs_<campus>`, `ttfs_tree_stewardship_logs_<campus>`). Tree photo attachment prompts explicitly prohibit student faces.
*   **Zero Vendor Lock-In (Global Rule 2)**: 100% static HTML5/CSS3/ES6 JavaScript and self-contained PDF assets (`docs/curriculum_inputs/`), ready for offline PWA caching and direct transfer to Texas Trees Foundation (`dashboard.texastrees.org`).


---

#### [2026-11-29] 3D Living Tree Twin — Mature RGV Specimen Gaussian Splat, Pipe-Model Branch Skeleton & Wind Rig
*   **Auditor**: `frontend-analog-builder`, `cto-handoff-architect`, `privacy-compliance-auditor`, `qa-usability-tester` + Human Oversight
*   **Scope**: `living_tree_twin.html`, `living_tree_twin.css`, `living_tree_twin.js`, `data/living_tree_twins_data.js`, `scripts/tree_splat_skeleton_pipeline.py`, `docs/3D_Tree_Splat_Field_Capture_Guide.md`, `3d-vision.html`, `wind.html`, `montezuma_viewer.html`, `sw.js`
*   **Status**: **APPROVED — ZERO-PII, 100% STATIC HANDOFF-READY & OFFLINE CACHED**

##### 1. Technical Architecture & 4-Stage Reconstruction Pipeline (`living_tree_twin.*`, `scripts/tree_splat_skeleton_pipeline.py`)
*   **End-to-End Local Reconstruction & Skeletonization**: Implements a 4-stage digital arboriculture workflow (`01 · Cyan Splat Cloud`, `02 · Extracted Pipe-Model Branch Skeleton`, `03 · Static 3D Gaussian Splat`, `04 · Living RGV Wind Splat`) seeded with 4 mature Rio Grande Valley reference specimens (*Montezuma Bald Cypress* extracted directly from `assets/3d/montezuma_cypress/montezuma_cypress_old_growth.obj`, *Southern Live Oak*, *Texas Bur Oak*, and *Mexican Sycamore*, ~20,000 anisotropic splats and 98 topologically sorted Pipe-Model bones each).
*   **60 FPS WebGL1 Compatibility & Human-Analog UI**: Uses a 104-bone quaternion forward-kinematics wind solver (well within mobile iPad WebGL1 uniform limits), zero-allocation 2-pass Radix Counting Sort back-to-front Gaussian alpha compositing, tapered 6-sided 3D skeleton tubes, progressive disclosure (`Everyday Student View` vs. `Arborist & Physics View`), and an 8.5" × 11" `@media print` specimen sheet.

##### 2. COPPA/FERPA Privacy, UTRGV AI Governance & TTFS Portability
*   **Zero-PII Architecture (Global Rule 1 & Rule 3)**: Field capture protocol (`docs/3D_Tree_Splat_Field_Capture_Guide.md`) restricts walk-around video capture to mature UTRGV/municipal park reference trees or empty grounds with zero students/faces, enforces cylindrical turf-radius cropping (`--crop-radius`) in `scripts/tree_splat_skeleton_pipeline.py` (`ffmpeg` → `COLMAP` → `OpenSplat` locally on macOS), and processes dropped `.splat`/`.json` scans 100% locally in browser RAM with zero network upload.
*   **Turnkey Static Handoff (Global Rule 2)**: Packed into synchronous `data/living_tree_twins_data.js` (`window.LIVING_TREE_TWINS_DATA`, `1.63 MB`) and registered in `sw.js` (`PRECACHED_ASSETS`) so the entire 3D viewer operates offline on rural schoolyard tablets and transfers cleanly to Texas Trees Foundation static hosting (`dashboard.texastrees.org`).


---

#### [2026-11-30] RGV 4-County & Mid-Valley Family Nature Centers, *The Chachalaca* Journal & Long-Form Science Exploration Hub
*   **Auditor**: `cos-chief-of-staff`, `frontend-analog-builder`, `pedagogy-teks-trainer`, `privacy-compliance-auditor`, `cto-handoff-architect`, `qa-usability-tester` + Human Oversight
*   **Scope**: `rgv_nature_resources.html`, `rgv_nature_resources.css`, `rgv_nature_resources.js`, `sw.js`, `00-system/cos_cli.py`, and global navigation links across core dashboard and curriculum lab pages
*   **Status**: **APPROVED — 4-GATE LOOP CLOSED & FULLY COMPLIANT**

##### 1. Human-Analog Split-Screen Architecture & Hyper-Local Mid-Valley Priority (`rgv_nature_resources.*`)
*   **42/58 Human-Analog Split-Screen Workbench (Global Rule 4)**: Pairs a sticky left cartographic 4-county Rio Grande Valley SVG map (*Starr, Hidalgo, Willacy, and Cameron Counties* with a highlighted **Mid-Valley Core Halo** around **Donna, Weslaco, and Mercedes**) and live selected-site field dossier with a scrollable right resource directory.
*   **19 Family Nature Centers, Parks & Treescapes**: Ranks Mid-Valley priority stops first (*Estero Llano Grande State Park WBC*, *Frontera Audubon Thicket & Skaggs House*, and *Valley Nature Center* in Weslaco; *Llano Grande Lake & Arroyo Colorado Corridor* in Mercedes; *Donna Resaca Tracts & LRGV NWR Brush Corridors* in Donna; and *Santa Ana National Wildlife Refuge* 10 minutes west in Alamo), followed by sanctuaries across all 4 RGV counties (*Quinta Mazatlán, Edinburg Scenic Wetlands, Bentsen-RGV State Park, National Butterfly Center, Old Hidalgo Pumphouse, La Sal del Rey, Hugh Ramsey Nature Park / Harlingen Arroyo Colorado WBC, Resaca de la Palma State Park, Sabal Palm Sanctuary, Laguna Atascosa NWR, South Padre Island Birding & Nature Center, East Foundation / Port Mansfield Laguna Madre Nature Park,* and *Roma Bluffs WBC / Falcon State Park*).
*   ***The Chachalaca* Magazine Spotlight**: Connects students, parents, and teachers directly to ***The Chachalaca*** (official quarterly newsletter/magazine of the Rio Grande Valley Chapter of the Texas Master Naturalist program) alongside RGVCTMN (`rgvctmn.org`), South Texas Border Chapter (`stbctmn.org`), and Texas A&M AgriLife / TPWD Master Naturalist resources, framed with an encouraging student note explaining how to explore advanced wildlife photography and articles with family members.
*   **Two Long-Form Science & Natural History Compendiums**:
    *   *Compendium #1 (Living Biodiversity — 16 Curated Resources)*: **Entomology** (National Butterfly Center host plants, BAMONA county checklists, BugGuide, Texas A&M AgriLife CityBugs, OdonataCentral dragonflies, Xerces Society pollinators), **Botany & Native Treescapes** (NPSOT RGV Chapter, Texas A&M Forest Service *Trees of Texas* ID key, Lady Bird Johnson Wildflower Center, Texas Trees Foundation, USDA i-Tree Tools), and **Ornithology & Birding** (World Birding Center 9-site network, Cornell Lab Merlin Bird ID, eBird Live Hidalgo/Cameron Hotspots, Bird Academy, RGV Birding Festival).
    *   *Compendium #2 (Earth Systems & Young Scientist Labs — 13 Curated Resources)*: **Climate & Microclimates** (NOAA NWS Brownsville/RGV forecast office, NASA Climate Kids albedo/heat island labs, CoCoRaHS citizen rainfall network, U.S. Drought Monitor), **Water Cycles & Watersheds** (Arroyo Colorado Watershed Partnership, USGS Water Cycle & Transpiration diagrams in English/Spanish, TPWD Texas Aquatic Science resacas/estuaries, TWDB Kids Water Lab), and **Science Education** (UTRGV Agroecology & Hub of Prosperity Farm, Seek by iNaturalist, NASA/NSF GLOBE Program, TPWD Texas Nature Trackers BioBlitz, and direct links back to Cool Schools TEKS field labs).

##### 2. COPPA/FERPA Zero-PII Compliance, Print Fidelity & TTFS Portability
*   **Zero-PII Family Field Passport (Global Rule 1)**: The interactive *"Stamp Field Passport"* checklist stores visited park IDs strictly on the local device (`localStorage` key `ttfs_rgv_family_passport_v1`) with zero student names, logins, emails, or external telemetry.
*   **8.5" × 11" Letter Print Dossier & Offline PWA Caching (Global Rule 2)**: Includes `@media print` 8.5" × 11" US Letter refrigerator/clipboard formatting, strict ES6 IIFE encapsulation (`rgv_nature_resources.js`), zero inline `<script>` tags, `type="button"` on all buttons, and precaching in `sw.js` for turnkey deployment to `dashboard.texastrees.org`.


---

#### [2026-11-30] Agency-Model Shared Live Page & Site Feedback Board (Cloud Firestore `us-south1` + Offline Tablet Sync)
*   **Auditor**: `firestore-rules-author`, `cto-handoff-architect`, `privacy-compliance-auditor`, `frontend-analog-builder`, `qa-usability-tester` + Human Oversight
*   **Scope**: `site_feedback.css`, `site_feedback.js`, `config.js`, `firebase.json`, `.firebaserc`, `firestore.rules`, `firestore.indexes.json`, `sw.js`, and all 33 active Core Dashboard, Curriculum Lab, and 14 Partner Campus HTML pages
*   **Status**: **APPROVED — 4-GATE LOOP CLOSED, ZERO-PII HARDENED & HANDOFF-READY**

##### 1. Dedicated Agency-Model Cloud Architecture & Offline Fallback (`ttfs-cool-schools-hub`)
*   **Isolated Client-Transferable Project (Global Rule 2 — Handoff Mandate)**: Provisioned dedicated Firebase project `ttfs-cool-schools-hub` with Cloud Firestore `(default)` located in **Dallas, Texas (`us-south1`)** so operational ownership can be transferred directly to Texas Trees Foundation IT at contract closeout per `docs/handoff_and_maintenance_strategy.md` (§4 Agency Model) without touching any other UTRGV or developer projects.
*   **Zero-Bundler Static Portability & Rural Offline Queue**: `site_feedback.js` dynamically imports the official Modular Firebase Web SDK v11 (`gstatic.com`) inside a strict ES6 IIFE, falls back seamlessly to `localStorage` (`ttfs_coolschools_feedback_queue_v1` / `ttfs_coolschools_feedback_cache_v1`) when rural schoolyard tablets are offline, automatically flushes queued notes once connectivity resumes, supports 1-click CSV export, and hides cleanly during `@media print` 8.5" × 11" output.

##### 2. Hardened COPPA/FERPA Zero-PII Security Rules (`firestore.rules`)
*   **Server-Enforced Zero-PII & Schema Validation (Global Rule 1)**: Authored via `firestore-rules-author` with root default-deny (`allow read, write: if false;`) on all other paths and strict 10-field `hasOnly` + `hasAll` validation on `/page_feedback/{commentId}`. Both client pre-checks and server CEL regexes (`hasNoPii` with multiline normalization) block email addresses, SSNs, 10-digit phone numbers, and `student_id` strings, requiring role-based group labels (`TTFS Team`, `Donna ISD Educator`, `Mercedes ISD Educator`, `District Administrator`, `UTRGV Research Team`, `Community / Family Member`).
*   **RBAC Status Moderation & Self-Cleanup**: Enforces `createdAt == request.time` and `uidUnchanged()` on creation; restricts status updates (`open` / `resolved`) to verified `@utrgv.edu` or `@texastrees.org` moderators (`isProjectModerator()`); and permits note deletion only by verified moderators or the original authenticated session poster (`isDocOwner()`).


---

#### [2026-12-01] Standalone Subproject: Donna & Mercedes Neighborhood Development Age × Tree Ordinances × Canopy GIS Study
*   **Auditor**: Multi-Agent Research & GIS Swarm (`Municipal Ordinance & Land-Use Researcher`, `Geospatial Data Scientist & Grid Modeler`, `Civic Traffic & Open-Data Strategist`, `privacy-compliance-auditor`, `cto-handoff-architect`) + Human Oversight
*   **Scope**: `donna_mercedes_canopy_age_gis.html`, `donna_mercedes_canopy_age_gis.css`, `donna_mercedes_canopy_age_gis.js`, `subprojects/donna_mercedes_canopy_age_gis/` (`data/*`, `docs/*`, `figures/*`, `paper/*`, `briefing/*`, `scripts/build_canopy_age_gis.py`), `sw.js`
*   **Status**: **APPROVED — 100% ZERO-PII AGGREGATE GEOSPATIAL STUDY & STATIC HANDOFF-READY**

##### 1. Empirical Public Data Provenance & Zero-PII Aggregation (Global Rule 1)
*   **Zero Individual / Parcel PII**: All spatial polygons and tabular records are aggregated strictly at the **U.S. Census Block Group (`n = 64`)** and **`300m × 300m` (`9-hectare`) residential grid (`n = 621`)** levels derived from public U.S. Census ACS 5-Year (`B25035`, `B25034`, `B25001`, `B19013`), TIGERweb geometries, USGS MRLC NLCD (`2001–2021`), and USGS 4-band NAIP (`RGB + NIR`) orthoimagery. Zero homeowner names, street addresses, student records, or non-approved emails exist anywhere in the datasets or codebase.
*   **Standalone Modular Packaging (Global Rule 2)**: Packaged as a self-contained static web GIS application (`donna_mercedes_canopy_age_gis.html`) backed by synchronous `window.DONNA_MERCEDES_CANOPY_AGE` (`subprojects/donna_mercedes_canopy_age_gis/data/donna_mercedes_canopy_age_data.js`) and cached in `sw.js` so it operates without cluttering the K–12 student navigation bar and transfers cleanly to standard static hosting.

##### 2. Parcel-Level (`22,467` Lots), `1m` Canopy Height, Winter Storm Uri Freeze & Collective GIS Context Upgrade (`[2026-12-01]`)
*   **Zero-PII Cadastral Sanitization (Global Rule 1)**: Ingested `22,467` urban/residential parcel boundaries (`15,697` Donna; `6,770` Mercedes) from public TxGIO StratMap 2026 Hidalgo County (`FIPS 48215`) land parcels using strict column-whitelist extraction (`YEAR_BUILT`, `STATE_CD`, geometry, and subdivision rollup name where `N >= 8` lots, grouping smaller plats as `MINOR PLAT / UNPLATTED`). Owner names, mailing addresses, street house numbers, and appraisal account IDs were never loaded or exported; sequential anonymous IDs (`D-00001..`, `M-00001..`) are used exclusively.
*   **1m Remote Sensing & Collective GIS Stack (Global Rule 2 & Rule 3)**: Fused Meta/WRI `1m` Global Canopy Height + USGS 3DEP LiDAR, `2020 vs. 2024` `0.60m` USDA NAIP 4-band Winter Storm Uri crown change, `557` USDA NRCS SSURGO soil polygons, `714` HCID #1/#9 irrigation canals/resacas/HCDD1 ditches, `21` overhead power corridors, and `14` `500m` Cool Schools walksheds into static client-side JS/PNG/GeoJSON bundles, accompanied by `.docx` manuscripts and the printable `8.5" × 11"` `Donna_Mercedes_Cool_Lot_Ordinance_Brief.html`.

---

#### [2026-12-01] Standalone Subproject: Lunar Heights (Donna, TX) `0.60m` Individual Tree Crown, Species Guild & Google/Gemini Visual Arborist Pilot
*   **Auditor**: `agroecology-gis-modeler`, `frontend-analog-builder`, `privacy-compliance-auditor`, `cto-handoff-architect` + Human Oversight
*   **Scope**: `lunar_heights_arborist_pilot.html`, `lunar_heights_arborist_pilot.css`, `lunar_heights_arborist_pilot.js`, `subprojects/lunar_heights_visual_arborist/` (`data/*`, `figures/*`, `scripts/*`), `sw.js`
*   **Status**: **APPROVED — ZERO-PII, ZERO VENDOR LOCK-IN & GOOGLE MAPS / UTRGV AI COMPLIANT**
*   **Zero-PII & Zero Vendor Lock-In (Global Rules 1 & 2)**: Segments `425` individual tree crowns across `166` anonymized Lunar Heights lots (`D-xxxxx`) at `0.60m` NAIP + `1m` CHM + Sentinel-2 phenology resolution (`0.67 MB` static bundle with built-in zero-key 2D & 3D viewers). Optional Google Maps Platform (`Maps JS API`, `Map3DElement`, `StreetViewPanorama`, `Solar API`) and Gemini (`gemini-4-hydrogen`, `store: false`) features accept runtime `sessionStorage` keys only (never hardcoded, never cached `>30` days, never used for ML training, and gated by mandatory human arborist confirmation per Global Rule 3).

---

#### [2026-12-03] Expanded Census ACS, CDC PLACES Health, Landsat 8/9 Summer `°F` Layer & Dual-Screen ArcGIS Starter Vault
*   **Auditor**: `agroecology-gis-modeler`, `frontend-analog-builder`, `privacy-compliance-auditor`, `cto-handoff-architect` + Human Oversight
*   **Scope**: `arcgis_bootcamp_donna_mercedes.html`, `arcgis_bootcamp_donna_mercedes.css`, `arcgis_bootcamp_donna_mercedes.js`, `subprojects/arcgis_starter_pack/`, `subprojects/donna_mercedes_canopy_age_gis/scripts/build_census_health_lst_enrichment.py`, `donna_mercedes_canopy_age_gis.html/js`, `sw.js`
*   **Status**: **APPROVED — 100% ZERO-PII AGGREGATE DEMOGRAPHICS & PORTABLE OGC/SHAPEFILE VAULT**
*   **Zero-PII & Open-Standard Portability (Global Rules 1 & 2)**: Enriches all `64` Donna & Mercedes Census Block Groups (`93,918` residents) strictly with aggregate U.S. Census ACS 5-Year (`B01001`, `B03003`, `B25003`, `B25024`, `C17002`, `C16002`, `B08201`, `C24030`), `CDC PLACES` tract health rates, and USGS Landsat 8/9 peak-summer Surface Temperature (`°F`), packaged into open OGC GeoPackage (`Donna_Mercedes_CoolSchools_Master.gpkg`) and ESRI Shapefile `.zip` archives alongside a dual-screen, zero-PII `localStorage` ArcGIS training portal.

---

#### [2026-12-03] Campus iPad & Phone Nature Photography Field Kit Procurement Spec & PO Calculator (TTFS / 14 Campuses)
*   **Auditor**: `pedagogy-teks-trainer`, `print-dossier-publisher`, `privacy-compliance-auditor`, `cto-handoff-architect` + Human Oversight
*   **Scope**: `print_media/Campus_iPad_Phone_Nature_Photo_Kit.html`, `print_media/campus_photo_kit.js`, `campus_photo_kit_sourcing.html`, `campus_photo_kit_sourcing.css`, `campus_photo_kit_sourcing.js`, `docs/Campus_iPad_Phone_Biodiversity_Photo_Kit_TTFS.md`, `docs/Campus_iPad_Phone_Biodiversity_Photo_Kit_TTFS.docx`, `print_media/iNaturalist_Campus_Activation_One_Pager.html`, `biodiversity.html`, `teks_lesson_plans.html`, `sw.js`
*   **Status**: **APPROVED — 100% COPPA/FERPA ZERO-PII & PORTABLE STATIC PRINT/PO MODULE**
*   **Zero-PII Classroom Camera Protocol & Portability (Global Rules 1 & 2)**: Specifies rugged-case-safe optical hardware (local Wi-Fi microscope wands requiring zero internet/student accounts, screw-tension macro clamps, fence-mounted bird telephotos, and 5 mm grid bug cups) paired strictly with zero-login *Seek by iNaturalist* + *Merlin Bird ID* and a mandatory laminated lid rule prohibiting student faces or name badges. Delivered as a self-contained `8.5" × 11"` printable HTML/ES6 module with client-side Purchase-Order CSV export and downloadable `.docx` procurement memo.

---

#### [2026-12-07] 4-County RGV Nature Centers, BioBlitz Projects & 610-School K–12 iNaturalist Census Explorer
*   **Auditor**: `agroecology-gis-modeler`, `district-data-steward`, `frontend-analog-builder`, `privacy-compliance-auditor`, `cto-handoff-architect` + Human Oversight
*   **Scope**: `rgv_inat_bioblitz_schools.html`, `rgv_inat_bioblitz_schools.css`, `rgv_inat_bioblitz_schools.js`, `subprojects/rgv_inat_bioblitz_schools/` (`data/*`, `scripts/*`, `RGV_BIOBLITZ_PLAYBOOK_NOTES.md`), `docs/RGV_BioBlitz_and_K12_Schools_iNaturalist_Report.docx`, `biodiversity.html`, `rgv_nature_resources.html`, `sw.js`
*   **Status**: **APPROVED — 100% ZERO-PII AGGREGATE BIODIVERSITY CENSUS & PORTABLE STATIC GIS**
*   **Zero-PII & Open Portability (Global Rules 1 & 2)**: Aggregates public `api.inaturalist.org/v1` biodiversity metrics strictly at the campus (`<=220m` pinpoint, non-obscured), park (`31` RGV hotspots), and project (`40` RGV BioBlitzes) levels across all `610` deduplicated K–12 schools in Hidalgo, Cameron, Starr, and Willacy counties. Zero `user.login`, `user.name`, individual `user.id`, or photo attribution strings are stored anywhere on disk; packaged as a zero-API-key static Leaflet/Canvas split-screen explorer with CSV and `.docx` exports.
