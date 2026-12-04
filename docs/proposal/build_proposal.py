# ruff: noqa: E501
"""Build the CSE 593 Phoenix HeatSafe Transit proposal PDF.

Usage:
    python build_proposal.py [--no-ids] [OUTPUT_PDF]

The title block prints each author's university identifiers only when
PROPOSAL_ID_FILE names a local text file with four lines (two per author);
otherwise, or with --no-ids, it prints the affiliation. Keep that file out of
version control. Requires reportlab and the Times New Roman TrueType fonts
shipped with macOS (see FONT_DIR).
"""

import os
import sys
from pathlib import Path

from reportlab.lib import colors
from reportlab.lib.enums import TA_CENTER, TA_JUSTIFY, TA_LEFT
from reportlab.lib.pagesizes import letter
from reportlab.lib.styles import ParagraphStyle, getSampleStyleSheet
from reportlab.lib.units import inch
from reportlab.pdfbase import pdfmetrics
from reportlab.pdfbase.ttfonts import TTFont
from reportlab.platypus import (
    BaseDocTemplate,
    Flowable,
    Frame,
    KeepTogether,
    PageTemplate,
    Paragraph,
    Spacer,
    Table,
    TableStyle,
)


ARGS = [a for a in sys.argv[1:] if not a.startswith("--")]
ID_FILE = Path(os.environ.get("PROPOSAL_ID_FILE", ""))
ID_LINES = (
    [ln.strip() for ln in ID_FILE.read_text().splitlines() if ln.strip()]
    if "--no-ids" not in sys.argv and ID_FILE.name and ID_FILE.is_file()
    else []
)
SHOW_IDS = len(ID_LINES) == 4
OUTPUT = Path(ARGS[0]) if ARGS else Path("output/pdf/CSE_593_Phoenix_HeatSafe_Transit_Project_Proposal.pdf")
OUTPUT.parent.mkdir(parents=True, exist_ok=True)

# Times New Roman carries the Greek letters and math operators that the
# standard Type 1 Times font lacks. It is metric-compatible with Times-Roman.
FONT_DIR = Path("/System/Library/Fonts/Supplemental")
pdfmetrics.registerFont(TTFont("TNR", str(FONT_DIR / "Times New Roman.ttf")))
pdfmetrics.registerFont(TTFont("TNR-Italic", str(FONT_DIR / "Times New Roman Italic.ttf")))
pdfmetrics.registerFont(TTFont("TNR-Bold", str(FONT_DIR / "Times New Roman Bold.ttf")))
pdfmetrics.registerFont(
    TTFont("TNR-BoldItalic", str(FONT_DIR / "Times New Roman Bold Italic.ttf"))
)
pdfmetrics.registerFontFamily(
    "TNR", normal="TNR", bold="TNR-Bold", italic="TNR-Italic", boldItalic="TNR-BoldItalic"
)

PAGE_W, PAGE_H = letter
LEFT = 0.55 * inch
RIGHT = 0.55 * inch
BOTTOM = 0.48 * inch
GAP = 0.24 * inch
USABLE_W = PAGE_W - LEFT - RIGHT
COL_W = (USABLE_W - GAP) / 2


class ArchitectureDiagram(Flowable):
    def __init__(self, width=COL_W, height=3.10 * inch):
        super().__init__()
        self.width = width
        self.height = height

    def wrap(self, avail_width, avail_height):
        return min(self.width, avail_width), self.height

    def draw(self):
        c = self.canv
        w = self.width
        h = self.height
        c.saveState()
        c.setStrokeColor(colors.HexColor("#444444"))
        c.setFillColor(colors.white)
        c.setLineWidth(0.55)
        c.setFont("Helvetica", 5.7)

        def box(x, y, bw, bh, lines):
            c.rect(x, y, bw, bh, stroke=1, fill=1)
            c.setFillColor(colors.black)
            line_h = 6.3
            total = len(lines) * line_h
            baseline = y + (bh + total) / 2 - line_h + 0.8
            for i, line in enumerate(lines):
                c.drawCentredString(x + bw / 2, baseline - i * line_h, line)
            c.setFillColor(colors.white)

        def arrow(x1, y1, x2, y2):
            c.setStrokeColor(colors.HexColor("#444444"))
            c.setFillColor(colors.HexColor("#444444"))
            c.line(x1, y1, x2, y2)
            dx = x2 - x1
            dy = y2 - y1
            length = max((dx * dx + dy * dy) ** 0.5, 1)
            ux, uy = dx / length, dy / length
            px, py = -uy, ux
            size = 3.1
            c.line(x2, y2, x2 - ux * size + px * 1.8, y2 - uy * size + py * 1.8)
            c.line(x2, y2, x2 - ux * size - px * 1.8, y2 - uy * size - py * 1.8)
            c.setFillColor(colors.white)

        step = 0.42 * inch
        bh = 0.33 * inch

        top_w = 2.10 * inch
        top_x = (w - top_w) / 2
        top_y = h - bh - 0.03 * inch
        box(top_x, top_y, top_w, bh, ["Public Data Sources", "GTFS, NCEI, HRRR, ACS, NAIP, Cooling"])

        ingest_w = 1.78 * inch
        ingest_x = (w - ingest_w) / 2
        ingest_y = top_y - step
        box(ingest_x, ingest_y, ingest_w, bh, ["Python Ingestion and Validation", "Lineage, Types, Coordinates, Dates"])
        arrow(w / 2, top_y, w / 2, ingest_y + bh)

        wh_w = 1.78 * inch
        wh_x = (w - wh_w) / 2
        wh_y = ingest_y - step
        box(wh_x, wh_y, wh_w, bh, ["DuckDB Analytical Warehouse", "Raw, Processed, Analytics Ready"])
        arrow(w / 2, ingest_y, w / 2, wh_y + bh)

        model_w = 1.42 * inch
        model_h = 0.36 * inch
        left_x = 0.12 * inch
        right_x = w - model_w - 0.12 * inch
        cls_y = wh_y - step - 0.03 * inch
        box(left_x, cls_y, model_w, model_h, ["Shade Classifier (ResNet)", "NAIP Tiles, OSM Tags"])
        box(right_x, cls_y, model_w, model_h, ["Equity Priority P", "ACS Vulnerability, Separate"])
        arrow(w / 2 - 0.20 * inch, wh_y, left_x + model_w / 2, cls_y + model_h)
        arrow(w / 2 + 0.20 * inch, wh_y, right_x + model_w / 2, cls_y + model_h)
        model_y = cls_y - step - 0.03 * inch
        box(left_x, model_y, model_w, model_h, ["Exposure Score E", "Heat, Wait, Learned Shade, Cooling"])
        arrow(left_x + model_w / 2, cls_y, left_x + model_w / 2, model_y + model_h)

        opt_w = 2.30 * inch
        opt_h = 0.36 * inch
        opt_x = (w - opt_w) / 2
        opt_y = model_y - step - 0.03 * inch
        box(opt_x, opt_y, opt_w, opt_h, ["Fairness-Constrained Budget Optimization (MILP)", "Benefit, Cost, Budget B, Equity Share, Six Baselines"])
        arrow(left_x + model_w / 2, model_y, opt_x + 0.45 * inch, opt_y + opt_h)
        arrow(right_x + model_w / 2, cls_y, opt_x + opt_w - 0.45 * inch, opt_y + opt_h)

        final_w = 2.00 * inch
        final_h = 0.34 * inch
        final_x = (w - final_w) / 2
        final_y = 0.03 * inch
        box(final_x, final_y, final_w, final_h, ["Tableau Marts and Dashboard", "Map, Stop Detail, Pareto Frontier, Priorities"])
        arrow(w / 2, opt_y, w / 2, final_y + final_h)
        c.restoreState()


