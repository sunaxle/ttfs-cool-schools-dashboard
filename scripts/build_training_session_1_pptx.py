#!/usr/bin/env python3
"""
Generate the 14-Slide Editable Widescreen (16:9) PowerPoint Deck for:
TTFS x UTRGV Project Cool Schools — Online Training Session #1 (January 2027)

Output:
    docs/TTFS_UTRGV_Online_Training_Session_1_Jan2027.pptx

Run with:
    /Users/dr3/.local/bin/uv run --with python-pptx python3 scripts/build_training_session_1_pptx.py
"""

from pathlib import Path
from pptx import Presentation
from pptx.dml.color import RGBColor
from pptx.enum.shapes import MSO_SHAPE
from pptx.enum.text import MSO_ANCHOR, PP_ALIGN
from pptx.util import Inches, Pt

# ---------------------------------------------------------------------------
# Handcrafted Human-Analog Visual Palette (TTFS x UTRGV Cool Schools)
# ---------------------------------------------------------------------------
CREAM_BG = RGBColor(0xFA, 0xF8, 0xF2)       # #FAF8F2 Warm Cream background
FOREST_GREEN = RGBColor(0x17, 0x3F, 0x30)   # #173F30 Forest Green header/accents
UTRGV_NAVY = RGBColor(0x0C, 0x23, 0x40)     # #0C2340 UTRGV Navy headings
UTRGV_ORANGE = RGBColor(0xF0, 0x50, 0x23)   # #F05023 UTRGV Orange callout tags
WHITE = RGBColor(0xFF, 0xFF, 0xFF)          # #FFFFFF Clean white cards
SOFT_TINT = RGBColor(0xF1, 0xF5, 0xF2)      # Subtle sage-tinted callout card
WARM_TINT = RGBColor(0xFF, 0xF4, 0xEE)      # Subtle warm orange-tinted callout card
CARD_BORDER = RGBColor(0xD4, 0xCF, 0xC3)    # Subtle warm gray card border
TEXT_DARK = RGBColor(0x1E, 0x29, 0x3B)      # High-contrast slate body copy
TEXT_MUTED = RGBColor(0x47, 0x55, 0x69)     # Footer metadata copy

FONT_HEADING = "Georgia"
FONT_BODY = "Calibri"

SLIDE_W = Inches(13.333)
SLIDE_H = Inches(7.5)


def set_slide_background(slide, color: RGBColor = CREAM_BG) -> None:
    bg = slide.background
    fill = bg.fill
    fill.solid()
    fill.fore_color.rgb = color


def add_speaker_notes(slide, notes_text: str) -> None:
    notes_slide = slide.notes_slide
    tf = notes_slide.notes_text_frame
    tf.clear()
    p = tf.paragraphs[0]
    p.text = notes_text.strip()


def add_rect(
    slide,
    left: float,
    top: float,
    width: float,
    height: float,
    fill_color: RGBColor,
    border_color: RGBColor | None = None,
    border_pt: float = 1.0,
    rounded: bool = False,
):
    shape_type = MSO_SHAPE.ROUNDED_RECTANGLE if rounded else MSO_SHAPE.RECTANGLE
    shape = slide.shapes.add_shape(
        shape_type, Inches(left), Inches(top), Inches(width), Inches(height)
    )
    if rounded and hasattr(shape, "adjustments") and len(shape.adjustments) > 0:
        shape.adjustments[0] = 0.06
    shape.fill.solid()
    shape.fill.fore_color.rgb = fill_color
    if border_color is not None:
        shape.line.color.rgb = border_color
        shape.line.width = Pt(border_pt)
    else:
        shape.line.fill.background()
    return shape


def add_pill_tag(
    slide,
    left: float,
    top: float,
    width: float,
    height: float,
    text: str,
    bg_color: RGBColor = UTRGV_ORANGE,
    fg_color: RGBColor = WHITE,
    font_size: int = 13,
):
    pill = slide.shapes.add_shape(
        MSO_SHAPE.ROUNDED_RECTANGLE,
        Inches(left),
        Inches(top),
        Inches(width),
        Inches(height),
    )
    if hasattr(pill, "adjustments") and len(pill.adjustments) > 0:
        pill.adjustments[0] = 0.45
    pill.fill.solid()
    pill.fill.fore_color.rgb = bg_color
    pill.line.fill.background()

    tf = pill.text_frame
    tf.word_wrap = False
    tf.vertical_anchor = MSO_ANCHOR.MIDDLE
    tf.margin_left = Inches(0.10)
    tf.margin_right = Inches(0.10)
    tf.margin_top = Inches(0.02)
    tf.margin_bottom = Inches(0.02)

    p = tf.paragraphs[0]
    p.alignment = PP_ALIGN.CENTER
    run = p.add_run()
    run.text = text
    run.font.name = FONT_BODY
    run.font.size = Pt(font_size)
    run.font.bold = True
    run.font.color.rgb = fg_color
    return pill


def add_chrome(
    slide,
    slide_num: int,
    total_slides: int,
    track_tag: str,
    title_text: str,
    title_size: int = 29,
) -> None:
    """Render standardized Forest Green top bar, Orange track tag, Navy heading, and footer."""
    set_slide_background(slide, CREAM_BG)

    # Top Forest Green bar + Orange accent rule
    add_rect(slide, 0.0, 0.0, 13.333, 0.46, FOREST_GREEN)
    add_rect(slide, 0.0, 0.46, 13.333, 0.05, UTRGV_ORANGE)

    # Top-left program label
    brand_box = slide.shapes.add_textbox(
        Inches(0.55), Inches(0.05), Inches(8.2), Inches(0.36)
    )
    btf = brand_box.text_frame
    btf.vertical_anchor = MSO_ANCHOR.MIDDLE
    bp = btf.paragraphs[0]
    brun = bp.add_run()
    brun.text = "PROJECT COOL SCHOOLS  •  TEXAS TREES FOUNDATION × UTRGV AGROECOLOGY"
    brun.font.name = FONT_BODY
    brun.font.size = Pt(13)
    brun.font.bold = True
    brun.font.color.rgb = WHITE

    # Top-right UTRGV Orange callout pill tag
    tag_w = max(2.5, min(4.2, len(track_tag) * 0.115 + 0.55))
    add_pill_tag(
        slide,
        12.78 - tag_w,
        0.08,
        tag_w,
        0.30,
        track_tag,
        bg_color=UTRGV_ORANGE,
        fg_color=WHITE,
        font_size=12,
    )

    # Slide Heading (UTRGV Navy, 28-34 pt Georgia Bold)
    title_box = slide.shapes.add_textbox(
        Inches(0.55), Inches(0.56), Inches(12.23), Inches(0.76)
    )
    ttf = title_box.text_frame
    ttf.word_wrap = True
    ttf.vertical_anchor = MSO_ANCHOR.MIDDLE
    ttf.margin_left = 0
    ttf.margin_right = 0
    ttf.margin_top = 0
    ttf.margin_bottom = 0
    tp = ttf.paragraphs[0]
    trun = tp.add_run()
    trun.text = title_text
    trun.font.name = FONT_HEADING
    trun.font.size = Pt(title_size)
    trun.font.bold = True
    trun.font.color.rgb = UTRGV_NAVY

    # Short Forest Green + Orange divider accent below title
    add_rect(slide, 0.55, 1.34, 1.35, 0.05, FOREST_GREEN)
    add_rect(slide, 1.95, 1.34, 0.45, 0.05, UTRGV_ORANGE)

    # Footer separator line & metadata
    add_rect(slide, 0.55, 7.08, 12.23, 0.02, CARD_BORDER)

    foot_left = slide.shapes.add_textbox(
        Inches(0.55), Inches(7.12), Inches(9.5), Inches(0.30)
    )
    fl_p = foot_left.text_frame.paragraphs[0]
    fl_r = fl_p.add_run()
    fl_r.text = "Online Training Session #1  |  Donna ISD & Mercedes ISD  |  100% Zero-PII (COPPA / FERPA Safe)"
    fl_r.font.name = FONT_BODY
    fl_r.font.size = Pt(12)
    fl_r.font.color.rgb = TEXT_MUTED

    foot_right = slide.shapes.add_textbox(
        Inches(10.8), Inches(7.12), Inches(1.98), Inches(0.30)
    )
    fr_p = foot_right.text_frame.paragraphs[0]
    fr_p.alignment = PP_ALIGN.RIGHT
    fr_r = fr_p.add_run()
    fr_r.text = f"Slide {slide_num} of {total_slides}"
    fr_r.font.name = FONT_BODY
    fr_r.font.size = Pt(12)
    fr_r.font.bold = True
    fr_r.font.color.rgb = FOREST_GREEN


