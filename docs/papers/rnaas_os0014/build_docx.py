"""Build the Word manuscript for the AAS submission system from the Markdown draft.
usage (repo root): uv run --with python-docx python docs/papers/rnaas_os0014/build_docx.py"""
import re

from docx import Document
from docx.enum.text import WD_ALIGN_PARAGRAPH
from docx.shared import Inches, Pt

D = "docs/papers/rnaas_os0014/"
OUT = D + "Shortz_OS-0014_occultation_RNAAS.docx"
src = open("docs/papers/RNAAS_OS-0014_draft.md").read().split("\n", 1)[1]  # drop the DRAFT line
doc = Document()
doc.styles["Normal"].font.name = "Times New Roman"
doc.styles["Normal"].font.size = Pt(12)


def para(text, bold=False, align=None):
    p = doc.add_paragraph()
    for i, part in enumerate(re.split(r"\*\*(.+?)\*\*", text)):
        if part:
            p.add_run(part).bold = bold or i % 2 == 1
    if align:
        p.alignment = align
    return p


body, refs = src.split("## References")
blocks = [" ".join(b.split()) for b in re.split(r"\n\s*\n", body) if b.strip()]
title_done = False
for b in blocks:
    if b == "---" or b.startswith("![") or b.startswith("*The text below"):
        continue
    if not title_done and b.startswith("**") and b.endswith("**"):
        para(b.strip("*"), bold=True, align=WD_ALIGN_PARAGRAPH.CENTER)
        title_done = True
    elif b.startswith("Alan Shortz") or b.startswith("¹"):
        para(b, align=WD_ALIGN_PARAGRAPH.CENTER)
    elif b.startswith("## "):
        para(b[3:].upper(), bold=True, align=WD_ALIGN_PARAGRAPH.CENTER if b[3:] == "Abstract" else None)
    elif b.startswith("**Figure 1.**"):
        doc.add_picture(D + "figure1.png", width=Inches(6.5))
        para(b)
    else:
        para(b)
para("REFERENCES", bold=True)
for ln in refs.strip().split("\n"):
    if ln.strip():
        para(ln.strip())
doc.save(OUT)
print("written", OUT, len(doc.paragraphs), "paragraphs")
