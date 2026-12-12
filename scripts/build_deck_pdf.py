#!/usr/bin/env python3
"""Render docs/ROUND2_SUBMISSION.md into a submission PDF.

Kept deliberately simple and dependency-light (reportlab only) so the deck can be
regenerated in seconds if a claim changes. Each `## Slide` starts a new page.
"""
import re
import sys
from pathlib import Path

from reportlab.lib import colors
from reportlab.lib.enums import TA_LEFT
from reportlab.lib.pagesizes import A4
from reportlab.lib.styles import ParagraphStyle, getSampleStyleSheet
from reportlab.lib.units import mm
from reportlab.lib.utils import ImageReader
from reportlab.platypus import (HRFlowable, Image, ListFlowable, ListItem, PageBreak,
                                Paragraph, SimpleDocTemplate, Spacer, Table, TableStyle)

ROOT = Path(__file__).resolve().parent.parent
SRC = ROOT / "docs" / "ROUND2_SUBMISSION.md"
OUT = ROOT / "docs" / "Proofline-Round-2.pdf"

NAVY = colors.HexColor("#0f2740")
COBALT = colors.HexColor("#1f4fa3")
INK = colors.HexColor("#1a1a1a")
MUTED = colors.HexColor("#55606b")
RULE = colors.HexColor("#c9d3dd")
TINT = colors.HexColor("#eef3f8")

ss = getSampleStyleSheet()
H1 = ParagraphStyle("H1", parent=ss["Title"], fontName="Helvetica-Bold", fontSize=20,
                    leading=24, textColor=NAVY, alignment=TA_LEFT, spaceAfter=4)
H2 = ParagraphStyle("H2", parent=ss["Heading2"], fontName="Helvetica-Bold", fontSize=15,
                    leading=19, textColor=NAVY, spaceBefore=2, spaceAfter=6)
H3 = ParagraphStyle("H3", parent=ss["Heading3"], fontName="Helvetica-Bold", fontSize=12,
                    leading=15, textColor=COBALT, spaceBefore=8, spaceAfter=3)
BODY = ParagraphStyle("BODY", parent=ss["BodyText"], fontName="Helvetica", fontSize=9.5,
                      leading=13.5, textColor=INK, spaceAfter=4)
BULLET = ParagraphStyle("BULLET", parent=BODY, leftIndent=10, spaceAfter=2)
QUOTE = ParagraphStyle("QUOTE", parent=BODY, fontName="Helvetica-Oblique", textColor=NAVY,
                       backColor=TINT, borderPadding=(6, 8, 6, 8), spaceBefore=4, spaceAfter=8)
CELL = ParagraphStyle("CELL", parent=BODY, fontSize=8, leading=10.5, spaceAfter=0)
CODE = ParagraphStyle("CODE", parent=BODY, fontName="Courier", fontSize=8, leading=10.5,
                      textColor=MUTED)


def inline(text):
    text = text.replace("&", "&amp;").replace("<", "&lt;").replace(">", "&gt;")
    text = re.sub(r"\*\*(.+?)\*\*", r"<b>\1</b>", text)
    text = re.sub(r"`(.+?)`", r'<font face="Courier" color="#1f4fa3">\1</font>', text)
    return text


def table_block(rows):
    """Render a markdown table as a real table, wrapping cell text."""
    cells = [[inline(c.strip()) for c in r.strip().strip("|").split("|")] for r in rows]
    if len(cells) > 1 and set("".join(cells[1])) <= set("-: "):
        header, body = cells[0], cells[2:]
    else:
        header, body = cells[0], cells[1:]
    width = 170 * mm / len(header)
    data = [[Paragraph(c, ParagraphStyle("TH", parent=CELL, fontName="Helvetica-Bold",
                                         textColor=colors.white)) for c in header]]
    for row in body:
        row = row + [""] * (len(header) - len(row))
        data.append([Paragraph(c, CELL) for c in row[: len(header)]])
    t = Table(data, colWidths=[width] * len(header), repeatRows=1)
    t.setStyle(TableStyle([
        ("BACKGROUND", (0, 0), (-1, 0), NAVY),
        ("TEXTCOLOR", (0, 0), (-1, 0), colors.white),
        ("VALIGN", (0, 0), (-1, -1), "TOP"),
        ("GRID", (0, 0), (-1, -1), 0.4, RULE),
        ("ROWBACKGROUNDS", (0, 1), (-1, -1), [colors.white, TINT]),
        ("LEFTPADDING", (0, 0), (-1, -1), 4),
        ("RIGHTPADDING", (0, 0), (-1, -1), 4),
        ("TOPPADDING", (0, 0), (-1, -1), 3),
        ("BOTTOMPADDING", (0, 0), (-1, -1), 3),
    ]))
    return t


