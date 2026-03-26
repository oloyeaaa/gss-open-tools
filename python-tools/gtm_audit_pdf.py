"""
Tool: gtm_audit_pdf
Purpose: Convert a GTM audit markdown report into a branded PDF
Inputs: input_path (str), output_path (str)
Dependencies: reportlab
"""

import sys
import re
import os
from reportlab.lib.pagesizes import A4
from reportlab.lib.units import mm, cm
from reportlab.lib.colors import HexColor
from reportlab.platypus import (
    SimpleDocTemplate, Paragraph, Spacer, Table, TableStyle,
    PageBreak, HRFlowable
)
from reportlab.lib.styles import getSampleStyleSheet, ParagraphStyle
from reportlab.lib.enums import TA_LEFT, TA_CENTER, TA_RIGHT
from reportlab.platypus.doctemplate import PageTemplate, BaseDocTemplate, Frame
from reportlab.platypus import NextPageTemplate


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
        "ScoreBig", parent=styles["Title"],
        fontSize=48, textColor=ORANGE, alignment=TA_CENTER,
        fontName="Helvetica-Bold", spaceAfter=8*mm, leading=56
    ))
    styles.add(ParagraphStyle(
        "SectionHead", parent=styles["Heading1"],
        fontSize=18, textColor=NAVY, spaceBefore=8*mm, spaceAfter=4*mm,
        fontName="Helvetica-Bold", borderWidth=0,
        borderPadding=0, borderColor=ORANGE
    ))
    styles.add(ParagraphStyle(
        "SubHead", parent=styles["Heading2"],
        fontSize=13, textColor=DARK_GRAY, spaceBefore=5*mm, spaceAfter=2*mm,
        fontName="Helvetica-Bold"
    ))
    styles.add(ParagraphStyle(
        "BodyText2", parent=styles["Normal"],
        fontSize=10, textColor=DARK_GRAY, spaceAfter=2*mm,
        fontName="Helvetica", leading=14
    ))
    styles.add(ParagraphStyle(
        "FindingCritical", parent=styles["Normal"],
        fontSize=10, textColor=RED, fontName="Helvetica-Bold",
        spaceAfter=1*mm
    ))
    styles.add(ParagraphStyle(
        "FindingHigh", parent=styles["Normal"],
        fontSize=10, textColor=ORANGE, fontName="Helvetica-Bold",
        spaceAfter=1*mm
    ))
    styles.add(ParagraphStyle(
        "FindingMedium", parent=styles["Normal"],
        fontSize=10, textColor=YELLOW, fontName="Helvetica-Bold",
        spaceAfter=1*mm
    ))
    styles.add(ParagraphStyle(
        "Footer", parent=styles["Normal"],
        fontSize=8, textColor=MED_GRAY, alignment=TA_CENTER
    ))

    return styles


def clean_md_line(line):
    """Convert a markdown line to reportlab-safe HTML. Strips raw markdown artifacts."""
    line = line.strip()
    # Skip horizontal rules
    if re.match(r'^-{3,}$', line) or re.match(r'^\*{3,}$', line):
        return None
    # Strip heading markers (### / #### etc) — render as bold instead
    heading_match = re.match(r'^(#{1,4})\s+(.+)', line)
    if heading_match:
        return f"<b>{heading_match.group(2)}</b>"
    # Bold: **text**
    line = re.sub(r'\*\*(.+?)\*\*', r'<b>\1</b>', line)
    # Italic: *text*
    line = re.sub(r'\*(.+?)\*', r'<i>\1</i>', line)
    # Bullet points: - text or * text → bullet char
    if re.match(r'^[-*]\s+', line):
        line = re.sub(r'^[-*]\s+', '\u2022 ', line)
    # Numbered list: keep as-is
    # Inline code: `text` → just text
    line = re.sub(r'`(.+?)`', r'\1', line)
    # Remove leftover pipe chars from table rows that weren't caught
    if line.startswith('|') and line.endswith('|'):
        return None  # skip raw table rows (already handled by extract_scores)
    return line


def parse_markdown_report(md_text):
    """Parse the markdown report into structured sections."""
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
    """Extract the score table from the report."""
    scores = {}
    # Match lines like: | ICP Clarity | 58 | C- | Average |
    pattern = r"\|\s*\*?\*?([^|]+?)\*?\*?\s*\|\s*\*?\*?(\d+)\*?\*?\s*\|\s*\*?\*?([A-F][+-]?)\*?\*?\s*\|\s*\*?\*?([^|]+?)\*?\*?\s*\|"
    for match in re.finditer(pattern, md_text):
        category = match.group(1).strip()
        score = int(match.group(2))
        grade = match.group(3).strip()
        status = match.group(4).strip()
        scores[category] = {"score": score, "grade": grade, "status": status}
    return scores


