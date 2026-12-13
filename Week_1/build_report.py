"""Build the comprehensive Week 1 Logistics Data Collection & Cleaning Report (.docx)."""

from __future__ import annotations

from pathlib import Path
from docx import Document
from docx.enum.table import WD_TABLE_ALIGNMENT
from docx.enum.text import WD_ALIGN_PARAGRAPH
from docx.oxml import OxmlElement, parse_xml
from docx.oxml.ns import nsdecls, qn
from docx.shared import Inches, Pt, RGBColor

BASE_DIR = Path(__file__).resolve().parent
OUTPUT_DOC = BASE_DIR / "Week1_Logistics_Data_Collection_and_Cleaning_Report.docx"

NAVY = RGBColor(0x1B, 0x36, 0x5D)
TEAL = RGBColor(0x1B, 0x7A, 0x6E)
SLATE = RGBColor(0x4A, 0x55, 0x68)
DARK_TEXT = RGBColor(0x22, 0x22, 0x22)


def set_cell_background(cell, hex_color: str) -> None:
    shading = parse_xml(f'<w:shd {nsdecls("w")} w:fill="{hex_color}"/>')
    cell._tc.get_or_add_tcPr().append(shading)


def set_cell_margins(cell, top=80, bottom=80, left=120, right=120) -> None:
    tcPr = cell._tc.get_or_add_tcPr()
    tcMar = OxmlElement("w:tcMar")
    for side, val in [("top", top), ("bottom", bottom), ("left", left), ("right", right)]:
        node = OxmlElement(f"w:{side}")
        node.set(qn("w:w"), str(val))
        node.set(qn("w:type"), "dxa")
        tcMar.append(node)
    tcPr.append(tcMar)


def add_heading_1(doc: Document, text: str) -> None:
    p = doc.add_paragraph()
    p.paragraph_format.space_before = Pt(16)
    p.paragraph_format.space_after = Pt(6)
    p.paragraph_format.keep_with_next = True
    run = p.add_run(text)
    run.font.name = "Calibri"
    run.font.size = Pt(16)
    run.font.bold = True
    run.font.color.rgb = NAVY
    # Bottom border under H1
    pPr = p._p.get_or_add_pPr()
    pBdr = parse_xml(f'<w:pBdr {nsdecls("w")}><w:bottom w:val="single" w:sz="8" w:space="4" w:color="1B365D"/></w:pBdr>')
    pPr.append(pBdr)


def add_heading_2(doc: Document, text: str) -> None:
    p = doc.add_paragraph()
    p.paragraph_format.space_before = Pt(12)
    p.paragraph_format.space_after = Pt(4)
    p.paragraph_format.keep_with_next = True
    run = p.add_run(text)
    run.font.name = "Calibri"
    run.font.size = Pt(13)
    run.font.bold = True
    run.font.color.rgb = TEAL


def add_body(doc: Document, text: str, bold_prefix: str | None = None) -> None:
    p = doc.add_paragraph()
    p.paragraph_format.space_after = Pt(6)
    p.paragraph_format.line_spacing = 1.15
    if bold_prefix:
        r_pre = p.add_run(bold_prefix)
        r_pre.font.name = "Calibri"
        r_pre.font.size = Pt(10.5)
        r_pre.font.bold = True
        r_pre.font.color.rgb = DARK_TEXT
    r = p.add_run(text)
    r.font.name = "Calibri"
    r.font.size = Pt(10.5)
    r.font.color.rgb = DARK_TEXT


def add_bullet(doc: Document, bold_prefix: str, text: str) -> None:
    p = doc.add_paragraph(style="List Bullet")
    p.paragraph_format.space_after = Pt(3)
    p.paragraph_format.line_spacing = 1.15
    r_pre = p.add_run(bold_prefix)
    r_pre.font.name = "Calibri"
    r_pre.font.size = Pt(10.5)
    r_pre.font.bold = True
    r_pre.font.color.rgb = DARK_TEXT
    r = p.add_run(text)
    r.font.name = "Calibri"
    r.font.size = Pt(10.5)
    r.font.color.rgb = DARK_TEXT


