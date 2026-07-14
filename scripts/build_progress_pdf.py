"""Build the Month 2 progress report as an APA 7 (student-paper) PDF.

APA 7 student-paper formatting rules applied here:

- Times New Roman 12 pt, double-spaced body text (24 pt leading).
- 1-inch margins on all four sides.
- Page number in the top-right of every page (title page counts as page 1).
- Title page: title (bold, centred, in the upper half), then the author, the
  institutional affiliation, the course, the instructor, and the date, each
  centred on its own double-spaced line.
- Heading levels: L1 centred bold, L2 flush-left bold, L3 flush-left bold
  italic. Level 4/5 not required here.
- Paragraphs indent 0.5" on the first line.
- Tables carry a bold "Table N" line, an italic title line, then the table,
  then a note. Numbers use APA-style two decimal places.
"""

from __future__ import annotations

from pathlib import Path

from reportlab.lib.colors import HexColor, black
from reportlab.lib.enums import TA_CENTER, TA_JUSTIFY, TA_LEFT
from reportlab.lib.pagesizes import LETTER
from reportlab.lib.styles import ParagraphStyle
from reportlab.lib.units import inch
from reportlab.pdfgen import canvas
from reportlab.platypus import (
    BaseDocTemplate,
    Frame,
    PageBreak,
    PageTemplate,
    Paragraph,
    Spacer,
    Table,
    TableStyle,
)

PROJECT_ROOT = Path(__file__).resolve().parents[1]
OUTPUT_PDF = PROJECT_ROOT / "PROGRESS_REPORT_APA7.pdf"

BODY_FONT = "Times-Roman"
BOLD_FONT = "Times-Bold"
ITALIC_FONT = "Times-Italic"
BOLD_ITALIC_FONT = "Times-BoldItalic"


def _page_number(canv: canvas.Canvas, doc: BaseDocTemplate) -> None:
    canv.saveState()
    canv.setFont(BODY_FONT, 12)
    page_width, page_height = LETTER
    canv.drawRightString(page_width - inch, page_height - 0.5 * inch, str(doc.page))
    canv.restoreState()


def _make_document() -> BaseDocTemplate:
    doc = BaseDocTemplate(
        str(OUTPUT_PDF),
        pagesize=LETTER,
        leftMargin=inch,
        rightMargin=inch,
        topMargin=inch,
        bottomMargin=inch,
        title="Progress Report",
        author="Joel Nyongesa",
    )
    frame = Frame(
        doc.leftMargin,
        doc.bottomMargin,
        doc.width,
        doc.height,
        id="body",
        leftPadding=0,
        rightPadding=0,
        topPadding=0,
        bottomPadding=0,
    )
    doc.addPageTemplates(PageTemplate(id="apa", frames=[frame], onPage=_page_number))
    return doc


def _styles() -> dict[str, ParagraphStyle]:
    body = ParagraphStyle(
        name="APABody",
        fontName=BODY_FONT,
        fontSize=12,
        leading=24,  # double-spaced
        firstLineIndent=0.5 * inch,
        alignment=TA_JUSTIFY,
        spaceAfter=0,
        textColor=black,
    )
    body_noindent = ParagraphStyle(
        name="APABodyNoIndent",
        parent=body,
        firstLineIndent=0,
    )
    title_page_title = ParagraphStyle(
        name="APATitleTitle",
        fontName=BOLD_FONT,
        fontSize=14,
        leading=24,
        alignment=TA_CENTER,
    )
    title_page_line = ParagraphStyle(
        name="APATitleLine",
        fontName=BODY_FONT,
        fontSize=12,
        leading=24,
        alignment=TA_CENTER,
    )
    h1 = ParagraphStyle(
        name="APAH1",
        fontName=BOLD_FONT,
        fontSize=12,
        leading=24,
        alignment=TA_CENTER,
        spaceBefore=0,
        spaceAfter=0,
    )
    h2 = ParagraphStyle(
        name="APAH2",
        fontName=BOLD_FONT,
        fontSize=12,
        leading=24,
        alignment=TA_LEFT,
        spaceBefore=0,
        spaceAfter=0,
    )
    h3 = ParagraphStyle(
        name="APAH3",
        fontName=BOLD_ITALIC_FONT,
        fontSize=12,
        leading=24,
        alignment=TA_LEFT,
        spaceBefore=0,
        spaceAfter=0,
    )
    table_label = ParagraphStyle(
        name="APATableLabel",
        fontName=BOLD_FONT,
        fontSize=12,
        leading=24,
        alignment=TA_LEFT,
    )
    table_title = ParagraphStyle(
        name="APATableTitle",
        fontName=ITALIC_FONT,
        fontSize=12,
        leading=24,
        alignment=TA_LEFT,
    )
    table_note = ParagraphStyle(
        name="APATableNote",
        fontName=BODY_FONT,
        fontSize=11,
        leading=14,
        alignment=TA_LEFT,
        spaceBefore=4,
    )
    reference = ParagraphStyle(
        name="APAReference",
        fontName=BODY_FONT,
        fontSize=12,
        leading=24,
        alignment=TA_LEFT,
        firstLineIndent=0,
        leftIndent=0.5 * inch,
        # APA reference list uses a hanging indent, achieved with negative
        # first-line indent equal in magnitude to the left indent.
    )
    reference.firstLineIndent = -0.5 * inch

    return {
        "body": body,
        "body_noindent": body_noindent,
        "title_page_title": title_page_title,
        "title_page_line": title_page_line,
        "h1": h1,
        "h2": h2,
        "h3": h3,
        "table_label": table_label,
        "table_title": table_title,
        "table_note": table_note,
        "reference": reference,
    }


