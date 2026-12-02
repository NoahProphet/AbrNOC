"""Render the Markdown subset used by the assignment reports."""
import argparse
import re
from html import escape
from pathlib import Path

from reportlab.lib import colors
from reportlab.lib.pagesizes import A4
from reportlab.lib.styles import ParagraphStyle
from reportlab.platypus import Paragraph, SimpleDocTemplate, Spacer, Table, TableStyle

INK = colors.HexColor("#122239")
BLUE = colors.HexColor("#166372")
SLATE = colors.HexColor("#455566")
BODY = ParagraphStyle("body", fontName="Helvetica", fontSize=10.25, leading=15,
                      textColor=INK, spaceAfter=8)
TITLE = ParagraphStyle("title", parent=BODY, fontName="Helvetica-Bold",
                       fontSize=27, leading=32, spaceAfter=16)
HEADING = ParagraphStyle("heading", parent=BODY, fontName="Helvetica-Bold",
                         fontSize=15, leading=20, textColor=BLUE, spaceBefore=9,
                         keepWithNext=True)
SUBHEAD = ParagraphStyle("subhead", parent=HEADING, fontSize=12, leading=16)
CELL = ParagraphStyle("cell", parent=BODY, fontSize=9.25, leading=13)
LABEL = ParagraphStyle("label", parent=CELL, fontName="Helvetica-Bold",
                       textColor=colors.white)


def inline(value):
    value = escape(value.replace('—', '-').replace('–', '-'))
    value = re.sub(r"`([^`]+)`", r'<font name="Courier" size="9">\1</font>', value)
    value = re.sub(r"\*\*([^*]+)\*\*", r"<b>\1</b>", value)
    return re.sub(r"\[([^]]+)\]\((https?://[^)]+)\)",
                  r'<link href="\2" color="#166372">\1</link>', value)


def render(source, destination):
    blocks = []
    rows = []
    lines = source.read_text().splitlines()

    def flush_table():
        if not rows:
            return
        column_count = len(rows[0])
        widths = {2: [105, 381], 3: [48, 102, 336]}.get(
            column_count, [486 / column_count] * column_count
        )
        table = Table(rows.copy(), colWidths=widths, repeatRows=1, hAlign="LEFT")
        table.setStyle(TableStyle([
            ("VALIGN", (0, 0), (-1, -1), "TOP"),
            ("BACKGROUND", (0, 0), (-1, 0), BLUE),
            ("ROWBACKGROUNDS", (0, 1), (-1, -1), [colors.HexColor("#EFF5F5"), colors.white]),
            ("BOTTOMPADDING", (0, 0), (-1, -1), 3),
            ("TOPPADDING", (0, 0), (-1, -1), 3),
        ]))
        blocks.extend([table, Spacer(1, 12)])
        rows.clear()

    for line in lines:
        if line.startswith("|"):
            cells = [cell.strip() for cell in line.strip("|").split("|")]
            if all(re.fullmatch(r":?-+:?", cell) for cell in cells):
                continue
            style = CELL if rows else LABEL
            rows.append([Paragraph(inline(cell), style) for cell in cells])
            continue
        flush_table()
        if line.startswith("# "):
            blocks.append(Paragraph(inline(line[2:]), TITLE))
        elif line.startswith("## "):
            blocks.append(Paragraph(inline(line[3:]), HEADING))
        elif line.startswith("### "):
            blocks.append(Paragraph(inline(line[4:]), SUBHEAD))
        elif line.startswith("- "):
            blocks.append(Paragraph(inline(line[2:]), BODY, bulletText="•"))
        elif line:
            blocks.append(Paragraph(inline(line), BODY))
    flush_table()

    title = lines[0].lstrip("# ")

    def furniture(canvas, doc):
        width, height = A4
        canvas.setStrokeColor(BLUE)
        canvas.line(48, height - 43, width - 48, height - 43)
        canvas.setFillColor(SLATE)
        canvas.setFont("Helvetica-Bold", 9)
        canvas.drawString(48, height - 34, "ABRNOC  /  INFRASTRUCTURE OPERATIONS")
        canvas.line(48, 41, width - 48, 41)
        canvas.setFont("Helvetica", 8)
        canvas.drawString(48, 28, title)
        canvas.drawRightString(width - 48, 28, str(doc.page))

    document = SimpleDocTemplate(str(destination), title=title, pagesize=A4,
                                 leftMargin=48, rightMargin=48, topMargin=56, bottomMargin=52)
    document.build(blocks, onFirstPage=furniture, onLaterPages=furniture)


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("source", type=Path)
    parser.add_argument("destination", type=Path)
    args = parser.parse_args()
    render(args.source, args.destination)
