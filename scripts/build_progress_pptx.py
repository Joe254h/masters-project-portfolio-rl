"""Build the Month 2 progress presentation deck.

Ocean Gradient palette: deep blue #065A82 (primary), midnight #21295C (dark
sandwich), teal #1C7293 (secondary), coral #F97316 (accent for critical
items), white content background. Cambria titles + Calibri body.

The deck is a supervisor-meeting piece: 12 slides, 20-25 minutes of talk
time, visual motifs repeated across slides (icon-in-circle for section
headers, big-number stat cards, and a two-column layout for challenges).
"""

from __future__ import annotations

from pathlib import Path

from pptx import Presentation
from pptx.dml.color import RGBColor
from pptx.enum.shapes import MSO_SHAPE
from pptx.enum.text import MSO_ANCHOR, PP_ALIGN
from pptx.util import Emu, Inches, Pt

PROJECT_ROOT = Path(__file__).resolve().parents[1]
OUTPUT_PPTX = PROJECT_ROOT / "PROGRESS_SLIDES.pptx"

# ---------------------------------------------------------------- palette --
NAVY = RGBColor(0x21, 0x29, 0x5C)
DEEP_BLUE = RGBColor(0x06, 0x5A, 0x82)
TEAL = RGBColor(0x1C, 0x72, 0x93)
CORAL = RGBColor(0xF9, 0x73, 0x16)
WHITE = RGBColor(0xFF, 0xFF, 0xFF)
INK = RGBColor(0x1A, 0x1A, 0x1A)
MUTED = RGBColor(0x55, 0x66, 0x77)
LIGHT_BG = RGBColor(0xF6, 0xF8, 0xFA)
DIVIDER = RGBColor(0xD8, 0xDF, 0xE7)

SERIF = "Cambria"
SANS = "Calibri"

SLIDE_W = Inches(13.333)
SLIDE_H = Inches(7.5)


# ------------------------------------------------------------- primitives --
def _fill_solid(shape, color: RGBColor) -> None:
    shape.fill.solid()
    shape.fill.fore_color.rgb = color
    shape.line.fill.background()


def _add_rect(slide, x, y, w, h, color: RGBColor):
    rect = slide.shapes.add_shape(MSO_SHAPE.RECTANGLE, x, y, w, h)
    _fill_solid(rect, color)
    return rect


def _add_rounded(slide, x, y, w, h, color: RGBColor):
    rect = slide.shapes.add_shape(MSO_SHAPE.ROUNDED_RECTANGLE, x, y, w, h)
    rect.adjustments[0] = 0.08
    _fill_solid(rect, color)
    return rect


def _add_circle(slide, x, y, d, color: RGBColor):
    circle = slide.shapes.add_shape(MSO_SHAPE.OVAL, x, y, d, d)
    _fill_solid(circle, color)
    return circle


def _add_text(
    slide,
    x,
    y,
    w,
    h,
    text: str,
    *,
    font: str = SANS,
    size: int = 14,
    bold: bool = False,
    italic: bool = False,
    color: RGBColor = INK,
    align: int = PP_ALIGN.LEFT,
    anchor: int = MSO_ANCHOR.TOP,
):
    box = slide.shapes.add_textbox(x, y, w, h)
    frame = box.text_frame
    frame.margin_left = Emu(0)
    frame.margin_right = Emu(0)
    frame.margin_top = Emu(0)
    frame.margin_bottom = Emu(0)
    frame.word_wrap = True
    frame.vertical_anchor = anchor
    lines = text.split("\n")
    for idx, line in enumerate(lines):
        para = frame.paragraphs[0] if idx == 0 else frame.add_paragraph()
        para.alignment = align
        run = para.add_run()
        run.text = line
        run.font.name = font
        run.font.size = Pt(size)
        run.font.bold = bold
        run.font.italic = italic
        run.font.color.rgb = color
    return box


def _slide_number(slide, page: int, total: int, dark: bool = False) -> None:
    color = WHITE if dark else MUTED
    _add_text(
        slide,
        SLIDE_W - Inches(1.5),
        SLIDE_H - Inches(0.4),
        Inches(1.2),
        Inches(0.3),
        f"{page} / {total}",
        size=10,
        color=color,
        align=PP_ALIGN.RIGHT,
    )


def _footer(slide, page: int, total: int) -> None:
    _add_text(
        slide,
        Inches(0.5),
        SLIDE_H - Inches(0.4),
        Inches(9),
        Inches(0.3),
        "Nyongesa · Master’s Thesis Progress · AIMS Senegal 2026",
        size=10,
        color=MUTED,
    )
    _slide_number(slide, page, total)


