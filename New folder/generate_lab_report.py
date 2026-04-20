from __future__ import annotations

from pathlib import Path

from docx import Document
from docx.enum.section import WD_SECTION
from docx.enum.text import WD_ALIGN_PARAGRAPH
from docx.oxml import OxmlElement
from docx.oxml.ns import qn
from docx.shared import Inches, Pt


ROOT = Path(__file__).resolve().parent
SOURCE = ROOT / "LAB_REPORT.md"
OUTPUT = ROOT / "ECG_HRV_Lab_Report.docx"


def set_document_defaults(document: Document) -> None:
    section = document.sections[0]
    section.top_margin = Inches(1)
    section.bottom_margin = Inches(1)
    section.left_margin = Inches(1)
    section.right_margin = Inches(1)

    normal_style = document.styles["Normal"]
    normal_style.font.name = "Times New Roman"
    normal_style.font.size = Pt(12)

    for style_name, size in [("Title", 20), ("Heading 1", 15), ("Heading 2", 13)]:
        style = document.styles[style_name]
        style.font.name = "Times New Roman"
        style.font.size = Pt(size)
        style.font.bold = True


def add_page_number(paragraph) -> None:
    run = paragraph.add_run()
    fld_char_begin = OxmlElement("w:fldChar")
    fld_char_begin.set(qn("w:fldCharType"), "begin")

    instr_text = OxmlElement("w:instrText")
    instr_text.set(qn("xml:space"), "preserve")
    instr_text.text = "PAGE"

    fld_char_end = OxmlElement("w:fldChar")
    fld_char_end.set(qn("w:fldCharType"), "end")

    run._r.append(fld_char_begin)
    run._r.append(instr_text)
    run._r.append(fld_char_end)


def build_document(markdown_text: str) -> Document:
    lines = markdown_text.splitlines()
    document = Document()
    set_document_defaults(document)

    title = ""
    cover_lines: list[str] = []
    body_start = 0

    for index, line in enumerate(lines):
        if line.startswith("# "):
            title = line[2:].strip()
            body_start = index + 1
            break

    for index in range(body_start, len(lines)):
        line = lines[index]
        if line.startswith("## "):
            body_start = index
            break
        if line.strip():
            cover_lines.append(line.strip())

    if title:
        para = document.add_paragraph(style="Title")
        para.alignment = WD_ALIGN_PARAGRAPH.CENTER
        para.add_run(title)

    for item in cover_lines:
        para = document.add_paragraph()
        para.alignment = WD_ALIGN_PARAGRAPH.CENTER
        run = para.add_run(item)
        run.font.name = "Times New Roman"
        run.font.size = Pt(12)

    document.add_page_break()

    current_paragraph_lines: list[str] = []

    def flush_paragraph() -> None:
        nonlocal current_paragraph_lines
        if not current_paragraph_lines:
            return
        paragraph = document.add_paragraph(" ".join(current_paragraph_lines))
        paragraph.alignment = WD_ALIGN_PARAGRAPH.JUSTIFY
        current_paragraph_lines = []

    for line in lines[body_start:]:
        stripped = line.strip()
        if not stripped:
            flush_paragraph()
            continue

        if stripped.startswith("## "):
            flush_paragraph()
            document.add_paragraph(stripped[3:].strip(), style="Heading 1")
            continue

        if stripped.startswith("### "):
            flush_paragraph()
            document.add_paragraph(stripped[4:].strip(), style="Heading 2")
            continue

        if stripped.startswith("- "):
            flush_paragraph()
            document.add_paragraph(stripped[2:].strip(), style="List Bullet")
            continue

        numbered_prefix = stripped.split(". ", 1)
        if len(numbered_prefix) == 2 and numbered_prefix[0].isdigit():
            flush_paragraph()
            document.add_paragraph(numbered_prefix[1].strip(), style="List Number")
            continue

        current_paragraph_lines.append(stripped)

    flush_paragraph()

    for section in document.sections:
        footer = section.footer.paragraphs[0]
        footer.alignment = WD_ALIGN_PARAGRAPH.CENTER
        add_page_number(footer)

    return document


def main() -> None:
    markdown_text = SOURCE.read_text(encoding="utf-8")
    document = build_document(markdown_text)
    document.save(OUTPUT)
    print(f"Created: {OUTPUT}")


if __name__ == "__main__":
    main()
