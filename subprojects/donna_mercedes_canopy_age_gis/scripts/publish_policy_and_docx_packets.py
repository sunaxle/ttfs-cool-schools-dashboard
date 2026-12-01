#!/usr/bin/env python3
"""
Municipal Policy Brief & Academic DOCX Packet Publisher
Donna & Mercedes Neighborhood Age × Tree Ordinances × Canopy GIS Study
UTRGV Agroecology & Resilient Food Systems × Texas Trees Foundation (Project Cool Schools)

Generates:
1. subprojects/donna_mercedes_canopy_age_gis/paper/Donna_Mercedes_Neighborhood_Age_Ordinance_Canopy_Paper.docx
2. subprojects/donna_mercedes_canopy_age_gis/briefing/Donna_Mercedes_Parcel_1m_Geodesign_and_Discoveries_Briefing.docx

Zero-PII & Approved-Domain Compliant. Run via:
  /Users/dr3/.local/bin/uv run --with python-docx python3 subprojects/donna_mercedes_canopy_age_gis/scripts/publish_policy_and_docx_packets.py
"""

import os
import re
from pathlib import Path
from docx import Document
from docx.shared import Inches, Pt, RGBColor
from docx.enum.text import WD_ALIGN_PARAGRAPH
from docx.enum.table import WD_TABLE_ALIGNMENT, WD_ALIGN_VERTICAL
from docx.oxml import OxmlElement, parse_xml
from docx.oxml.ns import nsdecls, qn

# Brand Palette (UTRGV Navy & Texas Trees Foundation Forest Green)
NAVY_HEX = "0C2340"
FOREST_HEX = "1B4D3E"
SLATE_HEX = "334155"
MUTED_HEX = "52606D"
TEXT_HEX = "1A202C"
ZEBRA_HEX = "F4F7F6"
CALLOUT_BG_HEX = "EEF5F2"
BANNER_ACCENT_HEX = "C85A17"  # Subtle UTRGV copper-orange rule accent
BORDER_HEX = "CBD5E1"
CODE_BG_HEX = "F1F5F9"

NAVY_RGB = RGBColor(0x0C, 0x23, 0x40)
FOREST_RGB = RGBColor(0x1B, 0x4D, 0x3E)
SLATE_RGB = RGBColor(0x33, 0x41, 0x55)
MUTED_RGB = RGBColor(0x52, 0x60, 0x6D)
TEXT_RGB = RGBColor(0x1A, 0x20, 0x2C)
WHITE_RGB = RGBColor(0xFF, 0xFF, 0xFF)

SUBPROJECT_DIR = Path(__file__).resolve().parent.parent

# Rich Academic Captions for Paper Figures
RICH_FIGURE_CAPTIONS = {
    "fig1_donna_mercedes_age_cohorts.png": (
        "Figure 1. Residential Neighborhood Development Age Cohorts Across Donna and Mercedes, Texas (1904–2026). "
        "Sub-tract 300m × 300m residential grid disaggregation (n = 621 populated grids across 61 core Hidalgo County "
        "Census Block Groups; 30,073 housing units) fusing U.S. Census ACS B25035/B25034 decade housing distributions "
        "with six historical epochs of USGS NLCD Imperviousness (2001–2021) and post-2021 NAIP reflectance."
    ),
    "fig2_donna_mercedes_tree_canopy.png": (
        "Figure 2. High-Resolution Woody Tree Canopy Cover (%) Derived from 4-Band USGS NAIP (RGB + NIR, ~2.8m GSD). "
        "Two-stage photosynthetic NDVI (≥0.18) and 3D woody crown-shadow texture segmentation resolves the 30m Landsat "
        "NLCD zero-clamping bias (1.01% NLCD mean vs. 12.87% calibrated NAIP mean; verified within 0.55% of 14 Cool Schools ground-truth parcels)."
    ),
    "fig3_bivariate_gap_hotspot_map.png": (
        "Figure 3. Bivariate Neighborhood Age × Canopy Policy Typology & Chronic Canopy Gap Hotspots (T1–T5). "
        "Type 3 Chronic Canopy Gaps (≥20 yrs old, <8.0% canopy; n = 161 cells, 25.9%) outnumber Type 2 Young Sapling Lag "
        "grids (<12 yrs old, <8.0% canopy; n = 41 cells, 6.6%) by 3.93-to-1, clustering along 1990s mass-graded corridors and school walksheds."
    ),
    "fig4_canopy_vs_age_trajectory_chart.png": (
        "Figure 4. Residential Woody Canopy Maturation Trajectory and Post-20-Year Bifurcation Curve. "
        "While median canopy rises modestly from 7.66% (<12 yrs) to 13.07% (35+ yrs; r = +0.1191, p = 0.00286), neighborhoods "
        "older than 20 years bifurcate sharply between Type 1 Mature Canopy Havens (22.79% mean) and Type 3 Chronic Gaps (3.91% mean; peak 37.8% failure in 1991–2001 cohort)."
    ),
}


def set_cell_background(cell, hex_color: str):
    tcPr = cell._tc.get_or_add_tcPr()
    shd = parse_xml(f'<w:shd {nsdecls("w")} w:fill="{hex_color}"/>')
    tcPr.append(shd)