def _title_bar(slide, title: str, subtitle: str = "") -> None:
    _add_text(
        slide,
        Inches(0.5),
        Inches(0.35),
        Inches(12.3),
        Inches(0.6),
        title,
        font=SERIF,
        size=30,
        bold=True,
        color=NAVY,
    )
    if subtitle:
        _add_text(
            slide,
            Inches(0.5),
            Inches(0.95),
            Inches(12.3),
            Inches(0.4),
            subtitle,
            size=14,
            italic=True,
            color=TEAL,
        )


# ---------------------------------------------------------------- slides --
def _make_presentation() -> Presentation:
    pres = Presentation()
    pres.slide_width = SLIDE_W
    pres.slide_height = SLIDE_H
    return pres


def _blank(pres: Presentation):
    layout = pres.slide_layouts[6]  # blank
    return pres.slides.add_slide(layout)


def _dark_background(slide, color: RGBColor = NAVY) -> None:
    _add_rect(slide, 0, 0, SLIDE_W, SLIDE_H, color)


def _light_background(slide) -> None:
    _add_rect(slide, 0, 0, SLIDE_W, SLIDE_H, WHITE)


def slide_title(pres: Presentation, total: int) -> None:
    slide = _blank(pres)
    _dark_background(slide, NAVY)
    # decorative circles for motif
    _add_circle(slide, Inches(-1.8), Inches(-1.8), Inches(4.5), DEEP_BLUE)
    _add_circle(slide, Inches(11.4), Inches(5.4), Inches(3.5), TEAL)
    _add_text(
        slide,
        Inches(0.9),
        Inches(1.4),
        Inches(11.5),
        Inches(0.4),
        "MSc Thesis Progress Report · Month 2",
        size=16,
        color=CORAL,
        bold=True,
    )
    _add_text(
        slide,
        Inches(0.9),
        Inches(1.9),
        Inches(11.5),
        Inches(2.4),
        "Model-Free Deep Reinforcement Learning\nfor Portfolio Allocation",
        font=SERIF,
        size=44,
        bold=True,
        color=WHITE,
    )
    _add_text(
        slide,
        Inches(0.9),
        Inches(3.9),
        Inches(11.5),
        Inches(0.7),
        "A Cross-Market Benchmark on the Dow Jones 30 and the Nairobi Securities Exchange",
        font=SERIF,
        size=20,
        italic=True,
        color=RGBColor(0xCA, 0xDC, 0xFC),
    )
    # divider line
    line = slide.shapes.add_shape(MSO_SHAPE.RECTANGLE, Inches(0.9), Inches(5.0), Inches(2.4), Inches(0.05))
    _fill_solid(line, CORAL)
    _add_text(
        slide,
        Inches(0.9),
        Inches(5.2),
        Inches(11.5),
        Inches(0.4),
        "Joel Nyongesa",
        size=18,
        bold=True,
        color=WHITE,
    )
    _add_text(
        slide,
        Inches(0.9),
        Inches(5.7),
        Inches(11.5),
        Inches(0.35),
        "MSc in Mathematical Sciences · Cohort 2025–2026",
        size=13,
        color=RGBColor(0xCA, 0xDC, 0xFC),
    )
    _add_text(
        slide,
        Inches(0.9),
        Inches(6.05),
        Inches(11.5),
        Inches(0.35),
        "African Institute for Mathematical Sciences (AIMS), Senegal",
        size=13,
        color=RGBColor(0xCA, 0xDC, 0xFC),
    )
    _add_text(
        slide,
        Inches(0.9),
        Inches(6.4),
        Inches(11.5),
        Inches(0.35),
        "Supervisor: [Name]  ·  14 July 2026",
        size=12,
        italic=True,
        color=RGBColor(0xCA, 0xDC, 0xFC),
    )
    _slide_number(slide, 1, total, dark=True)


def slide_agenda(pres: Presentation, total: int) -> None:
    slide = _blank(pres)
    _light_background(slide)
    _title_bar(slide, "Agenda", "What we’ll cover in the next 20 minutes")
    items_left = [
        ("1", "Research questions", "Three questions the thesis will answer"),
        ("2", "What has been built", "Pipeline, environment, agents, evaluation"),
        ("3", "Empirical results so far", "Dow 30 baselines and RL smoke run"),
    ]
    items_right = [
        ("4", "Statistical protocol", "IQM Sharpe, bootstrap CI, seed variance"),
        ("5", "Challenges", "NSE data, compute, corrected baseline bug"),
        ("6", "Asks and next steps", "Where I need supervisor input"),
    ]

    def _row(x, y, num, title, sub):
        _add_circle(slide, x, y, Inches(0.55), DEEP_BLUE)
        _add_text(
            slide, x, y, Inches(0.55), Inches(0.55), num,
            font=SERIF, size=20, bold=True, color=WHITE, align=PP_ALIGN.CENTER,
            anchor=MSO_ANCHOR.MIDDLE,
        )
        _add_text(
            slide, x + Inches(0.75), y - Inches(0.02), Inches(5.2), Inches(0.4),
            title, font=SERIF, size=18, bold=True, color=NAVY,
        )
        _add_text(
            slide, x + Inches(0.75), y + Inches(0.4), Inches(5.2), Inches(0.4),
            sub, size=13, color=MUTED,
        )

    for i, (n, t, s) in enumerate(items_left):
        _row(Inches(0.7), Inches(1.7 + i * 1.7), n, t, s)
    for i, (n, t, s) in enumerate(items_right):
        _row(Inches(6.9), Inches(1.7 + i * 1.7), n, t, s)
    _footer(slide, 2, total)