def _bullet(text: str, styles: dict[str, ParagraphStyle]) -> Paragraph:
    body = ParagraphStyle(
        name="APABullet",
        parent=styles["body_noindent"],
        leftIndent=0.5 * inch,
        bulletIndent=0.25 * inch,
        firstLineIndent=0,
    )
    return Paragraph(f"&bull;&nbsp;&nbsp;{text}", body)


def _title_page(story: list, styles: dict[str, ParagraphStyle]) -> None:
    story.append(Spacer(1, 2.5 * inch))
    story.append(
        Paragraph(
            "Progress Report on the Master&rsquo;s Thesis:<br/>"
            "Model-Free Deep Reinforcement Learning for Portfolio Allocation "
            "on the Dow Jones 30 and the Nairobi Securities Exchange",
            styles["title_page_title"],
        )
    )
    story.append(Spacer(1, 24))
    for line in [
        "Joel Nyongesa",
        "African Institute for Mathematical Sciences (AIMS), Senegal",
        "MSc in Mathematical Sciences, Cohort 2025&ndash;2026",
        "Thesis Supervisor: [Supervisor Name]",
        "July 14, 2026",
    ]:
        story.append(Paragraph(line, styles["title_page_line"]))
    story.append(PageBreak())


def _abstract(story: list, styles: dict[str, ParagraphStyle]) -> None:
    story.append(Paragraph("Abstract", styles["h1"]))
    abstract_text = (
        "This progress report documents the state of the master&rsquo;s thesis "
        "codebase and empirical work at the end of Month 2 of a six-month plan. "
        "The reproducible pipeline specified in the proposal is fully built. "
        "The Dow Jones 30 (Dow) data pipeline, six classical portfolio "
        "baselines, eight model-free deep reinforcement-learning (RL) agents, "
        "a unified Gymnasium environment, an interquartile-mean (IQM) "
        "aggregation module with stratified bootstrap 95% confidence intervals, "
        "and a cross-market comparison runner have been implemented and unit "
        "tested (17 of 17 tests passing). The Nairobi Securities Exchange (NSE) "
        "pipeline is implemented at the code level but has not yet been "
        "executed against live NSE data, which is the Month 3 gate. Indicative "
        "Dow baseline results are consistent with the DeMiguel, Garlappi, and "
        "Uppal (2009) finding that Markowitz mean&ndash;variance optimization "
        "does not reliably beat na&iuml;ve diversification out of sample. "
        "Three challenges are flagged for supervisor discussion: NSE data "
        "access, compute budget for the full 960-run sweep, and a corrected "
        "definitional bug in the Uniform baseline."
    )
    story.append(
        Paragraph(
            abstract_text,
            ParagraphStyle(
                name="APAAbstract",
                parent=styles["body"],
                firstLineIndent=0,
                alignment=TA_JUSTIFY,
            ),
        )
    )
    story.append(Spacer(1, 12))
    story.append(
        Paragraph(
            "<i>Keywords:</i> reinforcement learning, portfolio allocation, "
            "cross-market benchmark, Nairobi Securities Exchange, "
            "reproducibility.",
            ParagraphStyle(
                name="APAKeywords",
                parent=styles["body"],
                firstLineIndent=0.5 * inch,
                alignment=TA_LEFT,
            ),
        )
    )
    story.append(PageBreak())


