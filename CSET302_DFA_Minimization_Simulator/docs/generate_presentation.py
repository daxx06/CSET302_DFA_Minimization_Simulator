#!/usr/bin/env python3
"""Generate pastel-themed M2_Presentation.pptx for CSET302 DFA Minimization Simulator."""

from __future__ import annotations

from pathlib import Path
from PIL import Image
from pptx import Presentation
from pptx.dml.color import RGBColor
from pptx.enum.shapes import MSO_SHAPE
from pptx.enum.text import MSO_ANCHOR, PP_ALIGN
from pptx.util import Inches, Pt


DOCS_DIR = Path(__file__).resolve().parent
SHOTS_DIR = DOCS_DIR / "screenshots"
OUT_PPTX = DOCS_DIR / "M2_Presentation.pptx"

# Soft Pastel Palette
BG_CREAM = RGBColor(250, 249, 255)      # #FAF9FF (airy warm pastel canvas)
WHITE = RGBColor(255, 255, 255)

LAVENDER_BG = RGBColor(238, 242, 255)   # #EEF2FF
LAVENDER_HDR = RGBColor(224, 231, 255)  # #E0E7FF
LAVENDER_BD = RGBColor(165, 180, 252)   # #A5B4FC
LAVENDER_TXT = RGBColor(55, 48, 163)    # #3730A3

MINT_BG = RGBColor(236, 253, 245)       # #ECFDF5
MINT_BD = RGBColor(110, 231, 183)       # #6EE7B7
MINT_TXT = RGBColor(6, 95, 70)          # #065F46

BUTTER_BG = RGBColor(255, 251, 235)     # #FFFBEB
BUTTER_BD = RGBColor(252, 211, 77)      # #FCD34D
BUTTER_TXT = RGBColor(146, 64, 14)      # #92400E

SKY_BG = RGBColor(240, 249, 255)        # #F0F9FF
SKY_BD = RGBColor(125, 211, 252)        # #7DD3FC
SKY_TXT = RGBColor(7, 89, 133)          # #075985

BLUSH_BG = RGBColor(253, 242, 248)      # #FDF2F8
BLUSH_BD = RGBColor(249, 168, 212)      # #F9A8D4
BLUSH_TXT = RGBColor(157, 23, 77)       # #9D174D

LILAC_BG = RGBColor(245, 243, 255)      # #F5F3FF
LILAC_BD = RGBColor(196, 181, 253)      # #C4B5FD

BORDER_SOFT = RGBColor(226, 232, 240)   # #E2E8F0
TEXT_MAIN = RGBColor(30, 41, 59)        # #1E293B (readable slate charcoal)
TEXT_MUTED = RGBColor(71, 85, 105)      # #475569

FONT_MAIN = "Calibri"


def set_slide_bg(slide, color: RGBColor) -> None:
    bg = slide.background
    fill = bg.fill
    fill.solid()
    fill.fore_color.rgb = color


def add_header(slide, title: str, subtitle: str, slide_num: int, total_slides: int, tag: str) -> None:
    set_slide_bg(slide, BG_CREAM)

    # Soft pastel header bar
    bar = slide.shapes.add_shape(MSO_SHAPE.RECTANGLE, Inches(0), Inches(0), Inches(13.333), Inches(0.96))
    bar.fill.solid()
    bar.fill.fore_color.rgb = LAVENDER_HDR
    bar.line.fill.background()

    # Pastel bottom border line
    accent = slide.shapes.add_shape(MSO_SHAPE.RECTANGLE, Inches(0), Inches(0.96), Inches(13.333), Inches(0.04))
    accent.fill.solid()
    accent.fill.fore_color.rgb = LAVENDER_BD
    accent.line.fill.background()

    # Title & subtitle text
    tb = slide.shapes.add_textbox(Inches(0.5), Inches(0.11), Inches(10.6), Inches(0.78))
    tf = tb.text_frame
    tf.word_wrap = True
    tf.margin_left = tf.margin_right = tf.margin_top = tf.margin_bottom = 0

    p1 = tf.paragraphs[0]
    p1.text = title
    p1.font.name = FONT_MAIN
    p1.font.size = Pt(21.5)
    p1.font.bold = True
    p1.font.color.rgb = TEXT_MAIN

    p2 = tf.add_paragraph()
    p2.text = subtitle
    p2.font.name = FONT_MAIN
    p2.font.size = Pt(11.5)
    p2.font.color.rgb = TEXT_MUTED

    # Pastel section pill on top-right
    badge = slide.shapes.add_shape(
        MSO_SHAPE.ROUNDED_RECTANGLE, Inches(11.2), Inches(0.26), Inches(1.68), Inches(0.42)
    )
    badge.adjustments[0] = 0.25
    badge.fill.solid()
    badge.fill.fore_color.rgb = WHITE
    badge.line.color.rgb = LAVENDER_BD
    badge.line.width = Pt(1.2)
    btf = badge.text_frame
    btf.vertical_anchor = MSO_ANCHOR.MIDDLE
    bp = btf.paragraphs[0]
    bp.text = tag
    bp.alignment = PP_ALIGN.CENTER
    bp.font.name = FONT_MAIN
    bp.font.size = Pt(10.5)
    bp.font.bold = True
    bp.font.color.rgb = LAVENDER_TXT

    # Clean footer without batch label
    ft = slide.shapes.add_textbox(Inches(0.5), Inches(7.16), Inches(12.333), Inches(0.25))
    ftf = ft.text_frame
    ftf.margin_left = ftf.margin_right = ftf.margin_top = ftf.margin_bottom = 0
    fp = ftf.paragraphs[0]
    fp.text = f"CSET302 — Automata Theory & Computability | Topic #3: DFA Minimization Simulator   •   Slide {slide_num} / {total_slides}"
    fp.alignment = PP_ALIGN.RIGHT
    fp.font.name = FONT_MAIN
    fp.font.size = Pt(9.5)
    fp.font.color.rgb = TEXT_MUTED