def slide_research_questions(pres: Presentation, total: int) -> None:
    slide = _blank(pres)
    _light_background(slide)
    _title_bar(slide, "The Three Research Questions", "Locked in at proposal stage")

    cards = [
        ("RQ1", "U.S. benchmark", "Do the eight deep-RL agents beat the six\nclassical baselines on the Dow Jones 30\n(2014–2024)? Which are stable across seeds?", DEEP_BLUE),
        ("RQ2", "Cross-market transfer", "When retrained on the NSE Kenya, does the\nU.S. ranking hold? Does deep RL still beat\nMarkowitz mean–variance?", TEAL),
        ("RQ3", "Cost & concentration", "Under realistic per-market cost regimes,\nwhich agents remain attractive? Do any\nlearn the Markowitz trade-off implicitly?", CORAL),
    ]
    card_w = Inches(4.05)
    card_h = Inches(4.6)
    gap = Inches(0.15)
    total_w = card_w * 3 + gap * 2
    start_x = (SLIDE_W - total_w) / 2

    for i, (label, title, body, color) in enumerate(cards):
        x = start_x + (card_w + gap) * i
        y = Inches(1.7)
        card = _add_rounded(slide, x, y, card_w, card_h, LIGHT_BG)
        card.line.color.rgb = DIVIDER
        card.line.width = Pt(0.75)
        _add_rect(slide, x, y, card_w, Inches(0.9), color)
        _add_text(
            slide, x, y, card_w, Inches(0.9),
            label, font=SERIF, size=32, bold=True, color=WHITE,
            align=PP_ALIGN.CENTER, anchor=MSO_ANCHOR.MIDDLE,
        )
        _add_text(
            slide, x + Inches(0.3), y + Inches(1.05), card_w - Inches(0.6), Inches(0.5),
            title, font=SERIF, size=18, bold=True, color=NAVY,
        )
        _add_text(
            slide, x + Inches(0.3), y + Inches(1.7), card_w - Inches(0.6), Inches(2.5),
            body, size=13, color=INK,
        )
    _footer(slide, 3, total)


def slide_pipeline(pres: Presentation, total: int) -> None:
    slide = _blank(pres)
    _light_background(slide)
    _title_bar(slide, "What Has Been Built", "One reproducible pipeline, from raw prices to headline table")

    stages = [
        ("Data", "Dow 30 done\nNSE pipeline coded"),
        ("Environment", "PortfolioEnv\nsoftmax → simplex"),
        ("Agents", "6 baselines\n+ 8 RL"),
        ("Evaluation", "Metrics\n+ IQM & bootstrap"),
        ("Report", "CSV + Markdown\nper stage"),
    ]
    n = len(stages)
    box_w = Inches(2.05)
    box_h = Inches(1.8)
    gap = Inches(0.22)
    total_w = box_w * n + gap * (n - 1)
    start_x = (SLIDE_W - total_w) / 2
    y = Inches(2.0)
    palette = [DEEP_BLUE, TEAL, DEEP_BLUE, TEAL, CORAL]
    for i, (label, sub) in enumerate(stages):
        x = start_x + (box_w + gap) * i
        card = _add_rounded(slide, x, y, box_w, box_h, palette[i])
        _add_text(
            slide, x, y + Inches(0.25), box_w, Inches(0.5),
            label, font=SERIF, size=20, bold=True, color=WHITE, align=PP_ALIGN.CENTER,
        )
        _add_text(
            slide, x, y + Inches(0.85), box_w, Inches(0.9),
            sub, size=12, color=WHITE, align=PP_ALIGN.CENTER,
        )
        if i < n - 1:
            arrow = slide.shapes.add_shape(
                MSO_SHAPE.RIGHT_ARROW,
                x + box_w + Inches(0.03),
                y + Inches(0.75),
                gap - Inches(0.06),
                Inches(0.3),
            )
            _fill_solid(arrow, NAVY)

    # bottom stats
    stats = [
        ("29 / 30", "Dow tickers cleaned", "UTX correctly missing"),
        ("2,766", "Daily return rows", "2014-01 → 2024-12"),
        ("14", "Agents behind one interface", "6 baselines + 8 RL"),
        ("17 / 17", "Unit tests passing", "env, agents, stats, data"),
    ]
    sy = Inches(4.6)
    sw = Inches(2.9)
    sh = Inches(1.9)
    sgap = Inches(0.16)
    total_sw = sw * 4 + sgap * 3
    sx0 = (SLIDE_W - total_sw) / 2
    for i, (big, mid, small) in enumerate(stats):
        sx = sx0 + (sw + sgap) * i
        card = _add_rounded(slide, sx, sy, sw, sh, LIGHT_BG)
        card.line.color.rgb = DIVIDER
        card.line.width = Pt(0.75)
        _add_text(
            slide, sx, sy + Inches(0.2), sw, Inches(0.8),
            big, font=SERIF, size=32, bold=True, color=CORAL, align=PP_ALIGN.CENTER,
        )
        _add_text(
            slide, sx, sy + Inches(1.05), sw, Inches(0.35),
            mid, size=13, bold=True, color=NAVY, align=PP_ALIGN.CENTER,
        )
        _add_text(
            slide, sx, sy + Inches(1.45), sw, Inches(0.35),
            small, size=11, italic=True, color=MUTED, align=PP_ALIGN.CENTER,
        )
    _footer(slide, 4, total)