def draw_title_page(canvas, doc):
    canvas.saveState()
    canvas.setTitle("CSE 593 Phoenix HeatSafe Transit Project Proposal")
    canvas.setAuthor("Sanjay Soralamavu Dev and Vibha Govin Satish")
    canvas.setSubject("CSE 593 Computer Science MS project proposal")
    canvas.setFont("Times-Roman", 18.4)
    canvas.drawCentredString(
        PAGE_W / 2,
        PAGE_H - 0.74 * inch,
        "Phoenix HeatSafe Transit: Learned Shade Detection and",
    )
    canvas.drawCentredString(
        PAGE_W / 2,
        PAGE_H - 1.03 * inch,
        "Fairness-Constrained Heat-Mitigation Investment for Bus Stops",
    )
    canvas.setFont("Times-Roman", 11.1)
    canvas.drawCentredString(
        PAGE_W / 2,
        PAGE_H - 1.44 * inch,
        "Project Proposal - CSE 593: Computer Science MS",
    )
    canvas.setFont("Times-Bold", 11.0)
    canvas.drawCentredString(PAGE_W / 2 - 1.50 * inch, PAGE_H - 1.90 * inch, "Sanjay Soralamavu Dev")
    canvas.drawCentredString(PAGE_W / 2 + 1.50 * inch, PAGE_H - 1.90 * inch, "Vibha Govin Satish")
    canvas.setFont("Times-Roman", 9.0)
    if SHOW_IDS:
        canvas.drawCentredString(PAGE_W / 2 - 1.50 * inch, PAGE_H - 2.10 * inch, ID_LINES[0])
        canvas.drawCentredString(PAGE_W / 2 - 1.50 * inch, PAGE_H - 2.28 * inch, ID_LINES[1])
        canvas.drawCentredString(PAGE_W / 2 + 1.50 * inch, PAGE_H - 2.10 * inch, ID_LINES[2])
        canvas.drawCentredString(PAGE_W / 2 + 1.50 * inch, PAGE_H - 2.28 * inch, ID_LINES[3])
    else:
        canvas.drawCentredString(PAGE_W / 2 - 1.50 * inch, PAGE_H - 2.10 * inch, "Arizona State University")
        canvas.drawCentredString(PAGE_W / 2 + 1.50 * inch, PAGE_H - 2.10 * inch, "Arizona State University")
    canvas.restoreState()


def later_page(canvas, doc):
    canvas.saveState()
    canvas.setFont("Times-Roman", 7.5)
    canvas.setFillColor(colors.HexColor("#555555"))
    canvas.drawCentredString(PAGE_W / 2, 0.28 * inch, f"{doc.page}")
    canvas.restoreState()


styles = getSampleStyleSheet()
body = ParagraphStyle(
    "BodyIEEE",
    parent=styles["BodyText"],
    fontName="Times-Roman",
    fontSize=8.6,
    leading=9.65,
    alignment=TA_JUSTIFY,
    firstLineIndent=0.14 * inch,
    spaceAfter=2.0,
    splitLongWords=False,
    allowWidows=0,
    allowOrphans=0,
)
body_no_indent = ParagraphStyle("BodyNoIndent", parent=body, firstLineIndent=0)
abstract = ParagraphStyle(
    "Abstract",
    parent=body,
    fontName="Times-Bold",
    fontSize=8.35,
    leading=9.45,
    firstLineIndent=0,
    spaceAfter=2.5,
)
index_terms = ParagraphStyle(
    "IndexTerms",
    parent=body,
    fontName="Times-Bold",
    fontSize=8.25,
    leading=9.35,
    firstLineIndent=0,
    spaceAfter=5.2,
)
section = ParagraphStyle(
    "SectionIEEE",
    parent=styles["Heading1"],
    fontName="Times-Roman",
    fontSize=10.1,
    leading=11.4,
    alignment=TA_CENTER,
    spaceBefore=4.0,
    spaceAfter=2.6,
    keepWithNext=True,
    textTransform="uppercase",
)
subsection = ParagraphStyle(
    "SubsectionIEEE",
    parent=styles["Heading2"],
    fontName="Times-Italic",
    fontSize=9.2,
    leading=10.5,
    alignment=TA_LEFT,
    spaceBefore=3.0,
    spaceAfter=1.6,
    keepWithNext=True,
)
subsection_split = ParagraphStyle("SubsectionSplit", parent=subsection, keepWithNext=False)
caption = ParagraphStyle(
    "CaptionIEEE",
    parent=body_no_indent,
    fontSize=7.2,
    leading=8.2,
    alignment=TA_CENTER,
    spaceBefore=1.5,
    spaceAfter=3.4,
)
table_number = ParagraphStyle("TableNumber", parent=caption, fontSize=7.4, leading=8.2, spaceAfter=0)
table_title = ParagraphStyle(
    "TableTitle", parent=caption, fontSize=6.9, leading=7.8, spaceBefore=0, spaceAfter=2.0
)
table_head = ParagraphStyle(
    "TableHead", parent=body_no_indent, fontName="Times-Bold", fontSize=7.0, leading=7.8
)
table_text = ParagraphStyle("TableText", parent=body_no_indent, fontSize=6.7, leading=7.5, alignment=TA_LEFT)
equation = ParagraphStyle(
    "Equation",
    parent=body_no_indent,
    fontName="TNR",
    fontSize=8.75,
    leading=11.2,
    alignment=TA_CENTER,
)
equation_number = ParagraphStyle(
    "EquationNumber", parent=equation, alignment=TA_LEFT
)
reference = ParagraphStyle(
    "Reference",
    parent=body_no_indent,
    fontSize=6.5,
    leading=7.05,
    leftIndent=0.17 * inch,
    firstLineIndent=-0.17 * inch,
    spaceAfter=0.2,
    alignment=TA_LEFT,
)


def P(text, style=body):
    return Paragraph(text, style)


def heading(number, title):
    return Paragraph(f"{number}.&nbsp;&nbsp;{title.upper()}", section)


def sub(letter, title, split=False):
    style = subsection_split if split else subsection
    return Paragraph(f"{letter}.&nbsp;&nbsp;{title}", style)