def add_card(
    slide,
    left: float,
    top: float,
    width: float,
    height: float,
    title: str = "",
    fill_color: RGBColor = WHITE,
    border_color: RGBColor = BORDER_SOFT,
    accent_color: RGBColor | None = None,
    title_color: RGBColor = TEXT_MAIN,
):
    card = slide.shapes.add_shape(
        MSO_SHAPE.ROUNDED_RECTANGLE, Inches(left), Inches(top), Inches(width), Inches(height)
    )
    card.adjustments[0] = 0.03
    card.fill.solid()
    card.fill.fore_color.rgb = fill_color
    card.line.color.rgb = border_color
    card.line.width = Pt(1.3)

    if accent_color is not None:
        strip = slide.shapes.add_shape(
            MSO_SHAPE.RECTANGLE, Inches(left + 0.03), Inches(top + 0.1), Inches(0.08), Inches(height - 0.2)
        )
        strip.fill.solid()
        strip.fill.fore_color.rgb = accent_color
        strip.line.fill.background()

    if title:
        tx_left = left + (0.22 if accent_color else 0.18)
        tb = slide.shapes.add_textbox(Inches(tx_left), Inches(top + 0.1), Inches(width - 0.35), Inches(0.35))
        tf = tb.text_frame
        tf.word_wrap = True
        tf.margin_left = tf.margin_right = tf.margin_top = tf.margin_bottom = 0
        p = tf.paragraphs[0]
        p.text = title
        p.font.name = FONT_MAIN
        p.font.size = Pt(14)
        p.font.bold = True
        p.font.color.rgb = title_color
    return card


def add_bullets(
    slide,
    left: float,
    top: float,
    width: float,
    height: float,
    items: list[tuple[str, str] | str],
    font_size: int = 12,
    space_after: int = 5,
) -> None:
    tb = slide.shapes.add_textbox(Inches(left), Inches(top), Inches(width), Inches(height))
    tf = tb.text_frame
    tf.word_wrap = True
    tf.margin_left = tf.margin_right = tf.margin_top = tf.margin_bottom = 0

    for idx, item in enumerate(items):
        p = tf.paragraphs[0] if idx == 0 else tf.add_paragraph()
        p.space_after = Pt(space_after)
        p.line_spacing = 1.15
        if isinstance(item, tuple):
            lead, rest = item
            r0 = p.add_run()
            r0.text = "• " + lead + " "
            r0.font.name = FONT_MAIN
            r0.font.size = Pt(font_size)
            r0.font.bold = True
            r0.font.color.rgb = TEXT_MAIN

            r1 = p.add_run()
            r1.text = rest
            r1.font.name = FONT_MAIN
            r1.font.size = Pt(font_size)
            r1.font.color.rgb = TEXT_MUTED
        else:
            r0 = p.add_run()
            r0.text = "• " + item
            r0.font.name = FONT_MAIN
            r0.font.size = Pt(font_size)
            r0.font.color.rgb = TEXT_MAIN


def add_image_fit(slide, img_path: Path, left: float, top: float, max_w: float, max_h: float) -> None:
    with Image.open(img_path) as im:
        iw, ih = im.size
    ratio = iw / ih
    w = max_w
    h = w / ratio
    if h > max_h:
        h = max_h
        w = h * ratio
    x = left + (max_w - w) / 2
    y = top + (max_h - h) / 2

    frame = slide.shapes.add_shape(
        MSO_SHAPE.ROUNDED_RECTANGLE, Inches(x - 0.05), Inches(y - 0.05), Inches(w + 0.1), Inches(h + 0.1)
    )
    frame.adjustments[0] = 0.02
    frame.fill.solid()
    frame.fill.fore_color.rgb = WHITE
    frame.line.color.rgb = LAVENDER_BD
    frame.line.width = Pt(1.3)
    slide.shapes.add_picture(str(img_path), Inches(x), Inches(y), width=Inches(w), height=Inches(h))


def style_table_cell(
    cell,
    text: str,
    font_size: int = 10.5,
    bold: bool = False,
    color: RGBColor = TEXT_MAIN,
    bg: RGBColor | None = None,
    align=PP_ALIGN.LEFT,
) -> None:
    if bg is not None:
        cell.fill.solid()
        cell.fill.fore_color.rgb = bg
    cell.vertical_anchor = MSO_ANCHOR.MIDDLE
    cell.margin_left = Inches(0.08)
    cell.margin_right = Inches(0.08)
    cell.margin_top = Inches(0.05)
    cell.margin_bottom = Inches(0.05)
    tf = cell.text_frame
    tf.word_wrap = True
    p = tf.paragraphs[0]
    p.text = text
    p.alignment = align
    p.font.name = FONT_MAIN
    p.font.size = Pt(font_size)
    p.font.bold = bold
    p.font.color.rgb = color