def set_cell_margins(cell, top=100, bottom=100, left=140, right=140):
    tcPr = cell._tc.get_or_add_tcPr()
    tcMar = OxmlElement("w:tcMar")
    for side, val in (("top", top), ("bottom", bottom), ("left", left), ("right", right)):
        node = OxmlElement(f"w:{side}")
        node.set(qn("w:w"), str(val))
        node.set(qn("w:type"), "dxa")
        tcMar.append(node)
    tcPr.append(tcMar)


def set_table_borders(table, border_color=BORDER_HEX, header_bottom_color=FOREST_HEX):
    tblPr = table._tbl.tblPr
    borders = parse_xml(
        f'<w:tblBorders {nsdecls("w")}>'
        f'  <w:top w:val="single" w:sz="6" w:space="0" w:color="{header_bottom_color}"/>'
        f'  <w:bottom w:val="single" w:sz="8" w:space="0" w:color="{header_bottom_color}"/>'
        f'  <w:insideH w:val="single" w:sz="4" w:space="0" w:color="{border_color}"/>'
        f'  <w:insideV w:val="single" w:sz="4" w:space="0" w:color="{border_color}"/>'
        f'  <w:left w:val="none"/>'
        f'  <w:right w:val="none"/>'
        f"</w:tblBorders>"
    )
    tblPr.append(borders)


def set_row_cant_split(row):
    trPr = row._tr.get_or_add_trPr()
    trPr.append(OxmlElement("w:cantSplit"))


def set_repeat_table_header(row):
    trPr = row._tr.get_or_add_trPr()
    trPr.append(OxmlElement("w:tblHeader"))


def add_paragraph_bottom_border(paragraph, color_hex=FOREST_HEX, sz="12"):
    pPr = paragraph._p.get_or_add_pPr()
    pBdr = parse_xml(
        f'<w:pBdr {nsdecls("w")}>'
        f'  <w:bottom w:val="single" w:sz="{sz}" w:space="4" w:color="{color_hex}"/>'
        f"</w:pBdr>"
    )
    pPr.append(pBdr)


def style_callout_paragraph(paragraph, bg_hex=CALLOUT_BG_HEX, border_hex=FOREST_HEX):
    pPr = paragraph._p.get_or_add_pPr()
    shd = parse_xml(f'<w:shd {nsdecls("w")} w:fill="{bg_hex}"/>')
    pBdr = parse_xml(
        f'<w:pBdr {nsdecls("w")}>'
        f'  <w:left w:val="single" w:sz="24" w:space="10" w:color="{border_hex}"/>'
        f'  <w:top w:val="single" w:sz="4" w:space="6" w:color="D1E2DC"/>'
        f'  <w:bottom w:val="single" w:sz="4" w:space="6" w:color="D1E2DC"/>'
        f'  <w:right w:val="single" w:sz="4" w:space="8" w:color="D1E2DC"/>'
        f"</w:pBdr>"
    )
    pPr.append(shd)
    pPr.append(pBdr)


def add_page_number_field(run):
    fldChar1 = parse_xml(r'<w:fldChar %s w:fldCharType="begin"/>' % nsdecls("w"))
    instrText = parse_xml(r'<w:instrText %s xml:space="preserve"> PAGE </w:instrText>' % nsdecls("w"))
    fldChar2 = parse_xml(r'<w:fldChar %s w:fldCharType="separate"/>' % nsdecls("w"))
    fldChar3 = parse_xml(r'<w:fldChar %s w:fldCharType="end"/>' % nsdecls("w"))
    run._r.append(fldChar1)
    run._r.append(instrText)
    run._r.append(fldChar2)
    run._r.append(fldChar3)


def add_numpages_field(run):
    fldChar1 = parse_xml(r'<w:fldChar %s w:fldCharType="begin"/>' % nsdecls("w"))
    instrText = parse_xml(r'<w:instrText %s xml:space="preserve"> NUMPAGES </w:instrText>' % nsdecls("w"))
    fldChar2 = parse_xml(r'<w:fldChar %s w:fldCharType="separate"/>' % nsdecls("w"))
    fldChar3 = parse_xml(r'<w:fldChar %s w:fldCharType="end"/>' % nsdecls("w"))
    run._r.append(fldChar1)
    run._r.append(instrText)
    run._r.append(fldChar2)
    run._r.append(fldChar3)


def clean_latex_and_operators(text: str) -> str:
    """Convert inline LaTeX math and ASCII operators into clean academic Unicode."""
    # Specific formulas in the paper & briefing
    text = text.replace(
        r"$\text{NDVI} = (\text{NIR} - R)/(\text{NIR} + R) \ge 0.18$",
        "NDVI = (NIR − R) / (NIR + R) ≥ 0.18",
    )
    text = text.replace(r"$T_{\text{mrt}}$", "Tₘᵣₜ")
    text = text.replace(r"$\rho = +0.1610$", "ρ = +0.1610")
    text = text.replace(r"$G_i^*$", "*G*ᵢ*")
    text = text.replace(r"$I$", "*I*")

    # Generic $...$ correlation blocks such as $r = +0.1191, p = 0.00286$
    def _replace_math(match):
        inner = match.group(1)
        inner = inner.replace(r"\ge", "≥").replace(r"\le", "≤").replace(r"\rho", "ρ")
        inner = re.sub(r"\\text\{([^}]*)\}", r"\1", inner)
        # Italicize standalone statistical symbols r and p
        inner = re.sub(r"\b([rp])\s*=", r"*\1* =", inner)
        return inner

    text = re.sub(r"\$([^$]+)\$", _replace_math, text)
    text = text.replace(">=", "≥").replace("<=", "≤")
    return text


