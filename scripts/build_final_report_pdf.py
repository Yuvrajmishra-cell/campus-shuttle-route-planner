"""Build final_report.pdf from final_report.md and its referenced figures."""

from __future__ import annotations

import html
import re
from pathlib import Path

from reportlab.lib import colors
from reportlab.lib.enums import TA_CENTER, TA_LEFT
from reportlab.lib.pagesizes import letter
from reportlab.lib.styles import ParagraphStyle, getSampleStyleSheet
from reportlab.lib.units import inch
from reportlab.platypus import (
    Image,
    PageBreak,
    Paragraph,
    Preformatted,
    SimpleDocTemplate,
    Spacer,
    Table,
    TableStyle,
)
from reportlab.lib.utils import ImageReader


PROJECT_ROOT = Path(__file__).resolve().parents[1]
MARKDOWN_PATH = PROJECT_ROOT / "documentation" / "final_report.md"
PDF_PATH = PROJECT_ROOT / "documentation" / "final_report.pdf"
PAGE_WIDTH, PAGE_HEIGHT = letter
LEFT_MARGIN = 0.62 * inch
RIGHT_MARGIN = 0.62 * inch
TOP_MARGIN = 0.62 * inch
BOTTOM_MARGIN = 0.62 * inch
CONTENT_WIDTH = PAGE_WIDTH - LEFT_MARGIN - RIGHT_MARGIN
CONTENT_HEIGHT = PAGE_HEIGHT - TOP_MARGIN - BOTTOM_MARGIN


def build_styles() -> dict[str, ParagraphStyle]:
    """Create a compact but readable academic report style set."""
    base = getSampleStyleSheet()
    return {
        "cover_case": ParagraphStyle(
            "CoverCase", parent=base["Title"], fontName="Helvetica-Bold",
            fontSize=19, leading=24, alignment=TA_CENTER, textColor=colors.HexColor("#17324D"),
            spaceBefore=8, spaceAfter=12,
        ),
        "cover_project": ParagraphStyle(
            "CoverProject", parent=base["Title"], fontName="Helvetica-Bold",
            fontSize=22, leading=28, alignment=TA_CENTER, textColor=colors.HexColor("#17324D"),
            spaceAfter=10,
        ),
        "cover_report": ParagraphStyle(
            "CoverReport", parent=base["Title"], fontName="Helvetica-Bold",
            fontSize=19, leading=24, alignment=TA_CENTER, textColor=colors.black,
            spaceBefore=4, spaceAfter=4,
        ),
        "cover_topic": ParagraphStyle(
            "CoverTopic", parent=base["Heading2"], fontName="Helvetica",
            fontSize=15, leading=20, alignment=TA_CENTER, textColor=colors.HexColor("#3E6385"),
            spaceAfter=12,
        ),
        "cover_school": ParagraphStyle(
            "CoverSchool", parent=base["Heading2"], fontName="Helvetica-Bold",
            fontSize=15, leading=19, alignment=TA_CENTER, textColor=colors.black,
            spaceBefore=15, spaceAfter=22,
        ),
        "cover_subtitle": ParagraphStyle(
            "CoverSubtitle", parent=base["Normal"], fontName="Helvetica-Oblique",
            fontSize=11, leading=15, alignment=TA_CENTER, textColor=colors.HexColor("#526577"),
            spaceAfter=20,
        ),
        "cover_body": ParagraphStyle(
            "CoverBody", parent=base["BodyText"], fontName="Helvetica",
            fontSize=12, leading=17, alignment=TA_CENTER,
            textColor=colors.HexColor("#303B46"), spaceAfter=6,
        ),
        "index": ParagraphStyle(
            "Index", parent=base["Heading1"], fontName="Helvetica",
            fontSize=14, leading=18, textColor=colors.HexColor("#666666"),
            spaceBefore=2, spaceAfter=12,
        ),
        "numbered": ParagraphStyle(
            "Numbered", parent=base["BodyText"], fontName="Helvetica",
            fontSize=9.2, leading=13, leftIndent=23, firstLineIndent=-19,
            textColor=colors.HexColor("#222B35"), spaceAfter=4,
        ),
        "section": ParagraphStyle(
            "Section", parent=base["Heading1"], fontName="Helvetica-Bold",
            fontSize=13, leading=16, textColor=colors.HexColor("#17324D"),
            spaceBefore=9, spaceAfter=5, keepWithNext=True,
        ),
        "subsection": ParagraphStyle(
            "Subsection", parent=base["Heading2"], fontName="Helvetica-Bold",
            fontSize=10.2, leading=12.5, textColor=colors.HexColor("#245A8D"),
            spaceBefore=6, spaceAfter=3, keepWithNext=True,
        ),
        "body": ParagraphStyle(
            "Body", parent=base["BodyText"], fontName="Helvetica",
            fontSize=8.6, leading=11.2, textColor=colors.HexColor("#222B35"),
            alignment=TA_LEFT, spaceAfter=4,
        ),
        "bullet": ParagraphStyle(
            "Bullet", parent=base["BodyText"], fontName="Helvetica",
            fontSize=8.5, leading=10.8, leftIndent=13, firstLineIndent=-8,
            textColor=colors.HexColor("#222B35"), spaceAfter=2,
        ),
        "table_header": ParagraphStyle(
            "TableHeader", parent=base["BodyText"], fontName="Helvetica-Bold",
            fontSize=7.3, leading=8.8, textColor=colors.white,
        ),
        "table_cell": ParagraphStyle(
            "TableCell", parent=base["BodyText"], fontName="Helvetica",
            fontSize=7.2, leading=8.8, textColor=colors.HexColor("#222B35"),
        ),
        "caption": ParagraphStyle(
            "Caption", parent=base["BodyText"], fontName="Helvetica",
            fontSize=7.8, leading=10.2, textColor=colors.HexColor("#4A5568"),
            alignment=TA_CENTER, spaceBefore=2, spaceAfter=7,
        ),
        "code": ParagraphStyle(
            "Code", fontName="Courier", fontSize=7.0, leading=8.7,
            leftIndent=5, rightIndent=5, borderColor=colors.HexColor("#D5DEE8"),
            borderWidth=0.5, borderPadding=5, backColor=colors.HexColor("#F4F7FA"),
            spaceBefore=3, spaceAfter=6,
        ),
    }