def add_card_with_header(
    slide,
    left: float,
    top: float,
    width: float,
    height: float,
    header_text: str,
    bullets: list[tuple[str, str] | str],
    header_bg: RGBColor = FOREST_GREEN,
    card_bg: RGBColor = WHITE,
    bullet_pt: int = 18,
    header_pt: int = 19,
    space_after_pt: int = 7,
):
    """
    Create a clean white content card with a colored header band and >=18pt bullets.
    Bullets may be strings or (bold_lead, body_rest) tuples.
    """
    add_rect(
        slide,
        left,
        top,
        width,
        height,
        fill_color=card_bg,
        border_color=CARD_BORDER,
        border_pt=1.25,
        rounded=False,
    )
    hdr_h = 0.50
    add_rect(slide, left, top, width, hdr_h, fill_color=header_bg)

    hdr_box = slide.shapes.add_textbox(
        Inches(left + 0.15), Inches(top + 0.04), Inches(width - 0.30), Inches(hdr_h - 0.08)
    )
    htf = hdr_box.text_frame
    htf.word_wrap = True
    htf.vertical_anchor = MSO_ANCHOR.MIDDLE
    htf.margin_left = 0
    htf.margin_right = 0
    htf.margin_top = 0
    htf.margin_bottom = 0
    hp = htf.paragraphs[0]
    hrun = hp.add_run()
    hrun.text = header_text
    hrun.font.name = FONT_HEADING
    hrun.font.size = Pt(header_pt)
    hrun.font.bold = True
    hrun.font.color.rgb = WHITE

    body_box = slide.shapes.add_textbox(
        Inches(left + 0.18),
        Inches(top + hdr_h + 0.10),
        Inches(width - 0.36),
        Inches(height - hdr_h - 0.18),
    )
    btf = body_box.text_frame
    btf.word_wrap = True
    btf.margin_left = 0
    btf.margin_right = 0
    btf.margin_top = 0
    btf.margin_bottom = 0

    for idx, item in enumerate(bullets):
        p = btf.paragraphs[0] if idx == 0 else btf.add_paragraph()
        p.space_after = Pt(space_after_pt)
        p.line_spacing = 1.12

        bullet_char = p.add_run()
        bullet_char.text = "• "
        bullet_char.font.name = FONT_BODY
        bullet_char.font.size = Pt(bullet_pt)
        bullet_char.font.bold = True
        bullet_char.font.color.rgb = UTRGV_ORANGE

        if isinstance(item, tuple):
            lead, rest = item
            r_lead = p.add_run()
            r_lead.text = lead
            r_lead.font.name = FONT_BODY
            r_lead.font.size = Pt(bullet_pt)
            r_lead.font.bold = True
            r_lead.font.color.rgb = UTRGV_NAVY

            if rest:
                r_rest = p.add_run()
                r_rest.text = rest
                r_rest.font.name = FONT_BODY
                r_rest.font.size = Pt(bullet_pt)
                r_rest.font.color.rgb = TEXT_DARK
        else:
            r_text = p.add_run()
            r_text.text = item
            r_text.font.name = FONT_BODY
            r_text.font.size = Pt(bullet_pt)
            r_text.font.color.rgb = TEXT_DARK


def add_banner_card(
    slide,
    left: float,
    top: float,
    width: float,
    height: float,
    lead_text: str,
    body_text: str,
    accent_color: RGBColor = FOREST_GREEN,
    bg_color: RGBColor = WHITE,
    font_pt: int = 18,
):
    """Horizontal callout banner with a thick left accent stripe and >=18pt text."""
    add_rect(
        slide,
        left,
        top,
        width,
        height,
        fill_color=bg_color,
        border_color=CARD_BORDER,
        border_pt=1.25,
    )
    add_rect(slide, left, top, 0.14, height, fill_color=accent_color)

    tb = slide.shapes.add_textbox(
        Inches(left + 0.26), Inches(top + 0.06), Inches(width - 0.40), Inches(height - 0.12)
    )
    tf = tb.text_frame
    tf.word_wrap = True
    tf.vertical_anchor = MSO_ANCHOR.MIDDLE
    tf.margin_left = 0
    tf.margin_right = 0
    tf.margin_top = 0
    tf.margin_bottom = 0
    p = tf.paragraphs[0]
    p.line_spacing = 1.12

    r1 = p.add_run()
    r1.text = lead_text
    r1.font.name = FONT_BODY
    r1.font.size = Pt(font_pt)
    r1.font.bold = True
    r1.font.color.rgb = accent_color if accent_color != UTRGV_ORANGE else UTRGV_NAVY

    r2 = p.add_run()
    r2.text = body_text
    r2.font.name = FONT_BODY
    r2.font.size = Pt(font_pt)
    r2.font.color.rgb = TEXT_DARK