def append_formatted_runs(
    paragraph,
    raw_text: str,
    base_size_pt: float = 10.5,
    base_color: RGBColor = TEXT_RGB,
    force_bold: bool = False,
    force_italic: bool = False,
    font_name: str = "Calibri",
):
    """
    Recursively render **bold**, *italic*, and `code` spans (including nested **`code`** or *`code`*)
    without leaving raw markdown punctuation.
    """
    text = clean_latex_and_operators(raw_text)

    def _emit(segment: str, bold: bool, italic: bool, is_code: bool):
        if not segment:
            return
        run = paragraph.add_run(segment)
        run.bold = bold or force_bold
        run.italic = italic or force_italic
        if is_code:
            run.font.name = "Calibri"
            run.font.size = Pt(max(8.5, base_size_pt - 0.3))
            if base_color == WHITE_RGB:
                run.font.color.rgb = WHITE_RGB
            elif bold or force_bold:
                run.font.color.rgb = NAVY_RGB
            else:
                run.font.color.rgb = FOREST_RGB
        else:
            run.font.name = font_name
            run.font.size = Pt(base_size_pt)
            run.font.color.rgb = base_color

    def _walk(s: str, bold: bool = False, italic: bool = False):
        pattern = re.compile(
            r"(\*\*\*(.+?)\*\*\*|\*\*(.+?)\*\*|\*(?!\s)(.+?)(?<!\s)\*|`([^`]+)`)"
        )
        pos = 0
        for m in pattern.finditer(s):
            if m.start() > pos:
                _emit(s[pos : m.start()], bold, italic, False)
            if m.group(2) is not None:
                _walk(m.group(2), bold=True, italic=True)
            elif m.group(3) is not None:
                _walk(m.group(3), bold=True, italic=italic)
            elif m.group(4) is not None:
                _walk(m.group(4), bold=bold, italic=True)
            elif m.group(5) is not None:
                _emit(m.group(5), bold, italic, True)
            pos = m.end()
        if pos < len(s):
            _emit(s[pos:], bold, italic, False)

    _walk(text)


def configure_document_chrome(doc: Document, running_header_text: str, doc_title: str):
    """Configure US Letter margins, base styles, running header, and page-numbered footer."""
    for section in doc.sections:
        section.page_width = Inches(8.5)
        section.page_height = Inches(11.0)
        section.top_margin = Inches(0.8)
        section.bottom_margin = Inches(0.8)
        section.left_margin = Inches(0.8)
        section.right_margin = Inches(0.8)
        section.different_first_page_header_footer = True

        # Running Header (pages 2+)
        hdr = section.header
        hp = hdr.paragraphs[0]
        hp.alignment = WD_ALIGN_PARAGRAPH.RIGHT
        hrun = hp.add_run(running_header_text)
        hrun.font.name = "Calibri"
        hrun.font.size = Pt(8.5)
        hrun.font.color.rgb = MUTED_RGB
        add_paragraph_bottom_border(hp, color_hex=BORDER_HEX, sz="4")

        # Running Footer (pages 2+)
        ftr = section.footer
        fp = ftr.paragraphs[0]
        fp.alignment = WD_ALIGN_PARAGRAPH.LEFT
        fr1 = fp.add_run(
            "UTRGV Agroecology × Texas Trees Foundation (Project Cool Schools)  |  Zero-PII Verified  |  Page "
        )
        fr1.font.name = "Calibri"
        fr1.font.size = Pt(8.5)
        fr1.font.color.rgb = MUTED_RGB
        add_page_number_field(fp.add_run())
        fr2 = fp.add_run(" of ")
        fr2.font.name = "Calibri"
        fr2.font.size = Pt(8.5)
        fr2.font.color.rgb = MUTED_RGB
        add_numpages_field(fp.add_run())
        for r in fp.runs:
            r.font.name = "Calibri"
            r.font.size = Pt(8.5)
            r.font.color.rgb = MUTED_RGB

        # First-page footer
        fp_first = section.first_page_footer.paragraphs[0]
        fp_first.alignment = WD_ALIGN_PARAGRAPH.LEFT
        ff_run = fp_first.add_run(
            "Prepared by UTRGV Agroecology & Resilient Food Systems in partnership with Texas Trees Foundation  •  "
            "Pre-Publication Executive & Municipal Review Edition (MSA §Miscellaneous Compliant)"
        )
        ff_run.font.name = "Calibri"
        ff_run.font.size = Pt(8.0)
        ff_run.font.italic = True
        ff_run.font.color.rgb = MUTED_RGB

    normal = doc.styles["Normal"]
    normal.font.name = "Calibri"
    normal.font.size = Pt(10.5)
    normal.font.color.rgb = TEXT_RGB
    normal.paragraph_format.line_spacing = 1.18
    normal.paragraph_format.space_after = Pt(5)

    doc.core_properties.author = "UTRGV Agroecology & Texas Trees Foundation"
    doc.core_properties.title = doc_title
    doc.core_properties.subject = "Donna & Mercedes Neighborhood Age, Tree Ordinances & Canopy GIS Study"