def eq(text, number):
    """Centered display equation with a right-aligned equation number."""
    num_w = 0.34 * inch
    table = Table(
        [[Paragraph(text, equation), Paragraph(f"({number})", equation_number)]],
        colWidths=[COL_W - num_w, num_w],
        hAlign="CENTER",
    )
    table.setStyle(
        TableStyle(
            [
                ("VALIGN", (0, 0), (-1, -1), "MIDDLE"),
                ("LEFTPADDING", (0, 0), (-1, -1), 0),
                ("RIGHTPADDING", (0, 0), (-1, -1), 0),
                ("TOPPADDING", (0, 0), (-1, -1), 2.2),
                ("BOTTOMPADDING", (0, 0), (-1, -1), 2.2),
            ]
        )
    )
    return table


def ruled_table(number, title, rows, col_widths, keep=True):
    header = rows[0]
    data = [[Paragraph(str(value), table_head) for value in header]]
    for row in rows[1:]:
        data.append([Paragraph(str(value), table_text) for value in row])
    table = Table(data, colWidths=col_widths, repeatRows=1, hAlign="CENTER")
    table.setStyle(
        TableStyle(
            [
                ("LINEABOVE", (0, 0), (-1, 0), 0.7, colors.black),
                ("LINEBELOW", (0, 0), (-1, 0), 0.45, colors.HexColor("#555555")),
                ("LINEBELOW", (0, -1), (-1, -1), 0.7, colors.black),
                ("VALIGN", (0, 0), (-1, -1), "TOP"),
                ("LEFTPADDING", (0, 0), (-1, -1), 3.0),
                ("RIGHTPADDING", (0, 0), (-1, -1), 3.0),
                ("TOPPADDING", (0, 0), (-1, -1), 1.1),
                ("BOTTOMPADDING", (0, 0), (-1, -1), 1.1),
            ]
        )
    )
    parts = [
        KeepTogether([Paragraph(f"TABLE {number}", table_number), Paragraph(title.upper(), table_title)]),
        table,
        Spacer(1, 3.0),
    ]
    return KeepTogether(parts) if keep else parts


story = []

# ---------------------------------------------------------------- Abstract
story.append(
    P(
        "<i>Abstract</i>-Waiting for a bus in Phoenix summer heat is hazardous, yet regional "
        "heat maps cannot show where temperature, scheduled waiting, missing shade, distant "
        "cooling resources, and transportation-constrained communities overlap at individual "
        "stops. This project proposes Phoenix HeatSafe Transit, a reproducible geospatial "
        "analytics system for Valley Metro bus stops with three layers. First, because no "
        "complete or current shelter inventory exists, a convolutional network trained on "
        "OpenStreetMap shelter tags predicts shelter at the untagged stops and flags outdated "
        "tags, while tree-canopy cover is "
        "computed from USDA aerial near-infrared imagery. Second, a stop-level heat exposure score combines General Transit Feed "
        "Specification schedules, NOAA station and 3-km HRRR weather fields, the learned shade "
        "estimates, and cooling-resource access, beside a separate equity-priority score from "
        "Census American Community Survey indicators. Third, it formulates intervention "
        "selection as a fairness-constrained "
        "budget optimization: a mixed-integer program chooses shade, cooling-access, or "
        "service-frequency improvements for each stop to maximize modeled exposure reduction "
        "under a fixed budget while guaranteeing a minimum share of benefit to the most "
        "vulnerable tracts. The optimizer is compared against six baselines, including "
        "current ridership-first practice, on exposure reduction, benefit per dollar, worst-group benefit, coverage, "
        "and selection stability under perturbed weights and costs. The classifier is "
        "evaluated on spatially held-out tagged stops, and its errors are propagated through the "
        "optimizer to measure how much shade uncertainty changes the funded set. Results are "
        "published through a DuckDB warehouse and an explainable Tableau dashboard that shows "
        "every component behind a recommendation and never presents scores as medical advice.",
        abstract,
    )
)
story.append(
    P(
        "<i>Index Terms</i>-Extreme heat, public transit, geospatial analytics, aerial imagery, "
        "convolutional neural networks, weak supervision, OpenStreetMap, equity, mixed-integer programming, "
        "fairness constraints.",
        index_terms,
    )
)

# ------------------------------------------------------- I. Problem definition
story.append(heading("I", "Problem Definition"))
story.append(
    P(
        "Phoenix has long stretches of extreme heat each summer. Transit riders wait outdoors, "
        "where shade, service frequency, and nearby cooling resources determine how much heat "
        "they absorb. Stop design shapes how hot riders perceive a wait [1], and transit-system "
        "design has been tied to rider heat vulnerability [3]. A citywide temperature surface "
        "cannot say which stops combine high heat with long waits and no alternatives, and it "
        "says nothing about which improvements an agency should fund first."
    )
)
story.append(
    P(
        "Current practice ranks stops by a weighted score and funds the top of the list. That "
        "approach ignores intervention costs, treats every improvement as equally effective, "
        "and gives no guarantee that any benefit reaches the neighborhoods with the fewest "
        "transportation alternatives. The research question is therefore: <i>Can a fairness-constrained optimization model allocate a limited "
        "heat-mitigation budget across Phoenix-area bus stops more effectively and more "
        "equitably than conventional stop-ranking methods?</i> "
        "RQ1: Can a classifier trained on crowd-sourced OpenStreetMap shelter tags fill the "
        "untagged stops and flag outdated tags with agreement high enough to use, and how much "
        "does its remaining error change which stops get funded? RQ2: "
        "Under a fixed budget, how much more modeled exposure reduction does an exact "
        "optimizer deliver than current ridership-first practice and exposure-first, "
        "equity-first, equal-weight, greedy, and random selection? RQ3: What is the price of fairness, measured as the exposure reduction "
        "given up as the required benefit share for high-vulnerability tracts increases?"
    )
)
story.append(
    P(
        "The project keeps two measures distinct. The exposure score describes physical "
        "conditions at a stop; the equity-priority score places that exposure beside "
        "tract-level indicators such as zero-vehicle households, poverty, age, and disability. "
        "Every published value exposes its components, source dates, and assumptions. The "
        "first release uses scheduled service, public non-personal data only, and one complete "
        "hot season. The expected "
        "contributions are a shelter classifier trained from open map tags with a stop-level "
        "shade data set, a documented stop-level exposure model, a formal fairness-constrained allocation "
        "model with an open-source solver, an empirical comparison against six baselines with "
        "learned-input and parameter uncertainty, and a public reproducible data product."
    )
)

