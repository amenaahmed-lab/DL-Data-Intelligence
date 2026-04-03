"""Convert DL_EPAs_Revised.md to a formatted .docx file."""
import re
from docx import Document
from docx.shared import Pt, Inches, RGBColor
from docx.enum.text import WD_ALIGN_PARAGRAPH
from docx.enum.table import WD_TABLE_ALIGNMENT
from docx.oxml.ns import qn

INPUT = r"c:\Users\HP\Desktop\DL-Data-Intelligence\DL_EPAs_Revised.md"
OUTPUT = r"c:\Users\HP\Desktop\DL-Data-Intelligence\DL_EPAs_Revised.docx"

doc = Document()

# -- Style setup --
style = doc.styles["Normal"]
style.font.name = "Calibri"
style.font.size = Pt(10)
style.paragraph_format.space_after = Pt(4)
style.paragraph_format.space_before = Pt(2)

for level in range(1, 4):
    hs = doc.styles[f"Heading {level}"]
    hs.font.name = "Calibri"
    hs.font.color.rgb = RGBColor(0x1A, 0x1A, 0x2E)
    if level == 1:
        hs.font.size = Pt(18)
    elif level == 2:
        hs.font.size = Pt(14)
    else:
        hs.font.size = Pt(11)


def add_table_from_rows(rows):
    """Add a formatted table to the document."""
    if not rows:
        return
    ncols = max(len(r) for r in rows)
    # Pad rows to same length
    for r in rows:
        while len(r) < ncols:
            r.append("")
    tbl = doc.add_table(rows=len(rows), cols=ncols)
    tbl.style = "Light Grid Accent 1"
    tbl.alignment = WD_TABLE_ALIGNMENT.LEFT
    for i, row_data in enumerate(rows):
        for j, cell_text in enumerate(row_data):
            cell = tbl.cell(i, j)
            cell.text = cell_text.strip()
            for paragraph in cell.paragraphs:
                paragraph.paragraph_format.space_after = Pt(1)
                paragraph.paragraph_format.space_before = Pt(1)
                for run in paragraph.runs:
                    run.font.size = Pt(9)
                    run.font.name = "Calibri"
                    if i == 0:
                        run.bold = True
    doc.add_paragraph()  # spacer


def parse_table_block(lines):
    """Parse markdown table lines into list of lists."""
    rows = []
    for line in lines:
        line = line.strip()
        if line.startswith("|") and not re.match(r"^\|[\s\-:|]+\|$", line):
            cells = [c.strip() for c in line.split("|")]
            # Remove empty first/last from leading/trailing pipes
            if cells and cells[0] == "":
                cells = cells[1:]
            if cells and cells[-1] == "":
                cells = cells[:-1]
            rows.append(cells)
    return rows


with open(INPUT, "r", encoding="utf-8") as f:
    md = f.read()

lines = md.split("\n")
i = 0
while i < len(lines):
    line = lines[i]
    stripped = line.strip()

    # Skip empty lines
    if not stripped:
        i += 1
        continue

    # Horizontal rule
    if stripped == "---":
        doc.add_paragraph()  # visual break
        i += 1
        continue

    # Headings
    if stripped.startswith("# ") and not stripped.startswith("## "):
        doc.add_heading(stripped[2:], level=1)
        i += 1
        continue
    if stripped.startswith("## "):
        doc.add_heading(stripped[3:], level=2)
        i += 1
        continue
    if stripped.startswith("### "):
        doc.add_heading(stripped[4:], level=3)
        i += 1
        continue

    # Table block
    if stripped.startswith("|"):
        table_lines = []
        while i < len(lines) and lines[i].strip().startswith("|"):
            table_lines.append(lines[i])
            i += 1
        rows = parse_table_block(table_lines)
        if rows:
            add_table_from_rows(rows)
        continue

    # Italic note (*Note:... or *This EPA...*)
    if stripped.startswith("*") and stripped.endswith("*"):
        p = doc.add_paragraph()
        run = p.add_run(stripped.strip("*"))
        run.italic = True
        run.font.size = Pt(9)
        run.font.color.rgb = RGBColor(0x55, 0x55, 0x55)
        i += 1
        continue

    # Bold line (**text**)
    if stripped.startswith("**") and stripped.endswith("**"):
        p = doc.add_paragraph()
        run = p.add_run(stripped.strip("*"))
        run.bold = True
        i += 1
        continue

    # Bullet points
    if stripped.startswith("- "):
        p = doc.add_paragraph(stripped[2:], style="List Bullet")
        p.paragraph_format.space_after = Pt(2)
        for run in p.runs:
            run.font.size = Pt(10)
        i += 1
        continue

    # Regular paragraph — handle inline bold/italic
    text = stripped
    p = doc.add_paragraph()
    # Split on bold markers
    parts = re.split(r"(\*\*.*?\*\*)", text)
    for part in parts:
        if part.startswith("**") and part.endswith("**"):
            run = p.add_run(part[2:-2])
            run.bold = True
        else:
            p.add_run(part)
    i += 1

doc.save(OUTPUT)
print(f"Saved to {OUTPUT}")