def slide_agents(pres: Presentation, total: int) -> None:
    slide = _blank(pres)
    _light_background(slide)
    _title_bar(slide, "Agents Behind a Single Interface", "Six classical baselines vs eight deep RL agents")

    # Left column: baselines
    lx = Inches(0.7)
    ly = Inches(1.7)
    lw = Inches(5.9)
    lh = Inches(4.9)
    card = _add_rounded(slide, lx, ly, lw, lh, LIGHT_BG)
    card.line.color.rgb = DIVIDER
    card.line.width = Pt(0.75)
    _add_rect(slide, lx, ly, lw, Inches(0.6), DEEP_BLUE)
    _add_text(
        slide, lx, ly, lw, Inches(0.6),
        "Classical Baselines (6)",
        font=SERIF, size=18, bold=True, color=WHITE,
        align=PP_ALIGN.CENTER, anchor=MSO_ANCHOR.MIDDLE,
    )
    baselines = [
        ("Uniform", "1/N held constant, drifts (fixed)"),
        ("Rebalanced 1/N", "Reset to equal weights daily"),
        ("Buy-and-hold", "Mean-weighted initial, then hold"),
        ("Minimum variance", "Ledoit–Wolf covariance, SLSQP"),
        ("Equal risk contribution", "Risk parity, Maillard et al. 2010"),
        ("Markowitz", "Mean–variance with Ledoit–Wolf"),
    ]
    for i, (name, desc) in enumerate(baselines):
        yy = ly + Inches(0.9 + i * 0.62)
        _add_text(
            slide, lx + Inches(0.35), yy, Inches(2.3), Inches(0.4),
            name, size=13, bold=True, color=NAVY,
        )
        _add_text(
            slide, lx + Inches(2.65), yy, lw - Inches(2.9), Inches(0.4),
            desc, size=12, color=MUTED,
        )

    # Right column: RL agents
    rx = Inches(6.85)
    ry = Inches(1.7)
    rw = Inches(5.9)
    rh = Inches(4.9)
    card = _add_rounded(slide, rx, ry, rw, rh, LIGHT_BG)
    card.line.color.rgb = DIVIDER
    card.line.width = Pt(0.75)
    _add_rect(slide, rx, ry, rw, Inches(0.6), TEAL)
    _add_text(
        slide, rx, ry, rw, Inches(0.6),
        "Deep RL Agents (8)",
        font=SERIF, size=18, bold=True, color=WHITE,
        align=PP_ALIGN.CENTER, anchor=MSO_ANCHOR.MIDDLE,
    )
    rl_groups = [
        ("Value-based", "NAF", CORAL),
        ("Policy gradient", "REINFORCE", CORAL),
        ("Actor–critic (off-policy)", "DDPG · TD3 · SAC", DEEP_BLUE),
        ("Actor–critic (on-policy)", "A2C · PPO · TRPO", DEEP_BLUE),
    ]
    for i, (group, agents, color) in enumerate(rl_groups):
        yy = ry + Inches(0.9 + i * 0.95)
        chip = _add_rounded(slide, rx + Inches(0.35), yy, Inches(2.4), Inches(0.55), color)
        _add_text(
            slide, rx + Inches(0.35), yy, Inches(2.4), Inches(0.55),
            group, size=11, bold=True, color=WHITE,
            align=PP_ALIGN.CENTER, anchor=MSO_ANCHOR.MIDDLE,
        )
        _add_text(
            slide, rx + Inches(2.9), yy + Inches(0.05), rw - Inches(3.1), Inches(0.5),
            agents, font=SERIF, size=17, bold=True, color=NAVY,
            anchor=MSO_ANCHOR.MIDDLE,
        )
    _footer(slide, 5, total)