def add_banner_title_block(
    doc: Document,
    kicker: str,
    main_title: str,
    subtitle: str,
    meta_pairs: list[tuple[str, str]],
):
    """Create a polished UTRGV Navy + TTFS Forest Green executive header banner."""
    banner_tbl = doc.add_table(rows=1, cols=1)
    banner_tbl.alignment = WD_TABLE_ALIGNMENT.CENTER
    banner_tbl.autofit = False
    cell = banner_tbl.cell(0, 0)
    cell.width = Inches(6.9)
    set_cell_background(cell, NAVY_HEX)
    set_cell_margins(cell, top=180, bottom=180, left=220, right=220)

    # Bottom accent bar in Forest Green
    tcPr = cell._tc.get_or_add_tcPr()
    tcPr.append(
        parse_xml(
            f'<w:tcBorders {nsdecls("w")}>'
            f'  <w:top w:val="single" w:sz="18" w:space="0" w:color="{FOREST_HEX}"/>'
            f'  <w:bottom w:val="single" w:sz="24" w:space="0" w:color="{FOREST_HEX}"/>'
            f'  <w:left w:val="none"/><w:right w:val="none"/>'
            f"</w:tcBorders>"
        )
    )

    p_kicker = cell.paragraphs[0]
    p_kicker.paragraph_format.space_before = Pt(0)
    p_kicker.paragraph_format.space_after = Pt(4)
    rk = p_kicker.add_run(kicker.upper())
    rk.font.name = "Calibri"
    rk.font.size = Pt(8.5)
    rk.font.bold = True
    rk.font.color.rgb = RGBColor(0x86, 0xEF, 0xAC)

    p_title = cell.add_paragraph()
    p_title.paragraph_format.space_before = Pt(0)
    p_title.paragraph_format.space_after = Pt(6)
    p_title.paragraph_format.line_spacing = 1.12
    rt = p_title.add_run(main_title)
    rt.font.name = "Calibri"
    rt.font.size = Pt(17.5)
    rt.font.bold = True
    rt.font.color.rgb = WHITE_RGB

    if subtitle:
        p_sub = cell.add_paragraph()
        p_sub.paragraph_format.space_before = Pt(0)
        p_sub.paragraph_format.space_after = Pt(2)
        rs = p_sub.add_run(subtitle)
        rs.font.name = "Calibri"
        rs.font.size = Pt(10.5)
        rs.font.italic = True
        rs.font.color.rgb = RGBColor(0xE2, 0xE8, 0xF0)

    # Metadata Strip Table directly beneath banner
    if meta_pairs:
        meta_tbl = doc.add_table(rows=len(meta_pairs), cols=2)
        meta_tbl.alignment = WD_TABLE_ALIGNMENT.CENTER
        meta_tbl.autofit = False
        set_table_borders(meta_tbl, border_color="DCE5E0", header_bottom_color=FOREST_HEX)
        for idx, (label, val) in enumerate(meta_pairs):
            row = meta_tbl.rows[idx]
            set_row_cant_split(row)
            c0, c1 = row.cells[0], row.cells[1]
            c0.width = Inches(1.65)
            c1.width = Inches(5.25)
            set_cell_background(c0, ZEBRA_HEX)
            set_cell_background(c1, "FFFFFF")
            set_cell_margins(c0, top=65, bottom=65, left=110, right=100)
            set_cell_margins(c1, top=65, bottom=65, left=110, right=110)

            p0 = c0.paragraphs[0]
            p0.paragraph_format.space_after = Pt(0)
            r0 = p0.add_run(label)
            r0.font.name = "Calibri"
            r0.font.size = Pt(9.2)
            r0.font.bold = True
            r0.font.color.rgb = FOREST_RGB

            p1 = c1.paragraphs[0]
            p1.paragraph_format.space_after = Pt(0)
            append_formatted_runs(p1, val, base_size_pt=9.2, base_color=TEXT_RGB)

    spacer = doc.add_paragraph()
    spacer.paragraph_format.space_before = Pt(0)
    spacer.paragraph_format.space_after = Pt(4)


def add_section_h2(doc: Document, text: str):
    p = doc.add_paragraph()
    p.paragraph_format.space_before = Pt(13)
    p.paragraph_format.space_after = Pt(5)
    p.paragraph_format.keep_with_next = True
    append_formatted_runs(p, text, base_size_pt=13.5, base_color=NAVY_RGB, force_bold=True)
    add_paragraph_bottom_border(p, color_hex=FOREST_HEX, sz="10")
    return p


def add_subsection_h3(doc: Document, text: str):
    p = doc.add_paragraph()
    p.paragraph_format.space_before = Pt(9)
    p.paragraph_format.space_after = Pt(3)
    p.paragraph_format.keep_with_next = True
    append_formatted_runs(p, text, base_size_pt=11.5, base_color=FOREST_RGB, force_bold=True)
    return p