def build():
    lines = SRC.read_text(encoding="utf-8").splitlines()
    flow, bullets, table, first = [], [], [], True

    def flush_bullets():
        nonlocal bullets
        if bullets:
            flow.append(ListFlowable([ListItem(Paragraph(b, BULLET), leftIndent=12)
                                      for b in bullets], bulletType="bullet",
                                     start="circle", leftIndent=12))
            bullets = []

    def flush_table():
        nonlocal table
        if table:
            flow.append(Spacer(1, 4))
            flow.append(table_block(table))
            flow.append(Spacer(1, 6))
            table = []

    for raw in lines:
        line = raw.rstrip()
        img = re.match(r"^!\[(.*?)\]\((.+?)\)$", line.strip())
        if img:
            flush_bullets()
            flush_table()
            path = (SRC.parent / img.group(2)).resolve()
            if path.exists():
                iw, ih = ImageReader(str(path)).getSize()
                width = 170 * mm
                flow.append(Paragraph(inline(img.group(1)), ParagraphStyle(
                    "CAP", parent=BODY, fontSize=8, textColor=MUTED, spaceAfter=2)))
                flow.append(Image(str(path), width=width, height=width * ih / iw))
                flow.append(Spacer(1, 7))
            continue
        if line.startswith("|"):
            flush_bullets()
            table.append(line)
            continue
        flush_table()

        if not line.strip() or line.strip() == "---":
            flush_bullets()
            continue
        if line.startswith("## "):
            flush_bullets()
            if not first:
                flow.append(PageBreak())
            flow.append(Paragraph(inline(line[3:]), H2))
            flow.append(HRFlowable(width="100%", thickness=1, color=COBALT, spaceAfter=8))
            first = False
        elif line.startswith("### "):
            flush_bullets()
            flow.append(Paragraph(inline(line[4:]), H3))
        elif line.startswith("# "):
            flow.append(Paragraph(inline(line[2:]), H1))
        elif line.lstrip().startswith("- "):
            bullets.append(inline(line.lstrip()[2:]))
        elif line.lstrip().startswith("> "):
            flush_bullets()
            flow.append(Paragraph(inline(line.lstrip()[2:]), QUOTE))
        elif re.match(r"^\d+\.\s", line.lstrip()):
            bullets.append(inline(re.sub(r"^\d+\.\s", "", line.lstrip())))
        else:
            flow.append(Paragraph(inline(line), BODY))

    flush_bullets()
    flush_table()

    doc = SimpleDocTemplate(str(OUT), pagesize=A4, leftMargin=20 * mm, rightMargin=20 * mm,
                            topMargin=16 * mm, bottomMargin=16 * mm,
                            title="Proofline — Round 2 Submission",
                            author="Team syedsuhailahamed.m26")

    def footer(canv, d):
        canv.saveState()
        canv.setFont("Helvetica", 7.5)
        canv.setFillColor(MUTED)
        canv.drawString(20 * mm, 10 * mm, "Proofline — Round 2 submission · team syedsuhailahamed.m26")
        canv.drawRightString(A4[0] - 20 * mm, 10 * mm, f"{d.page}")
        canv.restoreState()

    doc.build(flow, onFirstPage=footer, onLaterPages=footer)
    print(f"wrote {OUT} ({OUT.stat().st_size // 1024} KB)")


if __name__ == "__main__":
    sys.exit(build())