def slide_baseline_table(pres: Presentation, total: int) -> None:
    slide = _blank(pres)
    _light_background(slide)
    _title_bar(
        slide,
        "Indicative Baseline Result on the Dow 30",
        "8 assets, 690 days, 10 bp cost, 60-day look-back",
    )

    headers = ["Agent", "Sharpe", "Cum. return", "Max drawdown", "Avg. turnover"]
    rows = [
        ("Minimum variance (Ledoit–Wolf)", "0.67", "0.25", "−0.17", "0.006", False),
        ("Rebalanced 1/N", "0.67", "0.25", "−0.17", "0.006", False),
        ("Uniform (1/N, drifting)", "0.65", "0.24", "−0.16", "0.000", True),
        ("Equal risk contribution", "0.62", "0.22", "−0.16", "0.015", False),
        ("Buy-and-hold", "0.37", "0.15", "−0.32", "0.002", False),
        ("Markowitz (Ledoit–Wolf)", "−0.21", "−0.10", "−0.24", "0.253", False),
    ]

    x0 = Inches(0.6)
    y0 = Inches(1.7)
    col_widths = [Inches(4.6), Inches(1.6), Inches(1.9), Inches(2.0), Inches(2.0)]
    row_h = Inches(0.45)

    # Header
    cx = x0
    for i, h in enumerate(headers):
        cell = _add_rect(slide, cx, y0, col_widths[i], row_h, NAVY)
        _add_text(
            slide, cx + Inches(0.15), y0, col_widths[i] - Inches(0.3), row_h,
            h, size=13, bold=True, color=WHITE,
            align=PP_ALIGN.LEFT if i == 0 else PP_ALIGN.RIGHT,
            anchor=MSO_ANCHOR.MIDDLE,
        )
        cx += col_widths[i]

    # Body
    for r, row in enumerate(rows):
        yy = y0 + row_h * (r + 1)
        agent, sharpe, cum, dd, turn, is_new = row
        bg = RGBColor(0xEA, 0xF3, 0xFB) if is_new else (LIGHT_BG if r % 2 == 0 else WHITE)
        cx = x0
        for i, val in enumerate([agent, sharpe, cum, dd, turn]):
            _add_rect(slide, cx, yy, col_widths[i], row_h, bg)
            _add_text(
                slide, cx + Inches(0.15), yy, col_widths[i] - Inches(0.3), row_h,
                val, size=12, bold=(i == 0 and is_new), color=INK,
                align=PP_ALIGN.LEFT if i == 0 else PP_ALIGN.RIGHT,
                anchor=MSO_ANCHOR.MIDDLE,
            )
            cx += col_widths[i]

    # Takeaways
    ty = y0 + row_h * (len(rows) + 1) + Inches(0.2)
    _add_text(
        slide, x0, ty, Inches(12.2), Inches(0.4),
        "Three qualitative observations",
        font=SERIF, size=16, bold=True, color=NAVY,
    )
    takeaways = [
        "Markowitz loses in this window — consistent with DeMiguel, Garlappi & Uppal (2009).",
        "Min-variance ≡ 1/N-rebalanced because Ledoit–Wolf shrinkage on 8 similar Dow names converges to equal weights.",
        "Uniform now behaves differently from 1/N-rebalanced (near-zero turnover, drifting) after the fix flagged in §challenges.",
    ]
    for i, t in enumerate(takeaways):
        _add_text(
            slide, x0 + Inches(0.1), ty + Inches(0.5 + i * 0.35),
            Inches(12.1), Inches(0.35),
            f"•  {t}", size=12, color=INK,
        )
    _footer(slide, 6, total)