def add_part_divider_banner(doc: Document, part_kicker: str, part_title: str, part_desc: str):
    doc.add_page_break()
    tbl = doc.add_table(rows=1, cols=1)
    tbl.alignment = WD_TABLE_ALIGNMENT.CENTER
    tbl.autofit = False
    cell = tbl.cell(0, 0)
    cell.width = Inches(6.9)
    set_cell_background(cell, FOREST_HEX)
    set_cell_margins(cell, top=140, bottom=140, left=200, right=200)
    cell._tc.get_or_add_tcPr().append(
        parse_xml(
            f'<w:tcBorders {nsdecls("w")}>'
            f'  <w:top w:val="single" w:sz="18" w:space="0" w:color="{NAVY_HEX}"/>'
            f'  <w:bottom w:val="single" w:sz="18" w:space="0" w:color="{NAVY_HEX}"/>'
            f'  <w:left w:val="none"/><w:right w:val="none"/>'
            f"</w:tcBorders>"
        )
    )
    pk = cell.paragraphs[0]
    pk.paragraph_format.space_after = Pt(2)
    rk = pk.add_run(part_kicker.upper())
    rk.font.name = "Calibri"
    rk.font.size = Pt(8.5)
    rk.font.bold = True
    rk.font.color.rgb = RGBColor(0xBB, 0xF7, 0xD0)

    pt = cell.add_paragraph()
    pt.paragraph_format.space_after = Pt(4)
    rt = pt.add_run(part_title)
    rt.font.name = "Calibri"
    rt.font.size = Pt(15.0)
    rt.font.bold = True
    rt.font.color.rgb = WHITE_RGB

    pd = cell.add_paragraph()
    pd.paragraph_format.space_after = Pt(0)
    rd = pd.add_run(part_desc)
    rd.font.name = "Calibri"
    rd.font.size = Pt(9.8)
    rd.font.italic = True
    rd.font.color.rgb = RGBColor(0xEC, 0xFD, 0xF5)

    sp = doc.add_paragraph()
    sp.paragraph_format.space_after = Pt(4)


def render_markdown_table(doc: Document, table_lines: list[str]):
    """Parse markdown pipe table and render as styled Navy/Forest corporate academic table."""
    parsed_rows = []
    alignments = []
    for idx, line in enumerate(table_lines):
        stripped = line.strip().strip("|")
        cells = [c.strip() for c in stripped.split("|")]
        if idx == 1 and all(re.match(r"^:?-+:?$", c.replace(" ", "")) for c in cells):
            for c in cells:
                c_clean = c.replace(" ", "")
                if c_clean.startswith(":") and c_clean.endswith(":"):
                    alignments.append(WD_ALIGN_PARAGRAPH.CENTER)
                elif c_clean.endswith(":"):
                    alignments.append(WD_ALIGN_PARAGRAPH.RIGHT)
                else:
                    alignments.append(WD_ALIGN_PARAGRAPH.LEFT)
            continue
        parsed_rows.append(cells)

    if not parsed_rows:
        return

    num_cols = max(len(r) for r in parsed_rows)
    if not alignments:
        alignments = [WD_ALIGN_PARAGRAPH.LEFT] * num_cols

    # Compute sensible column widths totaling 6.9 inches
    total_width = 6.9
    if num_cols == 2:
        col_widths = [0.65, 6.25] if len(parsed_rows[0][0]) <= 3 else [2.2, 4.7]
    elif num_cols == 3:
        col_widths = [0.55, 2.35, 4.00] if parsed_rows[0][0] == "#" else [1.85, 2.35, 2.70]
    elif num_cols == 4:
        col_widths = [1.55, 1.95, 1.35, 2.05]
    elif num_cols == 5:
        col_widths = [1.20, 1.25, 1.55, 1.55, 1.35]
    elif num_cols == 7:
        col_widths = [1.45, 0.78, 0.92, 0.78, 1.12, 0.78, 1.07]
    else:
        col_widths = [total_width / num_cols] * num_cols

    tbl = doc.add_table(rows=len(parsed_rows), cols=num_cols)
    tbl.alignment = WD_TABLE_ALIGNMENT.CENTER
    tbl.autofit = False
    set_table_borders(tbl, border_color=BORDER_HEX, header_bottom_color=NAVY_HEX)

    font_pt = 8.4 if num_cols >= 5 else 9.0

    for r_idx, row_vals in enumerate(parsed_rows):
        row = tbl.rows[r_idx]
        set_row_cant_split(row)
        is_header = r_idx == 0
        if is_header:
            set_repeat_table_header(row)

        bg_hex = NAVY_HEX if is_header else (ZEBRA_HEX if r_idx % 2 == 0 else "FFFFFF")

        for c_idx in range(num_cols):
            val = row_vals[c_idx] if c_idx < len(row_vals) else ""
            cell = row.cells[c_idx]
            cell.width = Inches(col_widths[c_idx])
            cell.vertical_alignment = WD_ALIGN_VERTICAL.CENTER if is_header else WD_ALIGN_VERTICAL.TOP
            set_cell_background(cell, bg_hex)
            set_cell_margins(cell, top=75, bottom=75, left=95, right=95)

            # Support <br/> or <br> inside markdown table cells
            sub_lines = re.split(r"<br\s*/?>", val, flags=re.IGNORECASE)
            for s_idx, sub_line in enumerate(sub_lines):
                p = cell.paragraphs[0] if s_idx == 0 else cell.add_paragraph()
                p.alignment = alignments[c_idx] if c_idx < len(alignments) else WD_ALIGN_PARAGRAPH.LEFT
                p.paragraph_format.space_before = Pt(0)
                p.paragraph_format.space_after = Pt(2 if s_idx < len(sub_lines) - 1 else 0)
                p.paragraph_format.line_spacing = 1.12
                append_formatted_runs(
                    p,
                    sub_line.strip(),
                    base_size_pt=font_pt,
                    base_color=WHITE_RGB if is_header else TEXT_RGB,
                    force_bold=is_header,
                )

    spacer = doc.add_paragraph()
    spacer.paragraph_format.space_before = Pt(0)
    spacer.paragraph_format.space_after = Pt(4)


