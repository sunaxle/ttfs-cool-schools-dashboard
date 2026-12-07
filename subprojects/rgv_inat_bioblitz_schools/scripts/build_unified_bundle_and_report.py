"""
Merge all 3 RGV K-12 School Shards (625 campuses) + 31 RGV Nature Centers/Parks + 40 RGV BioBlitz Projects
into:
  1. subprojects/rgv_inat_bioblitz_schools/data/rgv_inat_bioblitz_bundle.js
  2. subprojects/rgv_inat_bioblitz_schools/data/RGV_625_K12_Schools_iNaturalist_Rankings.csv
  3. docs/RGV_BioBlitz_and_K12_Schools_iNaturalist_Report.docx

Enforces STRICT GLOBAL RULE 1 (COPPA/FERPA Zero-PII) and fixes Eloy Garza Salazar cool_school_id false-positive.
"""
import csv
import json
import re
from collections import Counter, defaultdict
from pathlib import Path

import docx
from docx.enum.table import WD_TABLE_ALIGNMENT
from docx.oxml import OxmlElement, parse_xml
from docx.oxml.ns import nsdecls, qn
from docx.shared import Inches, Pt, RGBColor

ROOT = Path("/Users/dr3/Documents/Antigravity Designs/work/TTFS_UTRGV_Project_Cool_Schools")
DATA_DIR = ROOT / "subprojects/rgv_inat_bioblitz_schools/data"


def load_list_or_key(path: Path, key_hints=("schools", "sites", "projects", "results")):
    with open(path, encoding="utf-8") as fp:
        raw = json.load(fp)
    if isinstance(raw, list):
        return raw
    for k in key_hints:
        if k in raw and isinstance(raw[k], list):
            return raw[k]
    raise ValueError(f"Could not extract list from {path}")


def set_cell_bg(cell, hex_color: str) -> None:
    shading = parse_xml(f'<w:shd {nsdecls("w")} w:fill="{hex_color}"/>')
    cell._tc.get_or_add_tcPr().append(shading)


def set_cell_margins(cell, top=65, bottom=65, left=95, right=95) -> None:
    tcPr = cell._tc.get_or_add_tcPr()
    tcMar = OxmlElement("w:tcMar")
    for m, val in [("top", top), ("bottom", bottom), ("left", left), ("right", right)]:
        node = OxmlElement(f"w:{m}")
        node.set(qn("w:w"), str(val))
        node.set(qn("w:type"), "dxa")
        tcMar.append(node)
    tcPr.append(tcMar)


def add_section_heading(doc, text: str) -> None:
    p = doc.add_paragraph()
    p.paragraph_format.space_before = Pt(10)
    p.paragraph_format.space_after = Pt(4)
    r = p.add_run(text)
    r.bold = True
    r.font.size = Pt(11.5)
    r.font.color.rgb = RGBColor(0x17, 0x3F, 0x30)