def build_presentation() -> None:
    prs = Presentation()
    prs.slide_width = Inches(13.333)
    prs.slide_height = Inches(7.5)
    blank = prs.slide_layouts[6]
    total_slides = 11

    # =========================================================================
    # SLIDE 1: SOFT PASTEL TITLE SLIDE (Batch 65 appears ONLY here)
    # =========================================================================
    s1 = prs.slides.add_slide(blank)
    set_slide_bg(s1, BG_CREAM)

    # Pastel rainbow accent ribbon at top
    ribbon_colors = [LAVENDER_BD, MINT_BD, BUTTER_BD, BLUSH_BD]
    seg_w = 13.333 / len(ribbon_colors)
    for i, rc in enumerate(ribbon_colors):
        seg = s1.shapes.add_shape(MSO_SHAPE.RECTANGLE, Inches(i * seg_w), Inches(0), Inches(seg_w + 0.01), Inches(0.14))
        seg.fill.solid()
        seg.fill.fore_color.rgb = rc
        seg.line.fill.background()

    # Soft decorative pastel hero card behind title
    hero = s1.shapes.add_shape(
        MSO_SHAPE.ROUNDED_RECTANGLE, Inches(0.75), Inches(0.62), Inches(11.83), Inches(3.5)
    )
    hero.adjustments[0] = 0.04
    hero.fill.solid()
    hero.fill.fore_color.rgb = LILAC_BG
    hero.line.color.rgb = LAVENDER_BD
    hero.line.width = Pt(1.4)

    pill = s1.shapes.add_shape(MSO_SHAPE.ROUNDED_RECTANGLE, Inches(1.1), Inches(0.92), Inches(6.05), Inches(0.42))
    pill.adjustments[0] = 0.3
    pill.fill.solid()
    pill.fill.fore_color.rgb = LAVENDER_HDR
    pill.line.color.rgb = LAVENDER_BD
    pill.line.width = Pt(1.1)
    ptf = pill.text_frame
    ptf.vertical_anchor = MSO_ANCHOR.MIDDLE
    pp = ptf.paragraphs[0]
    pp.text = "CSET302 · AUTOMATA THEORY & COMPUTABILITY · MILESTONE-II"
    pp.alignment = PP_ALIGN.CENTER
    pp.font.name = FONT_MAIN
    pp.font.size = Pt(11.5)
    pp.font.bold = True
    pp.font.color.rgb = LAVENDER_TXT

    # Batch 65 pill (only on Slide 1)
    batch_pill = s1.shapes.add_shape(MSO_SHAPE.ROUNDED_RECTANGLE, Inches(10.55), Inches(0.92), Inches(1.65), Inches(0.42))
    batch_pill.adjustments[0] = 0.3
    batch_pill.fill.solid()
    batch_pill.fill.fore_color.rgb = MINT_BG
    batch_pill.line.color.rgb = MINT_BD
    batch_pill.line.width = Pt(1.2)
    btf = batch_pill.text_frame
    btf.vertical_anchor = MSO_ANCHOR.MIDDLE
    bp = btf.paragraphs[0]
    bp.text = "Batch 65"
    bp.alignment = PP_ALIGN.CENTER
    bp.font.name = FONT_MAIN
    bp.font.size = Pt(12.5)
    bp.font.bold = True
    bp.font.color.rgb = MINT_TXT

    tbox = s1.shapes.add_textbox(Inches(1.1), Inches(1.55), Inches(11.1), Inches(1.65))
    ttf = tbox.text_frame
    ttf.word_wrap = True
    tp1 = ttf.paragraphs[0]
    tp1.text = "DFA Minimization Simulator"
    tp1.font.name = FONT_MAIN
    tp1.font.size = Pt(42)
    tp1.font.bold = True
    tp1.font.color.rgb = TEXT_MAIN

    tp2 = ttf.add_paragraph()
    tp2.text = "Unreachable State Pruning  ·  Myhill–Nerode Table-Filling  ·  Partition Refinement  ·  Quotient Synthesis  ·  Equivalence Proof"
    tp2.font.name = FONT_MAIN
    tp2.font.size = Pt(15.5)
    tp2.font.color.rgb = LAVENDER_TXT

    meta_bar = s1.shapes.add_textbox(Inches(1.1), Inches(3.45), Inches(11.1), Inches(0.45))
    mtf = meta_bar.text_frame
    mp = mtf.paragraphs[0]
    mp.text = "Topic #3   |   3rd Year B.Tech.   |   Batch 65   |   November 2026"
    mp.font.name = FONT_MAIN
    mp.font.size = Pt(13.5)
    mp.font.bold = True
    mp.font.color.rgb = TEXT_MUTED

    members = [
        ("Daksh Bhatnagar", "S24CSU2466", "Input Engine & Reachability BFS", LAVENDER_BG, LAVENDER_BD, LAVENDER_TXT),
        ("Pranjal", "S24CSU2452", "Myhill–Nerode Table-Filling", MINT_BG, MINT_BD, MINT_TXT),
        ("Kushal Garg", "S24CSEU2468", "Partition Refinement & Quotient", BUTTER_BG, BUTTER_BD, BUTTER_TXT),
        ("Rakesh Kukkadapu", "S24CSEU2438", "SVG Visualizer, Proof & Validation", BLUSH_BG, BLUSH_BD, BLUSH_TXT),
    ]
    for idx, (name, roll, role, bg_c, bd_c, tx_c) in enumerate(members):
        x = 0.75 + idx * 3.01
        card = s1.shapes.add_shape(MSO_SHAPE.ROUNDED_RECTANGLE, Inches(x), Inches(4.5), Inches(2.81), Inches(2.0))
        card.adjustments[0] = 0.06
        card.fill.solid()
        card.fill.fore_color.rgb = bg_c
        card.line.color.rgb = bd_c
        card.line.width = Pt(1.6)

        cb = s1.shapes.add_textbox(Inches(x + 0.18), Inches(4.7), Inches(2.45), Inches(1.65))
        ctf = cb.text_frame
        ctf.word_wrap = True
        p0 = ctf.paragraphs[0]
        p0.text = f"Member {idx + 1}"
        p0.font.name = FONT_MAIN
        p0.font.size = Pt(10.5)
        p0.font.bold = True
        p0.font.color.rgb = TEXT_MUTED

        p1 = ctf.add_paragraph()
        p1.text = name
        p1.font.name = FONT_MAIN
        p1.font.size = Pt(16)
        p1.font.bold = True
        p1.font.color.rgb = TEXT_MAIN

        p2 = ctf.add_paragraph()
        p2.text = roll
        p2.font.name = FONT_MAIN
        p2.font.size = Pt(12.5)
        p2.font.bold = True
        p2.font.color.rgb = tx_c
        p2.space_after = Pt(7)

        p3 = ctf.add_paragraph()
        p3.text = role
        p3.font.name = FONT_MAIN
        p3.font.size = Pt(11.5)
        p3.font.color.rgb = TEXT_MUTED

    # =========================================================================
    # SLIDE 2: PROBLEM STATEMENT & FORMAL SPECIFICATION
    # =========================================================================
    s2 = prs.slides.add_slide(blank)
    add_header(
        s2,
        "1. Problem Statement & Formal Automata Specification",
        "Why DFA minimization matters and the mathematical foundations behind M′ = M / ≡_M",
        2,
        total_slides,
        "THEORY",
    )

    add_card(s2, 0.5, 1.25, 6.0, 2.7, "Problem Motivation & Objectives", fill_color=LAVENDER_BG, border_color=LAVENDER_BD, accent_color=LAVENDER_BD)
    add_bullets(
        s2,
        0.72,
        1.75,
        5.55,
        2.05,
        [
            ("Redundant States:", "DFAs from Thompson + subset construction or manual design often contain unreachable and equivalent states."),
            ("Engineering Impact:", "Minimizing reduces transition-table memory and simplifies lexical analyzers & hardware FSMs without altering L(M)."),
            ("Pedagogical Gap:", "Most visualizers hide intermediate witness strings and partition splits; our tool visualizes both methods step-by-step."),
        ],
        font_size=12,
    )

    add_card(s2, 6.75, 1.25, 6.08, 2.7, "Formal 5-Tuple & Quotient Theorem", fill_color=MINT_BG, border_color=MINT_BD, accent_color=MINT_BD)
    add_bullets(
        s2,
        6.97,
        1.75,
        5.65,
        2.05,
        [
            ("DFA Model:", "M = (Q, Σ, δ, q₀, F), with ε ∉ Σ and total transition function δ : Q × Σ → Q."),
            ("Reachability:", "Q_reach = { q ∈ Q | ∃w ∈ Σ*, δ̂(q₀, w) = q }. States in Q \\ Q_reach are pruned first."),
            ("Myhill–Nerode (≡_M):", "p ≡_M q  iff  ∀w ∈ Σ*,  δ̂(p, w) ∈ F ⇔ δ̂(q, w) ∈ F."),
            ("Uniqueness:", "M′ = (Q/≡_M, Σ, δ′, [q₀], F′) is minimal and unique up to state isomorphism."),
        ],
        font_size=11.8,
    )

    add_card(s2, 0.5, 4.18, 12.33, 2.72, "CSET302 Minimum Technical Standard — 5-Stage Pipeline", fill_color=WHITE, border_color=LILAC_BD)
    stages = [
        ("1. User Input", "Table Builder, DSL & JSON\nValidate + DEAD Trap State", LAVENDER_BG, LAVENDER_BD, LAVENDER_TXT),
        ("2. Reachability", "BFS from Start State q₀\nEliminate Unreachable States", MINT_BG, MINT_BD, MINT_TXT),
        ("3. Dual Algorithms", "Myhill–Nerode Table-Filling\n+ Partition Refinement Πₖ", BUTTER_BG, BUTTER_BD, BUTTER_TXT),
        ("4. Quotient M′", "Build Equivalence Classes\nSVG Graphs & Metrics", SKY_BG, SKY_BD, SKY_TXT),
        ("5. Validation", "Product-DFA BFS Proof\nString Trace + 8-Case Suite", BLUSH_BG, BLUSH_BD, BLUSH_TXT),
    ]
    for i, (st_title, st_body, bg_c, bd_c, tx_c) in enumerate(stages):
        sx = 0.72 + i * 2.42
        box = s2.shapes.add_shape(MSO_SHAPE.ROUNDED_RECTANGLE, Inches(sx), Inches(4.78), Inches(2.18), Inches(1.82))
        box.adjustments[0] = 0.08
        box.fill.solid()
        box.fill.fore_color.rgb = bg_c
        box.line.color.rgb = bd_c
        box.line.width = Pt(1.6)
        bt = box.text_frame
        bt.word_wrap = True
        bt.vertical_anchor = MSO_ANCHOR.MIDDLE
        bp0 = bt.paragraphs[0]
        bp0.text = st_title
        bp0.alignment = PP_ALIGN.CENTER
        bp0.font.name = FONT_MAIN
        bp0.font.size = Pt(13)
        bp0.font.bold = True
        bp0.font.color.rgb = tx_c
        bp0.space_after = Pt(6)
        bp1 = bt.add_paragraph()
        bp1.text = st_body
        bp1.alignment = PP_ALIGN.CENTER
        bp1.font.name = FONT_MAIN
        bp1.font.size = Pt(11)
        bp1.font.color.rgb = TEXT_MUTED

        if i < 4:
            arr = s2.shapes.add_textbox(Inches(sx + 2.18), Inches(5.45), Inches(0.24), Inches(0.4))
            ap = arr.text_frame.paragraphs[0]
            ap.text = "→"
            ap.alignment = PP_ALIGN.CENTER
            ap.font.name = FONT_MAIN
            ap.font.size = Pt(18)
            ap.font.bold = True
            ap.font.color.rgb = LAVENDER_TXT

    # =========================================================================
    # SLIDE 3: SYSTEM ARCHITECTURE & TECH STACK
    # =========================================================================
    s3 = prs.slides.add_slide(blank)
    add_header(
        s3,
        "2. System Architecture & Engineering Design",
        "Zero-dependency Python 3.9+ backend engine paired with an offline-capable interactive SVG UI",
        3,
        total_slides,
        "ARCHITECTURE",
    )

    add_card(s3, 0.5, 1.25, 4.0, 5.65, "Python Engine (dfa_engine/)", fill_color=SKY_BG, border_color=SKY_BD, accent_color=SKY_BD, title_color=SKY_TXT)
    add_bullets(
        s3,
        0.72,
        1.78,
        3.55,
        4.9,
        [
            ("models.py:", "5-tuple dataclass, validation, ε-guard, DSL parser, DEAD completion."),
            ("reachability.py:", "BFS queue snapshots & pruned sub-automaton."),
            ("table_filling.py:", "Synchronous triangular matrix & shortest witness reconstruction."),
            ("partition_refinement.py:", "Iterative Π₀ → Πₖ transition signature splitting."),
            ("quotient.py:", "Quotient DFA M′ + dual-algorithm agreement invariant check."),
            ("equivalence.py:", "Product-DFA BFS prover & lockstep string tracer."),
            ("server.py:", "Stdlib ThreadingHTTPServer exposing 5 JSON endpoints."),
        ],
        font_size=11.5,
        space_after=7,
    )

    add_card(s3, 4.72, 1.25, 4.0, 5.65, "Interactive Web UI (static/)", fill_color=MINT_BG, border_color=MINT_BD, accent_color=MINT_BD, title_color=MINT_TXT)
    add_bullets(
        s3,
        4.94,
        1.78,
        3.55,
        4.9,
        [
            ("Zero Build Tools:", "Pure HTML5/CSS/ES6 + native SVG; works completely offline."),
            ("Dynamic Input:", "Live state/alphabet matrix + bidirectional DSL/JSON sync."),
            ("graph.js:", "BFS layered layout, draggable nodes, parallel edge grouping, curved bidirectional edges & self-loops."),
            ("stepper.js:", "Unified Play/Pause/Prev/Next controller across all 4 animated phases."),
            ("Witness Inspector:", "Click any cell (p, q) in the matrix to inspect its witness string."),
            ("SVG Export:", "One-click vector export of Original M and Minimized M′."),
        ],
        font_size=11.5,
        space_after=7,
    )

    add_card(s3, 8.94, 1.25, 3.89, 5.65, "Key Engineering Decisions", fill_color=LAVENDER_BG, border_color=LAVENDER_BD, accent_color=LAVENDER_BD, title_color=LAVENDER_TXT)
    add_bullets(
        s3,
        9.16,
        1.78,
        3.48,
        4.9,
        [
            ("Single Source of Truth:", "All Automata algorithms live once in Python; UI renders API snapshots without duplicating logic."),
            ("Dual Cross-Check:", "Every minimization runs both Table-Filling and Partition Refinement and asserts set equality."),
            ("Exact Proof over Sampling:", "Product-DFA BFS proves equivalence across infinite Σ*, not just finite tests."),
            ("Zero External Runtime Deps:", "Runs immediately on any Python 3.9+ machine with no pip install needed for live demo."),
            ("Automated Verification:", "9 unit/API tests + 8 UI benchmark suites + Playwright headless Chrome check."),
        ],
        font_size=11.5,
        space_after=7,
    )

    # =========================================================================
    # SLIDE 4: TECHNICAL EXPLANATION I — INPUT VALIDATION & BFS REACHABILITY
    # =========================================================================
    s4 = prs.slides.add_slide(blank)
    add_header(
        s4,
        "3. Technical Explanation I: Input Validation & Phase 1 (BFS)",
        "Enforcing DFA determinism/completeness and eliminating unreachable states prior to minimization",
        4,
        total_slides,
        "PHASE 1",
    )

    add_card(s4, 0.5, 1.25, 6.05, 5.65, "Input Validation & Trap-State Completion (models.py)", fill_color=LAVENDER_BG, border_color=LAVENDER_BD, accent_color=LAVENDER_BD, title_color=LAVENDER_TXT)
    add_bullets(
        s4,
        0.72,
        1.78,
        5.6,
        4.9,
        [
            ("5-Tuple Integrity:", "Verifies Q ≠ ∅, Σ ≠ ∅, q₀ ∈ Q, F ⊆ Q, and every transition target lies in Q."),
            ("Determinism Guard:", "Rejects ε / epsilon / λ symbols in Σ since DFAs cannot perform ε-transitions."),
            ("Incomplete DFA Handling:", "If any δ(q, a) is omitted, returns structured missing-cell diagnostics (HTTP 400) and offers one-click DEAD completion."),
            ("Collision-Free Trap Name:", "Automatically selects DEAD → TRAP → q_dead → DEAD_k so existing state names never collide; adds self-loops on all a ∈ Σ."),
            ("Text DSL & JSON Sync:", "Supports intuitive rules like 'q0, 0 -> q1' alongside interactive matrix edits."),
        ],
        font_size=12,
        space_after=8,
    )

    add_card(s4, 6.78, 1.25, 6.05, 3.6, "Phase 1: Unreachable State Pruning (reachability.py)", fill_color=MINT_BG, border_color=MINT_BD, accent_color=MINT_BD, title_color=MINT_TXT)
    add_bullets(
        s4,
        7.0,
        1.78,
        5.6,
        2.95,
        [
            ("BFS Algorithm:", "Initializes queue = [q₀], visited = {q₀}; explores all outgoing symbols a ∈ Σ in O(|Q|·|Σ|) time."),
            ("Why Prune First?", "Unreachable states never affect L(M). Keeping unreachable accepting states (e.g., u2 in Preset #3) would distort Π₀ and produce non-minimal DFAs."),
            ("Order Preservation:", "Stores bfs_order for step animation while preserving original input order in Q_reach so matrix labels remain intuitive."),
        ],
        font_size=12,
        space_after=8,
    )

    add_card(
        s4,
        6.78,
        5.05,
        6.05,
        1.85,
        "Example Highlights (Presets #2 & #3)",
        fill_color=BUTTER_BG,
        border_color=BUTTER_BD,
        accent_color=BUTTER_BD,
        title_color=BUTTER_TXT,
    )
    add_bullets(
        s4,
        7.0,
        5.52,
        5.6,
        1.25,
        [
            ("Hopcroft–Ullman 8-State:", "State D has zero incoming edges from A → pruned in Phase 1."),
            ("Unreachable Accepting Cycle:", "States {u1, u2} (with u2 ∈ F) are pruned safely without altering L(M)."),
        ],
        font_size=11.5,
        space_after=5,
    )

    # =========================================================================
    # SLIDE 5: TECHNICAL EXPLANATION II — TABLE-FILLING
    # =========================================================================
    s5 = prs.slides.add_slide(blank)
    add_header(
        s5,
        "4. Technical Explanation II: Myhill–Nerode Table-Filling",
        "Bottom-up distinguishability matrix with synchronous passes and shortest witness reconstruction",
        5,
        total_slides,
        "PHASE 2A",
    )

    add_card(s5, 0.5, 1.25, 4.65, 5.65, "Algorithm & Witness Logic", fill_color=BUTTER_BG, border_color=BUTTER_BD, accent_color=BUTTER_BD, title_color=BUTTER_TXT)
    add_bullets(
        s5,
        0.72,
        1.78,
        4.22,
        4.9,
        [
            ("Lower-Triangular Grid:", "Compares all unordered pairs (sᵢ, sⱼ) with i > j across Q_reach."),
            ("Pass 0 (Base Case):", "Marks (p, q) with ×₀ if (p ∈ F) ≠ (q ∈ F); distinguished by ε."),
            ("Synchronous Pass k ≥ 1:", "Checks unmarked pairs only against marks from passes < k. Thus Pass k finds pairs whose shortest distinguishing string has length k!"),
            ("Witness Reconstruction:", "Stores symbol a and target (δ(p,a), δ(q,a)) to construct exact witness string w (e.g., (G, A) → '01')."),
            ("Class Extraction:", "Unmarked pairs form equivalence edges; Union-Find builds disjoint quotient blocks in O(|Σ|·n³) worst-case."),
        ],
        font_size=11.5,
        space_after=7,
    )

    add_image_fit(s5, SHOTS_DIR / "03_table_filling.png", 5.32, 1.25, 7.51, 5.65)

    # =========================================================================
    # SLIDE 6: TECHNICAL EXPLANATION III — PARTITION REFINEMENT & QUOTIENT
    # =========================================================================
    s6 = prs.slides.add_slide(blank)
    add_header(
        s6,
        "5. Technical Explanation III: Partition Refinement & Quotient DFA",
        "Top-down k-equivalence splitting (Π₀ → Πₖ) and quotient synthesis M′ = M / ≡_M",
        6,
        total_slides,
        "PHASE 2B & 3",
    )

    add_card(s6, 0.5, 1.25, 4.65, 5.65, "Partition Refinement & Quotient M′", fill_color=LAVENDER_BG, border_color=LAVENDER_BD, accent_color=LAVENDER_BD, title_color=LAVENDER_TXT)
    add_bullets(
        s6,
        0.72,
        1.78,
        4.22,
        4.9,
        [
            ("Initial Π₀:", "Splits Q_reach into {Q_reach \\ F, F} (omitting empty sets so F = ∅ and F = Q collapse to 1 state cleanly)."),
            ("Signature Splitting:", "Each state q computes signature tuple (block(δ(q, a)) for a ∈ Σ). Differing signatures split the block and log which symbol caused the split."),
            ("Fixed Point:", "Terminates when Πₖ₊₁ = Πₖ in O(|Σ|·n²) time; matches Table-Filling pass-for-pass."),
            ("Quotient Construction:", "Orders M0 as start class [q₀], defines δ′([q], a) = [δ(q, a)], and asserts every member of [q] agrees on target block."),
        ],
        font_size=11.5,
        space_after=7,
    )

    add_image_fit(s6, SHOTS_DIR / "04_partition_refinement.png", 5.32, 1.25, 7.51, 5.65)

    # =========================================================================
    # SLIDE 7: TECHNICAL EXPLANATION IV — PRODUCT-DFA PROOF & SVG RENDERER
    # =========================================================================
    s7 = prs.slides.add_slide(blank)
    add_header(
        s7,
        "6. Technical Explanation IV: Product-DFA Proof & SVG Visualization",
        "Proving language equality over infinite Σ* and rendering clean interactive state diagrams",
        7,
        total_slides,
        "PHASE 4",
    )

    add_card(s7, 0.5, 1.25, 4.65, 5.65, "Verification & Visualization Design", fill_color=SKY_BG, border_color=SKY_BD, accent_color=SKY_BD, title_color=SKY_TXT)
    add_bullets(
        s7,
        0.72,
        1.78,
        4.22,
        4.9,
        [
            ("Product-DFA Equivalence:", "Runs BFS on Q × Q′ from (q₀, q₀′). Zero accepting mismatches across all reachable pairs mathematically proves L(M) = L(M′) for every string in Σ*."),
            ("Counterexample Finder:", "If two arbitrary DFAs differ, returns the shortest distinguishing string via BFS path."),
            ("SVG Layered Layout:", "Places states by BFS distance from q₀ (unreachable in dashed red rightmost column) with interactive pointer dragging."),
            ("Clean Edge Routing:", "Merges parallel transitions ('0, 1'), offsets bidirectional curves, avoids colinear node overlap, and flips self-loops upward into clear space."),
        ],
        font_size=11.5,
        space_after=7,
    )

    add_image_fit(s7, SHOTS_DIR / "02_diagrams_hopcroft_8state.png", 5.32, 1.25, 7.51, 5.65)

    # =========================================================================
    # SLIDE 8: VALIDATION & TEST RESULTS
    # =========================================================================
    s8 = prs.slides.add_slide(blank)
    add_header(
        s8,
        "7. Validation, Edge Cases & Test Suite Results",
        "9/9 automated unit/API tests, 8/8 expected-vs-actual benchmark cases, and 0 UI runtime errors",
        8,
        total_slides,
        "VALIDATION",
    )

    add_card(s8, 0.5, 1.25, 5.55, 5.65, "8 Built-In Validation Cases (All Pass)", fill_color=WHITE, border_color=MINT_BD, accent_color=MINT_BD, title_color=MINT_TXT)
    tbl_shape = s8.shapes.add_table(9, 4, Inches(0.72), Inches(1.75), Inches(5.12), Inches(4.2))
    tbl = tbl_shape.table
    tbl.columns[0].width = Inches(2.62)
    tbl.columns[1].width = Inches(0.85)
    tbl.columns[2].width = Inches(0.95)
    tbl.columns[3].width = Inches(0.70)

    headers = ["Test Case (Normal & Edge)", "|Q|→|Q′|", "Proof", "Status"]
    for c, h in enumerate(headers):
        style_table_cell(
            tbl.cell(0, c),
            h,
            font_size=9.5,
            bold=True,
            color=LAVENDER_TXT,
            bg=LAVENDER_HDR,
            align=PP_ALIGN.CENTER if c > 0 else PP_ALIGN.LEFT,
        )

    suite_rows = [
        ("1. Classic 6-State (Ends '01')", "6 → 3", "6 pairs", "PASS"),
        ("2. Hopcroft–Ullman (Unreach D)", "8 → 5", "7 pairs", "PASS"),
        ("3. Unreachable Accept Cycle", "7 → 2", "5 pairs", "PASS"),
        ("4. Already Minimal (Mod-3)", "3 → 3", "3 pairs", "PASS"),
        ("5. All Accepting (F = Q)", "4 → 1", "4 pairs", "PASS"),
        ("6. Empty Language (F = ∅)", "4 → 1", "4 pairs", "PASS"),
        ("7. Partial DFA → DEAD Trap", "5 → 4", "5 pairs", "PASS"),
        ("8. Three-Symbol {a, b, c}", "6 → 3", "6 pairs", "PASS"),
    ]
    for r, row in enumerate(suite_rows, start=1):
        bg_row = WHITE if r % 2 == 1 else LILAC_BG
        for c, val in enumerate(row):
            is_pass = c == 3
            style_table_cell(
                tbl.cell(r, c),
                val,
                font_size=9.2,
                bold=is_pass,
                color=MINT_TXT if is_pass else TEXT_MAIN,
                bg=MINT_BG if is_pass else bg_row,
                align=PP_ALIGN.CENTER if c > 0 else PP_ALIGN.LEFT,
            )

    summary_tb = s8.shapes.add_textbox(Inches(0.74), Inches(6.05), Inches(5.12), Inches(0.75))
    stf = summary_tb.text_frame
    stf.word_wrap = True
    sp = stf.paragraphs[0]
    sp.text = "✓  unittest (tests/test_dfa_minimization.py): 9/9 passed (0.52s)\n✓  Playwright Chrome E2E: 0 console/page errors across all tabs"
    sp.font.name = FONT_MAIN
    sp.font.size = Pt(11)
    sp.font.bold = True
    sp.font.color.rgb = MINT_TXT

    add_image_fit(s8, SHOTS_DIR / "06_validation_suite.png", 6.22, 1.25, 6.61, 5.65)

    # =========================================================================
    # SLIDE 9: INDIVIDUAL CONTRIBUTION BREAKDOWN
    # =========================================================================
    s9 = prs.slides.add_slide(blank)
    add_header(
        s9,
        "8. Individual Contribution Breakdown",
        "Equal modular ownership across core Automata algorithms, backend infrastructure, UI, and testing",
        9,
        total_slides,
        "CONTRIBUTIONS",
    )

    contrib_cards = [
        (
            "Daksh Bhatnagar",
            "S24CSU2466",
            "Input Engine, Reachability BFS & Server",
            "models.py · reachability.py · server.py · run_simulator.py",
            [
                "Formal 5-tuple validator & ε-symbol guard for DFAs.",
                "Text DSL parser & collision-free DEAD/TRAP auto-completion.",
                "BFS unreachable-state identification & step snapshots.",
                "Zero-dependency HTTP server & browser launcher.",
            ],
            LAVENDER_BG,
            LAVENDER_BD,
            LAVENDER_TXT,
        ),
        (
            "Pranjal",
            "S24CSU2452",
            "Myhill–Nerode Table-Filling Engine",
            "table_filling.py · Matrix Witness UI",
            [
                "Lower-triangular distinguishability matrix construction.",
                "Synchronous Pass 0 (ε) & inductive Pass k (|w|=k) solver.",
                "Witness symbol & shortest distinguishing string builder.",
                "Union-Find equivalence extraction & clickable cell inspector.",
            ],
            MINT_BG,
            MINT_BD,
            MINT_TXT,
        ),
        (
            "Kushal Garg",
            "S24CSEU2468",
            "Partition Refinement & Quotient DFA",
            "partition_refinement.py · quotient.py",
            [
                "Iterative k-equivalence partitioning (Π₀ → Πₖ) via signatures.",
                "Handles F = ∅ & F = Q edge cases cleanly without empty blocks.",
                "Quotient DFA M′ synthesis & transition invariant assertion.",
                "Cross-verifies Table-Filling == Partition Refinement classes.",
            ],
            BUTTER_BG,
            BUTTER_BD,
            BUTTER_TXT,
        ),
        (
            "Rakesh Kukkadapu",
            "S24CSEU2438",
            "SVG Visualizer, Equivalence Proof & Tests",
            "equivalence.py · presets.py · graph.js · tests/*",
            [
                "Exact Product-DFA BFS equivalence proof over Q × Q′.",
                "Synchronized original-vs-minimized string tracer.",
                "Layered draggable SVG renderer with curved edges & loops.",
                "8-case validation suite & 9/9 automated unit/API tests.",
            ],
            BLUSH_BG,
            BLUSH_BD,
            BLUSH_TXT,
        ),
    ]

    for idx, (name, roll, role, files, bullets, bg_c, bd_c, tx_c) in enumerate(contrib_cards):
        col = idx % 2
        row = idx // 2
        cx = 0.5 + col * 6.26
        cy = 1.25 + row * 2.90
        add_card(s9, cx, cy, 6.07, 2.72, fill_color=bg_c, border_color=bd_c, accent_color=bd_c)

        hdr = s9.shapes.add_textbox(Inches(cx + 0.22), Inches(cy + 0.1), Inches(5.65), Inches(0.58))
        htf = hdr.text_frame
        htf.word_wrap = True
        htf.margin_left = htf.margin_top = 0
        hp0 = htf.paragraphs[0]
        r_name = hp0.add_run()
        r_name.text = f"{name}  "
        r_name.font.name = FONT_MAIN
        r_name.font.size = Pt(15)
        r_name.font.bold = True
        r_name.font.color.rgb = TEXT_MAIN

        r_roll = hp0.add_run()
        r_roll.text = f"({roll})"
        r_roll.font.name = FONT_MAIN
        r_roll.font.size = Pt(12.5)
        r_roll.font.bold = True
        r_roll.font.color.rgb = tx_c

        hp1 = htf.add_paragraph()
        hp1.text = f"{role}   |   {files}"
        hp1.font.name = FONT_MAIN
        hp1.font.size = Pt(10.5)
        hp1.font.bold = True
        hp1.font.color.rgb = TEXT_MUTED

        add_bullets(s9, cx + 0.24, cy + 0.78, 5.6, 1.8, bullets, font_size=11.2, space_after=4)

    # =========================================================================
    # SLIDE 10: TEAMWORK & COLLABORATION WORKFLOW
    # =========================================================================
    s10 = prs.slides.add_slide(blank)
    add_header(
        s10,
        "9. Teamwork, Collaboration & Integration Workflow",
        "How the team coordinated parallel engineering, formal verification, and live demo readiness",
        10,
        total_slides,
        "TEAMWORK",
    )

    phases = [
        (
            "Phase A · Contract First",
            "Shared 5-Tuple & API Spec",
            "Agreed upfront on the JSON schema for DFA inputs, step snapshots, and equivalence classes so backend modules and the SVG frontend developed smoothly in parallel.",
            LAVENDER_BG,
            LAVENDER_BD,
            LAVENDER_TXT,
        ),
        (
            "Phase B · Parallel Engines",
            "Independent Algorithm Tracks",
            "Daksh built input validation + BFS pruning, Pranjal built Table-Filling, Kushal built Partition Refinement + Quotient, and Rakesh built SVG visualization + equivalence proofs.",
            MINT_BG,
            MINT_BD,
            MINT_TXT,
        ),
        (
            "Phase C · Cross-Verification",
            "Dual-Algorithm Consistency Gate",
            "Integrated quotient.py assertions verifying Table-Filling and Partition Refinement agree on every test case, backed by exact Product-DFA BFS equivalence proofs.",
            BUTTER_BG,
            BUTTER_BD,
            BUTTER_TXT,
        ),
        (
            "Phase D · Joint QA & Viva",
            "Edge-Case Testing & Report",
            "Jointly stressed tricky edge cases (F=∅, F=Q, unreachable accepting cycles, partial DFAs), verified 9/9 unit/API tests + Chrome E2E, and rehearsed every member's viva explanation.",
            SKY_BG,
            SKY_BD,
            SKY_TXT,
        ),
    ]

    for idx, (tag, heading, desc, bg_c, bd_c, tx_c) in enumerate(phases):
        px = 0.5 + idx * 3.14
        add_card(s10, px, 1.28, 2.95, 3.2, fill_color=WHITE, border_color=bd_c)
        band = s10.shapes.add_shape(MSO_SHAPE.RECTANGLE, Inches(px + 0.03), Inches(1.31), Inches(2.89), Inches(0.42))
        band.fill.solid()
        band.fill.fore_color.rgb = bg_c
        band.line.fill.background()
        btf = band.text_frame
        btf.vertical_anchor = MSO_ANCHOR.MIDDLE
        bp = btf.paragraphs[0]
        bp.text = tag
        bp.alignment = PP_ALIGN.CENTER
        bp.font.name = FONT_MAIN
        bp.font.size = Pt(11.5)
        bp.font.bold = True
        bp.font.color.rgb = tx_c

        tb = s10.shapes.add_textbox(Inches(px + 0.16), Inches(1.86), Inches(2.63), Inches(2.45))
        tf = tb.text_frame
        tf.word_wrap = True
        p0 = tf.paragraphs[0]
        p0.text = heading
        p0.font.name = FONT_MAIN
        p0.font.size = Pt(13.5)
        p0.font.bold = True
        p0.font.color.rgb = TEXT_MAIN
        p0.space_after = Pt(6)

        p1 = tf.add_paragraph()
        p1.text = desc
        p1.font.name = FONT_MAIN
        p1.font.size = Pt(11.2)
        p1.font.color.rgb = TEXT_MUTED
        p1.line_spacing = 1.2

    add_card(s10, 0.5, 4.72, 12.33, 2.18, "Shared Engineering Practices & Accountability", fill_color=LILAC_BG, border_color=LILAC_BD, accent_color=LAVENDER_BD, title_color=LAVENDER_TXT)
    add_bullets(
        s10,
        0.74,
        5.22,
        11.85,
        1.5,
        [
            ("No Logic Duplication:", "Shared playback stepper (stepper.js), single Python algorithm core, and centralized error handling."),
            ("Manual Hand-Verification:", "Hand-solved the 8-state Hopcroft–Ullman benchmark (M1) and cross-checked every pass (Pass 0–3, Π₀–Π₃) against simulator output."),
            ("Individual Readiness (Section 9):", "Every member can walk through the formal Automata Theory concepts, their owned code files, edge cases, and live tests."),
        ],
        font_size=12,
        space_after=6,
    )

    # =========================================================================
    # SLIDE 11: LIMITATIONS, FUTURE SCOPE & LIVE DEMO PLAN
    # =========================================================================
    s11 = prs.slides.add_slide(blank)
    add_header(
        s11,
        "10. Limitations, Future Scope & Live Demo Plan",
        "Honest scope boundaries, planned enhancements, and live evaluation walkthrough",
        11,
        total_slides,
        "CONCLUSION",
    )

    add_card(s11, 0.5, 1.25, 6.0, 2.75, "Current Limitations", fill_color=BLUSH_BG, border_color=BLUSH_BD, accent_color=BLUSH_BD, title_color=BLUSH_TXT)
    add_bullets(
        s11,
        0.72,
        1.78,
        5.55,
        2.05,
        [
            ("Deterministic Inputs Only:", "Assumes DFAs (ε-NFAs / NFAs must undergo subset construction first; partial DFAs use DEAD completion)."),
            ("Complexity Trade-off:", "Synchronous Table-Filling runs in O(|Σ|·n³) to preserve shortest-witness length k per pass (ideal for classroom automata, n ≤ 25)."),
            ("Manual Graph Export:", "Exports SVG vector diagrams; PDF report generation uses standalone Chromium print script."),
        ],
        font_size=11.5,
        space_after=6,
    )

    add_card(s11, 0.5, 4.2, 6.0, 2.7, "Future Enhancements", fill_color=LAVENDER_BG, border_color=LAVENDER_BD, accent_color=LAVENDER_BD, title_color=LAVENDER_TXT)
    add_bullets(
        s11,
        0.72,
        4.72,
        5.55,
        2.0,
        [
            ("Hopcroft O(|Σ|·n log n) Mode:", "Add a third worklist-based splitter option to benchmark large DFAs (500+ states)."),
            ("NFA → DFA Pre-Pipeline:", "Integrate subset construction upfront to minimize arbitrary regular expressions end-to-end."),
            ("Counterexample Export:", "Allow comparing any two user-entered DFAs for equivalence directly."),
        ],
        font_size=11.5,
        space_after=6,
    )

    add_card(s11, 6.75, 1.25, 6.08, 5.65, "Live M2 Demonstration Checklist", fill_color=MINT_BG, border_color=MINT_BD, accent_color=MINT_BD, title_color=MINT_TXT)
    add_bullets(
        s11,
        6.98,
        1.8,
        5.62,
        4.85,
        [
            ("Step 1 — Launch:", "Run 'python3 run_simulator.py' (opens live UI cleanly offline)."),
            ("Step 2 — Normal Case:", "Show Preset #1 ('Ends with 01': 6 → 3 states, 50% reduction)."),
            ("Step 3 — Textbook Benchmark:", "Switch to Preset #2 (Hopcroft–Ullman): step BFS to show D pruned, click (G, A) in Table-Filling for witness '01', step Π₀ → Π₃."),
            ("Step 4 — Edge Case:", "Load Preset #7 (Partial DFA), show missing-transition validation error, then trigger one-click DEAD completion."),
            ("Step 5 — Proof & Tests:", "Trace '01' and 'ε' on both graphs simultaneously, then run the 8/8 Validation Suite & 9/9 terminal unit tests."),
        ],
        font_size=12,
        space_after=9,
    )

    prs.save(str(OUT_PPTX))
    print(f"Generated pastel presentation: {OUT_PPTX} ({OUT_PPTX.stat().st_size} bytes)")


if __name__ == "__main__":
    build_presentation()