def embed_figure_with_caption(doc: Document, img_path: Path, alt_caption: str):
    """Embed a 300-DPI PNG figure centered with border-framed academic caption."""
    if not img_path.exists():
        raise FileNotFoundError(f"Missing figure for DOCX embedding: {img_path}")

    p_img = doc.add_paragraph()
    p_img.alignment = WD_ALIGN_PARAGRAPH.CENTER
    p_img.paragraph_format.space_before = Pt(8)
    p_img.paragraph_format.space_after = Pt(3)
    p_img.paragraph_format.keep_with_next = True
    run_img = p_img.add_run()
    run_img.add_picture(str(img_path), width=Inches(6.6))

    caption_text = RICH_FIGURE_CAPTIONS.get(img_path.name, alt_caption)
    p_cap = doc.add_paragraph()
    p_cap.alignment = WD_ALIGN_PARAGRAPH.LEFT
    p_cap.paragraph_format.space_before = Pt(2)
    p_cap.paragraph_format.space_after = Pt(9)
    p_cap.paragraph_format.left_indent = Inches(0.15)
    p_cap.paragraph_format.right_indent = Inches(0.15)
    p_cap.paragraph_format.line_spacing = 1.12
    style_callout_paragraph(p_cap, bg_hex="F8FAFC", border_hex=FOREST_HEX)

    # Bold the "Figure X." prefix
    m = re.match(r"^(Figure\s+\d+\.)\s*(.*)$", caption_text)
    if m:
        r_lead = p_cap.add_run(m.group(1) + " ")
        r_lead.font.name = "Calibri"
        r_lead.font.size = Pt(8.8)
        r_lead.font.bold = True
        r_lead.font.color.rgb = NAVY_RGB

        r_body = p_cap.add_run(m.group(2))
        r_body.font.name = "Calibri"
        r_body.font.size = Pt(8.8)
        r_body.font.italic = True
        r_body.font.color.rgb = SLATE_RGB
    else:
        append_formatted_runs(p_cap, caption_text, base_size_pt=8.8, base_color=SLATE_RGB, force_italic=True)