def inline_markup(text: str) -> str:
    """Convert the small inline-Markdown subset used in this report."""
    escaped = html.escape(text, quote=False)
    escaped = re.sub(
        r"`([^`]+)`",
        lambda match: f'<font name="Courier">{match.group(1)}</font>',
        escaped,
    )
    escaped = re.sub(r"\*\*(.+?)\*\*", r"<b>\1</b>", escaped)
    escaped = re.sub(r"(?<!\*)\*([^*]+)\*(?!\*)", r"<i>\1</i>", escaped)
    escaped = re.sub(r"\[([^\]]+)\]\(([^)]+)\)", r"\1", escaped)
    escaped = escaped.replace("  \n", "<br/>")
    return escaped


def image_flowable(markdown_image: str, max_width: float, max_height: float) -> Image:
    """Resolve and proportionally size a Markdown image reference."""
    match = re.fullmatch(r"!\[([^]]*)\]\(([^)]+)\)", markdown_image.strip())
    if not match:
        raise ValueError(f"Invalid Markdown image reference: {markdown_image}")

    image_path = (MARKDOWN_PATH.parent / match.group(2)).resolve()
    if not image_path.is_file():
        raise FileNotFoundError(f"Report image was not found: {image_path}")

    image_width, image_height = ImageReader(str(image_path)).getSize()
    if image_path.name == "itm_skills_university_logo.png":
        max_width = min(max_width, 3.7 * inch)
        max_height = min(max_height, 1.25 * inch)
    elif image_path.name == "campus_network.png":
        max_height = min(max_height, 2.65 * inch)
    elif image_path.name == "benchmark_results_preview.png":
        max_height = min(max_height, 1.65 * inch)
    elif image_path.name == "runtime_comparison.png":
        max_height = min(max_height, 2.3 * inch)
    scale = min(max_width / image_width, max_height / image_height)
    return Image(
        str(image_path),
        width=image_width * scale,
        height=image_height * scale,
        hAlign="CENTER",
    )


