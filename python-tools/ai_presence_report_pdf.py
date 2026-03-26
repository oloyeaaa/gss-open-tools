"""
Tool: ai_presence_report_pdf
Purpose: Convert an AI Presence audit markdown report into a branded PDF
Inputs: input_path (str), output_path (str)
Usage:
  python ai_presence_report_pdf.py outputs/ai-presence-audits/ai-presence-company-date.md \
                                   outputs/ai-presence-audits/ai-presence-company-date.pdf
Dependencies: reportlab
"""

import sys
import re
import os
from reportlab.lib.pagesizes import A4
from reportlab.lib.units import mm
from reportlab.lib.colors import HexColor
from reportlab.platypus import (
    SimpleDocTemplate, Paragraph, Spacer, Table, TableStyle,
    PageBreak, HRFlowable
)
from reportlab.lib.styles import getSampleStyleSheet, ParagraphStyle
from reportlab.lib.enums import TA_LEFT, TA_CENTER, TA_RIGHT


# Brand colours (GTM Signal Studio)
NAVY = HexColor("#07202b")       # Primary dark
ORANGE = HexColor("#f17021")     # Signal orange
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
        fontSize=22, textColor=WHITE, spaceAfter=4 * mm,
        fontName="Helvetica-Bold"
    ))
    styles.add(ParagraphStyle(
        "CoverCompany", parent=styles["Title"],
        fontSize=32, textColor=ORANGE, spaceAfter=6 * mm,
        fontName="Helvetica-Bold"
    ))
    styles.add(ParagraphStyle(
        "ScoreBig", parent=styles["Title"],
        fontSize=48, textColor=ORANGE, alignment=TA_CENTER,
        fontName="Helvetica-Bold", spaceAfter=4 * mm, leading=52
    ))
    styles.add(ParagraphStyle(
        "ScoreLabel", parent=styles["Normal"],
        fontSize=11, textColor=MED_GRAY, alignment=TA_CENTER,
        fontName="Helvetica"
    ))
    styles.add(ParagraphStyle(
        "SectionHead", parent=styles["Heading1"],
        fontSize=16, textColor=NAVY, spaceBefore=8 * mm, spaceAfter=3 * mm,
        fontName="Helvetica-Bold"
    ))
    styles.add(ParagraphStyle(
        "SubHead", parent=styles["Heading2"],
        fontSize=12, textColor=DARK_GRAY, spaceBefore=4 * mm, spaceAfter=2 * mm,
        fontName="Helvetica-Bold"
    ))
    styles.add(ParagraphStyle(
        "BodyText2", parent=styles["Normal"],
        fontSize=10, textColor=DARK_GRAY, spaceAfter=2 * mm,
        fontName="Helvetica", leading=14
    ))
    styles.add(ParagraphStyle(
        "BulletItem", parent=styles["Normal"],
        fontSize=10, textColor=DARK_GRAY, spaceAfter=1 * mm,
        fontName="Helvetica", leading=14, leftIndent=8
    ))
    styles.add(ParagraphStyle(
        "SeverityCritical", parent=styles["Normal"],
        fontSize=10, textColor=RED, fontName="Helvetica-Bold", spaceAfter=1 * mm
    ))
    styles.add(ParagraphStyle(
        "SeverityHigh", parent=styles["Normal"],
        fontSize=10, textColor=ORANGE, fontName="Helvetica-Bold", spaceAfter=1 * mm
    ))
    styles.add(ParagraphStyle(
        "Footer", parent=styles["Normal"],
        fontSize=8, textColor=MED_GRAY, alignment=TA_CENTER
    ))
    styles.add(ParagraphStyle(
        "KeywordPresent", parent=styles["Normal"],
        fontSize=10, textColor=GREEN, fontName="Helvetica-Bold", spaceAfter=1 * mm
    ))
    styles.add(ParagraphStyle(
        "KeywordMissing", parent=styles["Normal"],
        fontSize=10, textColor=RED, fontName="Helvetica", spaceAfter=1 * mm
    ))

    return styles


def clean_md_line(line):
    """Convert a markdown line to reportlab-safe content."""
    line = line.strip()
    if re.match(r'^-{3,}$', line) or re.match(r'^\*{3,}$', line):
        return None
    heading_match = re.match(r'^(#{1,4})\s+(.+)', line)
    if heading_match:
        return f"<b>{heading_match.group(2)}</b>"
    line = re.sub(r'\*\*(.+?)\*\*', r'<b>\1</b>', line)
    line = re.sub(r'\*(.+?)\*', r'<i>\1</i>', line)
    if re.match(r'^[-*]\s+', line):
        line = re.sub(r'^[-*]\s+', '\u2022 ', line)
    line = re.sub(r'`(.+?)`', r'\1', line)
    if line.startswith('|') and line.endswith('|'):
        return None
    return line