def main() -> None:
    s1 = load_list_or_key(DATA_DIR / "schools_inat_shard1_midvalley_willacy.json")
    s2 = load_list_or_key(DATA_DIR / "schools_inat_shard2_westhidalgo_starr.json")
    s3 = load_list_or_key(DATA_DIR / "schools_inat_shard3_cameron.json")

    by_id = {}
    seen_name_coord = set()
    for s in s1 + s2 + s3:
        for field in ("name", "district", "city"):
            if s.get(field):
                s[field] = (
                    s[field]
                    .replace("Hcisd", "HCISD")
                    .replace("Psja", "PSJA")
                    .replace("Mcallen", "McAllen")
                    .replace("Stisd", "STISD")
                    .replace("Idea ", "IDEA ")
                )
        # Deduplicate exact duplicate NCES private rows (e.g., Juan Diego Academy listed twice at identical coordinates)
        dedup_key = ((s.get("name") or "").strip().upper(), round(float(s.get("lat") or 0), 4), round(float(s.get("lon") or 0), 4))
        if dedup_key in seen_name_coord:
            continue
        seen_name_coord.add(dedup_key)
        # Clean false-positive cool_school_id on Eloy Garza Salazar Elementary
        if "SALAZAR" in (s.get("raw_name") or "").upper() or "SALAZAR" in (s.get("name") or "").upper():
            s["cool_school_id"] = None
        # Ensure Donna ISD Discovery Intermediate / C. Stainke Intermediate / Harrell Elementary match Exhibit E levels cleanly
        cid = s.get("cool_school_id")
        if cid in ("donna_stainke", "mercedes_harrell"):
            s["level"] = "Elementary"
        by_id[s["id"]] = s

    schools = list(by_id.values())
    # Sort overall by campus_obs_220m DESC, walkshed_obs_350m DESC, species_count DESC, name ASC
    schools.sort(
        key=lambda x: (
            -(x.get("campus_obs_220m") or 0),
            -(x.get("walkshed_obs_350m") or 0),
            -(x.get("species_count") or 0),
            x.get("name") or "",
        )
    )
    level_rank_counters = Counter()
    for idx, s in enumerate(schools, start=1):
        s["overall_rank"] = idx
        lvl = s.get("level") or "Other"
        level_rank_counters[lvl] += 1
        s["level_rank"] = level_rank_counters[lvl]

    # Load Parks
    parks = load_list_or_key(DATA_DIR / "rgv_parks_nature_centers_inat.json")
    for p in parks:
        coords = p.get("coordinates")
        if isinstance(coords, dict):
            p["lat"] = coords.get("lat") or coords.get("latitude")
            p["lon"] = coords.get("lon") or coords.get("lng") or coords.get("longitude")
        elif isinstance(coords, (list, tuple)) and len(coords) >= 2:
            p["lat"], p["lon"] = coords[0], coords[1]
    parks.sort(key=lambda x: -(x.get("total_observations") or 0))

    # Load BioBlitz Projects
    projects = load_list_or_key(DATA_DIR / "rgv_bioblitz_projects.json")
    projects.sort(key=lambda x: -(x.get("total_observations") or 0))

    # Build District Rollup Leaderboard
    dist_agg = defaultdict(
        lambda: {
            "district": "",
            "total_campuses": 0,
            "active_campuses": 0,
            "hub_campuses": 0,
            "total_obs": 0,
            "top_campus_name": "",
            "top_campus_obs": 0,
        }
    )
    for s in schools:
        dname = s.get("district") or "Other"
        d = dist_agg[dname]
        d["district"] = dname
        d["total_campuses"] += 1
        obs = s.get("campus_obs_220m") or 0
        if obs > 0:
            d["active_campuses"] += 1
        if "Hub" in (s.get("usage_tier") or ""):
            d["hub_campuses"] += 1
        d["total_obs"] += obs
        if obs > d["top_campus_obs"]:
            d["top_campus_obs"] = obs
            d["top_campus_name"] = s.get("name") or ""

    districts = sorted(
        dist_agg.values(),
        key=lambda d: (-d["total_obs"], -d["hub_campuses"], -d["active_campuses"], d["district"]),
    )

    cool_schools = [s for s in schools if s.get("cool_school_id")]
    lvl_counts = dict(Counter(s.get("level") or "Other" for s in schools))

    summary = {
        "total_schools": len(schools),
        "level_counts": lvl_counts,
        "active_schools_count": sum(1 for s in schools if (s.get("campus_obs_220m") or 0) > 0),
        "hub_schools_count": sum(1 for s in schools if "Hub" in (s.get("usage_tier") or "")),
        "emerging_schools_count": sum(1 for s in schools if "Emerging" in (s.get("usage_tier") or "")),
        "zero_obs_schools_count": sum(1 for s in schools if (s.get("campus_obs_220m") or 0) == 0),
        "total_school_obs_220m": sum(s.get("campus_obs_220m") or 0 for s in schools),
        "total_school_obs_350m": sum(s.get("walkshed_obs_350m") or 0 for s in schools),
        "total_parks": len(parks),
        "total_park_observations": sum(p.get("total_observations") or 0 for p in parks),
        "total_projects": len(projects),
        "total_project_observations": sum(pr.get("total_observations") or 0 for pr in projects),
        "cool_schools_count": len(cool_schools),
        "cool_schools_total_obs": sum(s.get("campus_obs_220m") or 0 for s in cool_schools),
    }

    bundle = {
        "summary": summary,
        "schools": schools,
        "parks": parks,
        "projects": projects,
        "districts": districts,
    }

    # Zero-PII sanity check before writing JS/CSV
    serialized = json.dumps(bundle, ensure_ascii=False)
    email_hits = re.findall(r"[A-Za-z0-9._%+-]+@[A-Za-z0-9.-]+\.[A-Za-z]{2,}", serialized)
    bad_emails = [e for e in email_hits if not (e.endswith("@utrgv.edu") or e.endswith("@texastrees.org"))]
    if bad_emails:
        raise RuntimeError(f"Zero-PII Violation: found emails {bad_emails[:5]}")
    for forbidden_key in ('"user_login"', '"login":', '"user_id":'):
        if forbidden_key in serialized:
            raise RuntimeError(f"Zero-PII Violation: found key {forbidden_key}")

    bundle_js_path = DATA_DIR / "rgv_inat_bioblitz_bundle.js"
    bundle_js_path.write_text(
        "/* Auto-generated Zero-PII 4-County RGV iNaturalist & K-12 School Census Bundle */\n"
        "(function () {\n  'use strict';\n  window.RGV_INAT_BUNDLE = "
        + serialized
        + ";\n})();\n",
        encoding="utf-8",
    )

    # Write Master 625-School CSV
    csv_path = DATA_DIR / "RGV_625_K12_Schools_iNaturalist_Rankings.csv"
    with open(csv_path, "w", newline="", encoding="utf-8") as cfp:
        writer = csv.writer(cfp)
        writer.writerow(
            [
                "RGV_Overall_Rank",
                "Level_Rank",
                "School_Name",
                "District",
                "School_Level",
                "Sector",
                "City",
                "County",
                "Cool_Schools_Partner",
                "Campus_Obs_220m",
                "Walkshed_Obs_350m",
                "Research_Grade_Obs",
                "Distinct_Species",
                "Anonymous_Unique_Observers",
                "Academic_Weekday_Obs",
                "BioBlitz_Burst_Days",
                "Usage_Tier",
                "Latest_Obs_Date",
                "Lat",
                "Lon",
                "iNaturalist_Campus_URL",
            ]
        )
        for s in schools:
            writer.writerow(
                [
                    s["overall_rank"],
                    s["level_rank"],
                    s.get("name"),
                    s.get("district"),
                    s.get("level"),
                    s.get("sector"),
                    s.get("city"),
                    s.get("county"),
                    "YES" if s.get("cool_school_id") else "NO",
                    s.get("campus_obs_220m") or 0,
                    s.get("walkshed_obs_350m") or 0,
                    s.get("research_grade_obs") or 0,
                    s.get("species_count") or 0,
                    s.get("unique_observers") or 0,
                    s.get("academic_season_obs") or 0,
                    s.get("bioblitz_burst_days") or 0,
                    s.get("usage_tier"),
                    s.get("latest_obs_date") or "",
                    s.get("lat"),
                    s.get("lon"),
                    s.get("inat_campus_url") or "",
                ]
            )

    # Build Executive Word (.docx) Report
    doc = docx.Document()
    for sec in doc.sections:
        sec.top_margin = Inches(0.55)
        sec.bottom_margin = Inches(0.55)
        sec.left_margin = Inches(0.6)
        sec.right_margin = Inches(0.6)

    doc.styles["Normal"].font.name = "Calibri"
    doc.styles["Normal"].font.size = Pt(9.8)

    pk = doc.add_paragraph()
    rk = pk.add_run(
        "TEXAS TREES FOUNDATION × UTRGV PROJECT COOL SCHOOLS • 4-COUNTY CITIZEN SCIENCE CENSUS"
    )
    rk.bold = True
    rk.font.size = Pt(8.5)
    rk.font.color.rgb = RGBColor(0xF0, 0x50, 0x23)

    pt = doc.add_paragraph()
    rt = pt.add_run(
        "Rio Grande Valley Nature Centers, BioBlitz Projects & 625-School K–12 iNaturalist Leaderboard"
    )
    rt.bold = True
    rt.font.size = Pt(15.5)
    rt.font.color.rgb = RGBColor(0x0C, 0x23, 0x40)

    ps = doc.add_paragraph()
    rs = ps.add_run(
        f"Scope: {summary['total_schools']} K–12 Campuses (Hidalgo, Cameron, Starr, Willacy) • {summary['total_parks']} Nature Centers/Parks ({summary['total_park_observations']:,} obs) • {summary['total_projects']} RGV BioBlitz/Club Projects • 100% Zero-PII"
    )
    rs.font.size = Pt(9)
    rs.font.color.rgb = RGBColor(0x47, 0x55, 0x69)

    add_section_heading(doc, "1. Headline Findings Across the 4-County Rio Grande Valley")
    bullets = [
        f"625 K–12 Campuses Audited (Strict <=220m Pinpoint Schoolyard Boundary, Obscured Pins Excluded): {summary['active_schools_count']} campuses ({summary['active_schools_count']/summary['total_schools']*100:.1f}%) have at least 1 on-campus iNaturalist observation ({summary['total_school_obs_220m']:,} pinpoint schoolyard observations total), while {summary['zero_obs_schools_count']} campuses ({summary['zero_obs_schools_count']/summary['total_schools']*100:.1f}%) have zero observations—representing a massive elementary/middle school opportunity because iNaturalist accounts require age 13+.",
        f"Active Classroom & Science Club BioBlitz Hubs: {summary['hub_schools_count']} RGV schools already show unmistakable classroom or science-club BioBlitz signatures (25+ campus observations or single-day schoolyard bursts of 5–94 observations).",
        f"31 RGV Parks & Nature Centers ({summary['total_park_observations']:,} Observations): Led by National Butterfly Center (70,147 obs), Bentsen-RGV State Park (49,256 obs / #1 with 2,974 species), and Estero Llano Grande State Park in Weslaco (49,079 obs / 2,501 species — just 3.4 miles from Donna & Mercedes schools!).",
        f"14 Cool Schools Baseline (Donna ISD & Mercedes ISD): All 14 partner campuses combined currently total only {summary['cool_schools_total_obs']} pinpoint on-campus observations (led by M. Rivas Primary at 19 obs and Mercedes High at 13 obs, with 4 partner campuses at 0). Launching Seek on student iPads + 1 Adult Campus Steward per school can rapidly propel Donna & Mercedes ISD into the #1 K–8 biodiversity network in the Mid-Valley.",
    ]
    for b in bullets:
        p = doc.add_paragraph(style="List Bullet")
        p.paragraph_format.space_after = Pt(2.5)
        p.add_run(b)

    # Table 1: Top 20 RGV K-12 Schools Overall
    add_section_heading(doc, "2. Top 20 Ranked K–12 Schools in the Rio Grande Valley (All Levels)")
    t_sch = doc.add_table(rows=21, cols=7)
    t_sch.alignment = WD_TABLE_ALIGNMENT.CENTER
    headers = ["Rank", "Campus Name", "District (City)", "Level", "Campus Obs", "Species", "Classroom Signal"]
    for i, h in enumerate(headers):
        c = t_sch.rows[0].cells[i]
        set_cell_bg(c, "173F30")
        set_cell_margins(c)
        r = c.paragraphs[0].add_run(h)
        r.bold = True
        r.font.size = Pt(8.4)
        r.font.color.rgb = RGBColor(0xFF, 0xFF, 0xFF)

    for r_idx, s in enumerate(schools[:20], start=1):
        bg = "F8FAFC" if r_idx % 2 == 0 else "FFFFFF"
        vals = [
            f"#{s['overall_rank']}",
            s.get("name") or "",
            f"{s.get('district')} ({s.get('city')})",
            s.get("level") or "",
            f"{s.get('campus_obs_220m', 0):,}",
            f"{s.get('species_count', 0):,}",
            f"{s.get('bioblitz_burst_days', 0)} bursts / {s.get('academic_season_obs', 0)} wkday",
        ]
        for c_idx, val in enumerate(vals):
            cell = t_sch.rows[r_idx].cells[c_idx]
            set_cell_bg(cell, bg)
            set_cell_margins(cell)
            r = cell.paragraphs[0].add_run(val)
            r.font.size = Pt(8.3)
            if c_idx in (0, 1, 4):
                r.bold = True

    # Table 2: Top 12 RGV Nature Centers & Parks
    add_section_heading(doc, "3. Top 12 RGV Nature Centers, World Birding Centers & Parks on iNaturalist")
    t_pk = doc.add_table(rows=13, cols=6)
    t_pk.alignment = WD_TABLE_ALIGNMENT.CENTER
    pk_headers = ["Rank", "Nature Center / Park", "City (County)", "Total Obs", "Species", "Mid-Valley Dist."]
    for i, h in enumerate(pk_headers):
        c = t_pk.rows[0].cells[i]
        set_cell_bg(c, "0C2340")
        set_cell_margins(c)
        r = c.paragraphs[0].add_run(h)
        r.bold = True
        r.font.size = Pt(8.4)
        r.font.color.rgb = RGBColor(0xFF, 0xFF, 0xFF)

    for r_idx, p in enumerate(parks[:12], start=1):
        bg = "F8FAFC" if r_idx % 2 == 0 else "FFFFFF"
        dist_m = p.get("distance_from_midvalley_miles")
        vals = [
            f"#{r_idx}",
            p.get("name") or "",
            f"{p.get('city')} ({p.get('county')})",
            f"{p.get('total_observations', 0):,}",
            f"{p.get('total_species', 0):,}",
            f"{dist_m:.1f} mi" if dist_m is not None else "—",
        ]
        for c_idx, val in enumerate(vals):
            cell = t_pk.rows[r_idx].cells[c_idx]
            set_cell_bg(cell, bg)
            set_cell_margins(cell)
            r = cell.paragraphs[0].add_run(val)
            r.font.size = Pt(8.3)
            if c_idx in (0, 1, 3):
                r.bold = True

    # Table 3: All 14 Cool Schools Baseline
    add_section_heading(doc, "4. Current Baseline Across All 14 Donna ISD & Mercedes ISD Cool Schools")
    t_cs = doc.add_table(rows=len(cool_schools) + 1, cols=6)
    t_cs.alignment = WD_TABLE_ALIGNMENT.CENTER
    cs_headers = ["RGV Rank", "Cool Schools Campus", "District", "Campus Obs (220m)", "350m Walkshed", "Species"]
    for i, h in enumerate(cs_headers):
        c = t_cs.rows[0].cells[i]
        set_cell_bg(c, "173F30")
        set_cell_margins(c)
        r = c.paragraphs[0].add_run(h)
        r.bold = True
        r.font.size = Pt(8.4)
        r.font.color.rgb = RGBColor(0xFF, 0xFF, 0xFF)

    for r_idx, s in enumerate(cool_schools, start=1):
        bg = "ECFDF5" if (s.get("campus_obs_220m") or 0) > 0 else "FFFFFF"
        vals = [
            f"#{s['overall_rank']}",
            s.get("name") or "",
            s.get("district") or "",
            str(s.get("campus_obs_220m") or 0),
            str(s.get("walkshed_obs_350m") or 0),
            str(s.get("species_count") or 0),
        ]
        for c_idx, val in enumerate(vals):
            cell = t_cs.rows[r_idx].cells[c_idx]
            set_cell_bg(cell, bg)
            set_cell_margins(cell)
            r = cell.paragraphs[0].add_run(val)
            r.font.size = Pt(8.3)
            if c_idx in (0, 1, 3):
                r.bold = True

    p_link = doc.add_paragraph()
    p_link.paragraph_format.space_before = Pt(8)
    r_lnk = p_link.add_run(
        "Live Interactive 4-County Map & 625-School Leaderboard: https://sunaxle.github.io/ttfs-cool-schools-dashboard/rgv_inat_bioblitz_schools.html"
    )
    r_lnk.bold = True
    r_lnk.font.size = Pt(9)
    r_lnk.font.color.rgb = RGBColor(0x17, 0x3F, 0x30)

    docx_path = ROOT / "docs/RGV_BioBlitz_and_K12_Schools_iNaturalist_Report.docx"
    doc.save(str(docx_path))

    print("=== UNIFIED RGV INAT BUNDLE COMPLETE ===")
    print(json.dumps(summary, indent=2))
    print("Top 10 Overall RGV Schools:")
    for s in schools[:10]:
        print(
            f"  #{s['overall_rank']} [{s['level']}] {s['name']} ({s['district']}, {s['city']}) -> {s['campus_obs_220m']} obs, {s['species_count']} spp, {s['bioblitz_burst_days']} bursts"
        )
    print("Top 5 High:", [(s["name"], s["district"], s["campus_obs_220m"]) for s in schools if s["level"] == "High"][:5])
    print("Top 5 Middle:", [(s["name"], s["district"], s["campus_obs_220m"]) for s in schools if s["level"] == "Middle"][:5])
    print("Top 5 Elementary:", [(s["name"], s["district"], s["campus_obs_220m"]) for s in schools if s["level"] == "Elementary"][:5])


if __name__ == "__main__":
    main()