story.append(heading("II", "Data Sets"))
story.append(
    P(
        "Table I summarizes the seven public source groups and their roles."
    )
)
story.append(sub("A", "Valley Metro Static GTFS"))
story.append(
    P(
        "The City of Phoenix publishes the Valley Metro static GTFS feed under the Open Data "
        "Commons Attribution License [19]. The snapshot retrieved on October 24, 2026 (version "
        "GTFS_v4.5_20260914) passed integrity checks and contains all required tables [16]. It "
        "defines "
        "service through <i>calendar_dates.txt</i> only, so service-date logic must handle "
        "exception-based calendars. The pipeline derives one record per active stop with route "
        "count, arrivals by day type and hour, mean headway, and a labeled scheduled-wait "
        "estimate. The publisher hosts only the current feed, so a summer feed will be sought "
        "from the Mobility Database archive; otherwise the current schedule stands in and the "
        "assumption is documented."
    )
)
story.append(sub("B", "Weather at Two Spatial Grains"))
story.append(
    P(
        "Hourly observations from the NOAA Integrated Surface Database [17] supply air "
        "temperature and dew point at a handful of Phoenix-area airports. Stations alone "
        "cannot resolve differences across the service area, so the project adds the NOAA "
        "High-Resolution Rapid Refresh analysis, a 3-km hourly grid with 2-m temperature and "
        "humidity, archived publicly since 2014 [7]. "
        "Stations bias-correct the grid; the grid supplies spatial variation. Heat index "
        "follows the National Weather Service equation [6], and coverage flags distinguish "
        "observed, modeled, and missing hours."
    )
)
story.append(sub("C", "Census ACS and Tract Geography"))
story.append(
    P(
        "American Community Survey five-year estimates and tract boundaries [18] provide "
        "zero-vehicle households, poverty, population aged 65 and older, disability, and total "
        "population, with vintage and margins of error documented. The tract index describes "
        "the area around a stop, never a rider; tracts in its top quartile form the "
        "high-vulnerability group in the fairness constraint."
    )
)
story.append(sub("D", "Cooling Resources"))
story.append(
    P(
        "The Maricopa Association of Governments Heat Relief Network map service lists cooling "
        "centers, respite sites, and hydration stations for each summer [20]; its reuse terms "
        "will be confirmed before any redistribution. Resource access is a network walking "
        "distance with a documented threshold, following the heat-refuge accessibility "
        "framing of Fraser et al. [4]."
    )
)
story.append(sub("E", "Shelter Tags and Aerial Imagery", split=True))
story.append(
    P(
        "No complete or current public inventory records shelter at every Valley Metro stop. "
        "OpenStreetMap carries a shelter tag on about 5,800 Phoenix-area bus stops (3,830 yes, "
        "1,926 no), keyed by Valley Metro stop code, some surveyed as early as 2019 [25]; the "
        "GTFS snapshot has 8,021 stops. These tags are the training labels, treated as noisy "
        "and partly stale. The USDA National Agriculture Imagery Program (NAIP) [21] supplies "
        "public-domain imagery at roughly 60-cm resolution with red, green, blue, and "
        "near-infrared bands; a 64-m tile is cut around each stop, and canopy fraction within "
        "20 m comes from the near-infrared vegetation index with no labels, checked against "
        "NLCD canopy [9]."
    )
)
story.append(sub("F", "Surface Temperature and Canopy Enrichment (Stretch)"))
story.append(
    P(
        "As a stretch goal, Landsat Collection 2 Level-2 surface temperature at 30 m [8] and "
        "the National Land Cover Database tree-canopy and impervious-surface layers [9] are "
        "sampled within 50 m of each stop to train a gradient-boosted downscaling model "
        "(Section III-E). Surface temperature is labeled separately from air temperature and "
        "never presented as what a rider feels; mobile measurements in Tempe show how sharply "
        "radiant load under shade differs from air temperature [5]."
    )
)
story.extend(
    ruled_table(
        "I",
        "Data Sources, Resolution, and Analytical Role",
        [
            ["Source", "Content and resolution", "Analytical role"],
            ["Valley Metro GTFS [16], [19]", "Stops, routes, trips, stop times, service exceptions", "Stop network, scheduled waiting, arrival weights"],
            ["NOAA ISD stations [17]", "Hourly temperature and dew point, point observations", "Ground truth, bias correction"],
            ["NOAA HRRR analysis [7]", "Hourly 2-m temperature and humidity, 3-km grid", "Stop-level hourly heat index"],
            ["Census ACS [18]", "Tract estimates with margins of error", "Vulnerability index, fairness groups"],
            ["MAG Heat Relief Network [20]", "Cooling centers, respite sites, hydration stations", "Cooling access, interventions"],
            ["OpenStreetMap [25]", "Bus stop nodes with shelter and bench tags, stop code key", "Shelter training labels, stale-tag audit"],
            ["USDA NAIP [21]", "60-cm RGB and near-infrared aerial tiles", "Shelter classifier input, canopy index"],
            ["Landsat C2 L2 [8], NLCD [9]", "30-m surface temperature, canopy, impervious cover", "Microscale shade modifier (stretch)"],
        ],
        [0.92 * inch, 1.36 * inch, 1.27 * inch],
        keep=False,
    )
)

# ------------------------------------------ III. State of the art methods
story.append(heading("III", "State of the Art Methods and Algorithms"))
story.append(sub("A", "Scheduled Waiting and Heat Exposure"))
story.append(
    P(
        "GTFS analysis converts stop times and calendars into arrivals by stop, day type, and "
        "hour; half the scheduled headway is the standard screening estimate of expected "
        "waiting, labeled as schedule-based. Transportation heat research measures exposure as "
        "time spent outdoors under dangerous conditions [3], [4], so "
        "each stop's heat component is the expected waiting minutes accumulated during hours "
        "when the heat index reaches the National Weather Service danger threshold of 103 °F."
    )
)
story.append(sub("B", "Weakly Supervised Aerial Shelter Detection"))
story.append(
    P(
        "Residual networks pretrained on ImageNet transfer well to small aerial-imagery tasks "
        "when fine-tuned [22], and deep networks trained on noisy labels still learn the "
        "dominant signal when the noise is not systematic [26]. The project fine-tunes a "
        "ResNet-18 on tiles of tagged stops with a binary shelter head, using rotation and flip "
        "augmentation since orientation carries no meaning overhead. Splits are made by spatial "
        "block so neighboring tiles never straddle train and test. Probabilities are calibrated "
        "on the validation block and carried into the exposure score, so shade uncertainty "
        "flows into the optimization. Confident predictions that contradict an old tag form a "
        "stale-tag list. A logistic-regression baseline on near-infrared vegetation statistics "
        "shows what the network adds."
    )
)
story.append(sub("C", "Transparent Multi-Criteria Scoring"))
story.append(
    P(
        "Weighted linear aggregation of normalized indicators dominates vulnerability indices "
        "because it is easy to audit; its weaknesses are arbitrary weights, sensitivity to "
        "normalization, and silent handling of missing values. The project makes each choice "
        "explicit: percentile-rank normalization with min-max as an alternative, documented "
        "directionality, weight renormalization over available components with a completeness "
        "flag, and a weight grid tested in Section V. Weights are policy parameters, and the "
        "dashboard shows the components beside every score."
    )
)
story.append(sub("D", "Budget-Constrained Selection"))
story.append(
    P(
        "Choosing which stops to improve under a budget is a covering and knapsack problem "
        "studied since the maximal covering location problem [10]. With per-item costs it "
        "becomes budgeted maximum coverage, where greedy benefit per dollar with partial "
        "enumeration reaches a (1 - 1/e) approximation [11] by the submodularity results of "
        "Nemhauser, Wolsey, and Fisher [12]. Equity in facility location has its own "
        "measurement literature separating total benefit from its distribution [13]. "
        "Open-source mixed-integer solvers such as HiGHS [15] solve instances with thousands of "
        "binary variables exactly in seconds, so an exact model is practical and the greedy "
        "rule becomes a baseline."
    )
)
story.append(sub("E", "Decisions Under Uncertain Parameters"))
story.append(
    P(
        "Exposure reductions, intervention costs, and now the learned shade inputs are "
        "estimates. Robust optimization bounds the damage of parameter error [14], and Monte "
        "Carlo resampling measures how stable a selected set is. The project uses the second "
        "approach, drawing shade labels from the classifier's calibrated probabilities together "
        "with perturbed weights and costs, and reports the stability of each stop's selection. "
        "As a stretch goal, a LightGBM model [23] trained on Landsat pass days downscales HRRR "
        "temperature to 30 m from canopy, impervious cover, and hour of day, and is validated "
        "on held-out scenes and stations."
    )
)
story.append(sub("F", "Explainable Public Visualization"))
story.append(
    P(
        "The Tableau Public interface connects every recommendation to its component values "
        "through a regional stop map, stop detail, route and neighborhood comparison, an "
        "efficiency-versus-equity frontier, and a budget scenario table, with source dates and "
        "limitations beside the results."
    )
)