def slide_rl_smoke(pres: Presentation, total: int) -> None:
    slide = _blank(pres)
    _light_background(slide)
    _title_bar(
        slide,
        "RL Smoke Run — Pipeline Validation, Not Evidence",
        "64 timesteps · 5 assets · 320 days — bounded for CPU",
    )

    # Warning banner
    banner = _add_rounded(slide, Inches(0.6), Inches(1.6), Inches(12.1), Inches(0.7), RGBColor(0xFF, 0xF2, 0xE3))
    banner.line.color.rgb = CORAL
    banner.line.width = Pt(1.25)
    _add_text(
        slide, Inches(0.9), Inches(1.6), Inches(11.5), Inches(0.7),
        "These numbers exercise the training loop. They are not thesis results and will not appear in the final table.",
        size=13, italic=True, color=CORAL,
        anchor=MSO_ANCHOR.MIDDLE,
    )

    headers = ["Agent", "Reward sum", "Sharpe"]
    rows = [
        ("PPO", "410", "0.32"),
        ("A2C", "293", "0.24"),
        ("NAF", "223", "0.20"),
        ("TRPO", "69", "0.11"),
        ("SAC", "−286", "−0.11"),
        ("REINFORCE", "−384", "−0.16"),
        ("DDPG", "−829", "−0.25"),
        ("TD3", "−890", "−0.27"),
    ]

    x0 = Inches(0.6)
    y0 = Inches(2.5)
    col_widths = [Inches(4.5), Inches(3.0), Inches(3.0)]
    row_h = Inches(0.45)

    cx = x0
    for i, h in enumerate(headers):
        _add_rect(slide, cx, y0, col_widths[i], row_h, NAVY)
        _add_text(
            slide, cx + Inches(0.2), y0, col_widths[i] - Inches(0.3), row_h,
            h, size=13, bold=True, color=WHITE,
            align=PP_ALIGN.LEFT if i == 0 else PP_ALIGN.RIGHT,
            anchor=MSO_ANCHOR.MIDDLE,
        )
        cx += col_widths[i]

    for r, row in enumerate(rows):
        yy = y0 + row_h * (r + 1)
        bg = LIGHT_BG if r % 2 == 0 else WHITE
        cx = x0
        for i, val in enumerate(row):
            _add_rect(slide, cx, yy, col_widths[i], row_h, bg)
            _add_text(
                slide, cx + Inches(0.2), yy, col_widths[i] - Inches(0.3), row_h,
                val, size=12, color=INK,
                align=PP_ALIGN.LEFT if i == 0 else PP_ALIGN.RIGHT,
                anchor=MSO_ANCHOR.MIDDLE,
            )
            cx += col_widths[i]

    # Side note
    side_x = Inches(11.0)
    side_y = Inches(2.5)
    side = _add_rounded(slide, side_x, side_y, Inches(1.9), Inches(4.2), TEAL)
    _add_text(
        slide, side_x + Inches(0.2), side_y + Inches(0.25), Inches(1.5), Inches(0.5),
        "Ordering matches the RL literature at tiny budgets:",
        size=11, bold=True, color=WHITE,
    )
    for i, t in enumerate([
        "On-policy PG methods train fastest",
        "SAC needs a warm buffer",
        "DDPG/TD3 are the last to stabilise",
    ]):
        _add_text(
            slide, side_x + Inches(0.2), side_y + Inches(1.05 + i * 1.1),
            Inches(1.55), Inches(1.0),
            "• " + t, size=11, color=WHITE,
        )
    _footer(slide, 7, total)


def slide_stats(pres: Presentation, total: int) -> None:
    slide = _blank(pres)
    _light_background(slide)
    _title_bar(
        slide,
        "Reporting Protocol",
        "Pre-registered in the proposal · following Agarwal et al. (2021)",
    )

    cards = [
        ("IQM", "Interquartile Mean", "Primary aggregation over seeds — the mean of the middle 50% of runs.", DEEP_BLUE),
        ("95% CI", "Stratified bootstrap", "2,000 resamples per (agent, market). Non-overlapping intervals required for a dominance claim.", TEAL),
        ("P(A > B)", "Probability of improvement", "Pairwise ordering over the seed distribution, with ties counted as ½.", CORAL),
    ]
    cw = Inches(4.05)
    ch = Inches(3.4)
    gap = Inches(0.15)
    total_w = cw * 3 + gap * 2
    x0 = (SLIDE_W - total_w) / 2
    y = Inches(1.9)
    for i, (label, title, body, color) in enumerate(cards):
        x = x0 + (cw + gap) * i
        card = _add_rounded(slide, x, y, cw, ch, LIGHT_BG)
        card.line.color.rgb = DIVIDER
        card.line.width = Pt(0.75)
        _add_circle(slide, x + cw / 2 - Inches(0.6), y + Inches(0.35), Inches(1.2), color)
        _add_text(
            slide, x, y + Inches(0.35), cw, Inches(1.2),
            label, font=SERIF, size=22, bold=True, color=WHITE,
            align=PP_ALIGN.CENTER, anchor=MSO_ANCHOR.MIDDLE,
        )
        _add_text(
            slide, x + Inches(0.3), y + Inches(1.75), cw - Inches(0.6), Inches(0.5),
            title, font=SERIF, size=17, bold=True, color=NAVY,
            align=PP_ALIGN.CENTER,
        )
        _add_text(
            slide, x + Inches(0.3), y + Inches(2.25), cw - Inches(0.6), Inches(1.2),
            body, size=12, color=INK, align=PP_ALIGN.CENTER,
        )

    _add_text(
        slide, Inches(0.6), y + ch + Inches(0.4), Inches(12.2), Inches(0.5),
        "Consequence: “deep RL wins” is only reportable if the bootstrap CI does not overlap any baseline.",
        size=14, italic=True, color=NAVY, align=PP_ALIGN.CENTER,
    )
    _footer(slide, 8, total)