def parse_table(lines: list[str], styles: dict[str, ParagraphStyle]) -> Table:
    """Convert a Markdown table into a styled ReportLab Table."""
    parsed_rows = [
        [cell.strip() for cell in row.strip().strip("|").split("|")]
        for row in lines
    ]
    if len(parsed_rows) > 1 and all(
        re.fullmatch(r":?-{3,}:?", cell.replace(" ", ""))
        for cell in parsed_rows[1]
    ):
        del parsed_rows[1]

    column_count = max(len(row) for row in parsed_rows)
    column_width = CONTENT_WIDTH / column_count
    font_size = 6.2 if column_count >= 7 else 7.2 if column_count >= 4 else 7.7
    cell_style = ParagraphStyle(
        f"TableCell{column_count}",
        parent=styles["table_cell"],
        fontSize=font_size,
        leading=font_size + 1.7,
    )
    header_style = ParagraphStyle(
        f"TableHeader{column_count}",
        parent=styles["table_header"],
        fontSize=font_size,
        leading=font_size + 1.7,
    )

    table_data: list[list[object]] = []
    for row_index, row in enumerate(parsed_rows):
        normalized_row = row + [""] * (column_count - len(row))
        converted: list[object] = []
        for cell in normalized_row:
            image_match = re.fullmatch(r"!\[([^]]*)\]\(([^)]+)\)", cell)
            if image_match:
                image_cell_path = (MARKDOWN_PATH.parent / image_match.group(2)).resolve()
                if not image_cell_path.is_file():
                    raise FileNotFoundError(f"Report image was not found: {image_cell_path}")
                image_width, image_height = ImageReader(str(image_cell_path)).getSize()
                max_image_height = (
                    1.85 * inch
                    if image_cell_path.name in {"sparse_comparison.png", "dense_comparison.png"}
                    else 4.0 * inch
                )
                scale = min((column_width - 10) / image_width, max_image_height / image_height)
                converted.append(
                    Image(
                        str(image_cell_path),
                        width=image_width * scale,
                        height=image_height * scale,
                        hAlign="CENTER",
                    )
                )
            else:
                style = header_style if row_index == 0 else cell_style
                converted.append(Paragraph(inline_markup(cell), style))
        table_data.append(converted)

    table = Table(
        table_data,
        colWidths=[column_width] * column_count,
        repeatRows=1,
        hAlign="LEFT",
    )
    table.setStyle(
        TableStyle(
            [
                ("BACKGROUND", (0, 0), (-1, 0), colors.HexColor("#245A8D")),
                ("TEXTCOLOR", (0, 0), (-1, 0), colors.white),
                ("GRID", (0, 0), (-1, -1), 0.35, colors.HexColor("#CBD5E0")),
                ("VALIGN", (0, 0), (-1, -1), "MIDDLE"),
                ("LEFTPADDING", (0, 0), (-1, -1), 4),
                ("RIGHTPADDING", (0, 0), (-1, -1), 4),
                ("TOPPADDING", (0, 0), (-1, -1), 3),
                ("BOTTOMPADDING", (0, 0), (-1, -1), 3),
                ("ROWBACKGROUNDS", (0, 1), (-1, -1),
                 [colors.white, colors.HexColor("#F4F7FA")]),
            ]
        )
    )
    return table


