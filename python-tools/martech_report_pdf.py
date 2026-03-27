"""
Tool: martech_report_pdf
Purpose: Generate a branded PDF report from MarTech Stack Audit JSON results.
Inputs: json_path (str) — path to scan result JSON, output_path (str) — PDF output
Outputs: Branded A4 PDF report
Dependencies: reportlab
API Keys: None
"""

import sys
import os
import json
from reportlab.lib.pagesizes import A4
from reportlab.lib.units import mm
from reportlab.lib.colors import HexColor
from reportlab.platypus import (
    SimpleDocTemplate, Paragraph, Spacer, Table, TableStyle,
    PageBreak, HRFlowable
)
from reportlab.lib.styles import getSampleStyleSheet, ParagraphStyle
from reportlab.lib.enums import TA_LEFT, TA_CENTER

# Brand colours
NAVY = HexColor("#1a1a2e")
ORANGE = HexColor("#e67e22")
DARK_GRAY = HexColor("#2c2c2c")
MED_GRAY = HexColor("#666666")
LIGHT_GRAY = HexColor("#f5f5f5")
WHITE = HexColor("#ffffff")
RED = HexColor("#e74c3c")
GREEN = HexColor("#27ae60")
YELLOW = HexColor("#f39c12")
BLUE = HexColor("#3498db")


def get_styles():
    styles = getSampleStyleSheet()

    styles.add(ParagraphStyle(
        "CoverTitle", parent=styles["Title"],
        fontSize=28, textColor=NAVY, spaceAfter=6*mm,
        fontName="Helvetica-Bold"
    ))
    styles.add(ParagraphStyle(
        "CoverSubtitle", parent=styles["Normal"],
        fontSize=14, textColor=ORANGE, spaceAfter=3*mm,
        fontName="Helvetica"
    ))
    styles.add(ParagraphStyle(
        "CoverMeta", parent=styles["Normal"],
        fontSize=10, textColor=MED_GRAY, spaceAfter=2*mm,
        fontName="Helvetica"
    ))
    styles.add(ParagraphStyle(
        "SectionHead", parent=styles["Heading2"],
        fontSize=16, textColor=NAVY, spaceBefore=8*mm, spaceAfter=4*mm,
        fontName="Helvetica-Bold"
    ))
    styles.add(ParagraphStyle(
        "SubHead", parent=styles["Heading3"],
        fontSize=12, textColor=ORANGE, spaceBefore=4*mm, spaceAfter=2*mm,
        fontName="Helvetica-Bold"
    ))
    styles.add(ParagraphStyle(
        "BodyText2", parent=styles["Normal"],
        fontSize=10, textColor=DARK_GRAY, spaceAfter=2*mm,
        fontName="Helvetica", leading=14
    ))
    styles.add(ParagraphStyle(
        "Signal", parent=styles["Normal"],
        fontSize=9, textColor=MED_GRAY, spaceAfter=1.5*mm,
        fontName="Helvetica", leftIndent=10*mm
    ))
    styles.add(ParagraphStyle(
        "BigScore", parent=styles["Normal"],
        fontSize=48, textColor=ORANGE, alignment=TA_CENTER,
        fontName="Helvetica-Bold", spaceAfter=2*mm
    ))
    styles.add(ParagraphStyle(
        "ScoreLabel", parent=styles["Normal"],
        fontSize=12, textColor=MED_GRAY, alignment=TA_CENTER,
        fontName="Helvetica", spaceAfter=6*mm
    ))

    return styles


def add_footer(canvas, doc):
    canvas.saveState()
    canvas.setFont("Helvetica", 8)
    canvas.setFillColor(MED_GRAY)
    canvas.drawCentredString(
        A4[0] / 2, 15*mm,
        f"GTM Signal Studio | gtmsignalstudio.com | Page {doc.page}"
    )
    canvas.setStrokeColor(ORANGE)
    canvas.setLineWidth(2)
    canvas.line(15*mm, A4[1] - 12*mm, A4[0] - 15*mm, A4[1] - 12*mm)
    canvas.restoreState()