def slide_challenges(pres: Presentation, total: int) -> None:
    slide = _blank(pres)
    _light_background(slide)
    _title_bar(slide, "Challenges", "Three material risks for the supervisor meeting")
    challenges = [
        (
            "NSE data access",
            "Highest risk",
            "No machine-readable price API. Yahoo Finance .NR coverage is uneven. Manual bulletin scraping is a real Month-3 task.",
            "JSE Top 40 pre-registered as fallback — but reframes the thesis.",
            CORAL,
        ),
        (
            "Compute budget",
            "6 GPU-weeks target",
            "960 runs specified by the proposal (8 agents × 5 seeds × 2 splits × 2 rewards × 3 costs × 2 markets).",
            "Currently CPU-only. Need AIMS allocation or cloud budget.",
            DEEP_BLUE,
        ),
        (
            "Corrected baseline bug",
            "Caught in review",
            "First cut of Uniform was silently identical to 1/N-rebalanced. Would have contaminated the RQ1 table.",
            "Fixed, regression-tested. One behaviour-pinning test per baseline going forward.",
            TEAL,
        ),
    ]
    cw = Inches(4.15)
    ch = Inches(4.7)
    gap = Inches(0.1)
    total_w = cw * 3 + gap * 2
    x0 = (SLIDE_W - total_w) / 2
    y = Inches(1.75)
    for i, (title, badge, body, mitig, color) in enumerate(challenges):
        x = x0 + (cw + gap) * i
        card = _add_rounded(slide, x, y, cw, ch, WHITE)
        card.line.color.rgb = DIVIDER
        card.line.width = Pt(1)
        _add_rect(slide, x, y, cw, Inches(1.0), color)
        _add_text(
            slide, x + Inches(0.3), y + Inches(0.1), cw - Inches(0.6), Inches(0.45),
            title, font=SERIF, size=18, bold=True, color=WHITE,
        )
        _add_text(
            slide, x + Inches(0.3), y + Inches(0.55), cw - Inches(0.6), Inches(0.35),
            badge.upper(), size=11, bold=True, color=RGBColor(0xFF, 0xF2, 0xE3),
        )
        _add_text(
            slide, x + Inches(0.3), y + Inches(1.25), cw - Inches(0.6), Inches(2.0),
            body, size=13, color=INK,
        )
        # separator
        sep = _add_rect(slide, x + Inches(0.3), y + Inches(3.25), cw - Inches(0.6), Emu(9525), DIVIDER)
        _add_text(
            slide, x + Inches(0.3), y + Inches(3.4), cw - Inches(0.6), Inches(0.35),
            "Mitigation",
            size=11, bold=True, color=color,
        )
        _add_text(
            slide, x + Inches(0.3), y + Inches(3.75), cw - Inches(0.6), Inches(1.0),
            mitig, size=12, italic=True, color=MUTED,
        )
    _footer(slide, 9, total)


def slide_next_steps(pres: Presentation, total: int) -> None:
    slide = _blank(pres)
    _light_background(slide)
    _title_bar(slide, "Roadmap: Month 3 to Defense", "Where the work goes next")

    milestones = [
        ("Month 3", "NSE data",
         "Run downloader on networked machine\nAudit against mystocks & bulletin\nDecision gate: NSE vs JSE fallback"),
        ("Month 4", "Full multi-seed sweep",
         "8 agents × 5 seeds on each market\nRun on GPU at full timesteps\nProduce first honest ranking"),
        ("Month 5", "Cross-market analysis",
         "IQM Sharpe + bootstrap CIs\nWeight turnover & concentration\nDraft Results and Discussion"),
        ("Month 6", "Writing & defense",
         "Complete manuscript\nOpen-source release\nDefense presentation"),
    ]
    n = len(milestones)
    box_w = Inches(3.0)
    box_h = Inches(4.2)
    gap = Inches(0.2)
    total_w = box_w * n + gap * (n - 1)
    x0 = (SLIDE_W - total_w) / 2
    y = Inches(1.85)

    palette = [CORAL, DEEP_BLUE, TEAL, NAVY]
    for i, (period, title, body) in enumerate(milestones):
        x = x0 + (box_w + gap) * i
        card = _add_rounded(slide, x, y, box_w, box_h, WHITE)
        card.line.color.rgb = palette[i]
        card.line.width = Pt(1.5)
        _add_circle(slide, x + box_w / 2 - Inches(0.5), y + Inches(0.35), Inches(1.0), palette[i])
        _add_text(
            slide, x, y + Inches(0.35), box_w, Inches(1.0),
            str(i + 3), font=SERIF, size=32, bold=True, color=WHITE,
            align=PP_ALIGN.CENTER, anchor=MSO_ANCHOR.MIDDLE,
        )
        _add_text(
            slide, x, y + Inches(1.55), box_w, Inches(0.4),
            period, size=11, bold=True, color=palette[i], align=PP_ALIGN.CENTER,
        )
        _add_text(
            slide, x, y + Inches(1.95), box_w, Inches(0.55),
            title, font=SERIF, size=18, bold=True, color=NAVY, align=PP_ALIGN.CENTER,
        )
        _add_text(
            slide, x + Inches(0.3), y + Inches(2.6), box_w - Inches(0.6), Inches(1.5),
            body, size=12, color=INK, align=PP_ALIGN.LEFT,
        )
    _footer(slide, 10, total)