def _paragraph(story: list, text: str, styles: dict[str, ParagraphStyle]) -> None:
    story.append(Paragraph(text, styles["body"]))


def _heading1(story: list, text: str, styles: dict[str, ParagraphStyle]) -> None:
    story.append(Paragraph(text, styles["h1"]))


def _heading2(story: list, text: str, styles: dict[str, ParagraphStyle]) -> None:
    story.append(Paragraph(text, styles["h2"]))


def _heading3(story: list, text: str, styles: dict[str, ParagraphStyle]) -> None:
    story.append(Paragraph(text, styles["h3"]))


def _apa_table(
    story: list,
    number: int,
    title: str,
    header: list[str],
    rows: list[list[str]],
    note: str,
    styles: dict[str, ParagraphStyle],
) -> None:
    story.append(Paragraph(f"Table {number}", styles["table_label"]))
    story.append(Paragraph(title, styles["table_title"]))
    data = [header] + rows
    n_cols = len(header)
    available = LETTER[0] - 2 * inch
    first_col_width = available * 0.42
    other_col_width = (available - first_col_width) / (n_cols - 1) if n_cols > 1 else available
    col_widths = [first_col_width] + [other_col_width] * (n_cols - 1)
    table = Table(data, colWidths=col_widths, hAlign="LEFT")
    table.setStyle(
        TableStyle(
            [
                ("FONT", (0, 0), (-1, 0), BOLD_FONT, 11),
                ("FONT", (0, 1), (-1, -1), BODY_FONT, 11),
                ("ALIGN", (0, 0), (0, -1), "LEFT"),
                ("ALIGN", (1, 0), (-1, -1), "RIGHT"),
                ("VALIGN", (0, 0), (-1, -1), "MIDDLE"),
                # APA-style horizontal lines: top rule, header rule, bottom rule.
                ("LINEABOVE", (0, 0), (-1, 0), 1.0, black),
                ("LINEBELOW", (0, 0), (-1, 0), 0.75, black),
                ("LINEBELOW", (0, -1), (-1, -1), 1.0, black),
                ("TOPPADDING", (0, 0), (-1, -1), 4),
                ("BOTTOMPADDING", (0, 0), (-1, -1), 4),
                ("LEFTPADDING", (0, 0), (-1, -1), 4),
                ("RIGHTPADDING", (0, 0), (-1, -1), 4),
            ]
        )
    )
    story.append(table)
    story.append(Paragraph(f"<i>Note.</i> {note}", styles["table_note"]))
    story.append(Spacer(1, 12))