def score_colour(score, max_score):
    ratio = score / max_score if max_score > 0 else 0
    if ratio >= 0.8:
        return GREEN
    elif ratio >= 0.5:
        return YELLOW
    else:
        return RED


def grade_label(total):
    if total >= 85:
        return "Excellent"
    elif total >= 70:
        return "Good"
    elif total >= 50:
        return "Needs Work"
    else:
        return "Critical"


def build_pdf(result: dict, output_path: str):
    styles = get_styles()

    doc = SimpleDocTemplate(
        output_path,
        pagesize=A4,
        leftMargin=20*mm, rightMargin=20*mm,
        topMargin=20*mm, bottomMargin=25*mm,
    )

    story = []

    # ── COVER PAGE ──
    story.append(Spacer(1, 30*mm))
    story.append(Paragraph("MARTECH STACK AUDIT", styles["CoverSubtitle"]))
    story.append(Paragraph(result["url"], styles["CoverTitle"]))
    story.append(HRFlowable(width="60%", color=ORANGE, thickness=2))
    story.append(Spacer(1, 10*mm))
    story.append(Paragraph(f"Date: {result['date_scanned']}", styles["CoverMeta"]))
    story.append(Paragraph(f"Tools detected: {result['tool_count']}", styles["CoverMeta"]))
    story.append(Paragraph(f"Categories: {len(result['categories'])}", styles["CoverMeta"]))
    story.append(Paragraph(f"Redundancies: {len(result['redundancies'])}", styles["CoverMeta"]))
    story.append(Spacer(1, 15*mm))

    # Big score
    story.append(Spacer(1, 10*mm))
    story.append(Paragraph(f"{result['total_score']}/100", styles["BigScore"]))
    story.append(Spacer(1, 4*mm))
    story.append(Paragraph(grade_label(result['total_score']), styles["ScoreLabel"]))

    story.append(PageBreak())

    # ── SCORE BREAKDOWN ──
    story.append(Paragraph("Score Breakdown", styles["SectionHead"]))

    score_data = [
        [
            Paragraph("<b>Dimension</b>", styles["BodyText2"]),
            Paragraph("<b>Score</b>", styles["BodyText2"]),
            Paragraph("<b>Grade</b>", styles["BodyText2"]),
        ]
    ]
    for dim_name, dim in result["scores"].items():
        label = dim_name.replace("_", " ").title()
        grade = grade_label(dim["score"] * 4)  # Scale 0-25 to 0-100 for grading
        score_data.append([
            Paragraph(label, styles["BodyText2"]),
            Paragraph(f"{dim['score']}/{dim['max']}", styles["BodyText2"]),
            Paragraph(grade, styles["BodyText2"]),
        ])
    score_data.append([
        Paragraph("<b>Total</b>", styles["BodyText2"]),
        Paragraph(f"<b>{result['total_score']}/100</b>", styles["BodyText2"]),
        Paragraph(f"<b>{grade_label(result['total_score'])}</b>", styles["BodyText2"]),
    ])

    score_table = Table(score_data, colWidths=[80*mm, 40*mm, 40*mm])
    score_table.setStyle(TableStyle([
        ("BACKGROUND", (0, 0), (-1, 0), NAVY),
        ("TEXTCOLOR", (0, 0), (-1, 0), WHITE),
        ("BACKGROUND", (0, 1), (-1, -2), WHITE),
        ("BACKGROUND", (0, -1), (-1, -1), LIGHT_GRAY),
        ("GRID", (0, 0), (-1, -1), 0.5, MED_GRAY),
        ("VALIGN", (0, 0), (-1, -1), "MIDDLE"),
        ("TOPPADDING", (0, 0), (-1, -1), 4),
        ("BOTTOMPADDING", (0, 0), (-1, -1), 4),
        ("LEFTPADDING", (0, 0), (-1, -1), 6),
    ]))
    story.append(score_table)
    story.append(Spacer(1, 6*mm))

    # Signals per dimension
    for dim_name, dim in result["scores"].items():
        label = dim_name.replace("_", " ").title()
        story.append(Paragraph(label, styles["SubHead"]))
        for signal in dim["signals"]:
            prefix = "\u2022 "
            story.append(Paragraph(f"{prefix}{signal}", styles["Signal"]))

    story.append(PageBreak())

    # ── TOOLS DETECTED ──
    story.append(Paragraph(f"Tools Detected ({result['tool_count']})", styles["SectionHead"]))

    tool_data = [
        [
            Paragraph("<b>Tool</b>", styles["BodyText2"]),
            Paragraph("<b>Category</b>", styles["BodyText2"]),
            Paragraph("<b>Est. Cost</b>", styles["BodyText2"]),
        ]
    ]
    for tool in result["tools_detected"]:
        tool_data.append([
            Paragraph(tool["name"], styles["BodyText2"]),
            Paragraph(tool["category"], styles["BodyText2"]),
            Paragraph(tool["estimated_cost"], styles["BodyText2"]),
        ])

    tool_table = Table(tool_data, colWidths=[60*mm, 50*mm, 50*mm])
    tool_table.setStyle(TableStyle([
        ("BACKGROUND", (0, 0), (-1, 0), NAVY),
        ("TEXTCOLOR", (0, 0), (-1, 0), WHITE),
        ("ROWBACKGROUNDS", (0, 1), (-1, -1), [WHITE, LIGHT_GRAY]),
        ("GRID", (0, 0), (-1, -1), 0.5, MED_GRAY),
        ("VALIGN", (0, 0), (-1, -1), "MIDDLE"),
        ("TOPPADDING", (0, 0), (-1, -1), 4),
        ("BOTTOMPADDING", (0, 0), (-1, -1), 4),
        ("LEFTPADDING", (0, 0), (-1, -1), 6),
    ]))
    story.append(tool_table)
    story.append(Spacer(1, 6*mm))

    # Evidence details
    story.append(Paragraph("Detection Evidence", styles["SubHead"]))
    for tool in result["tools_detected"]:
        story.append(Paragraph(
            f"\u2022 <b>{tool['name']}</b>: {tool['evidence']}",
            styles["Signal"]
        ))

    # ── REDUNDANCY ALERTS ──
    if result["redundancies"]:
        story.append(Spacer(1, 6*mm))
        story.append(Paragraph("Redundancy Alerts", styles["SectionHead"]))
        for r in result["redundancies"]:
            story.append(Paragraph(
                f"\u26a0 <b>{r['category']}</b>: {', '.join(r['tools'])}",
                styles["BodyText2"]
            ))
            story.append(Paragraph(r["note"], styles["Signal"]))

    story.append(PageBreak())

    # ── STACK BY CATEGORY ──
    story.append(Paragraph("Stack by Category", styles["SectionHead"]))
    for cat, tools in sorted(result["categories"].items()):
        story.append(Paragraph(f"<b>{cat}</b>: {', '.join(tools)}", styles["BodyText2"]))

    story.append(Spacer(1, 10*mm))

    # ── PAGES SCANNED ──
    story.append(Paragraph("Pages Scanned", styles["SubHead"]))
    for page in result["pages_checked"]:
        story.append(Paragraph(f"\u2022 {page}", styles["Signal"]))

    story.append(Spacer(1, 15*mm))
    story.append(HRFlowable(width="100%", color=ORANGE, thickness=1))
    story.append(Spacer(1, 4*mm))
    story.append(Paragraph(
        "Generated by MarTech Stack Auditor — GTM Signal Studio (gtmsignalstudio.com)",
        styles["CoverMeta"]
    ))

    # Build
    doc.build(story, onFirstPage=add_footer, onLaterPages=add_footer)
    print(f"PDF generated: {output_path}")


def main():
    if len(sys.argv) < 2:
        print("Usage: python martech_report_pdf.py <input.json> [output.pdf]")
        sys.exit(1)

    input_path = sys.argv[1]
    output_path = sys.argv[2] if len(sys.argv) >= 3 else input_path.replace(".json", ".pdf")

    with open(input_path, "r") as f:
        result = json.load(f)

    build_pdf(result, output_path)


if __name__ == "__main__":
    main()