def render_markdown_body(doc: Document, md_lines: list[str], base_dir: Path, in_abstract_callout: bool = False):
    """Stream markdown body lines into structured Word headings, lists, tables, callouts, and figures."""
    i = 0
    n = len(md_lines)
    current_section = ""

    while i < n:
        raw_line = md_lines[i]
        stripped = raw_line.strip()

        # Skip empty lines or horizontal rules
        if not stripped or stripped == "---":
            i += 1
            continue

        # Markdown Table
        if stripped.startswith("|") and stripped.endswith("|"):
            tbl_lines = []
            while i < n and md_lines[i].strip().startswith("|"):
                tbl_lines.append(md_lines[i])
                i += 1
            render_markdown_table(doc, tbl_lines)
            continue

        # Markdown Image ![alt](path)
        img_match = re.match(r"^!\[([^\]]*)\]\(([^)]+)\)$", stripped)
        if img_match:
            alt_text, rel_path = img_match.group(1), img_match.group(2)
            resolved_img = (base_dir / rel_path).resolve()
            embed_figure_with_caption(doc, resolved_img, alt_text)
            i += 1
            continue

        # H2 Heading
        if stripped.startswith("## "):
            heading_txt = stripped[3:].strip()
            current_section = heading_txt.lower()
            add_section_h2(doc, heading_txt)
            i += 1
            continue

        # H3 Heading
        if stripped.startswith("### "):
            add_subsection_h3(doc, stripped[4:].strip())
            i += 1
            continue

        # Blockquote
        if stripped.startswith(">"):
            q_text = stripped.lstrip(">").strip()
            pq = doc.add_paragraph()
            pq.paragraph_format.left_indent = Inches(0.25)
            pq.paragraph_format.right_indent = Inches(0.2)
            pq.paragraph_format.space_before = Pt(4)
            pq.paragraph_format.space_after = Pt(6)
            style_callout_paragraph(pq)
            append_formatted_runs(pq, q_text, base_size_pt=10.0, base_color=FOREST_RGB, force_italic=True)
            i += 1
            continue

        # Ordered or Unordered List Item (supports indentation levels)
        list_match = re.match(r"^(\s*)(\d+\.|[-*])\s+(.*)$", raw_line)
        if list_match:
            indent_spaces = len(list_match.group(1))
            marker = list_match.group(2)
            item_text = list_match.group(3).strip()

            p_li = doc.add_paragraph()
            level = 0 if indent_spaces < 2 else (1 if indent_spaces < 5 else 2)
            left_in = 0.28 + level * 0.26
            p_li.paragraph_format.left_indent = Inches(left_in)
            p_li.paragraph_format.first_line_indent = Inches(-0.20)
            p_li.paragraph_format.space_before = Pt(1.5)
            p_li.paragraph_format.space_after = Pt(3.5)
            p_li.paragraph_format.line_spacing = 1.15

            if marker.endswith("."):
                prefix_str = f"{marker} "
                r_pref = p_li.add_run(prefix_str)
                r_pref.font.name = "Calibri"
                r_pref.font.size = Pt(10.2)
                r_pref.font.bold = True
                r_pref.font.color.rgb = FOREST_RGB if level > 0 else NAVY_RGB
            else:
                bullet_char = "▪ " if level == 0 else ("• " if level == 1 else "◦ ")
                r_pref = p_li.add_run(bullet_char)
                r_pref.font.name = "Calibri"
                r_pref.font.size = Pt(10.0)
                r_pref.font.bold = True
                r_pref.font.color.rgb = FOREST_RGB if level == 0 else SLATE_RGB

            append_formatted_runs(p_li, item_text, base_size_pt=10.2, base_color=TEXT_RGB)
            i += 1
            continue

        # Standard Paragraph (accumulate contiguous prose lines)
        para_parts = [stripped]
        i += 1
        while i < n:
            nxt = md_lines[i].strip()
            if (
                not nxt
                or nxt == "---"
                or nxt.startswith("#")
                or nxt.startswith("|")
                or nxt.startswith("![")
                or nxt.startswith(">")
                or re.match(r"^(\s*)(\d+\.|[-*])\s+", md_lines[i])
            ):
                break
            para_parts.append(nxt)
            i += 1

        full_para = " ".join(para_parts)
        p = doc.add_paragraph()
        p.paragraph_format.space_before = Pt(2)
        p.paragraph_format.space_after = Pt(6)
        p.paragraph_format.line_spacing = 1.18

        if in_abstract_callout and current_section == "abstract" and full_para.startswith("Urban forestry theory"):
            style_callout_paragraph(p, bg_hex=CALLOUT_BG_HEX, border_hex=FOREST_HEX)
            p.paragraph_format.left_indent = Inches(0.12)
            p.paragraph_format.right_indent = Inches(0.12)

        append_formatted_runs(p, full_para, base_size_pt=10.5, base_color=TEXT_RGB)


def build_academic_paper_docx():
    """Deliverable 1: Full Academic Research Paper Word (.docx) Edition."""
    paper_md_path = SUBPROJECT_DIR / "paper" / "Donna_Mercedes_Neighborhood_Age_Ordinance_Canopy_Paper.md"
    out_docx_path = SUBPROJECT_DIR / "paper" / "Donna_Mercedes_Neighborhood_Age_Ordinance_Canopy_Paper.docx"

    lines = paper_md_path.read_text(encoding="utf-8").splitlines()

    # Extract title and header metadata lines prior to ## Abstract
    main_title = lines[0].lstrip("# ").strip()
    meta_pairs = []
    body_start_idx = 0
    for idx, line in enumerate(lines[1:], start=1):
        s = line.strip()
        if s.startswith("## "):
            body_start_idx = idx
            break
        m = re.match(r"^\*\*([^*]+):\*\*\s*(.+)$", s)
        if m:
            meta_pairs.append((m.group(1).strip(), m.group(2).strip()))

    meta_pairs.append(
        (
            "Statutory & QA Gate",
            "Tex. Loc. Gov't Code § 212.905 Legal Audit • 100% Zero-PII Aggregate Census & 300m NAIP Grid Data",
        )
    )

    doc = Document()
    configure_document_chrome(
        doc,
        running_header_text="Donna & Mercedes Neighborhood Age, Municipal Ordinances & Canopy Study  |  UTRGV × TTFS",
        doc_title=main_title,
    )

    add_banner_title_block(
        doc,
        kicker="UTRGV Agroecology × Texas Trees Foundation • Peer-Review & Municipal Policy Research Paper",
        main_title=main_title,
        subtitle="Empirical 300m Remote-Sensing, Census Housing-Age & Municipal Tree-Ordinance Evaluation in Hidalgo County, Texas",
        meta_pairs=meta_pairs,
    )

    render_markdown_body(doc, lines[body_start_idx:], paper_md_path.parent, in_abstract_callout=True)

    doc.save(str(out_docx_path))
    return out_docx_path


