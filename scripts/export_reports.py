"""Exporter le rapport Markdown et le one-pager en PDF lisibles."""

from __future__ import annotations

import re
from pathlib import Path

from reportlab.lib import colors
from reportlab.lib.enums import TA_CENTER
from reportlab.lib.pagesizes import A4
from reportlab.lib.styles import ParagraphStyle, getSampleStyleSheet
from reportlab.lib.units import mm
from reportlab.platypus import Paragraph, SimpleDocTemplate, Spacer, Table, TableStyle


ROOT = Path(__file__).resolve().parents[1]
OUT = ROOT / "output" / "pdf"
OUT.mkdir(parents=True, exist_ok=True)


def inline(text: str) -> str:
    text = re.sub(r"\[([^]]+)\]\([^)]*\)", r"\1", text)
    text = text.replace("`", "")
    text = text.replace("**", "")
    return text.replace("&", "&amp;").replace("<", "&lt;").replace(">", "&gt;")


def build(path: Path, target: Path, title: str, compact: bool = False) -> None:
    styles = getSampleStyleSheet()
    styles.add(ParagraphStyle("ReportTitle", parent=styles["Title"], alignment=TA_CENTER, fontSize=18 if not compact else 15, leading=22, spaceAfter=12))
    styles.add(ParagraphStyle("H2x", parent=styles["Heading2"], fontSize=13 if not compact else 10.5, leading=16 if not compact else 12, spaceBefore=9, spaceAfter=5, textColor=colors.HexColor("#17324d")))
    styles.add(ParagraphStyle("H3x", parent=styles["Heading3"], fontSize=10.5 if not compact else 9.5, leading=13, spaceBefore=5, spaceAfter=3))
    styles.add(ParagraphStyle("Bodyx", parent=styles["BodyText"], fontSize=8.7 if not compact else 7.7, leading=10.8 if not compact else 9.5, spaceAfter=3))
    styles.add(ParagraphStyle("Bulletx", parent=styles["BodyText"], fontSize=8.6 if not compact else 7.7, leading=10.4 if not compact else 9.5, leftIndent=11, firstLineIndent=-7, spaceAfter=1))
    styles.add(ParagraphStyle("Prex", parent=styles["Code"], fontSize=6.8 if not compact else 5.8, leading=8, backColor=colors.HexColor("#f1f4f7"), borderColor=colors.HexColor("#d0d7de"), borderWidth=0.3, borderPadding=4, spaceAfter=5))

    story = [Paragraph(inline(title), styles["ReportTitle"])]
    table_rows: list[list[str]] = []
    in_code = False
    code_lines: list[str] = []
    first_heading_skipped = False

    def flush_table() -> None:
        nonlocal table_rows
        if not table_rows:
            return
        data = [[Paragraph(inline(cell.strip()), styles["Bodyx"]) for cell in row] for row in table_rows]
        table = Table(data, repeatRows=1, hAlign="LEFT")
        table.setStyle(TableStyle([
            ("BACKGROUND", (0, 0), (-1, 0), colors.HexColor("#dce8f2")),
            ("GRID", (0, 0), (-1, -1), 0.3, colors.HexColor("#9aa9b5")),
            ("VALIGN", (0, 0), (-1, -1), "TOP"),
            ("LEFTPADDING", (0, 0), (-1, -1), 4), ("RIGHTPADDING", (0, 0), (-1, -1), 4),
            ("TOPPADDING", (0, 0), (-1, -1), 3), ("BOTTOMPADDING", (0, 0), (-1, -1), 3),
        ]))
        story.append(table)
        story.append(Spacer(1, 4))
        table_rows = []

    for raw in path.read_text(encoding="utf-8").splitlines():
        line = raw.strip()
        if line.startswith("```"):
            if in_code:
                story.append(Paragraph(inline("\n".join(code_lines)), styles["Prex"]))
                code_lines = []
            in_code = not in_code
            continue
        if in_code:
            code_lines.append(raw)
            continue
        if line.startswith("|"):
            cells = [c.strip() for c in line.strip("|").split("|")]
            if not all(set(c) <= {"-", ":", " "} for c in cells):
                table_rows.append(cells)
            continue
        flush_table()
        if not line:
            story.append(Spacer(1, 3))
        elif line.startswith("### "):
            story.append(Paragraph(inline(line[4:]), styles["H3x"]))
        elif line.startswith("## "):
            story.append(Paragraph(inline(line[3:]), styles["H2x"]))
        elif line.startswith("# "):
            if not first_heading_skipped:
                first_heading_skipped = True
            else:
                story.append(Paragraph(inline(line[2:]), styles["ReportTitle"]))
        elif line.startswith("- "):
            story.append(Paragraph("• " + inline(line[2:]), styles["Bulletx"]))
        else:
            story.append(Paragraph(inline(line), styles["Bodyx"]))
    flush_table()
    doc = SimpleDocTemplate(str(target), pagesize=A4, rightMargin=14 * mm, leftMargin=14 * mm, topMargin=10 * mm, bottomMargin=10 * mm)
    doc.build(story)


build(ROOT / "docs" / "rapport_final.md", OUT / "rapport_final_bachata_musicality_studio.pdf", "Rapport final - Bachata Musicality Studio")
build(ROOT / "docs" / "one_pager.md", OUT / "one_pager_bachata_musicality_studio.pdf", "One-pager - Bachata Musicality Studio", compact=True)
print(OUT / "rapport_final_bachata_musicality_studio.pdf")
print(OUT / "one_pager_bachata_musicality_studio.pdf")
