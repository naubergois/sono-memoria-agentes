#!/usr/bin/env python3
"""Regenerate Cover_Letter.docx and Cover_Letter.pdf from paper/cover_letter_IF.md.

Pure local Python (python-docx + reportlab with Times New Roman TTFs), no pandoc or
LibreOffice needed. Verifies both outputs by re-opening them after writing.
"""
from pathlib import Path
import re
import xml.sax.saxutils as sx

from docx import Document
from docx.shared import Pt, Inches
from reportlab.lib.pagesizes import letter
from reportlab.lib.styles import ParagraphStyle
from reportlab.lib.units import inch
from reportlab.pdfbase import pdfmetrics
from reportlab.pdfbase.ttfonts import TTFont
from reportlab.pdfbase.pdfmetrics import registerFontFamily
from reportlab.platypus import SimpleDocTemplate, Paragraph, Spacer
from pypdf import PdfReader

HERE = Path(__file__).resolve().parent
SRC = HERE.parent / "cover_letter_IF.md"
OUT_DOCX = HERE / "Cover_Letter.docx"
OUT_PDF = HERE / "Cover_Letter.pdf"


def clean(text: str) -> str:
    return text.replace("--", "–").strip()


def inline_runs(text: str):
    """Yield (chunk_text, bold, italic) for **bold** and *italic* markers."""
    text = clean(text)
    token_re = re.compile(r"(\*\*.+?\*\*|\*[^*]+?\*)")
    for part in token_re.split(text):
        if not part:
            continue
        if part.startswith("**") and part.endswith("**"):
            yield part[2:-2], True, False
        elif part.startswith("*") and part.endswith("*"):
            yield part[1:-1], False, True
        else:
            yield part, False, False


def parse_blocks(md_text: str):
    blocks = []
    for raw in md_text.splitlines():
        line = raw.strip()
        if not line:
            continue
        if line.startswith("## "):
            blocks.append(("h2", line[3:]))
        elif line.startswith("# "):
            blocks.append(("h1", line[2:]))
        elif re.match(r"^\d+\.\s+", line):
            num, body = re.match(r"^(\d+)\.\s+(.*)$", line).groups()
            blocks.append(("num", (num, body)))
        elif line.startswith("- "):
            blocks.append(("bullet", line[2:]))
        else:
            blocks.append(("p", line))
    return blocks


def build_docx(blocks):
    doc = Document()
    for section in doc.sections:
        section.top_margin = Inches(1)
        section.bottom_margin = Inches(1)
        section.left_margin = Inches(1)
        section.right_margin = Inches(1)
    normal = doc.styles["Normal"]
    normal.font.name = "Times New Roman"
    normal.font.size = Pt(11)
    normal.paragraph_format.space_after = Pt(6)
    normal.paragraph_format.line_spacing = 1.15
    for sname, size in (("Heading 1", 14), ("Heading 2", 12)):
        st = doc.styles[sname]
        st.font.name = "Times New Roman"
        st.font.size = Pt(size)
        st.font.bold = True
    for sname in ("List Number", "List Bullet"):
        doc.styles[sname].font.name = "Times New Roman"
        doc.styles[sname].font.size = Pt(11)

    def fill(p, content):
        for chunk, b, i in inline_runs(content):
            r = p.add_run(chunk)
            r.bold = b
            r.italic = i

    for kind, payload in blocks:
        if kind == "h1":
            p = doc.add_paragraph(style="Heading 1")
            fill(p, payload)
        elif kind == "h2":
            p = doc.add_paragraph(style="Heading 2")
            fill(p, payload)
        elif kind == "num":
            _, body = payload
            p = doc.add_paragraph(style="List Number")
            fill(p, body)
        elif kind == "bullet":
            p = doc.add_paragraph(style="List Bullet")
            fill(p, payload)
        else:
            p = doc.add_paragraph(style="Normal")
            fill(p, payload)
    doc.save(OUT_DOCX)


def build_pdf(blocks):
    font_dir = Path("/System/Library/Fonts/Supplemental")
    pdfmetrics.registerFont(TTFont("Times New Roman", str(font_dir / "Times New Roman.ttf")))
    pdfmetrics.registerFont(TTFont("Times New Roman-Bold", str(font_dir / "Times New Roman Bold.ttf")))
    pdfmetrics.registerFont(TTFont("Times New Roman-Italic", str(font_dir / "Times New Roman Italic.ttf")))
    pdfmetrics.registerFont(TTFont("Times New Roman-BoldItalic", str(font_dir / "Times New Roman Bold Italic.ttf")))
    registerFontFamily(
        "Times New Roman",
        normal="Times New Roman",
        bold="Times New Roman-Bold",
        italic="Times New Roman-Italic",
        boldItalic="Times New Roman-BoldItalic",
    )
    base = dict(fontName="Times New Roman", fontSize=11, leading=14.5, spaceAfter=6)
    def mk_style(name, **over):
        params = dict(base)
        params.update(over)
        return ParagraphStyle(name, **params)

    styles = {
        "h1": mk_style("h1", fontSize=14, leading=18, spaceBefore=0, spaceAfter=10),
        "h2": mk_style("h2", fontSize=12, leading=15.5, spaceBefore=10, spaceAfter=6, keepWithNext=True),
        "p": mk_style("p", alignment=4),
        "bullet": mk_style("bullet", leftIndent=18, firstLineIndent=-12),
        "num": mk_style("num", leftIndent=20, firstLineIndent=-20),
    }

    def to_xml(content):
        out = []
        for chunk, b, i in inline_runs(content):
            esc = sx.escape(chunk)
            if b and i:
                esc = f"<b><i>{esc}</i></b>"
            elif b:
                esc = f"<b>{esc}</b>"
            elif i:
                esc = f"<i>{esc}</i>"
            out.append(esc)
        return "".join(out)

    story = []
    for kind, payload in blocks:
        if kind == "num":
            num, body = payload
            story.append(Paragraph(f"{num}.&nbsp;&nbsp;{to_xml(body)}", styles["num"]))
        elif kind == "bullet":
            story.append(Paragraph(f"•&nbsp;&nbsp;{to_xml(payload)}", styles["bullet"]))
        else:
            story.append(Paragraph(to_xml(payload), styles[kind]))
    doc = SimpleDocTemplate(
        str(OUT_PDF),
        pagesize=letter,
        leftMargin=inch,
        rightMargin=inch,
        topMargin=inch,
        bottomMargin=inch,
        title="Cover Letter - Information Fusion",
        author="Francisco Nauber Bernardo Gois et al.",
    )
    doc.build(story)


def main():
    blocks = parse_blocks(SRC.read_text(encoding="utf-8"))
    build_docx(blocks)
    build_pdf(blocks)

    # Verify by re-opening both generated files
    d = Document(str(OUT_DOCX))
    docx_text = "\n".join(p.text for p in d.paragraphs)
    assert "Losada, Parapar and Barreiro" in docx_text
    assert "Q7. Have parts of this work been published" in docx_text
    assert "12 of the 49 references" in docx_text
    r = PdfReader(str(OUT_PDF))
    pdf_text = "\n".join(page.extract_text() or "" for page in r.pages)
    assert "Losada" in pdf_text and "Q7." in pdf_text and "12 of the 49 references" in pdf_text
    print(f"OK docx paragraphs={len(d.paragraphs)}; pdf pages={len(r.pages)}")
    print("PDF size bytes:", OUT_PDF.stat().st_size, "| DOCX size bytes:", OUT_DOCX.stat().st_size)


if __name__ == "__main__":
    main()