# ----------------------------------------------------------- IV. Research plan
story.append(heading("IV", "Research Plan"))
story.append(sub("A", "Exposure and Equity-Priority Scores"))
story.append(
    P(
        "Let <i>S</i> be the set of active stops and <i>J</i> the set of exposure components: "
        "heat (expected waiting minutes during danger-level heat index hours), scheduled "
        "waiting in the afternoon window, shade gap from the classifier's shelter probability "
        "and canopy estimate, and cooling-access gap. Each "
        "raw component is transformed to <i>z<sub size='6.5' rise='2.5'>s,j</sub></i> in [0, 1] by percentile rank "
        "with a declared direction so that larger always means worse. The exposure score is"
    )
)
story.append(
    eq(
        "<i>E<sub size='6.5' rise='2.5'>s</sub></i> = ( Σ<sub size='6.5' rise='2.5'><i>j</i> in <i>A</i>(<i>s</i>)</sub> "
        "<i>w<sub size='6.5' rise='2.5'>j</sub></i> <i>z<sub size='6.5' rise='2.5'>s,j</sub></i> ) / "
        "( Σ<sub size='6.5' rise='2.5'><i>j</i> in <i>A</i>(<i>s</i>)</sub> <i>w<sub size='6.5' rise='2.5'>j</sub></i> ), "
        "&nbsp;&nbsp;<i>w<sub size='6.5' rise='2.5'>j</sub></i> ≥ 0, &nbsp;Σ<sub size='6.5' rise='2.5'><i>j</i></sub> <i>w<sub size='6.5' rise='2.5'>j</sub></i> = 1,",
        1,
    )
)
story.append(
    P(
        "where <i>A</i>(<i>s</i>) is the set of components observed at stop <i>s</i>. A "
        "completeness ratio |<i>A</i>(<i>s</i>)| / |<i>J</i>| is published with every score, "
        "and stops below a documented completeness threshold are shown as insufficient data "
        "and excluded from optimization. Let <i>V<sub size='6.5' rise='2.5'>t</sub></i> in [0, 1] be the tract "
        "vulnerability index built the same way from ACS indicators. The equity-priority "
        "score is",
        body_no_indent,
    )
)
story.append(eq("<i>P<sub size='6.5' rise='2.5'>s</sub></i> = <i>E<sub size='6.5' rise='2.5'>s</sub></i> · ( 1 + γ <i>V<sub size='6.5' rise='2.5'>t(s)</sub></i> ),", 2))
story.append(
    P(
        "with a documented policy parameter γ (default 1). The multiplicative form means a "
        "stop with no exposure never gains priority from demographics alone, which keeps the "
        "two measures from being confused.",
        body_no_indent,
    )
)
story.append(sub("B", "Fairness-Constrained Budget Optimization"))
story.append(
    P(
        "Let <i>K</i> be the intervention set: shade shelter, cooling or hydration access, "
        "and a service-frequency increase. Binary <i>x<sub size='6.5' rise='2.5'>s,k</sub></i> = 1 if intervention "
        "<i>k</i> is funded at stop <i>s</i>. Cost <i>c<sub size='6.5' rise='2.5'>s,k</sub></i> comes from published "
        "Valley Metro and City of Phoenix unit-cost ranges. The benefit is the modeled "
        "exposure reduction weighted by scheduled arrivals <i>r<sub size='6.5' rise='2.5'>s</sub></i>, a labeled "
        "proxy for rider volume: <i>b<sub size='6.5' rise='2.5'>s,k</sub></i> = <i>r<sub size='6.5' rise='2.5'>s</sub></i> "
        "(<i>E<sub size='6.5' rise='2.5'>s</sub></i> - <i>E<sub size='6.5' rise='2.5'>s</sub></i><sup size='6.5' rise='3'>(<i>k</i>)</sup>), where "
        "<i>E<sub size='6.5' rise='2.5'>s</sub></i><sup size='6.5' rise='3'>(<i>k</i>)</sup> is the exposure recomputed after "
        "intervention <i>k</i> changes only its own component. Let <i>H</i> be the set of "
        "stops in high-vulnerability tracts and <i>R</i> the set of planning regions. The model "
        "is"
    )
)
story.append(KeepTogether([
    eq("max &nbsp;Σ<sub size='6.5' rise='2.5'><i>s</i> in <i>S</i></sub> Σ<sub size='6.5' rise='2.5'><i>k</i> in <i>K</i></sub> <i>b<sub size='6.5' rise='2.5'>s,k</sub></i> <i>x<sub size='6.5' rise='2.5'>s,k</sub></i>", 3),
    eq("s.t. &nbsp;Σ<sub size='6.5' rise='2.5'><i>s</i></sub> Σ<sub size='6.5' rise='2.5'><i>k</i></sub> <i>c<sub size='6.5' rise='2.5'>s,k</sub></i> <i>x<sub size='6.5' rise='2.5'>s,k</sub></i> ≤ <i>B</i>,", 4),
    eq("Σ<sub size='6.5' rise='2.5'><i>k</i></sub> <i>x<sub size='6.5' rise='2.5'>s,k</sub></i> ≤ 1 &nbsp;for all <i>s</i> in <i>S</i>,", 5),
    eq(
        "Σ<sub size='6.5' rise='2.5'><i>s</i> in <i>H</i></sub> Σ<sub size='6.5' rise='2.5'><i>k</i></sub> <i>b<sub size='6.5' rise='2.5'>s,k</sub></i> <i>x<sub size='6.5' rise='2.5'>s,k</sub></i> ≥ "
        "θ Σ<sub size='6.5' rise='2.5'><i>s</i> in <i>S</i></sub> Σ<sub size='6.5' rise='2.5'><i>k</i></sub> <i>b<sub size='6.5' rise='2.5'>s,k</sub></i> <i>x<sub size='6.5' rise='2.5'>s,k</sub></i>,",
        6,
    ),
    eq("Σ<sub size='6.5' rise='2.5'><i>s</i> in <i>S</i>(<i>r</i>)</sub> Σ<sub size='6.5' rise='2.5'><i>k</i></sub> <i>x<sub size='6.5' rise='2.5'>s,k</sub></i> ≥ 1 &nbsp;for all <i>r</i> in <i>R</i>, &nbsp;&nbsp;<i>x<sub size='6.5' rise='2.5'>s,k</sub></i> in {0, 1}.", 7),
]))
story.append(
    P(
        "Constraint (4) is the budget, (5) allows one intervention per stop, (6) is the "
        "fairness constraint requiring a share θ of modeled benefit to reach high-vulnerability "
        "tracts, and (7) guarantees every planning region at least one funded stop. All "
        "constraints are linear, so the model is a multiple-choice knapsack with side "
        "constraints and is solved exactly with HiGHS through the PuLP interface. Sweeping θ "
        "from 0 to 1 traces the efficiency-versus-equity frontier (RQ3). A maximin variant "
        "that maximizes the smallest per-capita benefit across regions is implemented as a "
        "second formulation. Budget <i>B</i> and the cost table are scenario inputs, and the "
        "model never claims a causal health outcome.",
        body_no_indent,
    )
)
story.append(sub("C", "Learned Shade Inputs"))
story.append(
    P(
        "Tiles are cut for every stop. OpenStreetMap nodes are joined to GTFS stops by stop "
        "code, with a fallback match on distance within 30 m and name; unmatched tags are "
        "dropped and the join rate is reported. The classifier is trained in PyTorch with fixed "
        "seeds on tagged stops, selected on the validation block, and scored once on the test "
        "block. Inference yields a shelter probability for every stop, with model version, tile "
        "date, and tag survey date recorded; for tagged stops both tag and prediction are kept "
        "and disagreements are flagged. Canopy fraction is the share of pixels within 20 m "
        "above a vegetation-index threshold. Both feed the shade component of (1); stops with "
        "unusable tiles keep the insufficient-data flag."
    )
)
story.append(sub("D", "Implementation Phases"))
story.append(
    P(
        "Work follows the dependency order of the data product. Each source is validated for "
        "license, coverage, schema, units, and join keys, with immutable raw snapshots keeping "
        "retrieval time, URL, and checksum. Tested Python pipelines load a layered DuckDB "
        "warehouse with dimensions for stop, route, date, hour, and tract and facts for "
        "scheduled service, hourly heat, shade predictions, and resource access. Scores (1) and "
        "(2) are computed with versioned configuration. The optimizer and six baselines run "
        "under one experiment harness that records configuration, seed, solver log, and "
        "outputs. Approved marts are exported to Tableau with methodology, data dictionary, "
        "limitations, and reproducible commands. Fig. 1 summarizes the flow."
    )
)
story.append(ArchitectureDiagram())
story.append(
    Paragraph(
        "Fig. 1. Phoenix HeatSafe Transit architecture from public source ingestion through "
        "the learned shade classifier, separate exposure and equity models, fairness-constrained "
        "optimization with baselines, and Tableau publication.",
        caption,
    )
)
story.append(sub("E", "Scope Boundary"))
story.append(
    P(
        "Core deliverables are the warehouse, the tag-joined tile set and shelter classifier, the "
        "exposure and equity models, the optimizer with six baselines, the evaluation in "
        "Section V, and the dashboard. Stretch goals are the Landsat downscaling model, a "
        "field validation with portable sensors at a dozen stops, and multiple cost scenarios. "
        "Out of scope are a mobile application, real-time alerts, trip planning, "
        "health-outcome prediction, and a custom web platform."
    )
)