def build_geodesign_and_discoveries_briefing_docx():
    """Deliverable 2: Master Geodesign & Collective Geospatial Intelligence + Executive Discoveries (.docx)."""
    exec_md_path = SUBPROJECT_DIR / "briefing" / "Executive_Briefing_and_Discoveries.md"
    geo_md_path = SUBPROJECT_DIR / "briefing" / "Parcel_1m_10m_Geodesign_and_Collective_GIS_Briefing.md"
    out_docx_path = (
        SUBPROJECT_DIR / "briefing" / "Donna_Mercedes_Parcel_1m_Geodesign_and_Discoveries_Briefing.docx"
    )

    exec_lines = exec_md_path.read_text(encoding="utf-8").splitlines()
    geo_lines = geo_md_path.read_text(encoding="utf-8").splitlines()

    # Locate body start in both markdown files (first ## section)
    exec_start = next(i for i, l in enumerate(exec_lines) if l.strip().startswith("## "))
    geo_start = next(i for i, l in enumerate(geo_lines) if l.strip().startswith("## "))

    doc = Document()
    doc_title = (
        "Donna & Mercedes Master Geodesign, Sub-Meter Parcel Intelligence & Executive Discoveries Briefing"
    )
    configure_document_chrome(
        doc,
        running_header_text="Donna & Mercedes Parcel Geodesign (10m / 1m / LiDAR) & Executive Discoveries  |  UTRGV × TTFS",
        doc_title=doc_title,
    )

    meta_pairs = [
        (
            "Prepared For",
            "City of Donna Council & P&Z • City of Mercedes Council & P&Z • Texas Trees Foundation & UTRGV Leadership",
        ),
        (
            "Empirical Baseline",
            "`621` Populated `300m × 300m` Residential Grids (`423` Donna • `198` Mercedes) & `64` Block Groups (`30,073` Homes)",
        ),
        (
            "Sub-Parcel Roadmap",
            "`26,781` Verified TxGIO/HCAD Property Lots (`17,309` Donna • `9,472` Mercedes) • `0.60m` NAIP NIR + `0.35m` QL1 3D LiDAR",
        ),
        (
            "Companion Assets",
            "Interactive GIS (`donna_mercedes_canopy_age_gis.html`) • P&Z Cool Lot Brief (`Donna_Mercedes_Cool_Lot_Ordinance_Brief.html`)",
        ),
        (
            "Governance & Privacy",
            "100% Zero-PII Architecture (Owner Names & Street Numbers Stripped in RAM; COPPA / FERPA / UTRGV Compliant)",
        ),
    ]

    add_banner_title_block(
        doc,
        kicker="Executive Leadership & Municipal Planning Packet • Hidalgo County (FIPS 48215)",
        main_title=doc_title,
        subtitle=(
            "Part I: 300m Empirical Ordinance & Canopy Gap Discoveries  •  "
            "Part II: Scaling to 26,781 Individual Lots, 1m/0.60m Canopy & 20-Layer Collective GIS"
        ),
        meta_pairs=meta_pairs,
    )

    # Part I Intro Callout
    p_part1 = doc.add_paragraph()
    p_part1.paragraph_format.space_before = Pt(2)
    p_part1.paragraph_format.space_after = Pt(6)
    style_callout_paragraph(p_part1, bg_hex=CALLOUT_BG_HEX, border_hex=NAVY_HEX)
    append_formatted_runs(
        p_part1,
        "**PART I — EXECUTIVE EMPIRICAL DISCOVERIES (`300m` GRID & MUNICIPAL CODE AUDIT):** "
        "Synthesizes why single-family exemptions in **Donna (`R-1`)** and **Mercedes (`Ord. No. 99-24` Dist. A)** "
        "produced `161` Chronic Canopy Gap neighborhoods (`3.91%` mean canopy at `34.7` years of age) and identifies "
        "the top school-walkshed corridors for immediate policy and reforestation action.",
        base_size_pt=9.8,
        base_color=NAVY_RGB,
    )

    render_markdown_body(doc, exec_lines[exec_start:], exec_md_path.parent, in_abstract_callout=False)

    # Embed Figure 3 (Bivariate Gap Hotspot Map) at the close of Part I for visual anchor
    fig3_path = SUBPROJECT_DIR / "figures" / "fig3_bivariate_gap_hotspot_map.png"
    embed_figure_with_caption(doc, fig3_path, "Figure 3: Bivariate Age vs Canopy Gap Hotspot Map")

    # Part II Divider Banner: Parcel 10m / 1m Geodesign & Collective GIS
    add_part_divider_banner(
        doc,
        part_kicker="Part II • Next-Generation Engineering & 6-Stage Geodesign Architecture",
        part_title="Scaling Donna & Mercedes to 26,781 Individual Property Lots, 10m, 1m & 0.35m QL1 3D LiDAR",
        part_desc=(
            "Operationalizing Dangermond's Geographic Approach, Steinitz's Six-Model Geodesign Framework, "
            "and 20 Essential Mid-Valley GIS Layers on Static Zero-PII Infrastructure"
        ),
    )

    render_markdown_body(doc, geo_lines[geo_start:], geo_md_path.parent, in_abstract_callout=False)

    doc.save(str(out_docx_path))
    return out_docx_path


def main():
    p1 = build_academic_paper_docx()
    p2 = build_geodesign_and_discoveries_briefing_docx()
    print(f"[OK] Paper DOCX:    {p1} ({p1.stat().st_size:,} bytes)")
    print(f"[OK] Briefing DOCX: {p2} ({p2.stat().st_size:,} bytes)")


if __name__ == "__main__":
    main()