def slide_asks(pres: Presentation, total: int) -> None:
    slide = _blank(pres)
    _light_background(slide)
    _title_bar(slide, "Asks for the Supervisor", "Four decisions that unblock Months 3–4")

    asks = [
        ("NSE contact",
         "Do you have a contact at the NSE, the Central Bank of Kenya, or in the AIMS network who could share a historical dataset?"),
        ("GPU access",
         "Does AIMS Senegal have a GPU allocation I can use, or should we budget cloud spend for the 960-run sweep?"),
        ("Scope discipline",
         "Confirmation that Dirichlet policies, transformer encoders, and regime detectors stay in Future Work — not Month 4."),
        ("Null-result acceptance",
         "If the RQ1 bootstrap CIs overlap, is a null result acceptable, or do we burn more compute to separate them?"),
    ]
    cw = Inches(5.9)
    ch = Inches(2.35)
    gap_x = Inches(0.25)
    gap_y = Inches(0.2)
    y0 = Inches(1.8)
    x0 = (SLIDE_W - (cw * 2 + gap_x)) / 2

    for i, (label, body) in enumerate(asks):
        col = i % 2
        row = i // 2
        x = x0 + (cw + gap_x) * col
        y = y0 + (ch + gap_y) * row
        card = _add_rounded(slide, x, y, cw, ch, WHITE)
        card.line.color.rgb = DIVIDER
        card.line.width = Pt(1)
        _add_circle(slide, x + Inches(0.35), y + Inches(0.35), Inches(0.6), CORAL)
        _add_text(
            slide, x + Inches(0.35), y + Inches(0.35), Inches(0.6), Inches(0.6),
            "?", font=SERIF, size=22, bold=True, color=WHITE,
            align=PP_ALIGN.CENTER, anchor=MSO_ANCHOR.MIDDLE,
        )
        _add_text(
            slide, x + Inches(1.1), y + Inches(0.35), cw - Inches(1.4), Inches(0.5),
            label, font=SERIF, size=18, bold=True, color=NAVY,
        )
        _add_text(
            slide, x + Inches(1.1), y + Inches(0.95), cw - Inches(1.4), Inches(1.3),
            body, size=13, color=INK,
        )
    _footer(slide, 11, total)


def slide_thanks(pres: Presentation, total: int) -> None:
    slide = _blank(pres)
    _dark_background(slide, NAVY)
    _add_circle(slide, Inches(-2), Inches(4.5), Inches(4.5), DEEP_BLUE)
    _add_circle(slide, Inches(11.5), Inches(-1.5), Inches(3.8), TEAL)

    _add_text(
        slide, Inches(0.9), Inches(2.3), Inches(11.5), Inches(1.2),
        "Thank you", font=SERIF, size=64, bold=True, color=WHITE,
    )
    line = slide.shapes.add_shape(MSO_SHAPE.RECTANGLE, Inches(0.9), Inches(3.6), Inches(3.0), Inches(0.06))
    _fill_solid(line, CORAL)
    _add_text(
        slide, Inches(0.9), Inches(3.9), Inches(11.5), Inches(0.6),
        "Questions, feedback, and decisions on the four asks.",
        size=20, italic=True, color=RGBColor(0xCA, 0xDC, 0xFC),
    )
    _add_text(
        slide, Inches(0.9), Inches(5.4), Inches(11.5), Inches(0.5),
        "Repository:", size=13, bold=True, color=CORAL,
    )
    _add_text(
        slide, Inches(0.9), Inches(5.8), Inches(11.5), Inches(0.5),
        "github.com/Joe254h/masters-project-portfolio-rl",
        size=16, color=WHITE, font="Consolas",
    )
    _add_text(
        slide, Inches(0.9), Inches(6.4), Inches(11.5), Inches(0.5),
        "Contact:  sangura.j.nyongesa@aims-senegal.org",
        size=13, italic=True, color=RGBColor(0xCA, 0xDC, 0xFC),
    )
    _slide_number(slide, 12, total, dark=True)


# ---------------------------------------------------------------- main --
def main() -> None:
    pres = _make_presentation()
    total = 12
    slide_title(pres, total)
    slide_agenda(pres, total)
    slide_research_questions(pres, total)
    slide_pipeline(pres, total)
    slide_agents(pres, total)
    slide_baseline_table(pres, total)
    slide_rl_smoke(pres, total)
    slide_stats(pres, total)
    slide_challenges(pres, total)
    slide_next_steps(pres, total)
    slide_asks(pres, total)
    slide_thanks(pres, total)
    pres.save(str(OUTPUT_PPTX))
    print(f"Wrote {OUTPUT_PPTX}")


if __name__ == "__main__":
    main()