def parse_markdown_report(md_text):
    """Parse the AI Presence audit markdown into sections keyed by ## heading."""
    sections = {}
    current_section = "preamble"
    current_content = []

    for line in md_text.split("\n"):
        if line.startswith("## "):
            if current_content:
                sections[current_section] = "\n".join(current_content)
            current_section = line[3:].strip()
            current_content = []
        elif line.startswith("# "):
            sections["title"] = line[2:].strip()
        else:
            current_content.append(line)

    if current_content:
        sections[current_section] = "\n".join(current_content)

    return sections


def extract_scores(md_text):
    """Extract the 4-dimension score table."""
    scores = {}
    pattern = r"\|\s*\*?\*?([^|]+?)\*?\*?\s*\|\s*\*?\*?(\d+)\*?\*?\s*\|\s*\*?\*?([A-F][+-]?)\*?\*?\s*\|\s*\*?\*?([^|]+?)\*?\*?\s*\|"
    for match in re.finditer(pattern, md_text):
        category = match.group(1).strip()
        score_val = int(match.group(2))
        grade = match.group(3).strip()
        status = match.group(4).strip()
        scores[category] = {"score": score_val, "grade": grade, "status": status}
    return scores


def extract_meta(md_text):
    """Extract company name, domain, date, overall score from report header."""
    meta = {}

    title_match = re.search(r"# AI Presence Audit:\s*(.+)", md_text)
    if title_match:
        meta["company"] = title_match.group(1).strip()

    domain_match = re.search(r"\*\*Domain:\*\*\s*([^|]+)", md_text)
    if domain_match:
        meta["domain"] = domain_match.group(1).strip()

    date_match = re.search(r"\*\*Date:\*\*\s*([^|]+)", md_text)
    if date_match:
        meta["date"] = date_match.group(1).strip()

    score_match = re.search(r"\*\*Score:\*\*\s*(\d+)/100\s*\(([A-F][+-]?)\)", md_text)
    if score_match:
        meta["score"] = int(score_match.group(1))
        meta["grade"] = score_match.group(2)

    keywords_match = re.search(r"\*\*Keywords audited:\*\*\s*(.+)", md_text)
    if keywords_match:
        meta["keywords"] = keywords_match.group(1).strip()

    if "score" not in meta:
        table_score = re.search(
            r"\|\s*\*\*Overall AI Presence Score\*\*\s*\|\s*\*\*(\d+)\*\*\s*\|\s*\*\*([A-F][+-]?)\*\*",
            md_text
        )
        if table_score:
            meta["score"] = int(table_score.group(1))
            meta["grade"] = table_score.group(2)

    return meta


def score_color(score):
    if score >= 85:
        return GREEN
    elif score >= 70:
        return BLUE
    elif score >= 55:
        return YELLOW
    elif score >= 40:
        return ORANGE
    else:
        return RED


def add_footer(canvas, doc):
    canvas.saveState()
    canvas.setFont("Helvetica", 8)
    canvas.setFillColor(MED_GRAY)
    canvas.drawCentredString(
        A4[0] / 2, 15 * mm,
        f"GTM Signal Studio | gtmsignalstudio.com | Page {doc.page}"
    )
    canvas.setStrokeColor(ORANGE)
    canvas.setLineWidth(2)
    canvas.line(15 * mm, A4[1] - 12 * mm, A4[0] - 15 * mm, A4[1] - 12 * mm)
    canvas.restoreState()