def add_callout(doc: Document, title: str, body: str) -> None:
    tbl = doc.add_table(rows=1, cols=1)
    tbl.alignment = WD_TABLE_ALIGNMENT.CENTER
    cell = tbl.cell(0, 0)
    set_cell_background(cell, "EDF2F7")
    set_cell_margins(cell, top=120, bottom=120, left=180, right=160)
    tcPr = cell._tc.get_or_add_tcPr()
    borders = parse_xml(
        f'<w:tcBorders {nsdecls("w")}>'
        '<w:left w:val="single" w:sz="24" w:space="0" w:color="1B7A6E"/>'
        '<w:top w:val="none"/><w:right w:val="none"/><w:bottom w:val="none"/>'
        "</w:tcBorders>"
    )
    tcPr.append(borders)
    p = cell.paragraphs[0]
    p.paragraph_format.space_after = Pt(2)
    rt = p.add_run(title + "\n")
    rt.font.name = "Calibri"
    rt.font.size = Pt(10.5)
    rt.font.bold = True
    rt.font.color.rgb = NAVY
    rb = p.add_run(body)
    rb.font.name = "Calibri"
    rb.font.size = Pt(10)
    rb.font.color.rgb = DARK_TEXT
    doc.add_paragraph().paragraph_format.space_after = Pt(4)


def add_code_block(doc: Document, caption: str, code: str) -> None:
    p_cap = doc.add_paragraph()
    p_cap.paragraph_format.space_before = Pt(6)
    p_cap.paragraph_format.space_after = Pt(2)
    p_cap.paragraph_format.keep_with_next = True
    rc = p_cap.add_run(caption)
    rc.font.name = "Calibri"
    rc.font.size = Pt(9.5)
    rc.font.bold = True
    rc.font.color.rgb = SLATE

    tbl = doc.add_table(rows=1, cols=1)
    tbl.alignment = WD_TABLE_ALIGNMENT.CENTER
    cell = tbl.cell(0, 0)
    set_cell_background(cell, "F7FAFC")
    set_cell_margins(cell, top=100, bottom=100, left=140, right=140)
    tcPr = cell._tc.get_or_add_tcPr()
    borders = parse_xml(
        f'<w:tcBorders {nsdecls("w")}>'
        '<w:top w:val="single" w:sz="4" w:space="0" w:color="CBD5E0"/>'
        '<w:bottom w:val="single" w:sz="4" w:space="0" w:color="CBD5E0"/>'
        '<w:left w:val="single" w:sz="12" w:space="0" w:color="1B365D"/>'
        '<w:right w:val="single" w:sz="4" w:space="0" w:color="CBD5E0"/>'
        "</w:tcBorders>"
    )
    tcPr.append(borders)
    p = cell.paragraphs[0]
    p.paragraph_format.space_after = Pt(0)
    p.paragraph_format.line_spacing = 1.05
    r = p.add_run(code.strip())
    r.font.name = "Consolas"
    r.font.size = Pt(8.5)
    r.font.color.rgb = RGBColor(0x1A, 0x20, 0x2C)
    doc.add_paragraph().paragraph_format.space_after = Pt(4)


def add_styled_table(doc: Document, headers: list[str], rows: list[list[str]]) -> None:
    tbl = doc.add_table(rows=len(rows) + 1, cols=len(headers))
    tbl.alignment = WD_TABLE_ALIGNMENT.CENTER

    # Header row
    hdr_cells = tbl.rows[0].cells
    for i, h in enumerate(headers):
        set_cell_background(hdr_cells[i], "1B365D")
        set_cell_margins(hdr_cells[i], top=80, bottom=80, left=100, right=100)
        p = hdr_cells[i].paragraphs[0]
        p.paragraph_format.space_after = Pt(0)
        r = p.add_run(h)
        r.font.name = "Calibri"
        r.font.size = Pt(9.5)
        r.font.bold = True
        r.font.color.rgb = RGBColor(0xFF, 0xFF, 0xFF)

    # Data rows
    for idx, row_data in enumerate(rows):
        row_cells = tbl.rows[idx + 1].cells
        bg = "FFFFFF" if idx % 2 == 0 else "F7FAFC"
        for i, val in enumerate(row_data):
            set_cell_background(row_cells[i], bg)
            set_cell_margins(row_cells[i], top=65, bottom=65, left=100, right=100)
            p = row_cells[i].paragraphs[0]
            p.paragraph_format.space_after = Pt(0)
            r = p.add_run(val)
            r.font.name = "Calibri"
            r.font.size = Pt(9.5)
            r.font.color.rgb = DARK_TEXT
            tcPr = row_cells[i]._tc.get_or_add_tcPr()
            tcPr.append(
                parse_xml(
                    f'<w:tcBorders {nsdecls("w")}>'
                    '<w:bottom w:val="single" w:sz="4" w:space="0" w:color="E2E8F0"/>'
                    "</w:tcBorders>"
                )
            )
    doc.add_paragraph().paragraph_format.space_after = Pt(4)