def markdown_to_story(markdown_text: str) -> list[object]:
    """Parse report headings, paragraphs, lists, code, tables, and images."""
    styles = build_styles()
    lines = markdown_text.splitlines()
    story: list[object] = []
    index = 0
    code_block = False
    code_lines: list[str] = []
    cover_mode = True

    while index < len(lines):
        line = lines[index]
        stripped = line.strip()

        if stripped.startswith("```"):
            if code_block:
                story.append(Preformatted("\n".join(code_lines), styles["code"], maxLineLength=100))
                code_lines = []
                code_block = False
            else:
                code_block = True
            index += 1
            continue
        if code_block:
            code_lines.append(line)
            index += 1
            continue

        if stripped == "<!-- PAGEBREAK -->":
            story.append(PageBreak())
            cover_mode = False
            index += 1
            continue
        if not stripped or stripped == "---":
            index += 1
            continue

        if stripped.startswith("|"):
            table_lines: list[str] = []
            while index < len(lines) and lines[index].strip().startswith("|"):
                table_lines.append(lines[index].strip())
                index += 1
            story.append(parse_table(table_lines, styles))
            story.append(Spacer(1, 5))
            continue

        if stripped.startswith("!["):
            story.append(image_flowable(stripped, CONTENT_WIDTH, 5.2 * inch))
            story.append(Spacer(1, 3))
            index += 1
            continue

        heading_match = re.match(r"^(#{1,3})\s+(.*)$", stripped)
        if heading_match:
            heading_level = len(heading_match.group(1))
            raw_heading = heading_match.group(2)
            heading_text = inline_markup(raw_heading)
            if cover_mode:
                if heading_level == 1:
                    style = styles["cover_project"]
                elif heading_level == 2:
                    style = styles["cover_report"] if raw_heading.casefold() == "case study report" else styles["cover_case"]
                elif raw_heading.casefold() == "school of future tech":
                    style = styles["cover_school"]
                else:
                    style = styles["cover_topic"]
            elif raw_heading.casefold() == "index":
                style = styles["index"]
            elif heading_level == 1:
                style = styles["cover_case"]
            elif heading_level == 2:
                style = styles["section"]
            else:
                style = styles["subsection"]
            story.append(Paragraph(heading_text, style))
            index += 1
            continue

        if stripped.startswith("- "):
            while index < len(lines) and lines[index].strip().startswith("- "):
                item_text = inline_markup(lines[index].strip()[2:])
                story.append(Paragraph(item_text, styles["bullet"], bulletText="-"))
                index += 1
            story.append(Spacer(1, 3))
            continue

        number_match = re.match(r"^(\d+)\.\s+(.*)$", stripped)
        if number_match:
            while index < len(lines):
                item_match = re.match(r"^(\d+)\.\s+(.*)$", lines[index].strip())
                if not item_match:
                    break
                story.append(
                    Paragraph(
                        inline_markup(item_match.group(2)),
                        styles["numbered"],
                        bulletText=f"{item_match.group(1)}.",
                    )
                )
                index += 1
            story.append(Spacer(1, 5))
            continue

        paragraph_lines = [stripped]
        index += 1
        while index < len(lines):
            next_line = lines[index].strip()
            if (
                not next_line
                or next_line == "---"
                or next_line == "<!-- PAGEBREAK -->"
                or next_line.startswith("#")
                or next_line.startswith("|")
                or next_line.startswith("![")
                or next_line.startswith("- ")
                or next_line == "```"
            ):
                break
            paragraph_lines.append(next_line)
            index += 1
        paragraph_text = " ".join(paragraph_lines)
        paragraph_text = paragraph_text.replace("  ", "  ")
        paragraph_style = styles["cover_body"] if cover_mode else styles["body"]
        story.append(Paragraph(inline_markup(paragraph_text), paragraph_style))

    if code_block:
        raise ValueError("The Markdown report contains an unclosed code block")
    return story


def draw_page(canvas, document) -> None:
    """Draw a discreet running footer and page number."""
    canvas.saveState()
    if document.page > 1:
        canvas.setStrokeColor(colors.HexColor("#D5DEE8"))
        canvas.setLineWidth(0.5)
        canvas.line(LEFT_MARGIN, PAGE_HEIGHT - 0.38 * inch,
                    PAGE_WIDTH - RIGHT_MARGIN, PAGE_HEIGHT - 0.38 * inch)
        canvas.setFont("Helvetica", 7.3)
        canvas.setFillColor(colors.HexColor("#637384"))
        canvas.drawString(LEFT_MARGIN, 0.34 * inch, "Campus Shuttle Route Planner | DSA Major Assignment")
        canvas.drawRightString(PAGE_WIDTH - RIGHT_MARGIN, 0.34 * inch, f"Page {document.page}")
    canvas.restoreState()


def build_pdf() -> Path:
    """Build the final PDF from the Markdown report and its real graph files."""
    if not MARKDOWN_PATH.is_file():
        raise FileNotFoundError(f"Markdown report not found: {MARKDOWN_PATH}")
    markdown_text = MARKDOWN_PATH.read_text(encoding="utf-8")
    story = markdown_to_story(markdown_text)
    document = SimpleDocTemplate(
        str(PDF_PATH),
        pagesize=letter,
        leftMargin=LEFT_MARGIN,
        rightMargin=RIGHT_MARGIN,
        topMargin=TOP_MARGIN,
        bottomMargin=BOTTOM_MARGIN,
        title="Case Study No. 30 - Campus Shuttle Route Planner",
        author="Yuvraj Amit Mishra",
        subject="Dijkstra's Algorithm - BTech CSE Major Assignment",
    )
    document.build(story, onFirstPage=draw_page, onLaterPages=draw_page)
    print(f"Created {PDF_PATH}")
    return PDF_PATH


if __name__ == "__main__":
    build_pdf()