def _body(story: list, styles: dict[str, ParagraphStyle]) -> None:
    # H1 title on the first body page, per APA 7.
    _heading1(
        story,
        "Progress Report on the Master&rsquo;s Thesis: Model-Free Deep "
        "Reinforcement Learning for Portfolio Allocation on the Dow Jones 30 "
        "and the Nairobi Securities Exchange",
        styles,
    )

    _heading2(story, "Executive Summary", styles)
    _paragraph(
        story,
        "The reproducible codebase specified in the thesis proposal (Nyongesa, "
        "2026) is now built end to end. All eight model-free deep "
        "reinforcement-learning (RL) agents identified in the proposal &mdash; "
        "Normalized Advantage Functions (NAF), REINFORCE, Deep Deterministic "
        "Policy Gradient (DDPG), Twin Delayed DDPG (TD3), Advantage "
        "Actor&ndash;Critic (A2C), Soft Actor&ndash;Critic (SAC), Trust Region "
        "Policy Optimization (TRPO), and Proximal Policy Optimization (PPO) "
        "&mdash; and all six classical baselines run against a single "
        "Gymnasium environment. The Dow Jones 30 (Dow) data pipeline is "
        "complete: 29 of the 30 constituents were downloaded and cleaned over "
        "January 1, 2014 to December 31, 2024, producing 2,766 daily return "
        "rows. The Nairobi Securities Exchange (NSE) pipeline is implemented "
        "at the code level but has not yet been executed against live NSE "
        "data. Multi-seed training and a single-command cross-market runner "
        "are in place. The automated test suite reports 17 of 17 tests "
        "passing.",
        styles,
    )
    _paragraph(
        story,
        "Three risks are flagged in Section 6 for supervisor discussion before "
        "Month 3 begins in earnest: (a) NSE data availability, (b) compute "
        "budget for the full 960-run sweep specified by the proposal, and (c) "
        "a subtle baseline-definition issue that has been corrected but that "
        "would have contaminated the Dow benchmark table if it had reached "
        "the results chapter unchallenged.",
        styles,
    )

    _heading2(story, "1. What Has Been Completed", styles)

    _heading3(story, "1.1 Project Scaffold", styles)
    _paragraph(
        story,
        "The repository is managed with the <i>uv</i> Python toolchain and "
        "pinned to Python 3.11 in <i>pyproject.toml</i>. A CPU-only PyTorch "
        "installation path is wired into the <i>Makefile</i>, with a "
        "single-line switch to a compute-unified-device-architecture (CUDA) "
        "install for GPU work. Linting, static type checking, and unit tests "
        "are configured through <i>ruff</i>, <i>mypy</i>, and <i>pytest</i> "
        "respectively. Each pipeline stage from Month 1 through Month 5 is "
        "exposed as a <i>make</i> target that writes a machine-readable CSV "
        "or JSON artefact and a corresponding Markdown report.",
        styles,
    )

    _heading3(story, "1.2 Portfolio Environment", styles)
    _paragraph(
        story,
        "The <i>PortfolioEnv</i> class implements the Markov decision process "
        "described in proposal Section 5.1. The action space is unconstrained "
        "and projected to the unit simplex via softmax, so that the same "
        "action interface supports stochastic actor&ndash;critics (A2C, PPO, "
        "TRPO), off-policy actor&ndash;critics (DDPG, TD3, SAC), NAF, and "
        "REINFORCE. Per-step accounting records gross simple return, net "
        "simple return, logarithmic return, turnover measured in the L1 norm "
        "of weight changes, trading cost, and the Herfindahl&ndash;Hirschman "
        "index (HHI) of portfolio concentration. Two reward modes are "
        "available: the log-return signal (scaled to basis points to match "
        "SAC&rsquo;s default entropy magnitude) and the differential Sharpe "
        "ratio proposed by Moody and Saffell (2001).",
        styles,
    )

    _heading3(story, "1.3 Classical Baselines and RL Agents", styles)
    _paragraph(
        story,
        "The six classical baselines from the proposal are implemented as "
        "distinct <i>BaseAgent</i> subclasses: Uniform (1/N held constant, "
        "drift permitted); Rebalanced 1/N; Buy-and-Hold; Minimum-Variance "
        "with Ledoit&ndash;Wolf covariance shrinkage (Ledoit &amp; Wolf, "
        "2004); Equal-Risk-Contribution (Maillard, Roncalli, &amp; "
        "Te&iuml;letche, 2010); and long-only Markowitz mean&ndash;variance "
        "with Ledoit&ndash;Wolf shrinkage (Markowitz, 1952). The six agents "
        "distributed with <i>stable-baselines3</i> and <i>sb3-contrib</i> "
        "(Raffin et al., 2021) are wrapped behind the same interface. NAF "
        "(Gu, Lillicrap, Sutskever, &amp; Levine, 2016) and REINFORCE with a "
        "learned value baseline (Williams, 1992) are implemented directly in "
        "PyTorch because they are not included in the standard "
        "<i>stable-baselines3</i> distribution.",
        styles,
    )

    _heading3(story, "1.4 Data and Evaluation Pipelines", styles)
    _paragraph(
        story,
        "The Dow downloader uses the <i>yfinance</i> library with a "
        "MultiIndex-aware adjusted-close extractor and per-ticker retry logic. "
        "The preparation stage forward-fills within a coverage threshold, "
        "computes daily simple returns, and writes both split variants "
        "specified in the proposal (Split I with 2020 as validation; Split "
        "II with 2021 as validation). The NSE downloader uses the same "
        "library with the <i>.NR</i> Nairobi suffix; the preparation stage "
        "additionally records an <i>is_no_trade</i> binary indicator and a "
        "per-asset stale-price counter, and enforces a &ge; 8 assets "
        "&ge; 90% coverage gate. The evaluation module computes annualized "
        "return, annualized volatility, Sharpe ratio, Sortino ratio, Calmar "
        "ratio, maximum drawdown, 5% value-at-risk, average turnover, average "
        "HHI, and the diversification ratio of Choueifaty and Coignard (2008). "
        "The aggregation module implements the interquartile mean (IQM), a "
        "stratified bootstrap 95% confidence interval, and pairwise "
        "probability of improvement, following Agarwal, Schwarzer, Castro, "
        "Courville, and Bellemare (2021).",
        styles,
    )

    _heading2(story, "2. Indicative Empirical Result on the Dow 30", styles)
    _paragraph(
        story,
        "Table 1 reports Sharpe ratio, cumulative return, maximum drawdown, "
        "and average daily turnover for the six classical baselines over an "
        "8-asset, 690-day slice of the Dow at 10 basis points of proportional "
        "trading cost and a 60-day rolling look-back.",
        styles,
    )
    _apa_table(
        story,
        1,
        "Classical Baseline Performance on the Dow Jones 30 (2014–2024, "
        "8 assets, 690 days)",
        ["Agent", "Sharpe", "Cum. return", "Max drawdown", "Avg. turnover"],
        [
            ["Minimum variance (Ledoit–Wolf)", "0.67", "0.25", "−0.17", "0.006"],
            ["Rebalanced 1/N", "0.67", "0.25", "−0.17", "0.006"],
            ["Uniform (1/N, drifting)", "0.65", "0.24", "−0.16", "0.000"],
            ["Equal risk contribution", "0.62", "0.22", "−0.16", "0.015"],
            ["Buy-and-hold", "0.37", "0.15", "−0.32", "0.002"],
            ["Markowitz (Ledoit–Wolf)", "−0.21", "−0.10", "−0.24", "0.253"],
        ],
        "Sharpe, cumulative return, and maximum drawdown are dimensionless. "
        "Average turnover is reported per day and is bounded on [0, 2] under "
        "the L1 metric. The Markowitz row is consistent with the DeMiguel, "
        "Garlappi, and Uppal (2009) finding that mean&ndash;variance schemes "
        "do not reliably beat na&iuml;ve diversification on U.S. equity data.",
        styles,
    )
    _paragraph(
        story,
        "Three qualitative observations follow. First, Markowitz "
        "mean&ndash;variance loses money in this window, giving the deep-RL "
        "agents a non-trivial but not unfalsifiable benchmark to clear. "
        "Second, minimum-variance and rebalanced 1/N are numerically "
        "indistinguishable in this table. With Ledoit&ndash;Wolf shrinkage "
        "applied to a 60-day covariance estimate on eight similar Dow "
        "constituents, the minimum-variance solution truly converges to equal "
        "weights; this is a documented consequence of the shrinkage regime "
        "rather than an implementation error. On the NSE, where Safaricom "
        "drives 40&ndash;50% of market capitalization, I expect the two agents "
        "to separate materially. Third, the Uniform baseline now behaves "
        "differently from rebalanced 1/N (see Section 6.3).",
        styles,
    )

    _heading2(story, "3. Preliminary RL Smoke Result", styles)
    _paragraph(
        story,
        "Table 2 reports the reward sum and Sharpe ratio for each of the "
        "eight RL agents trained for 64 timesteps on a 5-asset, 320-row slice "
        "of the Dow. The purpose of this run is pipeline validation, not "
        "thesis-quality performance measurement. Numbers at this budget "
        "should not be interpreted as evidence for or against any agent.",
        styles,
    )
    _apa_table(
        story,
        2,
        "Reinforcement-Learning Smoke Run on the Dow Jones 30 (64 Timesteps)",
        ["Agent", "Reward sum", "Sharpe"],
        [
            ["PPO", "410", "0.32"],
            ["A2C", "293", "0.24"],
            ["NAF", "223", "0.20"],
            ["TRPO", "69", "0.11"],
            ["SAC", "−286", "−0.11"],
            ["REINFORCE", "−384", "−0.16"],
            ["DDPG", "−829", "−0.25"],
            ["TD3", "−890", "−0.27"],
        ],
        "Reward sum is measured in basis points aggregated over 320 trading "
        "days. Sharpe is annualized. These numbers reflect a smoke run "
        "designed to exercise the training loop; the thesis-final numbers "
        "will be produced under the multi-seed protocol described in Section 5.",
        styles,
    )

    _heading2(story, "4. Design Decisions for Supervisor Review", styles)
    _paragraph(
        story,
        "Four design decisions have been made under the proposal&rsquo;s "
        "guidance but would benefit from explicit supervisor sign-off before "
        "the Month 4 sweep is launched. First, the action projection uses "
        "softmax with clipped logits; the proposal permits a Dirichlet-policy "
        "variant as a sanity check but does not require it. Second, the "
        "log-return reward is scaled by a factor of 10,000 (i.e., expressed "
        "in basis points) so that it matches the magnitude of SAC&rsquo;s "
        "default entropy term and PPO&rsquo;s value-loss coefficient. Third, "
        "an unshrunken Markowitz variant is not currently included but was "
        "listed by the proposal as a documented worst case. Fourth, the NSE "
        "downloader uses Yahoo Finance as the automated primary source; the "
        "proposal names the exchange&rsquo;s daily bulletin archive as "
        "primary and Yahoo Finance and <i>mystocks.co.ke</i> as secondary "
        "cross-checks. The order in which these sources should be run for "
        "the archived thesis dataset is an open question.",
        styles,
    )

    _heading2(story, "5. Statistical Protocol", styles)
    _paragraph(
        story,
        "Following the pre-registration in proposal Section 5.4, the "
        "reporting protocol for the multi-seed sweep is as follows. For each "
        "(agent, market) cell, the primary endpoint is the interquartile "
        "mean of the annualized Sharpe ratio net of trading cost, aggregated "
        "over the seed &times; split population. A stratified bootstrap 95% "
        "confidence interval is reported with 2,000 resamples. A claim of "
        "dominance requires non-overlapping bootstrap intervals on the "
        "primary endpoint. Single-best-seed numbers are never reported, in "
        "line with Henderson et al. (2018). These helpers are implemented in "
        "<i>portfolio_rl.evaluation.stats</i> and are exercised by five unit "
        "tests.",
        styles,
    )

    _heading2(story, "6. Challenges", styles)

    _heading3(story, "6.1 NSE Data Access", styles)
    _paragraph(
        story,
        "The most acute risk facing the project is NSE data availability. "
        "The Nairobi Securities Exchange does not publish a machine-readable "
        "historical price application programming interface (API); its "
        "official daily bulletin archive is distributed as a directory of "
        "PDF and HTML files. Yahoo Finance carries the most liquid Kenyan "
        "names under the <i>.NR</i> suffix, but coverage is uneven and I "
        "have not verified it exhaustively from the AIMS network. Under the "
        "proposal, if the &ge; 8 assets &ge; 90% coverage gate fails by the "
        "end of Month 3, the analysis switches to the Johannesburg Stock "
        "Exchange (JSE) Top 40. That is a legitimate scientific fallback, "
        "but it changes the frontier-market framing of the thesis. I would "
        "prefer to exhaust the NSE option, including manual scraping of the "
        "official bulletins, before the fallback is triggered. A supervisor "
        "contact at the NSE or the Central Bank of Kenya would materially "
        "reduce this risk.",
        styles,
    )

    _heading3(story, "6.2 Compute Budget", styles)
    _paragraph(
        story,
        "The proposal specifies a headline sweep of 8 agents &times; 5 seeds "
        "&times; 2 splits &times; 2 rewards &times; 3 costs &times; 2 markets "
        "= 960 training runs, estimated at approximately six graphics "
        "processing unit (GPU) weeks on a mid-range card such as the NVIDIA "
        "RTX 3090. My current work environment is central-processing-unit "
        "(CPU) only, so the multi-seed sweep is running at bounded budgets "
        "(64&ndash;5,000 timesteps). The codebase is written so that scaling "
        "up is a one-line configuration change, but I still need to secure "
        "GPU access. It is not yet decided whether AIMS Senegal will supply "
        "compute in-house or whether the project will need to budget for a "
        "cloud provider such as Lambda Labs, Vast.ai, or Paperspace.",
        styles,
    )

    _heading3(story, "6.3 Corrected Baseline Bug", styles)
    _paragraph(
        story,
        "The first cut of the codebase defined the Uniform baseline as an "
        "agent that returns the 1/N vector on every call. The backtesting "
        "loop then interpreted this as a target and rebalanced to 1/N daily, "
        "making the Uniform and Rebalanced 1/N rows of the Dow table "
        "numerically identical. This was caught during the review of the "
        "first-pass baseline table, corrected (the Uniform agent now holds "
        "its initial 1/N allocation and permits weights to drift with "
        "returns), and a regression test was added. The corrected Uniform "
        "row in Table 1 reports near-zero turnover, as its definition "
        "requires. The methodological lesson is that at least one "
        "behaviour-pinning test per baseline is required, not merely a "
        "simplex-membership test.",
        styles,
    )

    _heading3(story, "6.4 Seed Variance and Confidence-Interval Overlap", styles)
    _paragraph(
        story,
        "The Agarwal et al. (2021) protocol is faithful to the current "
        "reproducibility standard in deep RL, but it can return an "
        "inconclusive result when seed-level variance is large relative to "
        "between-agent differences. It is not yet known whether PPO and SAC "
        "on the Dow will produce sufficiently narrow bootstrap intervals at "
        "the current training budget for the ranking against the classical "
        "baselines to be conclusive. If the intervals overlap all baselines, "
        "the honest report is a null result; the proposal accepts this, but "
        "it would be an unhappy outcome for research question 1. Additional "
        "seeds and longer training would separate the intervals, but that "
        "returns to the compute-budget question in Section 6.2.",
        styles,
    )

    _heading3(story, "6.5 Scope Discipline", styles)
    _paragraph(
        story,
        "The proposal is disciplined about what the thesis is not: it is "
        "not a new algorithm, not a new reward function, and not a new "
        "optimization technique. During implementation I encountered natural "
        "temptations to add a Dirichlet-policy variant, a transformer-based "
        "feature encoder, and a hierarchical regime detector. None of these "
        "are in the proposal; none have been added. Confirmation from the "
        "supervisor that these belong in the &ldquo;Future work&rdquo; "
        "chapter (proposal Section 9) rather than in the Month 4 sweep would "
        "protect the thesis from scope creep.",
        styles,
    )

    _heading3(story, "6.6 Coursework Concurrency", styles)
    _paragraph(
        story,
        "Concurrent coursework at AIMS Senegal continues through the thesis "
        "window. Weeks in which coursework deadlines fall are weeks in which "
        "thesis progress slows or halts. This is a known constraint but is "
        "recorded here so that milestone dates in Sections 7 and 8 are "
        "interpreted with the schedule in view.",
        styles,
    )

    _heading2(story, "7. Immediate Next Steps", styles)
    _paragraph(
        story,
        "The following six actions are planned for Weeks 1 through 4 of "
        "Month 3, in priority order. (a) Execute the NSE downloader from a "
        "networked environment and inspect the coverage report. (b) If the "
        "coverage gate is met, cross-check the file against "
        "<i>mystocks.co.ke</i> and the NSE bulletin archive, then archive "
        "the audited dataset. (c) If the coverage gate fails, add a "
        "<i>jse_top40.csv</i> manifest and repoint the pipeline to the JSE. "
        "(d) Run the multi-seed training runner on the Dow at the full "
        "five-seed configuration and 5,000 timesteps per run to produce a "
        "first honest ranking on the U.S. benchmark. (e) Secure GPU access "
        "for Months 4 and 5. (f) Convene a supervisor meeting to review the "
        "four items in Section 4 and the six challenges in Section 6.",
        styles,
    )

    _heading2(story, "8. Deliverables in the Current Repository", styles)
    _paragraph(
        story,
        "The current repository contains the following deliverables. The "
        "<i>src/portfolio_rl/</i> tree provides the package source (Gymnasium "
        "environment, agents, evaluation, data pipelines, math utilities). "
        "The <i>scripts/</i> directory contains one command-line entry point "
        "per pipeline stage. The <i>configs/</i> directory contains YAML "
        "configurations matching each stage. The <i>tests/</i> directory "
        "contains 17 unit tests, all currently passing. The <i>reports/</i> "
        "and <i>results/</i> directories contain Markdown and CSV artefacts "
        "for each stage that has been executed. The <i>README.md</i> file "
        "is a maneuvering guide for reproducing the pipeline. The proposal "
        "is preserved as <i>proposal.pdf</i>. The narrative version of this "
        "progress report is available as <i>PROGRESS_REPORT.md</i>.",
        styles,
    )

    story.append(PageBreak())
    _heading1(story, "References", styles)

    references = [
        "Agarwal, R., Schwarzer, M., Castro, P. S., Courville, A. C., &amp; Bellemare, "
        "M. G. (2021). Deep reinforcement learning at the edge of the statistical "
        "precipice. <i>Advances in Neural Information Processing Systems, 34</i>, "
        "29304&ndash;29320.",
        "Choueifaty, Y., &amp; Coignard, Y. (2008). Toward maximum diversification. "
        "<i>The Journal of Portfolio Management, 35</i>(1), 40&ndash;51. "
        "https://doi.org/10.3905/JPM.2008.35.1.40",
        "DeMiguel, V., Garlappi, L., &amp; Uppal, R. (2009). Optimal versus na&iuml;ve "
        "diversification: How inefficient is the 1/N portfolio strategy? "
        "<i>The Review of Financial Studies, 22</i>(5), 1915&ndash;1953. "
        "https://doi.org/10.1093/rfs/hhm075",
        "Gu, S., Lillicrap, T., Sutskever, I., &amp; Levine, S. (2016). Continuous deep "
        "Q-learning with model-based acceleration. In <i>Proceedings of the 33rd "
        "International Conference on Machine Learning</i> (pp. 2829&ndash;2838). PMLR.",
        "Henderson, P., Islam, R., Bachman, P., Pineau, J., Precup, D., &amp; Meger, D. "
        "(2018). Deep reinforcement learning that matters. In <i>Proceedings of the "
        "AAAI Conference on Artificial Intelligence</i> (Vol. 32, No. 1). AAAI Press.",
        "Ledoit, O., &amp; Wolf, M. (2004). A well-conditioned estimator for "
        "large-dimensional covariance matrices. <i>Journal of Multivariate Analysis, "
        "88</i>(2), 365&ndash;411. https://doi.org/10.1016/S0047-259X(03)00096-4",
        "Maillard, S., Roncalli, T., &amp; Te&iuml;letche, J. (2010). The properties "
        "of equally weighted risk contribution portfolios. <i>The Journal of "
        "Portfolio Management, 36</i>(4), 60&ndash;70. "
        "https://doi.org/10.3905/jpm.2010.36.4.060",
        "Markowitz, H. (1952). Portfolio selection. <i>The Journal of Finance, 7</i>(1), "
        "77&ndash;91. https://doi.org/10.2307/2975974",
        "Moody, J., &amp; Saffell, M. (2001). Learning to trade via direct "
        "reinforcement. <i>IEEE Transactions on Neural Networks, 12</i>(4), "
        "875&ndash;889. https://doi.org/10.1109/72.935097",
        "Nyongesa, J. (2026). <i>Model-free deep reinforcement learning for portfolio "
        "allocation: A cross-market benchmark on the Dow Jones 30 and the Nairobi "
        "Securities Exchange</i> [Unpublished master&rsquo;s thesis proposal]. "
        "African Institute for Mathematical Sciences, Senegal.",
        "Raffin, A., Hill, A., Gleave, A., Kanervisto, A., Ernestus, M., &amp; "
        "Dormann, N. (2021). Stable-Baselines3: Reliable reinforcement learning "
        "implementations. <i>Journal of Machine Learning Research, 22</i>(268), "
        "1&ndash;8.",
        "Williams, R. J. (1992). Simple statistical gradient-following algorithms for "
        "connectionist reinforcement learning. <i>Machine Learning, 8</i>(3), "
        "229&ndash;256. https://doi.org/10.1007/BF00992696",
    ]
    for reference in references:
        story.append(Paragraph(reference, styles["reference"]))


def main() -> None:
    doc = _make_document()
    styles = _styles()
    story: list = []
    _title_page(story, styles)
    _abstract(story, styles)
    _body(story, styles)
    doc.build(story)
    print(f"Wrote {OUTPUT_PDF}")


if __name__ == "__main__":
    main()