def add_figure(doc: Document, img_path: str, caption: str, width_in: float = 6.2) -> None:
    p_img = doc.add_paragraph()
    p_img.alignment = WD_ALIGN_PARAGRAPH.CENTER
    p_img.paragraph_format.space_before = Pt(6)
    p_img.paragraph_format.space_after = Pt(2)
    p_img.paragraph_format.keep_with_next = True
    p_img.add_run().add_picture(img_path, width=Inches(width_in))

    p_cap = doc.add_paragraph()
    p_cap.alignment = WD_ALIGN_PARAGRAPH.CENTER
    p_cap.paragraph_format.space_after = Pt(8)
    r = p_cap.add_run(caption)
    r.font.name = "Calibri"
    r.font.size = Pt(9)
    r.font.italic = True
    r.font.color.rgb = SLATE


def build_report() -> None:
    doc = Document()

    # Configure page margins
    for section in doc.sections:
        section.top_margin = Inches(0.85)
        section.bottom_margin = Inches(0.85)
        section.left_margin = Inches(0.9)
        section.right_margin = Inches(0.9)

    # ---- COVER / TITLE BLOCK ----
    p_kicker = doc.add_paragraph()
    p_kicker.paragraph_format.space_before = Pt(24)
    p_kicker.paragraph_format.space_after = Pt(4)
    rk = p_kicker.add_run("LOGISTICS DATA ENGINEERING & ANALYTICS INTERNSHIP — WEEK 1 DELIVERABLE")
    rk.font.name = "Calibri"
    rk.font.size = Pt(10)
    rk.font.bold = True
    rk.font.color.rgb = TEAL

    p_title = doc.add_paragraph()
    p_title.paragraph_format.space_after = Pt(8)
    rt = p_title.add_run("Data Collection and Cleaning Strategies in Logistics")
    rt.font.name = "Calibri"
    rt.font.size = Pt(24)
    rt.font.bold = True
    rt.font.color.rgb = NAVY

    p_sub = doc.add_paragraph()
    p_sub.paragraph_format.space_after = Pt(18)
    rs = p_sub.add_run(
        "A Production-Grade Python Workflow for Programmatic Ingestion, Schema Validation, "
        "Domain-Aware Imputation, and Quality Auditing on U.S. Border Freight & Crossing Data"
    )
    rs.font.name = "Calibri"
    rs.font.size = Pt(12)
    rs.font.color.rgb = SLATE

    add_styled_table(
        doc,
        ["Attribute", "Details"],
        [
            ["Primary Dataset", "U.S. DOT Bureau of Transportation Statistics (BTS) — Border Crossing Entry Data"],
            ["Ingestion Endpoint", "https://data.bts.gov/resource/keg4-3bc2.csv (Socrata Open Data API)"],
            ["Sample Scope", "5,000 crossing records across 110 ports and 14 U.S. border states (Jan–Oct 2026)"],
            ["Codebase Modules", "ingest_preview.py, cleaning_pipeline.py, test_cleaning_pipeline.py, generate_charts.py"],
            ["Key Outcomes", "100% null resolution (0 remaining nulls), 1,167 port codes zero-padded, 627 outliers flagged"],
        ],
    )

    add_callout(
        doc,
        "Executive Summary",
        "Logistics and supply chain analytics depend on accurate, harmonized, and complete operational records. "
        "In this Week 1 project, we designed and implemented an end-to-end Python data collection and cleaning pipeline "
        "grounded in the U.S. Department of Transportation's Border Crossing Entry dataset (5,000 records). "
        "Automated profiling uncovered four real-world data integrity defects: leading-zero truncation on 1,167 CBP port codes "
        "(23.3% of records), 18 records missing state and geospatial coordinates for Chief Mountain, MT (port 3315), "
        "a missing crossing volume at Eagle Pass, TX, and unparsed ISO timestamp strings paired with redundant WKT geometry. "
        "Our modular LogisticsDataCleaner pipeline resolves every defect deterministically while preserving data lineage "
        "through explicit boolean flags (is_value_imputed, is_outlier) and automated unit tests.",
    )

    # ---- SECTION 1 ----
    add_heading_1(doc, "1. Introduction & Objectives")
    add_body(
        doc,
        "Modern logistics networks—spanning cross-border trucking, intermodal rail, maritime ports, and last-mile "
        "distribution—generate high-volume telemetry from heterogeneous systems such as Electronic Data Interchange (EDI) "
        "gateways, customs manifests, Warehouse Management Systems (WMS), and GPS telematics. When raw operational data "
        "is fed directly into forecasting, route optimization, or customs-delay models without rigorous cleaning, subtle "
        "defects compound into costly operational errors.",
    )
    add_body(
        doc,
        "For example, an unpadded port identifier ('715' instead of '0715') breaks relational joins against Customs and "
        "Border Protection (CBP) District tables; unflagged missing counts distort seasonal freight baselines; and naive "
        "statistical outlier removal can accidentally erase legitimate high-throughput hubs such as Laredo, Texas or "
        "Detroit, Michigan. The objective of this task is to establish a repeatable, auditable Python workflow that "
        "ingests public logistics data, profiles its integrity, and transforms it into an analysis-ready dataset.",
    )

    # ---- SECTION 2 ----
    add_heading_1(doc, "2. Public Dataset Selection & Rationale")
    add_body(
        doc,
        "Selecting an appropriate public dataset requires balancing domain authenticity, programmatic accessibility, "
        "schema richness, and the presence of realistic data quality imperfections. We evaluated three widely recognized "
        "public logistics datasets before selecting the U.S. DOT BTS Border Crossing Entry dataset as our primary "
        "implementation target, while referencing the other two for comparative supply-chain context.",
    )
    add_styled_table(
        doc,
        ["Dataset", "Publisher / Source", "Granularity & Focus", "Role in This Study"],
        [
            [
                "Border Crossing Entry Data",
                "U.S. DOT Bureau of Transportation Statistics (data.bts.gov / Data.gov)",
                "Monthly port-level inbound crossings across U.S.–Canada & U.S.–Mexico borders (Trucks, Trains, Buses, Vehicles) with CBP port codes and coordinates.",
                "Primary Dataset: Live API ingestion, profiling, cleaning, and visualization.",
            ],
            [
                "DataCo Smart Supply Chain Dataset",
                "DataCo Global (Kaggle / Mendeley Data)",
                "~180k order-level records covering shipping modes, scheduled vs. actual delivery days, late-delivery risk, and regional markets.",
                "Reference Benchmark: Illustrates order-to-delivery lead-time and PII/skew challenges.",
            ],
            [
                "SCMS Delivery History Dataset",
                "USAID Supply Chain Management System",
                "~10k global health commodity shipments with freight costs, weight (kg), Incoterms, and vendor/fulfillment modes.",
                "Reference Benchmark: Illustrates mixed units, currency/string numeric parsing, and missing weights.",
            ],
        ],
    )
    add_body(
        doc,
        "Why BTS Border Crossing Entry Data Was Selected: ",
        bold_prefix="Selection Rationale — ",
    )
    add_bullet(
        doc,
        "Official Government Provenance & Live API Access: ",
        "Unlike static Kaggle CSVs that require manual login or third-party mirrors, BTS exposes a live Socrata Open Data API (keg4-3bc2.csv), enabling a true programmatic ingestion pipeline.",
    )
    add_bullet(
        doc,
        "Rich Multi-Modal & Geospatial Structure: ",
        "The dataset combines temporal (date), categorical (border, measure, port_name, state), identifier (port_code), quantitative (value), and geospatial (latitude, longitude, point) attributes.",
    )
    add_bullet(
        doc,
        "Authentic Real-World Defects: ",
        "Even as an official federal dataset, the raw feed exhibits leading-zero truncation on port codes, missing state/coordinate metadata for specific ports, missing counts, and extreme right-skew across border mega-ports.",
    )

    # ---- SECTION 3 ----
    add_heading_1(doc, "3. Data Collection Strategy & Challenges")
    add_body(
        doc,
        "Our data collection strategy follows a two-tier ingestion pattern implemented in ingest_preview.py: "
        "(1) programmatic retrieval from the BTS Socrata REST/CSV endpoint with configurable row limits, and "
        "(2) local CSV caching with mandatory schema validation before any downstream processing.",
    )
    add_heading_2(doc, "Key Collection Challenges in Logistics")
    add_bullet(
        doc,
        "API Pagination & Rate Limits: ",
        "Open data portals cap single-request payloads (e.g., Socrata's $limit parameter). Production pipelines must paginate via $offset or incremental date filters ($where=date > '...') to avoid silent truncation.",
    )
    add_bullet(
        doc,
        "Schema Drift & Silent Type Coercion: ",
        "When CSVs are parsed without explicit dtype dictionaries, pandas infers integer types for numeric codes (stripping leading zeros from '0715') and promotes integer counts to float64 whenever a single NaN appears.",
    )
    add_bullet(
        doc,
        "Upstream Reporting Lags: ",
        "Border ports occasionally report provisional or delayed counts, resulting in null values for specific port-month-measure combinations (as observed at Eagle Pass, Texas).",
    )
    add_bullet(
        doc,
        "Reproducibility vs. Freshness: ",
        "Fetching live APIs on every run can yield non-deterministic results if upstream records are revised. Our script supports --fetch for fresh pulls while defaulting to a pinned local snapshot (bts_border_crossing_raw.csv) for reproducible auditing.",
    )

    add_code_block(
        doc,
        "Annotated Code Snippet 1: Programmatic Ingestion & Schema Validation (ingest_preview.py)",
        """
BTS_API_URL = "https://data.bts.gov/resource/keg4-3bc2.csv?%24limit=5000"
EXPECTED_COLUMNS = {
    "port_name", "state", "port_code", "border", "date",
    "measure", "value", "latitude", "longitude", "point",
}

def fetch_bts_dataset(url: str = BTS_API_URL, output_path: Path | str = "bts_border_crossing_raw.csv") -> Path:
    \"\"\"Download the BTS Border Crossing Entry dataset from the public Socrata API.\"\"\"
    output_path = Path(output_path)
    urllib.request.urlretrieve(url, output_path)
    return output_path

def load_dataset(filepath: Path | str) -> pd.DataFrame:
    \"\"\"Load a CSV dataset into a DataFrame and validate expected columns.\"\"\"
    filepath = Path(filepath)
    if not filepath.exists():
        raise FileNotFoundError(f"Dataset not found at {filepath}")
    df = pd.read_csv(filepath)
    missing_cols = EXPECTED_COLUMNS - set(df.columns)
    if missing_cols:
        raise ValueError(f"Dataset is missing expected columns: {sorted(missing_cols)}")
    return df
""",
    )

    # ---- SECTION 4 ----
    add_heading_1(doc, "4. Exploratory Data Profiling & Quality Issues Identified")
    add_body(
        doc,
        "Running ingest_preview.py on the 5,000-row BTS snapshot (covering January 1, 2026 to October 1, 2026 across "
        "110 ports and 14 states) produced a structured JSON quality profile (raw_profile.json). Table 2 summarizes "
        "every data quality issue detected in the raw feed and the corresponding remediation strategy.",
    )
    add_styled_table(
        doc,
        ["Quality Issue", "Observed Scope (Raw)", "Operational Risk", "Cleaning Strategy Applied"],
        [
            [
                "Truncated Port Codes",
                "1,167 rows (23.34%) have <4-digit port_code (e.g., 715 instead of 0715).",
                "Breaks joins with 4-digit CBP Customs District master tables.",
                "Cast to string, strip decimal artifacts, and zero-pad via .str.zfill(4).",
            ],
            [
                "Missing State & Geospatial Coords",
                "18 rows (0.36%) for 'Chief Mountain Mt Poe' (port_code 3315) lack state, lat, lon, point.",
                "Excludes port from state-level aggregations and GIS mapping.",
                "Domain lookup maps port 3315 to Montana (48.999444, -113.660556) + group ffill/bfill fallback.",
            ],
            [
                "Missing Crossing Volume",
                "1 row (0.02%) at Eagle Pass, TX has NaN in value; forces entire column to float64.",
                "Causes NaN propagation in sum/mean KPIs and breaks integer constraints.",
                "Impute via (port_code, measure) median, cast to Int64, and record is_value_imputed=True.",
            ],
            [
                "Unparsed Timestamps & Redundant WKT",
                "date stored as ISO string; point duplicates lat/lon as WKT text.",
                "Prevents time-series resampling; wastes memory and risks coordinate drift.",
                "Parse date to datetime64[ns], extract year/month/quarter, drop point.",
            ],
            [
                "Mixed Freight & Passenger Measures",
                "8 measures mix freight (Trucks: 967, Trains: 292) with passenger traffic (3,741 rows).",
                "Distorts freight capacity models if pedestrian/personal car counts are included.",
                "Enrich with transport_category ('Freight' vs. 'Passenger').",
            ],
            [
                "Extreme Right-Skew / Mega-Port Outliers",
                "627 records exceed Q3 + 1.5*IQR within (border, measure) groups.",
                "Blind deletion would erase major hubs (Laredo, Detroit, Otay Mesa).",
                "Flag via is_outlier=True rather than deleting, enabling dual-mode analysis.",
            ],
        ],
    )

    # ---- SECTION 5 ----
    add_heading_1(doc, "5. Data Cleaning Methodology & Annotated Implementation")
    add_body(
        doc,
        "The cleaning logic is encapsulated in the LogisticsDataCleaner class (cleaning_pipeline.py), designed around "
        "four sequential, idempotent stages. Every stage updates an internal audit dictionary persisted to cleaning_audit.json.",
    )

    add_heading_2(doc, "Stage 1: Format Normalization & Temporal Parsing")
    add_body(
        doc,
        "String columns (port_name, state, border, measure) are trimmed and collapsed to single spaces. "
        "CBP port codes are standardized to 4-character zero-padded strings. ISO timestamps are parsed into "
        "datetime64[ns], calendar features (year, month, quarter) are extracted for seasonal grouping, and the "
        "redundant WKT point column is removed.",
    )

    add_heading_2(doc, "Stage 2: Exact & Composite-Key Deduplication")
    add_body(
        doc,
        "In logistics feeds, duplicate records arise from retry loops or overlapping batch exports. We first drop "
        "exact row duplicates, then sort by (port_code, date, measure, value) with na_position='last' and "
        "deduplicate on the natural business key (port_code, date, measure). This deterministic ordering guarantees "
        "that if a duplicate exists where one record has a null value and the other has a valid count, the valid "
        "record is always retained.",
    )

    add_heading_2(doc, "Stage 3: Domain-Aware Missing Value Imputation")
    add_body(
        doc,
        "Rather than dropping the 18 Chief Mountain records (which would undercount Montana border traffic) or "
        "imputing a global mean, we apply a two-level domain strategy: (a) authoritative CBP port-code lookup "
        "for port 3315 (Montana), followed by within-port forward/backward fill, and (b) hierarchical median "
        "imputation for missing crossing counts—first at the (port_code, measure) level, then falling back to "
        "(border, measure). Crucially, is_value_imputed preserves full data lineage.",
    )

    add_heading_2(doc, "Stage 4: Concrete Before/After Record Evidence")
    add_body(
        doc,
        "Table 3 illustrates exact record-level transformations observed in bts_border_crossing_raw.csv versus "
        "bts_border_crossing_cleaned.csv, demonstrating how each cleaning rule operates on real observations:",
    )
    add_styled_table(
        doc,
        ["Port & Key", "Raw Record State", "Cleaned Record State", "Lineage / Rule Applied"],
        [
            [
                "Trout River, NY\n(2026-10-01 | Trains)",
                "port_code = 715 (int64); date = '2026-10-01T00:00:00.000'; point = 'POINT (-74.308172 44.992058)'",
                "port_code = '0715' (str); date = 2026-10-01; year=2026, month=10, quarter=4; transport_category = 'Freight'",
                "Zero-padded 4-digit CBP code; ISO timestamp parsed; redundant WKT dropped.",
            ],
            [
                "Chief Mountain Mt Poe\n(3315 | 2026-09-01 | Personal Vehicles)",
                "state = NaN; latitude = NaN; longitude = NaN; value = 4535.0",
                "state = 'Montana'; latitude = 48.999444; longitude = -113.660556; value = 4535 (Int64)",
                "CBP lookup enriched 18 Montana records; transport_category = 'Passenger'.",
            ],
            [
                "Eagle Pass, TX\n(2303 | 2026-05-01 | Train Passengers)",
                "value = NaN (forced entire column to float64)",
                "value = 45 (Int64); is_value_imputed = True",
                "Imputed using median of Eagle Pass Train Passengers; flagged for auditability.",
            ],
        ],
    )

    add_heading_2(doc, "Stage 5: Outlier Handling Strategy & Quantitative IQR Fences")
    add_body(
        doc,
        "In logistics networks, extreme values are frequently legitimate high-throughput hubs rather than sensor "
        "errors. To separate true mega-ports from routine regional crossings without losing data, we compute "
        "group-specific Tukey IQR upper fences (Q3 + 1.5 x IQR) stratified by (border, measure) and record a "
        "boolean is_outlier flag instead of deleting rows:",
    )
    add_styled_table(
        doc,
        ["Corridor (Trucks)", "Q1", "Q3", "IQR Upper Fence", "Flagged Rows", "Top Flagged Example"],
        [
            [
                "US-Canada Border",
                "84.25",
                "2,153.75",
                "5,258.0",
                "133",
                "Detroit, MI — peaked at 131,014 trucks/month (24.9x fence)",
            ],
            [
                "US-Mexico Border",
                "2,473.0",
                "31,946.0",
                "76,155.5",
                "18",
                "Laredo, TX — peaked at 268,861 trucks/month (3.5x fence)",
            ],
        ],
    )
    add_body(
        doc,
        "Why Flagging Beats Deletion: Deleting those 151 truck records (133 US-Canada + 18 US-Mexico) would remove "
        "Detroit, Laredo, Otay Mesa, and Buffalo Niagara Falls from the dataset—erasing over 55% of all U.S. border "
        "truck volume. Retaining them with is_outlier = True allows downstream analysts to compute both total "
        "network throughput and robust non-mega-port baselines.",
    )

    add_code_block(
        doc,
        "Annotated Code Snippet 2: Domain-Aware Imputation & Outlier Flagging (cleaning_pipeline.py)",
        """
# 1. Port-code reference enrichment for missing state and geospatial coordinates
for code, meta in PORT_METADATA_LOOKUP.items():
    code_mask = df["port_code"] == code
    state_missing = code_mask & df["state"].isna()
    if state_missing.any():
        df.loc[state_missing, "state"] = meta["state"]
        states_imputed += int(state_missing.sum())

# 2. Group-wise median imputation for missing crossing counts, with lineage flag
missing_val_mask = df["value"].isna()
df["is_value_imputed"] = missing_val_mask
if missing_val_mask.any():
    port_measure_medians = df.groupby(["port_code", "measure"])["value"].transform("median")
    df["value"] = df["value"].fillna(port_measure_medians)
    border_measure_medians = df.groupby(["border", "measure"])["value"].transform("median")
    df["value"] = df["value"].fillna(border_measure_medians)
df["value"] = df["value"].round().astype("Int64")

# 3. IQR-based outlier flagging per (border, measure) — preserves legitimate mega-ports
def _iqr_outlier_flags(series: pd.Series) -> pd.Series:
    q1, q3 = series.quantile(0.25), series.quantile(0.75)
    return series > (q3 + 1.5 * (q3 - q1))

df["is_outlier"] = (
    df.groupby(["border", "measure"])["value"]
    .transform(_iqr_outlier_flags)
    .fillna(False)
    .astype(bool)
)
""",
    )

    # ---- SECTION 6 ----
    add_heading_1(doc, "6. Outcomes, Validation & Visual Analysis")
    add_body(
        doc,
        "The pipeline was validated in two ways: (1) an automated unit test suite (test_cleaning_pipeline.py) "
        "verifying synthetic edge cases including exact duplicates, composite-key conflicts, whitespace trimming, "
        "and imputation lineage—all passing; and (2) end-to-end execution on the 5,000-row BTS dataset, producing "
        "bts_border_crossing_cleaned.csv and cleaning_audit.json.",
    )

    add_styled_table(
        doc,
        ["Audit Metric", "Raw Dataset", "Cleaned Dataset", "Impact / Notes"],
        [
            ["Total Rows", "5,000", "5,000", "0 invalid/duplicate rows in this snapshot; 100% retained."],
            ["Total Columns", "10", "15", "Dropped 'point'; added year, month, quarter, transport_category, is_value_imputed, is_outlier."],
            ["Remaining Nulls", "73 total cells", "0", "18 states, 18 lat/lon pairs, and 1 value imputed."],
            ["Truncated Port Codes", "1,167 (<4 digits)", "0", "100% standardized to 4-character CBP format."],
            ["Freight vs. Passenger Split", "Unclassified", "1,259 Freight / 3,741 Passenger", "Enables isolated freight corridor analytics."],
            ["Outliers Flagged", "Unflagged", "627 flagged", "Preserved mega-ports while enabling robust modeling."],
        ],
    )

    add_figure(
        doc,
        str(BASE_DIR / "charts/missing_values_comparison.png"),
        "Figure 1: Missing value counts before and after running LogisticsDataCleaner. All 55 missing cells across retained columns were resolved.",
    )

    add_figure(
        doc,
        str(BASE_DIR / "charts/top_freight_ports.png"),
        "Figure 2: Top 8 U.S. border ports by total freight crossings (Trucks & Trains, Jan–Oct 2026). Laredo, TX leads with 2.54M crossings.",
    )

    add_figure(
        doc,
        str(BASE_DIR / "charts/truck_outliers_by_border.png"),
        "Figure 3: Log-scale distribution of monthly truck crossings by border. High-volume hubs appear as upper-tail IQR points, confirming why flagging outperforms deletion.",
    )

    # ---- SECTION 7 ----
    add_heading_1(doc, "7. Key Reflections & Production Recommendations")
    add_bullet(
        doc,
        "Never Silently Drop Domain Outliers: ",
        "In logistics, volume follows a power-law distribution: the top 5 ports (Laredo, Detroit, Otay Mesa, Buffalo Niagara Falls, and Port Huron) handle a massive share of North American freight. Flagging outliers with is_outlier preserves analytical flexibility.",
    )
    add_bullet(
        doc,
        "Preserve Data Lineage at the Row Level: ",
        "Adding boolean flags like is_value_imputed ensures downstream analysts can distinguish measured ground truth from imputed estimates.",
    )
    add_bullet(
        doc,
        "Enforce Schema Contracts at Ingestion: ",
        "Treating identifier codes (port_code, ZIP codes, SKU IDs) as strings at read time prevents silent leading-zero corruption.",
    )
    add_bullet(
        doc,
        "Next Steps for Week 2+: ",
        "Extend the pipeline with incremental API pagination ($offset), automated Great Expectations / Pandera schema contracts, and time-series seasonal decomposition on the cleaned Freight subset.",
    )

    doc.save(OUTPUT_DOC)
    print(f"Saved report to {OUTPUT_DOC.resolve()}")


if __name__ == "__main__":
    build_report()