# --------------------------------------------------------- V. Evaluation plan
story.append(heading("V", "Evaluation Plan"))
story.append(sub("A", "Baselines"))
story.append(
    P(
        "Six baselines receive the same budget, cost table, and benefit estimates and fund "
        "stops in their own order until the budget is exhausted: ridership-first (the rule "
        "the City of Phoenix shelter program describes [24], fund unsheltered stops in descending "
        "order of scheduled arrivals, the public proxy for ridership), exposure-first (rank by "
        "<i>E</i>, fund the most effective affordable intervention), equity-first (rank by "
        "<i>P</i>), equal-weight ranking (mean of equally weighted components), greedy benefit "
        "per dollar (repeatedly fund the stop and intervention with the highest "
        "<i>b</i> / <i>c</i> that fits), and random feasible selection, repeated 200 times and "
        "reported as a mean with an interval. The proposed method solves (3) to (7) exactly "
        "with θ swept from 0 to 1."
    )
)
story.append(sub("B", "Shade Classifier"))
story.append(
    P(
        "The classifier is reported on the spatial test block with accuracy, precision, "
        "recall, F1, and a reliability diagram against the OpenStreetMap tags, and compared "
        "with the logistic-regression and majority-class baselines. Because the tags are noisy, "
        "every score is reported as agreement with the tags, and the stale-tag list is "
        "summarized by tag survey date and jurisdiction. Canopy fraction is validated against "
        "NLCD tree canopy at 30 m. Error propagation then draws shade labels from the "
        "calibrated probabilities across 200 runs and reports how the funded set and "
        "high-vulnerability share move."
    )
)
story.append(sub("C", "Allocation Metrics"))
story.append(
    P(
        "For each method and budget level the harness reports total modeled exposure "
        "reduction, benefit per dollar, share of benefit reaching high-vulnerability tracts, "
        "worst-group benefit (the smallest per-capita benefit across regions), geographic "
        "coverage (regions with at least one funded stop), and solve time. Selection stability "
        "is the mean Jaccard overlap between the funded set under the reference parameters "
        "and the funded sets under 200 Monte Carlo draws that perturb weights by up to 20 "
        "percent and costs by up to 50 percent. Rank stability of the scores themselves uses "
        "Spearman correlation and top-100 overlap across the weight grid. Table II maps "
        "dimensions to measures."
    )
)
story.append(sub("D", "Experiments"))
story.append(
    P(
        "Construct checks confirm that more heat or longer waits never lower exposure and that "
        "an intervention changes only its intended component. Ablation removes one component "
        "at a time from (1) and one constraint at a time from (3) to (7). Sensitivity sweeps "
        "normalization, weight grid, heat-index and walking thresholds, missing-data treatment, "
        "and station-only versus HRRR heat, and reports which stops stay funded across all "
        "defensible settings. Budgets are swept over five levels. Data quality checks cover "
        "coordinate validity, identifier uniqueness, service dates, weather-hour coverage, "
        "and tract and resource match rates, with sample stops reconciled by hand."
    )
)
story.append(
    P(
        "The dashboard is assessed with task-based review (locate a high-exposure stop, "
        "explain its components, compare two stops, identify missing data, read the frontier, "
        "and see why a stop was or was not funded), recording completion, interpretation "
        "errors, accessibility issues, and response time. A clean-environment reproduction run "
        "is the final acceptance test."
    )
)
story.extend(
    ruled_table(
        "II",
        "Evaluation Dimensions and Planned Measures",
        [
            ["Dimension", "Measures"],
            ["Data quality", "Completeness, uniqueness, coordinate validity, date and unit checks, join coverage"],
            ["Shade classifier", "Spatial-holdout agreement with tags, F1, calibration, stale-tag rate, canopy index versus NLCD"],
            ["Score behavior", "Monotonicity, ablation, completeness flags, Spearman and top-100 rank stability"],
            ["Allocation quality", "Exposure reduction, benefit per dollar, high-vulnerability share, worst-group benefit, coverage"],
            ["Robustness", "Jaccard stability under perturbed weights, costs, and sampled shade labels; constraint ablation; budget sweep"],
            ["Price of fairness", "Exposure reduction given up as θ rises; frontier shape"],
            ["Dashboard", "Task completion, interpretation errors, accessibility, response time"],
            ["Reproducibility", "Clean build, fixed seeds and configuration, lineage, solver logs"],
        ],
        [0.98 * inch, 2.56 * inch],
        keep=False,
    )
)