def build_score_table(scores, styles):
    """Build a formatted score table for the 4 AI Presence dimensions."""
    dimension_order = [
        "AI Citation Presence",
        "Entity Recognition",
        "Content Structure for AI",
        "Citation Breadth",
        "Overall AI Presence Score",
    ]

    header = ["Dimension", "Score", "Grade", "Status"]
    table_data = [header]

    for dim in dimension_order:
        for key, val in scores.items():
            if dim.lower() in key.lower() or key.lower() in dim.lower():
                is_overall = "overall" in key.lower()
                row = [
                    Paragraph(f"<b>{key}</b>" if is_overall else key,
                              ParagraphStyle("tc", parent=styles["BodyText2"],
                                             fontName="Helvetica-Bold" if is_overall else "Helvetica",
                                             fontSize=9)),
                    Paragraph(f"<b>{val['score']}</b>" if is_overall else str(val["score"]),
                              ParagraphStyle("tc2", parent=styles["BodyText2"],
                                             alignment=TA_CENTER, fontSize=9,
                                             textColor=score_color(val["score"]))),
                    Paragraph(val["grade"],
                              ParagraphStyle("tc3", parent=styles["BodyText2"],
                                             alignment=TA_CENTER, fontSize=9)),
                    Paragraph(val["status"],
                              ParagraphStyle("tc4", parent=styles["BodyText2"],
                                             alignment=TA_CENTER, fontSize=9)),
                ]
                table_data.append(row)
                break

    col_widths = [95 * mm, 20 * mm, 20 * mm, 35 * mm]
    t = Table(table_data, colWidths=col_widths)
    t.setStyle(TableStyle([
        ("BACKGROUND", (0, 0), (-1, 0), NAVY),
        ("TEXTCOLOR", (0, 0), (-1, 0), WHITE),
        ("FONTNAME", (0, 0), (-1, 0), "Helvetica-Bold"),
        ("FONTSIZE", (0, 0), (-1, 0), 9),
        ("ALIGN", (1, 0), (-1, -1), "CENTER"),
        ("VALIGN", (0, 0), (-1, -1), "MIDDLE"),
        ("ROWBACKGROUNDS", (0, 1), (-1, -2), [WHITE, LIGHT_GRAY]),
        ("BACKGROUND", (0, -1), (-1, -1), HexColor("#e8f4e8")),
        ("GRID", (0, 0), (-1, -1), 0.5, MED_GRAY),
        ("TOPPADDING", (0, 0), (-1, -1), 4),
        ("BOTTOMPADDING", (0, 0), (-1, -1), 4),
        ("LEFTPADDING", (0, 0), (-1, -1), 6),
    ]))
    return t


def render_section_content(content_text, styles):
    """Convert a section's markdown content into reportlab flowables."""
    story = []
    for line in content_text.split("\n"):
        if not line.strip():
            story.append(Spacer(1, 2 * mm))
            continue
        cleaned = clean_md_line(line)
        if cleaned is None:
            continue
        # Severity labels
        if line.strip().startswith("**Severity: Critical"):
            story.append(Paragraph(cleaned, styles["SeverityCritical"]))
        elif line.strip().startswith("**Severity: High"):
            story.append(Paragraph(cleaned, styles["SeverityHigh"]))
        elif cleaned.startswith("\u2022 "):
            story.append(Paragraph(cleaned, styles["BulletItem"]))
        elif cleaned.startswith("<b>"):
            story.append(Paragraph(cleaned, styles["SubHead"]))
        else:
            story.append(Paragraph(cleaned, styles["BodyText2"]))
    return story