def extract_meta(md_text):
    """Extract company name, URL, date, overall score. Handles multiple report formats."""
    meta = {}

    # Company name: "# GTM Audit Report: X" or "# GTM Audit: X"
    title_match = re.search(r"# GTM Audit(?:\s*Report)?:\s*(.+)", md_text)
    if title_match:
        meta["company"] = title_match.group(1).strip()

    # Metadata line format: **URL:** x | **Date:** y | **Type:** z | **Score:** n/100 (G)
    meta_line_match = re.search(
        r"\*\*URL:\*\*\s*([^|]+)\|\s*\*\*Date:\*\*\s*([^|]+)\|\s*\*\*Type:\*\*\s*([^|]+)\|\s*\*\*Score:\*\*\s*(\d+)/100\s*\(([A-F][+-]?)\)",
        md_text
    )
    if meta_line_match:
        meta["url"] = meta_line_match.group(1).strip()
        meta["date"] = meta_line_match.group(2).strip()
        meta["type"] = meta_line_match.group(3).strip()
        meta["score"] = int(meta_line_match.group(4))
        meta["grade"] = meta_line_match.group(5)
    else:
        # Fallback: separate lines
        url_match = re.search(r"\*\*URL:\*\*\s*(.+)", md_text)
        if url_match:
            meta["url"] = url_match.group(1).strip()
        date_match = re.search(r"\*\*(?:Audit )?Date:\*\*\s*(.+)", md_text)
        if date_match:
            meta["date"] = date_match.group(1).strip()
        type_match = re.search(r"\*\*(?:Business )?Type:\*\*\s*(.+)", md_text)
        if type_match:
            meta["type"] = type_match.group(1).strip()
        score_match = re.search(r"\*\*Overall GTM Score:\s*(\d+)/100\s*\(([A-F][+-]?)\)\*\*", md_text)
        if score_match:
            meta["score"] = int(score_match.group(1))
            meta["grade"] = score_match.group(2)

    # Last resort for score: pull from table row
    if "score" not in meta:
        table_score = re.search(r"\|\s*\*\*Overall GTM Score\*\*\s*\|\s*\*\*(\d+)\*\*\s*\|\s*\*\*([A-F][+-]?)\*\*", md_text)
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
    # Orange accent line at top
    canvas.setStrokeColor(ORANGE)
    canvas.setLineWidth(2)
    canvas.line(15 * mm, A4[1] - 12 * mm, A4[0] - 15 * mm, A4[1] - 12 * mm)
    canvas.restoreState()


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
    story.append(Spacer(1, 30 * mm))
    story.append(Paragraph("GTM AUDIT REPORT", styles["CoverTitle"]))
    story.append(Paragraph(
        meta.get("company", "Unknown Company"),
        ParagraphStyle("CompanyName", parent=styles["CoverTitle"],
                       fontSize=36, textColor=ORANGE)
    ))
    story.append(Spacer(1, 5 * mm))
    story.append(HRFlowable(width="60%", color=ORANGE, thickness=2))
    story.append(Spacer(1, 8 * mm))

    details = [
        f"<b>URL:</b> {meta.get('url', '')}",
        f"<b>Business Type:</b> {meta.get('type', '')}",
        f"<b>Audit Date:</b> {meta.get('date', '')}",
        f"<b>Auditor:</b> GTM Signal Studio",
    ]
    for d in details:
        story.append(Paragraph(d, styles["BodyText2"]))

    story.append(Spacer(1, 15 * mm))

    # Big score
    overall_score = meta.get("score", 0)
    overall_grade = meta.get("grade", "?")
    story.append(Paragraph(f"{overall_score}/100", styles["ScoreBig"]))
    story.append(Paragraph(
        f"Overall Grade: {overall_grade}",
        ParagraphStyle("GradeLabel", parent=styles["CoverSubtitle"],
                       alignment=TA_CENTER, fontSize=16, spaceBefore=4*mm)
    ))

    story.append(PageBreak())

    # ── EXECUTIVE SUMMARY ──
    story.append(Paragraph("Executive Summary", styles["SectionHead"]))
    if "Executive Summary" in sections:
        for line in sections["Executive Summary"].strip().split("\n"):
            cleaned = clean_md_line(line)
            if not cleaned or cleaned.startswith("<b>Overall"):
                continue
            story.append(Paragraph(cleaned, styles["BodyText2"]))

    story.append(Spacer(1, 8 * mm))

    # ── SCORE BREAKDOWN ──
    story.append(Paragraph("Score Breakdown", styles["SectionHead"]))

    if scores:
        table_data = [["Category", "Score", "Grade", "Status"]]
        for cat, info in scores.items():
            if "Overall" in cat:
                table_data.append([
                    Paragraph(f"<b>{cat}</b>", styles["BodyText2"]),
                    Paragraph(f"<b>{info['score']}</b>", styles["BodyText2"]),
                    Paragraph(f"<b>{info['grade']}</b>", styles["BodyText2"]),
                    ""
                ])
            else:
                table_data.append([cat, str(info["score"]), info["grade"], info["status"]])

        t = Table(table_data, colWidths=[65*mm, 25*mm, 20*mm, 40*mm])
        t.setStyle(TableStyle([
            ("BACKGROUND", (0, 0), (-1, 0), NAVY),
            ("TEXTCOLOR", (0, 0), (-1, 0), WHITE),
            ("FONTNAME", (0, 0), (-1, 0), "Helvetica-Bold"),
            ("FONTSIZE", (0, 0), (-1, -1), 10),
            ("ALIGN", (1, 0), (2, -1), "CENTER"),
            ("GRID", (0, 0), (-1, -1), 0.5, MED_GRAY),
            ("ROWBACKGROUNDS", (0, 1), (-1, -1), [WHITE, LIGHT_GRAY]),
            ("TOPPADDING", (0, 0), (-1, -1), 4),
            ("BOTTOMPADDING", (0, 0), (-1, -1), 4),
        ]))
        story.append(t)

    story.append(PageBreak())

    # ── KEY FINDINGS ──
    story.append(Paragraph("Key Findings", styles["SectionHead"]))

    if "Key Findings" in sections:
        findings_text = sections["Key Findings"]

        for line in findings_text.strip().split("\n"):
            raw = line.strip()
            if not raw:
                continue

            # Severity headers
            if raw.startswith("### Critical"):
                story.append(Paragraph("CRITICAL", styles["FindingCritical"]))
                continue
            elif raw.startswith("### High"):
                story.append(Spacer(1, 3*mm))
                story.append(Paragraph("HIGH", styles["FindingHigh"]))
                continue
            elif raw.startswith("### Medium"):
                story.append(Spacer(1, 3*mm))
                story.append(Paragraph("MEDIUM", styles["FindingMedium"]))
                continue
            elif raw.startswith("### Low"):
                story.append(Spacer(1, 3*mm))
                story.append(Paragraph("LOW", styles["BodyText2"]))
                continue

            cleaned = clean_md_line(raw)
            if not cleaned:
                continue
            # Remove leading number + dot
            cleaned = re.sub(r'^\d+\.\s*', '', cleaned)
            story.append(Paragraph(cleaned, styles["BodyText2"]))

    story.append(PageBreak())

    # ── COMPETITIVE LANDSCAPE ──
    story.append(Paragraph("Competitive Landscape", styles["SectionHead"]))

    if "Competitive Landscape" in sections:
        for line in sections["Competitive Landscape"].strip().split("\n"):
            cleaned = clean_md_line(line)
            if not cleaned:
                continue
            story.append(Paragraph(cleaned, styles["BodyText2"]))

    story.append(PageBreak())

    # ── PRIORITIZED ACTION PLAN ──
    story.append(Paragraph("Prioritized Action Plan", styles["SectionHead"]))

    if "Prioritized Action Plan" in sections:
        for line in sections["Prioritized Action Plan"].strip().split("\n"):
            raw = line.strip()
            if not raw:
                continue
            if raw.startswith("### "):
                story.append(Spacer(1, 3*mm))
                story.append(Paragraph(raw[4:], styles["SubHead"]))
                continue
            cleaned = clean_md_line(raw)
            if not cleaned:
                continue
            cleaned = re.sub(r'^\d+\.\s*', '', cleaned)
            story.append(Paragraph("  " + cleaned, styles["BodyText2"]))

    story.append(Spacer(1, 15*mm))

    # ── CTA ──
    story.append(HRFlowable(width="100%", color=ORANGE, thickness=2))
    story.append(Spacer(1, 5*mm))
    story.append(Paragraph(
        "Want help fixing these gaps?",
        ParagraphStyle("CTA", parent=styles["SectionHead"],
                       alignment=TA_CENTER, fontSize=20)
    ))
    story.append(Paragraph(
        "GTM Signal Studio builds signal-led growth systems for B2B companies.",
        ParagraphStyle("CTASub", parent=styles["BodyText2"],
                       alignment=TA_CENTER, fontSize=12)
    ))
    story.append(Paragraph(
        "Book a call: partner.gtmsignalstudio.com",
        ParagraphStyle("CTAContact", parent=styles["BodyText2"],
                       alignment=TA_CENTER, fontSize=11, textColor=ORANGE)
    ))

    # Build
    doc.build(story, onFirstPage=add_footer, onLaterPages=add_footer)
    return output_path


if __name__ == "__main__":
    if len(sys.argv) < 2:
        print("Usage: python gtm_audit_pdf.py <audit-report.md> [output.pdf]")
        sys.exit(1)

    input_path = sys.argv[1]
    output_path = sys.argv[2] if len(sys.argv) >= 3 else input_path.replace(".md", ".pdf")

    with open(input_path, "r", encoding="utf-8") as f:
        md_content = f.read()

    result = build_pdf(md_content, output_path)
    print(f"PDF saved to: {result}")