# ------------------------------------------------------------ VI. Timeline
story.append(heading("VI", "Project Timeline"))
story.append(
    P(
        "The sixteen-week schedule spans the semester in dependency order; a phase advances "
        "only after its data contract, tests, and documentation are accepted. Week 9 is the "
        "progress demo and week 16 the final submission."
    )
)
story.extend(
    ruled_table(
        "III",
        "Sixteen Week Project Timeline",
        [
            ["Week", "Focus", "Primary output"],
            ["1", "Foundation", "Environment, source manifest, harness skeleton"],
            ["2", "Source validation", "All sources approved with licenses and schemas"],
            ["3", "Transit tables", "Canonical stop, arrivals, headway, scheduled wait"],
            ["4", "Transit tests and tiles", "Service-date tests, NAIP tiles, OSM tag join"],
            ["5", "Shade inputs, heat model I", "Canopy index, tag audit, station heat"],
            ["6", "Classifier, heat model II", "ResNet fine-tuning, HRRR join and bias correction"],
            ["7", "Classifier eval., context", "Test metrics, inference; tract index, cooling"],
            ["8", "Warehouse and marts", "DuckDB facts and dimensions, data-quality report"],
            ["9", "Scores, progress demo", "Exposure and equity scores, ablation, rank stability"],
            ["10", "Optimization I", "MILP formulation, solver integration, cost scenarios"],
            ["11", "Optimization II", "Maximin variant, six baselines, harness runs"],
            ["12", "Experiments", "Budget sweep, frontier, Monte Carlo stability"],
            ["13", "Stretch and analysis", "Landsat downscaling if on schedule, results figures"],
            ["14", "Dashboard", "Tableau views, explanatory copy, tooltips"],
            ["15", "Quality assurance", "Task-based review, regression tests, reproduction run"],
            ["16", "Publication", "Final report, demo, repository release"],
        ],
        [0.34 * inch, 1.08 * inch, 2.10 * inch],
        keep=False,
    )
)

# ------------------------------------------------------ VII. Division of work
story.append(heading("VII", "Division of Work"))
story.append(
    P(
        "Each member owns primary deliverables and reviews the other's work at defined gates; "
        "Sanjay integrates the release and approves changes to data contracts and models."
    )
)
story.extend(
    ruled_table(
        "IV",
        "Division of Work Across the Team",
        [
            ["Member", "Responsibilities"],
            ["Sanjay", "Architecture, repository, GTFS ingestion, DuckDB warehouse, NAIP tiles, OSM tag join, classifier training and inference, exposure-score pipeline, optimization model and solver, experiment harness, Tableau exports, release, presentation."],
            ["Vibha", "Weather, ACS, cooling, and cost source validation, tag audit and canopy validation, classifier evaluation and calibration, bias correction, Landsat stretch, normalization study, sensitivity and Monte Carlo experiments, Tableau views."],
            ["Shared", "Review the stale-tag list, review model behavior, reconcile outputs, interpret the frontier, test dashboard tasks, document limitations, demo, final report."],
        ],
        [0.64 * inch, 2.88 * inch],
        keep=False,
    )
)