def build_pdf(md_text, output_path):
    meta = extract_meta(md_text)
    scores = extract_scores(md_text)
    sections = parse_markdown_report(md_text)
    styles = get_styles()

    doc = SimpleDocTemplate(
        output_path,
        pagesize=A4,
        leftMargin=20 * mm,
        rightMargin=20 * mm,
        topMargin=20 * mm,
        bottomMargin=25 * mm
    )

    story = []

    # ── COVER PAGE ──
    # Navy background block via a table
    cover_bg = Table(
        [[Paragraph("AI PRESENCE AUDIT", styles["CoverTitle"]),
          Paragraph(meta.get("company", "Unknown Company"), styles["CoverCompany"])]],
        colWidths=[170 * mm]
    )
    cover_bg.setStyle(TableStyle([
        ("BACKGROUND", (0, 0), (-1, -1), NAVY),
        ("TOPPADDING", (0, 0), (-1, -1), 20 * mm),
        ("BOTTOMPADDING", (0, 0), (-1, -1), 10 * mm),
        ("LEFTPADDING", (0, 0), (-1, -1), 10 * mm),
        ("SPAN", (0, 0), (-1, -1)),
    ]))
    story.append(Spacer(1, 10 * mm))
    story.append(Paragraph("AI PRESENCE AUDIT", styles["CoverTitle"]))
    story.append(Paragraph(
        meta.get("company", "Unknown Company"),
        ParagraphStyle("BigCo", parent=styles["CoverCompany"],
                       textColor=ORANGE, fontSize=34, fontName="Helvetica-Bold")
    ))
    story.append(Spacer(1, 4 * mm))
    story.append(HRFlowable(width="60%", color=ORANGE, thickness=2))
    story.append(Spacer(1, 6 * mm))

    details = [
        f"<b>Domain:</b> {meta.get('domain', '')}",
        f"<b>Audit Date:</b> {meta.get('date', '')}",
        f"<b>Keywords Audited:</b> {meta.get('keywords', '')}",
        "<b>Auditor:</b> GTM Signal Studio",
    ]
    for d in details:
        story.append(Paragraph(d, styles["BodyText2"]))

    story.append(Spacer(1, 10 * mm))

    # Overall score display
    overall_score = meta.get("score", 0)
    overall_grade = meta.get("grade", "?")
    story.append(Paragraph(
        f"{overall_score}/100",
        ParagraphStyle("BigScore", parent=styles["ScoreBig"],
                       textColor=score_color(overall_score))
    ))
    story.append(Paragraph(
        f"Overall AI Presence Score | Grade {overall_grade}",
        styles["ScoreLabel"]
    ))

    story.append(Spacer(1, 8 * mm))
    story.append(HRFlowable(width="100%", color=LIGHT_GRAY, thickness=0.5))
    story.append(Spacer(1, 4 * mm))
    story.append(Paragraph(
        "Prepared by GTM Signal Studio | gtmsignalstudio.com",
        styles["Footer"]
    ))

    story.append(PageBreak())

    # ── SCORE BREAKDOWN ──
    story.append(Paragraph("Score Breakdown", styles["SectionHead"]))
    story.append(HRFlowable(width="100%", color=ORANGE, thickness=1))
    story.append(Spacer(1, 4 * mm))
    if scores:
        story.append(build_score_table(scores, styles))
    story.append(Spacer(1, 6 * mm))

    # ── AI PRESENCE SUMMARY ──
    if "AI Presence Summary" in sections:
        story.append(Paragraph("AI Presence Summary", styles["SectionHead"]))
        story.append(HRFlowable(width="100%", color=ORANGE, thickness=1))
        story.append(Spacer(1, 3 * mm))
        story.extend(render_section_content(sections["AI Presence Summary"], styles))
        story.append(Spacer(1, 4 * mm))

    # ── WHAT AI CAN FIND ──
    if "What AI Can Find About You" in sections:
        story.append(Paragraph("What AI Can Find About You", styles["SectionHead"]))
        story.append(HRFlowable(width="100%", color=GREEN, thickness=1))
        story.append(Spacer(1, 3 * mm))
        story.extend(render_section_content(sections["What AI Can Find About You"], styles))
        story.append(Spacer(1, 4 * mm))

    # ── THE GAP ──
    if "The Gap" in sections:
        story.append(Paragraph("The Gap", styles["SectionHead"]))
        story.append(HRFlowable(width="100%", color=RED, thickness=1))
        story.append(Spacer(1, 3 * mm))
        story.extend(render_section_content(sections["The Gap"], styles))

    story.append(PageBreak())

    # ── PRIORITIZED FIX PLAN ──
    if "Prioritized Fix Plan" in sections:
        story.append(Paragraph("Prioritized Fix Plan", styles["SectionHead"]))
        story.append(HRFlowable(width="100%", color=ORANGE, thickness=1))
        story.append(Spacer(1, 3 * mm))
        story.extend(render_section_content(sections["Prioritized Fix Plan"], styles))
        story.append(Spacer(1, 4 * mm))

    # ── PROJECTED SCORES ──
    if "Projected Score After Fixes" in sections:
        story.append(Paragraph("Projected Score After Fixes", styles["SectionHead"]))
        story.append(HRFlowable(width="100%", color=ORANGE, thickness=1))
        story.append(Spacer(1, 3 * mm))
        story.extend(render_section_content(sections["Projected Score After Fixes"], styles))
        story.append(Spacer(1, 4 * mm))

    # ── METHODOLOGY ──
    if "Methodology" in sections:
        story.append(Spacer(1, 6 * mm))
        story.append(HRFlowable(width="100%", color=LIGHT_GRAY, thickness=0.5))
        story.append(Spacer(1, 3 * mm))
        story.extend(render_section_content(sections["Methodology"], styles))

    # Build PDF
    doc.build(story, onFirstPage=add_footer, onLaterPages=add_footer)
    print(f"PDF saved: {output_path}")


def main():
    if len(sys.argv) < 3:
        print("Usage: python ai_presence_report_pdf.py <input.md> <output.pdf>")
        sys.exit(1)

    input_path = sys.argv[1]
    output_path = sys.argv[2]

    if not os.path.exists(input_path):
        print(f"Error: Input file not found: {input_path}")
        sys.exit(1)

    os.makedirs(os.path.dirname(output_path), exist_ok=True) if os.path.dirname(output_path) else None

    with open(input_path, "r", encoding="utf-8") as f:
        md_text = f.read()

    build_pdf(md_text, output_path)


if __name__ == "__main__":
    main()