def build_deck() -> Path:
    prs = Presentation()
    prs.slide_width = SLIDE_W
    prs.slide_height = SLIDE_H
    blank_layout = prs.slide_layouts[6]
    total = 14

    # =========================================================================
    # SLIDE 1: Title Slide
    # =========================================================================
    s1 = prs.slides.add_slide(blank_layout)
    set_slide_background(s1, CREAM_BG)

    add_rect(s1, 0.0, 0.0, 13.333, 0.36, FOREST_GREEN)
    add_rect(s1, 0.0, 0.36, 13.333, 0.07, UTRGV_ORANGE)
    add_rect(s1, 0.0, 7.18, 13.333, 0.32, FOREST_GREEN)

    # Main white title frame
    add_rect(s1, 0.65, 0.78, 12.03, 6.02, WHITE, border_color=CARD_BORDER, border_pt=1.5)
    add_rect(s1, 0.65, 0.78, 0.22, 6.02, FOREST_GREEN)

    add_pill_tag(
        s1,
        1.15,
        1.08,
        5.85,
        0.38,
        "ONLINE TRAINING SESSION #1  •  ADMINISTRATORS & EDUCATORS",
        bg_color=UTRGV_ORANGE,
        fg_color=WHITE,
        font_size=13,
    )

    t1_box = s1.shapes.add_textbox(Inches(1.15), Inches(1.62), Inches(11.1), Inches(2.15))
    t1_tf = t1_box.text_frame
    t1_tf.word_wrap = True
    t1_tf.margin_left = 0
    t1_tf.margin_top = 0

    p_main = t1_tf.paragraphs[0]
    p_main.space_after = Pt(10)
    r_main = p_main.add_run()
    r_main.text = "Project Cool Schools — Online Training Session #1"
    r_main.font.name = FONT_HEADING
    r_main.font.size = Pt(34)
    r_main.font.bold = True
    r_main.font.color.rgb = UTRGV_NAVY

    p_sub = t1_tf.add_paragraph()
    r_sub = p_sub.add_run()
    r_sub.text = "Campus Shade Tracking & Outdoor Classroom Labs"
    r_sub.font.name = FONT_HEADING
    r_sub.font.size = Pt(26)
    r_sub.font.bold = True
    r_sub.font.color.rgb = FOREST_GREEN

    add_rect(s1, 1.15, 3.85, 10.95, 0.03, CARD_BORDER)

    meta_specs = [
        (
            1.15,
            3.55,
            "PARTNERSHIP",
            "Texas Trees Foundation ×\nUTRGV Agroecology",
            FOREST_GREEN,
            SOFT_TINT,
        ),
        (
            4.90,
            3.45,
            "PARTNER COHORT",
            "14 Partner Campuses\n8 Donna ISD • 6 Mercedes ISD",
            UTRGV_NAVY,
            WHITE,
        ),
        (
            8.55,
            3.55,
            "SESSION SCHEDULE",
            "January 2027\n(District Date/Time TBD)",
            UTRGV_ORANGE,
            WARM_TINT,
        ),
    ]
    for m_left, m_w, m_tag, m_body, m_accent, m_bg in meta_specs:
        add_rect(s1, m_left, 4.18, m_w, 2.18, m_bg, border_color=CARD_BORDER, border_pt=1.25)
        add_rect(s1, m_left, 4.18, m_w, 0.42, m_accent)

        mh = s1.shapes.add_textbox(Inches(m_left + 0.14), Inches(4.21), Inches(m_w - 0.28), Inches(0.36))
        mhp = mh.text_frame.paragraphs[0]
        mhr = mhp.add_run()
        mhr.text = m_tag
        mhr.font.name = FONT_BODY
        mhr.font.size = Pt(14)
        mhr.font.bold = True
        mhr.font.color.rgb = WHITE

        mb = s1.shapes.add_textbox(Inches(m_left + 0.16), Inches(4.72), Inches(m_w - 0.32), Inches(1.45))
        mbtf = mb.text_frame
        mbtf.word_wrap = True
        mbtf.vertical_anchor = MSO_ANCHOR.MIDDLE
        mbp = mbtf.paragraphs[0]
        mbp.line_spacing = 1.22
        mbr = mbp.add_run()
        mbr.text = m_body
        mbr.font.name = FONT_BODY
        mbr.font.size = Pt(19)
        mbr.font.bold = True
        mbr.font.color.rgb = UTRGV_NAVY

    add_speaker_notes(
        s1,
        """SLIDE 1 SPEAKER NOTES — WELCOME & TITLE:
• Welcome principals, administrators, instructional coaches, and classroom science teachers from Donna ISD and Mercedes ISD!
• Today's 60-minute interactive session is Online Training Session #1 for Project Cool Schools, delivered jointly by Texas Trees Foundation and UTRGV Agroecology under Texas A&M Forest Service Grant #25065.
• NOTE FOR FACILITATORS: Replace "January 2027 (District Date/Time TBD)" on this title card once final district calendar dates/times are locked with district coordinators.
• Everything we cover today is practical, ready to use right away, and 100% student-privacy safe (Zero-PII).""",
    )

    # =========================================================================
    # SLIDE 2: Today's 60-Minute Agenda (Two Practical Tracks)
    # =========================================================================
    s2 = prs.slides.add_slide(blank_layout)
    add_chrome(
        s2,
        2,
        total,
        "60-MINUTE SESSION AGENDA",
        "Today's 60-Minute Agenda: Two Practical Tracks",
        title_size=30,
    )

    add_card_with_header(
        s2,
        0.55,
        1.52,
        3.92,
        4.34,
        "Part 1 • Mins 0–20",
        [
            ("Audience: ", "Principals & Administrators"),
            ("Dashboard Tour: ", "Main shade & heat tabs"),
            ("Growth Stages: ", "Baseline → Yr 1 → Mature trees"),
            ("Beyond the Grant: ", "Zero-IT data continuity"),
        ],
        header_bg=UTRGV_NAVY,
        bullet_pt=18,
        space_after_pt=10,
    )

    add_card_with_header(
        s2,
        4.70,
        1.52,
        3.92,
        4.34,
        "Part 2 • Mins 20–55",
        [
            ("Audience: ", "Classroom Science Teachers"),
            ("Science TEKS: ", "TEKS 3.9A, 4.9A & 5.9A fit"),
            ("3 Turnkey Labs: ", "Tree Health, IR Temp & Birding"),
            ("Field Tools: ", "Seek app, offline & paper sheets"),
        ],
        header_bg=FOREST_GREEN,
        bullet_pt=18,
        space_after_pt=10,
    )

    add_card_with_header(
        s2,
        8.86,
        1.52,
        3.92,
        4.34,
        "Wrap-Up • Mins 55–60",
        [
            ("Audience: ", "All School Leaders & Teachers"),
            ("Live Q&A: ", "Campus trees, kits & pacing"),
            ("Help Desk: ", "Direct email technical support"),
            ("Next Steps: ", "Spring Session #2 & 4-step list"),
        ],
        header_bg=UTRGV_ORANGE,
        bullet_pt=18,
        space_after_pt=10,
    )

    add_banner_card(
        s2,
        0.55,
        6.00,
        12.23,
        0.92,
        "Respecting Your Schedule: ",
        "Principals get everything needed in Part 1 (first 20 mins) and are welcome to stay for Part 2 or hand off to science leads.",
        accent_color=FOREST_GREEN,
        bg_color=SOFT_TINT,
        font_pt=18,
    )

    add_speaker_notes(
        s2,
        """SLIDE 2 SPEAKER NOTES — AGENDA & TWO-TRACK PACING:
• We designed today's 60 minutes around busy school schedules.
• Minutes 0 to 20 (Part 1) are built specifically for Principals, Assistant Principals, and District Administrators—showing how to track campus canopy, surface cooling, and ongoing stewardship beyond the grant period.
• Minutes 20 to 55 (Part 2) shift directly into hands-on outdoor lessons for classroom teachers—covering TEKS 3.9A, 4.9A, and 5.9A, tree health checks, infrared surface temperature inquiry, RGV birding, and offline/paper options.
• Minutes 55 to 60 wrap up with Q&A, Technical Assistance contacts, and a simple 4-step checklist.""",
    )

    # =========================================================================
    # SLIDE 3: Our 14 Cool Schools Partner Campuses
    # =========================================================================
    s3 = prs.slides.add_slide(blank_layout)
    add_chrome(
        s3,
        3,
        total,
        "14 PARTNER CAMPUSES • MSA EXHIBIT E",
        "Our 14 Cool Schools Partner Campuses",
        title_size=30,
    )

    add_card_with_header(
        s3,
        0.55,
        1.48,
        5.96,
        4.26,
        "Donna ISD (8 Partner Schools)",
        [
            "J.W. Caceres Discovery Intermediate",
            "P.S. Garza Elementary School",
            "A.M. Ochoa Primary Academy",
            "M. Rivas Primary Discovery Academy",
            "Capt. D. Salinas II STEAM Academy",
            "C. Stainke Intermediate Academy",
            "Daniel Singleterry Sr. Elementary",
            "A.P. Solis Middle School",
        ],
        header_bg=FOREST_GREEN,
        bullet_pt=18,
        space_after_pt=3,
    )

    add_card_with_header(
        s3,
        6.82,
        1.48,
        5.96,
        4.26,
        "Mercedes ISD (6 Partner Schools)",
        [
            "Ruben Hinojosa Elementary School",
            "W.B. Travis Elementary School",
            "Sgt. Manuel Chacon Middle School",
            "Sgt. William G. Harrell Elementary",
            "Mercedes High School",
            "Mercedes Academic Academy",
        ],
        header_bg=UTRGV_NAVY,
        bullet_pt=18,
        space_after_pt=7,
    )

    add_banner_card(
        s3,
        0.55,
        5.86,
        12.23,
        1.08,
        "Why Shade Matters (Aug–Oct RGV Heat): ",
        "Early-fall heat pushes unshaded asphalt past 135°F–160°F during 105°F+ heat-index afternoons. Living tree shade cools walkways, protects recess, and supports daily attendance.",
        accent_color=UTRGV_ORANGE,
        bg_color=WARM_TINT,
        font_pt=18,
    )

    add_speaker_notes(
        s3,
        """SLIDE 3 SPEAKER NOTES — 14 PARTNER CAMPUSES & RGV HEAT CONTEXT:
• Recognize all 14 participating campuses across Donna ISD (8 schools: J.W. Caceres Discovery Intermediate Academy, P.S. Garza Elementary, A.M. Ochoa Primary Science & Sports Academy, M. Rivas Primary Discovery Academy, Captain D. Salinas II STEAM Academy, C. Stainke Intermediate Science & Sports Academy, Daniel Singleterry Senior Elementary, and A.P. Solis Middle School) and Mercedes ISD (6 schools: Ruben Hinojosa Elementary, W.B. Travis Elementary, Sgt. Manuel Chacon Middle, Sgt. William G. Harrell Elementary, Mercedes High School, and Mercedes Academic Academy).
• Every August through October, RGV students return during peak heat advisories when exposed blacktop exceeds 135°F–160°F. Growing native campus shade creates cooler walkways and healthier outdoor learning spaces.""",
    )

    # =========================================================================
    # SLIDE 4: Track 1 (Admins) — Navigating the Simplified Dashboard
    # =========================================================================
    s4 = prs.slides.add_slide(blank_layout)
    add_chrome(
        s4,
        4,
        total,
        "TRACK 1 • ADMINISTRATORS",
        "Navigating the Simplified Cool Schools Dashboard",
        title_size=30,
    )

    add_banner_card(
        s4,
        0.55,
        1.48,
        12.23,
        0.68,
        "Live Portal (No Login Needed): ",
        "https://sunaxle.github.io/ttfs-cool-schools-dashboard/",
        accent_color=UTRGV_ORANGE,
        bg_color=WHITE,
        font_pt=19,
    )

    tabs_top = [
        (
            0.55,
            3.92,
            "1. Select Campus",
            [
                ("14-School Picker: ", "Open any Donna or Mercedes ISD school."),
                ("Campus Map: ", "See parcel layout & planting zones."),
            ],
            FOREST_GREEN,
        ),
        (
            4.70,
            3.92,
            "2. Canopy Over Time",
            [
                ("Shade Growth: ", "Compare baseline to mature canopy."),
                ("Leadership Ready: ", "Clear charts for campus updates."),
            ],
            FOREST_GREEN,
        ),
        (
            8.86,
            3.92,
            "3. Albedo & Shade/Temp",
            [
                ("Heat Drop: ", "Compare hot asphalt vs. shaded zones."),
                ("Recess Safety: ", "Spot cooler play & pickup corridors."),
            ],
            FOREST_GREEN,
        ),
    ]
    for c_left, c_w, c_hdr, c_bul, c_bg in tabs_top:
        add_card_with_header(
            s4, c_left, 2.30, c_w, 2.34, c_hdr, c_bul, header_bg=c_bg, bullet_pt=18, space_after_pt=8
        )

    add_card_with_header(
        s4,
        0.55,
        4.78,
        5.96,
        2.16,
        "4. Impact (Everyday School Summary)",
        [
            ("Plain-Language Summary: ", "Shows comfortable outdoor recess days, shaded walkway cooling, and student wellness benefits."),
        ],
        header_bg=UTRGV_NAVY,
        bullet_pt=18,
    )

    add_card_with_header(
        s4,
        6.82,
        4.78,
        5.96,
        2.16,
        "5. i-Tree Eco Ledger",
        [
            ("Annual Ecosystem Benefits: ", "Quantifies yearly stormwater capture, carbon storage, and air-quality value per campus."),
        ],
        header_bg=UTRGV_NAVY,
        bullet_pt=18,
    )

    add_speaker_notes(
        s4,
        """SLIDE 4 SPEAKER NOTES — SIMPLIFIED DASHBOARD TOUR (TRACK 1):
• Screen-share or point administrators to https://sunaxle.github.io/ttfs-cool-schools-dashboard/.
• No passwords or software installs are required—it opens cleanly on any laptop, tablet, or phone.
• Walk through the 5 core tabs:
  1) Select Campus — choose your specific school among the 14 partner campuses.
  2) Canopy Over Time — view baseline vs. post-planting shade growth.
  3) Albedo & Shade/Temp — see surface heat reductions across asphalt, grass, and shaded zones.
  4) Impact — everyday summary of safe outdoor recess and student comfort.
  5) i-Tree Eco Ledger — quantified stormwater, carbon, and air-quality value for school board or community briefings.""",
    )

    # =========================================================================
    # SLIDE 5: Track 1 (Admins) — Tracking Before Planting -> Year 1 -> Mature
    # =========================================================================
    s5 = prs.slides.add_slide(blank_layout)
    add_chrome(
        s5,
        5,
        total,
        "TRACK 1 • ADMINISTRATORS",
        "Tracking Before Planting → Year 1 → Mature Trees (10–15 Yrs)",
        title_size=28,
    )

    stages = [
        (
            0.55,
            "Before Planting",
            "~4% Baseline Canopy",
            UTRGV_NAVY,
            WHITE,
            [
                ("Exposed Grounds: ", "Mostly open turf & sunny blacktop."),
                ("Surface Heat: ", "Asphalt hits 135°F–160°F in early fall."),
                ("Recess Limits: ", "Afternoon heat restricts outdoor play."),
            ],
        ),
        (
            4.70,
            "Year 1 Check-In",
            "~9% Planting Plan",
            UTRGV_ORANGE,
            WARM_TINT,
            [
                ("Native Saplings: ", "Planted along play & pickup zones."),
                ("Root Care: ", "Watering bags & 3-in mulch rings."),
                ("First Shade: ", "Early cooling by benches & walks."),
            ],
        ),
        (
            8.86,
            "Mature Trees (10–15 Yrs)",
            "~22% Mature Shade",
            FOREST_GREEN,
            SOFT_TINT,
            [
                ("Broad Canopy: ", "Shade corridors over courts & walks."),
                ("25°F–45°F Cooler: ", "Shaded ground drops surface heat."),
                ("Safe Recess Days: ", "More comfortable outdoor learning."),
            ],
        ),
    ]

    for st_left, st_title, st_metric, st_color, st_tint, st_bullets in stages:
        add_rect(s5, st_left, 1.50, 3.92, 4.32, WHITE, border_color=CARD_BORDER, border_pt=1.25)
        add_rect(s5, st_left, 1.50, 3.92, 0.48, st_color)

        th = s5.shapes.add_textbox(Inches(st_left + 0.15), Inches(1.53), Inches(3.62), Inches(0.42))
        thp = th.text_frame.paragraphs[0]
        thr = thp.add_run()
        thr.text = st_title
        thr.font.name = FONT_HEADING
        thr.font.size = Pt(19)
        thr.font.bold = True
        thr.font.color.rgb = WHITE

        add_rect(s5, st_left + 0.18, 2.10, 3.56, 0.58, st_tint, border_color=CARD_BORDER, border_pt=1.0)
        mb = s5.shapes.add_textbox(Inches(st_left + 0.22), Inches(2.13), Inches(3.48), Inches(0.52))
        mbtf = mb.text_frame
        mbtf.word_wrap = False
        mbtf.vertical_anchor = MSO_ANCHOR.MIDDLE
        mbp = mbtf.paragraphs[0]
        mbp.alignment = PP_ALIGN.CENTER
        mbr = mbp.add_run()
        mbr.text = st_metric
        mbr.font.name = FONT_BODY
        mbr.font.size = Pt(20)
        mbr.font.bold = True
        mbr.font.color.rgb = st_color if st_color != UTRGV_ORANGE else UTRGV_NAVY

        bb = s5.shapes.add_textbox(Inches(st_left + 0.18), Inches(2.82), Inches(3.56), Inches(2.88))
        bbtf = bb.text_frame
        bbtf.word_wrap = True
        bbtf.margin_left = 0
        bbtf.margin_right = 0
        for i, (lead, rest) in enumerate(st_bullets):
            p = bbtf.paragraphs[0] if i == 0 else bbtf.add_paragraph()
            p.space_after = Pt(9)
            p.line_spacing = 1.12
            rb = p.add_run()
            rb.text = "• "
            rb.font.name = FONT_BODY
            rb.font.size = Pt(18)
            rb.font.bold = True
            rb.font.color.rgb = UTRGV_ORANGE

            rl = p.add_run()
            rl.text = lead
            rl.font.name = FONT_BODY
            rl.font.size = Pt(18)
            rl.font.bold = True
            rl.font.color.rgb = UTRGV_NAVY

            rr = p.add_run()
            rr.text = rest
            rr.font.name = FONT_BODY
            rr.font.size = Pt(18)
            rr.font.color.rgb = TEXT_DARK

    add_banner_card(
        s5,
        0.55,
        5.96,
        12.23,
        0.96,
        "Using the 3-Stage Toggle: ",
        "Switch between Before Planting, Year 1, and Mature Trees on the dashboard to share realistic 10–15 year RGV shade returns with parents and leadership.",
        accent_color=FOREST_GREEN,
        bg_color=WHITE,
        font_pt=18,
    )

    add_speaker_notes(
        s5,
        """SLIDE 5 SPEAKER NOTES — REALISTIC 3-STAGE RGV CANOPY TRAJECTORY (TRACK 1):
• Trees are living infrastructure—they appreciate in cooling value every year.
• On the dashboard, administrators can toggle three realistic RGV schoolyard stages:
  1) Before Planting (~4% baseline canopy across typical semi-urban RGV campuses).
  2) Year 1 (~9% planting plan footprint as young native saplings establish roots with watering bags and mulch).
  3) Mature Trees at 10–15 Years (~22% campus shade as native Texas Ebony, Anacua, Live Oak, Cedar Elm, and Montezuma Cypress crowns expand).
• Practical campus outcome: 25°F to 45°F cooler shaded ground surfaces and more safe outdoor recess days.""",
    )

    # =========================================================================
    # SLIDE 6: Track 1 (Admins) — Keeping Campus Data Alive Beyond the Grant
    # =========================================================================
    s6 = prs.slides.add_slide(blank_layout)
    add_chrome(
        s6,
        6,
        total,
        "TRACK 1 • ADMINISTRATORS",
        "Keeping Campus Data Alive Beyond the Grant",
        title_size=30,
    )

    add_card_with_header(
        s6,
        0.55,
        1.52,
        5.96,
        4.26,
        "3 Living Feeds Your Campus Sustains",
        [
            ("Tree Stewardship Logs: ", "Classes check seasonal leaf health, trunk growth, and soil moisture."),
            ("Tree Sponsorship Roster: ", "Tracks adopted campus trees and community padrinos/madrinas."),
            ("Campus Wildlife Map: ", "Updates automatically when 1 adult steward logs wild campus sightings."),
        ],
        header_bg=FOREST_GREEN,
        bullet_pt=18,
        space_after_pt=12,
    )

    add_card_with_header(
        s6,
        6.82,
        1.52,
        5.96,
        4.26,
        "Zero IT Burden & 100% Student Privacy",
        [
            ("Zero District Servers: ", "Lightweight static web portal—no district servers or license fees."),
            ("100% COPPA & FERPA Safe: ", "Zero student logins, zero student names, and zero student face photos."),
            ("Built for Long-Term Handoff: ", "Designed for ongoing stewardship with Texas Trees Foundation."),
        ],
        header_bg=UTRGV_NAVY,
        bullet_pt=18,
        space_after_pt=12,
    )

    add_banner_card(
        s6,
        0.55,
        5.92,
        12.23,
        1.00,
        "Administrator Takeaway: ",
        "Naming just 1 adult Campus Steward keeps your school's tree health and wildlife story alive year after year with zero district IT maintenance.",
        accent_color=UTRGV_ORANGE,
        bg_color=WARM_TINT,
        font_pt=18,
    )

    add_speaker_notes(
        s6,
        """SLIDE 6 SPEAKER NOTES — SUSTAINING DATA BEYOND THE GRANT & ZERO-PII (TRACK 1 CLOSE):
• Answer the #1 administrative sustainability question upfront: zero district IT servers, zero custom databases, and zero software licensing fees after the grant.
• Strict COPPA/FERPA student privacy by architecture: no student ever creates an account, types their name, or uploads a student photo. Everything is aggregated at the school or anonymous class-team level.
• Pause briefly at Minute 20 to thank principals who need to step back to campus duties while welcoming everyone staying into Track 2 for classroom teachers!""",
    )

    # =========================================================================
    # SLIDE 7: Track 2 (Teachers) — Connecting Trees to Science TEKS
    # =========================================================================
    s7 = prs.slides.add_slide(blank_layout)
    add_chrome(
        s7,
        7,
        total,
        "TRACK 2 • CLASSROOM TEACHERS",
        "Connecting Schoolyard Trees to Science TEKS",
        title_size=30,
    )

    add_banner_card(
        s7,
        0.55,
        1.48,
        12.23,
        0.72,
        "Elementary & Middle Science Fit: ",
        "Every outdoor walk reinforces tested Texas Science TEKS & real measurement math—with zero extra grading!",
        accent_color=FOREST_GREEN,
        bg_color=SOFT_TINT,
        font_pt=18,
    )

    add_card_with_header(
        s7,
        0.55,
        2.34,
        3.92,
        4.56,
        "Grade 3 • TEKS 3.9A",
        [
            ("Focus: ", "How sunlight, shade, heat & soil moisture support life."),
            ("Field Skill: ", "Compare 4 surface temps & check root-zone moisture."),
            ("Campus Lab: ", "IR Surface Temp Lab & Tree Journal."),
        ],
        header_bg=FOREST_GREEN,
        bullet_pt=18,
        space_after_pt=10,
    )

    add_card_with_header(
        s7,
        4.70,
        2.34,
        3.92,
        4.56,
        "Grade 4 • TEKS 4.9A",
        [
            ("Focus: ", "Native trees as producers offering food & shelter in food webs."),
            ("Field Skill: ", "Link bird beaks & feet to pods, berries & bark bugs."),
            ("Campus Lab: ", "RGV Birding & Tree Bulletin Board."),
        ],
        header_bg=UTRGV_NAVY,
        bullet_pt=18,
        space_after_pt=10,
    )

    add_card_with_header(
        s7,
        8.86,
        2.34,
        3.92,
        4.56,
        "Grade 5 & MS • TEKS 5.9A",
        [
            ("Focus: ", "How living trees interact with sun, soil, mulch & care."),
            ("Field Skill: ", "Measure trunk growth, check mulch rings & graph cooling."),
            ("Campus Lab: ", "Combined 3-Lab Ecosystem Inquiry."),
        ],
        header_bg=UTRGV_ORANGE,
        bullet_pt=18,
        space_after_pt=10,
    )

    add_speaker_notes(
        s7,
        """SLIDE 7 SPEAKER NOTES — SCIENCE TEKS 3.9A, 4.9A, 5.9A CROSSWALK (TRACK 2 START):
• Welcome elementary and middle school science teachers to Track 2!
• Show how each outdoor walk reinforces vertical Texas Essential Knowledge and Skills (Science TEKS 3.9A, 4.9A, and 5.9A plus middle school ecosystem extensions):
  - TEKS 3.9A: Physical microclimate factors—sunlight, shade, surface heat, and soil moisture.
  - TEKS 4.9A: Native trees as primary producers supporting local insects, pollinators, and birds.
  - TEKS 5.9A: Biotic and abiotic interactions across trees, soil, mulch rings, and human stewardship.""",
    )

    # =========================================================================
    # SLIDE 8: Track 2 (Teachers) — TTFS Lesson 1: Quinceanera of a Tree
    # =========================================================================
    s8 = prs.slides.add_slide(blank_layout)
    add_chrome(
        s8,
        8,
        total,
        "TRACK 2 • TTFS LESSON 1",
        "TTFS Lesson 1: Tracking Tree Health (Quinceañera of a Tree)",
        title_size=28,
    )

    add_banner_card(
        s8,
        0.55,
        1.48,
        12.23,
        0.72,
        "15-Minute Tree Stewardship Journal: ",
        "Classes act as Padrinos & Madrinas caring for young campus trees on their journey toward a 15-year Quinceañera!",
        accent_color=UTRGV_ORANGE,
        bg_color=WARM_TINT,
        font_pt=18,
    )

    steps_s8 = [
        (
            0.55,
            2.34,
            "1. Leaf & Branch Health Check",
            [
                ("Visual Rating: ", "Mark tree vigor as Good, Medium, or Needs Improvement."),
                ("Early Care: ", "Spots heat stress or broken twigs early."),
            ],
            FOREST_GREEN,
        ),
        (
            6.82,
            2.34,
            "2. Trunk Measurement (DBH)",
            [
                ("Wrap at 4.5 Feet: ", "Measure trunk circumference/DBH with tape or string."),
                ("Living Math: ", "Track how much your class tree grows each semester!"),
            ],
            UTRGV_NAVY,
        ),
        (
            0.55,
            4.68,
            "3. 3-Inch Mulch Donut vs. Volcano",
            [
                ("Mulch Donut (Yes!): ", "3-inch mulch ring pulled back from trunk bark."),
                ("No Mulch Volcano: ", "Never pile mulch against bark—trunks must breathe!"),
            ],
            UTRGV_NAVY,
        ),
        (
            6.82,
            4.68,
            "4. Soil Moisture Check",
            [
                ("2-Inch Touch Check: ", "Test soil under the canopy drip line."),
                ("Simple Rule: ", "\"Dry like a cracker\" (water!) vs. \"wrung-out sponge\" (ideal)."),
            ],
            FOREST_GREEN,
        ),
    ]
    for x, y, hdr, bul, bg in steps_s8:
        add_card_with_header(s8, x, y, 5.96, 2.22, hdr, bul, header_bg=bg, bullet_pt=18, space_after_pt=6)

    add_speaker_notes(
        s8,
        """SLIDE 8 SPEAKER NOTES — TTFS LESSON 1: QUINCEAÑERA OF A TREE:
• Walk teachers through Texas Trees Foundation Lesson 1 ("Quinceañera of a Tree") using the Tree Stewardship Journal.
• Cultural connection: students act as padrinos and madrinas caring for their young tree through its early establishment years toward its 15-year Quinceañera canopy.
• Cover the four 15-minute outdoor checks:
  1) Leaf & branch health rating (Good / Medium / Needs Improvement).
  2) Trunk measurement (DBH at 4.5 ft, or string wrap for young saplings).
  3) Checking for a healthy 3-inch Mulch Donut vs. avoiding a suffocating Mulch Volcano.
  4) Finger soil moisture check ("dry like a cracker" vs. "damp like a wrung-out sponge").""",
    )

    # =========================================================================
    # SLIDE 9: Track 2 (Teachers) — Outdoor Heat Inquiry: IR Surface Temp Lab
    # =========================================================================
    s9 = prs.slides.add_slide(blank_layout)
    add_chrome(
        s9,
        9,
        total,
        "TRACK 2 • OUTDOOR HEAT LAB",
        "Outdoor Heat Inquiry: The IR Surface Temp Lab",
        title_size=30,
    )

    add_card_with_header(
        s9,
        0.55,
        1.52,
        5.96,
        5.38,
        "Compare 4 Schoolyard Surfaces",
        [
            ("1. Sunny Blacktop / Asphalt: ", "Absorbs sunlight fastest—usually hottest zone on campus."),
            ("2. Playground Surface: ", "Scan rubber surfacing, court paint, or play borders."),
            ("3. Open Sunny Grass: ", "Compare living grass right next to paved asphalt."),
            ("4. Native Tree Shade: ", "Scan shaded ground beneath a campus tree crown!"),
        ],
        header_bg=FOREST_GREEN,
        bullet_pt=18,
        space_after_pt=12,
    )

    add_card_with_header(
        s9,
        6.82,
        1.52,
        5.96,
        2.58,
        "Laser Thermometer Safety Rule",
        [
            ("Ground & Bark Only: ", "Aim downward 12–24 in from surface; never at eyes or glass."),
            ("Never Touch Hot Asphalt: ", "Measure extreme heat safely without touching pavement!"),
        ],
        header_bg=UTRGV_ORANGE,
        card_bg=WARM_TINT,
        bullet_pt=18,
        space_after_pt=8,
    )

    add_card_with_header(
        s9,
        6.82,
        4.28,
        5.96,
        2.62,
        "Simple Cooling Subtraction",
        [
            ("Formula: ", "Sunny Blacktop (°F) − Tree Shade (°F) = Cooling Power (°F)."),
            ("Real Campus Data: ", "Students regularly find a 25°F–45°F shade drop outdoors!"),
        ],
        header_bg=UTRGV_NAVY,
        card_bg=SOFT_TINT,
        bullet_pt=18,
        space_after_pt=8,
    )

    add_speaker_notes(
        s9,
        """SLIDE 9 SPEAKER NOTES — IR SURFACE TEMP LAB & LASER SAFETY:
• Demonstrate how quick and engaging the IR Surface Temp Lab is with a handheld infrared thermometer.
• Stress the two simple classroom safety rules before going outside:
  1) Point the thermometer strictly downward at ground surfaces or tree bark (12–24 inches away)—never at eyes, faces, or windows.
  2) Never touch hot sunny blacktop or playground equipment with bare hands.
• Students scan 4 schoolyard surfaces (sunny blacktop, playground surface, open grass, and tree shade) and subtract Tree Shade from Sunny Blacktop to discover their tree's real-time cooling power!""",
    )

    # =========================================================================
    # SLIDE 10: Track 2 (Teachers) — TTFS Lesson 2: RGV Birding & Biodiversity
    # =========================================================================
    s10 = prs.slides.add_slide(blank_layout)
    add_chrome(
        s10,
        10,
        total,
        "TRACK 2 • TTFS LESSON 2",
        "TTFS Lesson 2: RGV Birding & Biodiversity",
        title_size=30,
    )

    add_card_with_header(
        s10,
        0.55,
        1.52,
        5.96,
        5.38,
        "5 Signature RGV Birds to Spot",
        [
            ("Green Jay: ", "Bright green, blue & yellow Rio Grande Valley icon."),
            ("Great Kiskadee: ", "Bold yellow belly & cheerful \"Kis-ka-dee!\" call."),
            ("Plain Chachalaca: ", "Vocal native brushland bird heard in morning trees."),
            ("Golden-fronted Woodpecker: ", "Gold nape; hunts insects along tree bark."),
            ("Buff-bellied Hummingbird: ", "Visits native blooms along courtyard edges."),
        ],
        header_bg=FOREST_GREEN,
        bullet_pt=18,
        space_after_pt=10,
    )

    add_card_with_header(
        s10,
        6.82,
        1.52,
        5.96,
        5.38,
        "Classroom Birding & Tree Bulletin Board",
        [
            ("\"Parts of a Cowboy\" ID: ", "Fun TTFS field marks (Hat = Crown, Bandana = Throat, Lasso = Beak, Boots = Feet)."),
            ("Digital or Corkboard: ", "Log sightings on the web Bulletin Board or a hallway corkboard."),
            ("+1 Bird Spotted Tally: ", "Track seasonal bird & pollinator visits by class."),
            ("Living Habitat Proof: ", "Watch wildlife visits rise as campus shade trees grow!"),
        ],
        header_bg=UTRGV_NAVY,
        bullet_pt=18,
        space_after_pt=11,
    )

    add_speaker_notes(
        s10,
        """SLIDE 10 SPEAKER NOTES — TTFS LESSON 2: RGV BIRDING & BIODIVERSITY:
• Introduce the 5 signature Rio Grande Valley birds highlighted in TTFS Lesson 2: Green Jay, Great Kiskadee, Plain Chachalaca, Golden-fronted Woodpecker, and Buff-bellied Hummingbird.
• Show teachers how the classroom Birding & Tree Bulletin Board uses Texas Trees Foundation's kid-friendly "Parts of a Cowboy" visual cues (crown, throat, beak, feet) so beginners can spot field marks immediately.
• Works equally well projected on a classroom smartboard or pinned as paper cards on a physical hallway corkboard!""",
    )

    # =========================================================================
    # SLIDE 11: Track 2 (Teachers) — Student-Safe Wildlife Spotting (Seek + 1 Steward)
    # =========================================================================
    s11 = prs.slides.add_slide(blank_layout)
    add_chrome(
        s11,
        11,
        total,
        "TRACK 2 • ZERO-PII WILDLIFE WORKFLOW",
        "Student-Safe Wildlife Spotting: Seek + 1 Adult Steward",
        title_size=28,
    )

    add_card_with_header(
        s11,
        0.55,
        1.52,
        5.96,
        4.26,
        "Pre-K–8 Students: Free Seek App",
        [
            ("Free App: ", "Seek by iNaturalist on shared school iPads."),
            ("Works 100% Offline: ", "Identifies leaves, bugs & birds with zero Wi-Fi."),
            ("Zero Student Logins: ", "No accounts, no names, no GPS uploads (COPPA safe)."),
            ("Instant Badges: ", "On-screen species ID sparks outdoor curiosity!"),
        ],
        header_bg=FOREST_GREEN,
        bullet_pt=18,
        space_after_pt=9,
    )

    add_card_with_header(
        s11,
        6.82,
        1.52,
        5.96,
        4.26,
        "1 Adult Campus Steward: Live Map Feed",
        [
            ("1 Adult Account: ", "One teacher, coach, or librarian holds an adult iNaturalist login."),
            ("School Handle Only: ", "Non-PII name (e.g., \"hinojosa_outdoor_lab\")."),
            ("3–5 Wild Photos: ", "Upload verified wild campus birds, bugs, or blooms."),
            ("Auto-Dashboard Sync: ", "Wild campus sightings appear on your school map!"),
        ],
        header_bg=UTRGV_NAVY,
        bullet_pt=18,
        space_after_pt=9,
    )

    add_banner_card(
        s11,
        0.55,
        5.92,
        12.23,
        1.00,
        "Cool Schools Camera Rule: ",
        "Point lenses at Leaves, Bark, Bugs & Birds ONLY — Zero Student Faces or Name Badges! Release every bug gently right where found.",
        accent_color=UTRGV_ORANGE,
        bg_color=WARM_TINT,
        font_pt=18,
    )

    add_speaker_notes(
        s11,
        """SLIDE 11 SPEAKER NOTES — STUDENT-SAFE SEEK + 1 ADULT CAMPUS STEWARD:
• Clarify the clean two-tier privacy model that protects Pre-K–8 students under COPPA/FERPA and iNaturalist's 13+ terms:
  1) Students use the free "Seek by iNaturalist" app offline on shared iPads—zero logins, zero student names, zero photos uploaded to the internet.
  2) One designated adult Campus Steward per school logs 3–5 verified wild species photos using an adult staff account with an anonymous school handle.
• Reinforce the Cool Schools Camera Rule: point cameras strictly at leaves, bark, bugs, and birds—never student faces or name badges!""",
    )

    # =========================================================================
    # SLIDE 12: Track 2 (Teachers) — Offline Mode & 8.5" x 11" Paper Field Sheets
    # =========================================================================
    s12 = prs.slides.add_slide(blank_layout)
    add_chrome(
        s12,
        12,
        total,
        "TRACK 2 • OFFLINE & CLIPBOARD READY",
        "No Wi-Fi Outdoors? Offline Mode & 8.5\" × 11\" Paper Sheets",
        title_size=28,
    )

    add_card_with_header(
        s12,
        0.55,
        1.52,
        5.96,
        4.26,
        "Option A: Automatic Tablet Offline Mode",
        [
            ("Open Once on Wi-Fi: ", "Load any lab page indoors before heading outside."),
            ("Auto-Cached Outdoors: ", "Tree Journal, IR Temp Lab & Bird Guide work with zero outdoor Wi-Fi."),
            ("Local & Private: ", "Class notes stay on the classroom tablet (Zero-PII)."),
        ],
        header_bg=FOREST_GREEN,
        bullet_pt=18,
        space_after_pt=11,
    )

    add_card_with_header(
        s12,
        6.82,
        1.52,
        5.96,
        4.26,
        "Option B: 8.5\" × 11\" Clipboard Sheets",
        [
            ("One-Click Print: ", "Every lab page has a \"Print 8.5\" × 11\" Field Sheet\" button."),
            ("Copier Ready: ", "Clean black-and-white tables for pencils & clipboards."),
            ("Team Codes Only: ", "Uses anonymous codes (\"Room 204 - Team B\"), zero student names."),
        ],
        header_bg=UTRGV_NAVY,
        bullet_pt=18,
        space_after_pt=11,
    )

    add_banner_card(
        s12,
        0.55,
        5.92,
        12.23,
        1.00,
        "Ready for Every Classroom: ",
        "Whether you have 25 iPads, 1 teacher device, or paper clipboards, every class can run these 20-minute outdoor labs today.",
        accent_color=FOREST_GREEN,
        bg_color=SOFT_TINT,
        font_pt=18,
    )

    add_speaker_notes(
        s12,
        """SLIDE 12 SPEAKER NOTES — OFFLINE MODE & 8.5" x 11" PAPER FIELD SHEETS:
• Remove any worry about weak playground Wi-Fi or limited devices:
  - Option A (Tablets): Opening the dashboard once on school Wi-Fi caches the pages automatically so they work offline outdoors.
  - Option B (Paper Clipboards): Every single digital lab includes a one-click 8.5" × 11" printable worksheet ready for standard school copiers, pencils, and clipboards.""",
    )

    # =========================================================================
    # SLIDE 13: Q&A, Technical Assistance & What's Ahead in Spring (Session #2)
    # =========================================================================
    s13 = prs.slides.add_slide(blank_layout)
    add_chrome(
        s13,
        13,
        total,
        "SUPPORT & SPRING PREVIEW",
        "Q&A, Technical Assistance & What's Ahead in Spring",
        title_size=29,
    )

    add_card_with_header(
        s13,
        0.55,
        1.52,
        5.96,
        4.26,
        "Request Technical Assistance Anytime",
        [
            ("UTRGV Dashboard & Labs: ", "agroecology@utrgv.edu"),
            ("TTFS Lessons & Tree Care: ", "education@texastrees.org"),
            ("24–48 Hr Help Desk: ", "Support for field kits, print sheets, Steward setup, or tree health alerts."),
            ("Zero Cost to Districts: ", "Included for all 14 Donna & Mercedes ISD schools."),
        ],
        header_bg=FOREST_GREEN,
        bullet_pt=18,
        space_after_pt=10,
    )

    add_card_with_header(
        s13,
        6.82,
        1.52,
        5.96,
        4.26,
        "Coming Up in Spring 2027",
        [
            ("Spring Online Session #2: ", "Share early campus heat & tree logs and preview warm-season shade gains."),
            ("April City Nature Challenge: ", "Optional 20-minute Schoolyard Friday BioBlitz celebrating RGV wildlife!"),
            ("Campus Bulletin Showcase: ", "Celebrate class stewardship tallies across all 14 schools."),
        ],
        header_bg=UTRGV_NAVY,
        bullet_pt=18,
        space_after_pt=10,
    )

    add_banner_card(
        s13,
        0.55,
        5.92,
        12.23,
        1.00,
        "Live Q&A: ",
        "What questions can we answer about your campus dashboard, outdoor thermometers, tree care checks, or classroom iPads?",
        accent_color=UTRGV_ORANGE,
        bg_color=WARM_TINT,
        font_pt=19,
    )

    add_speaker_notes(
        s13,
        """SLIDE 13 SPEAKER NOTES — Q&A, TECHNICAL ASSISTANCE & SPRING PREVIEW:
• Share our two institutional Technical Assistance contacts:
  - agroecology@utrgv.edu (dashboard walkthroughs, IR Surface Temp Lab questions, Seek/iNaturalist setup).
  - education@texastrees.org (TTFS curriculum packets, Tree Stewardship lessons, and campus tree care questions).
• Preview Spring 2027 Online Training Session #2 plus the optional 20-minute Schoolyard Friday activity during April's Lower Rio Grande Valley City Nature Challenge.
• Open the floor and chat for live Q&A!""",
    )

    # =========================================================================
    # SLIDE 14: Thank You & Quick Next Steps Checklist
    # =========================================================================
    s14 = prs.slides.add_slide(blank_layout)
    add_chrome(
        s14,
        14,
        total,
        "THANK YOU & NEXT STEPS",
        "Thank You! Quick Next Steps Checklist",
        title_size=30,
    )

    checklist = [
        (
            0.55,
            1.50,
            "1. Bookmark the Dashboard",
            [
                ("Save Link: ", "https://sunaxle.github.io/ttfs-cool-schools-dashboard/"),
                ("Explore: ", "Check your campus 3-stage shade & impact tabs."),
            ],
            FOREST_GREEN,
        ),
        (
            6.82,
            1.50,
            "2. Name 1 Adult Campus Steward",
            [
                ("1 Point Person: ", "Pick 1 teacher, coach, or librarian per school."),
                ("Live Wildlife: ", "Logs verified campus sightings under a school handle."),
            ],
            UTRGV_NAVY,
        ),
        (
            0.55,
            3.80,
            "3. Ask IT for Free Seek App",
            [
                ("Push to iPads: ", "Ask IT to install free Seek by iNaturalist ($0)."),
                ("100% Safe: ", "Offline species ID with zero student logins or PII."),
            ],
            UTRGV_NAVY,
        ),
        (
            6.82,
            3.80,
            "4. Try One 20-Min Walk",
            [
                ("Start Small: ", "Run one 20-min tree check or 4-surface temp walk!"),
                ("Flexible: ", "Use offline tablets or 8.5\" × 11\" clipboard sheets."),
            ],
            UTRGV_ORANGE,
        ),
    ]
    for x, y, hdr, bul, bg in checklist:
        add_card_with_header(s14, x, y, 5.96, 2.16, hdr, bul, header_bg=bg, bullet_pt=18, space_after_pt=6)

    add_banner_card(
        s14,
        0.55,
        6.08,
        12.23,
        0.86,
        "Reach Out Anytime: ",
        "agroecology@utrgv.edu  •  education@texastrees.org  •  Thank you, Donna ISD & Mercedes ISD!",
        accent_color=FOREST_GREEN,
        bg_color=SOFT_TINT,
        font_pt=18,
    )

    add_speaker_notes(
        s14,
        """SLIDE 14 SPEAKER NOTES — CLOSING & 4-STEP CHECKLIST:
• Leave administrators and teachers with 4 quick, practical next steps:
  1) Bookmark https://sunaxle.github.io/ttfs-cool-schools-dashboard/.
  2) Identify 1 adult Campus Steward per school.
  3) Ask District IT to push the free Seek by iNaturalist app to shared class iPads.
  4) Try one 20-minute outdoor tree health or surface temperature walk this semester!
• Thank all 14 Donna ISD and Mercedes ISD campuses and remind everyone that agroecology@utrgv.edu and education@texastrees.org are available anytime.""",
    )

    repo_root = Path(__file__).resolve().parent.parent
    out_path = repo_root / "docs" / "TTFS_UTRGV_Online_Training_Session_1_Jan2027.pptx"
    out_path.parent.mkdir(parents=True, exist_ok=True)
    prs.save(str(out_path))
    return out_path


if __name__ == "__main__":
    output_file = build_deck()
    print(f"Generated 14-slide editable deck: {output_file}")