# ------------------------------------------------------------- References
story.append(Paragraph("REFERENCES", section))
refs = [
    "[1] Y. Dzyuban, D. M. Hondula, P. J. Coseo, and C. L. Redman, \"Public transit infrastructure and heat perceptions in hot and dry climates,\" <i>International Journal of Biometeorology</i>, vol. 66, no. 2, pp. 345-356, 2022, doi: 10.1007/s00484-021-02074-4.",
    "[2] K. Lanza and C. P. Durand, \"Heat-moderating effects of bus stop shelters and tree shade on public transport ridership,\" <i>International Journal of Environmental Research and Public Health</i>, vol. 18, no. 2, art. 463, 2021, doi: 10.3390/ijerph18020463.",
    "[3] A. M. Fraser and M. V. Chester, \"Transit system design and vulnerability of riders to heat,\" <i>Journal of Transport and Health</i>, vol. 4, pp. 216-225, 2017, doi: 10.1016/j.jth.2016.07.005.",
    "[4] A. M. Fraser, M. V. Chester, D. Eisenman, D. M. Hondula, S. S. Pincetl, P. English, and E. Bondank, \"Household accessibility to heat refuges: Residential air conditioning, public cooled space, and walkability,\" <i>Environment and Planning B: Urban Analytics and City Science</i>, vol. 44, no. 6, pp. 1036-1055, 2017, doi: 10.1177/0265813516657342.",
    "[5] A. Middel and E. S. Krayenhoff, \"Micrometeorological determinants of pedestrian thermal exposure during record-breaking heat in Tempe, Arizona: Introducing the MaRTy observational platform,\" <i>Science of the Total Environment</i>, vol. 687, pp. 137-151, 2019, doi: 10.1016/j.scitotenv.2019.06.085.",
    "[6] L. P. Rothfusz, \"The heat index equation (or, more than you ever wanted to know about heat index),\" National Weather Service Southern Region, Tech. Attachment SR 90-23, 1990.",
    "[7] D. C. Dowell et al., \"The High-Resolution Rapid Refresh (HRRR): An hourly updating convection-allowing forecast model. Part I: Motivation and system description,\" <i>Weather and Forecasting</i>, vol. 37, no. 8, pp. 1371-1395, 2022, doi: 10.1175/WAF-D-21-0151.1.",
    "[8] U.S. Geological Survey, \"Landsat Collection 2 Level-2 Science Products,\" [Online]. Available: https://www.usgs.gov/landsat-missions/landsat-collection-2-level-2-science-products. [Accessed: Dec. 3, 2026].",
    "[9] Multi-Resolution Land Characteristics Consortium, \"National Land Cover Database: Tree Canopy Cover and Impervious Surface,\" [Online]. Available: https://www.mrlc.gov/data. [Accessed: Dec. 3, 2026].",
    "[10] R. Church and C. ReVelle, \"The maximal covering location problem,\" <i>Papers of the Regional Science Association</i>, vol. 32, no. 1, pp. 101-118, 1974, doi: 10.1007/BF01942293.",
    "[11] S. Khuller, A. Moss, and J. S. Naor, \"The budgeted maximum coverage problem,\" <i>Information Processing Letters</i>, vol. 70, no. 1, pp. 39-45, 1999, doi: 10.1016/S0020-0190(99)00031-9.",
    "[12] G. L. Nemhauser, L. A. Wolsey, and M. L. Fisher, \"An analysis of approximations for maximizing submodular set functions I,\" <i>Mathematical Programming</i>, vol. 14, no. 1, pp. 265-294, 1978, doi: 10.1007/BF01588971.",
    "[13] M. T. Marsh and D. A. Schilling, \"Equity measurement in facility location analysis: A review and framework,\" <i>European Journal of Operational Research</i>, vol. 74, no. 1, pp. 1-17, 1994, doi: 10.1016/0377-2217(94)90200-3.",
    "[14] D. Bertsimas and M. Sim, \"The price of robustness,\" <i>Operations Research</i>, vol. 52, no. 1, pp. 35-53, 2004, doi: 10.1287/opre.1030.0065.",
    "[15] Q. Huangfu and J. A. J. Hall, \"Parallelizing the dual revised simplex method,\" <i>Mathematical Programming Computation</i>, vol. 10, no. 1, pp. 119-142, 2018, doi: 10.1007/s12532-017-0130-5.",
    "[16] MobilityData, \"General Transit Feed Specification Reference,\" [Online]. Available: https://gtfs.org/documentation/schedule/reference/. [Accessed: Dec. 3, 2026].",
    "[17] NOAA National Centers for Environmental Information, \"Integrated Surface Database (ISD),\" [Online]. Available: https://www.ncei.noaa.gov/products/land-based-station/integrated-surface-database. [Accessed: Dec. 3, 2026].",
    "[18] U.S. Census Bureau, \"American Community Survey 5-Year Data,\" [Online]. Available: https://www.census.gov/data/developers/data-sets/acs-5year.html. [Accessed: Dec. 3, 2026].",
    "[19] City of Phoenix, \"Valley Metro Bus Schedule,\" Phoenix Open Data, [Online]. Available: https://www.phoenixopendata.com/dataset/valley-metro-bus-schedule. [Accessed: Dec. 3, 2026].",
    "[20] Maricopa Association of Governments, \"Heat Relief Network,\" [Online]. Available: https://azmag.gov/Programs/Heat-Relief-Network. [Accessed: Dec. 3, 2026].",
    "[21] U.S. Department of Agriculture, \"National Agriculture Imagery Program (NAIP),\" [Online]. Available: https://naip-usdaonline.hub.arcgis.com/. [Accessed: Dec. 3, 2026].",
    "[22] K. He, X. Zhang, S. Ren, and J. Sun, \"Deep residual learning for image recognition,\" in <i>Proc. IEEE Conf. Computer Vision and Pattern Recognition (CVPR)</i>, 2016, pp. 770-778, doi: 10.1109/CVPR.2016.90.",
    "[23] G. Ke, Q. Meng, T. Finley, T. Wang, W. Chen, W. Ma, Q. Ye, and T.-Y. Liu, \"LightGBM: A highly efficient gradient boosting decision tree,\" in <i>Advances in Neural Information Processing Systems 30</i>, 2017, pp. 3146-3154.",
    "[24] C. Kuhn, \"Q&amp;AZ: When does Phoenix decide to replace bus stops?\" KJZZ, Feb. 6, 2019. [Online]. Available: https://kjzz.org/content/758205/qaz-when-does-phoenix-decide-replace-bus-stops. [Accessed: Dec. 3, 2026].",
    "[25] OpenStreetMap contributors, \"OpenStreetMap,\" bus stop nodes tagged highway=bus_stop and shelter, Phoenix area, data available under the Open Database License. [Online]. Available: https://www.openstreetmap.org. [Accessed: Dec. 3, 2026].",
    "[26] D. Rolnick, A. Veit, S. Belongie, and N. Shavit, \"Deep learning is robust to massive label noise,\" arXiv:1705.10694, 2017.",
]
for item in refs:
    story.append(Paragraph(item, reference))


first_top = 8.50 * inch
later_top = 10.55 * inch
first_frames = [
    Frame(LEFT, BOTTOM, COL_W, first_top - BOTTOM, leftPadding=0, rightPadding=0, topPadding=0, bottomPadding=0, id="first_left"),
    Frame(LEFT + COL_W + GAP, BOTTOM, COL_W, first_top - BOTTOM, leftPadding=0, rightPadding=0, topPadding=0, bottomPadding=0, id="first_right"),
]
later_frames = [
    Frame(LEFT, BOTTOM, COL_W, later_top - BOTTOM, leftPadding=0, rightPadding=0, topPadding=0, bottomPadding=0, id="later_left"),
    Frame(LEFT + COL_W + GAP, BOTTOM, COL_W, later_top - BOTTOM, leftPadding=0, rightPadding=0, topPadding=0, bottomPadding=0, id="later_right"),
]

doc = BaseDocTemplate(
    str(OUTPUT),
    pagesize=letter,
    leftMargin=LEFT,
    rightMargin=RIGHT,
    topMargin=0,
    bottomMargin=BOTTOM,
    title="Phoenix HeatSafe Transit: Learned Shade Detection and Fairness-Constrained Heat-Mitigation Investment for Bus Stops",
    author="Sanjay Soralamavu Dev and Vibha Govin Satish",
)
doc.addPageTemplates(
    [
        PageTemplate(id="First", frames=first_frames, onPage=draw_title_page, autoNextPageTemplate="Later"),
        PageTemplate(id="Later", frames=later_frames, onPage=later_page),
    ]
)
doc.build(story)
print(OUTPUT.resolve())
