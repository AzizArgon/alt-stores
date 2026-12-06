"""Open the built docx in Microsoft Word: update the table of contents and fields, save,
export PDF and (with --png) render every page to pages/NNN.png for a visual check.

--predef: make the pre-defense copy from the finished full thesis: the same title, annotation
and full table of contents (frozen as text, with the full work's page numbers), the body cut
right before chapter II. Run it after the full build."""
import sys
from pathlib import Path

import win32com.client

HERE = Path(__file__).resolve().parent
DOCS = HERE.parents[1] / "документы" / "Реферат"
FULL = DOCS / "ALT_STORES_VKR.docx"
PREDEF = "--predef" in sys.argv
NAME = "Предзащита" if PREDEF else "ALT_STORES_VKR"
DOCX = DOCS / f"{NAME}.docx"
PDF = DOCS / f"{NAME}.pdf"
CUT_AT = "ГЛАВА II."  # the pre-defense copy ends right before this heading


def word_update():
    word = win32com.client.DispatchEx("Word.Application")
    word.Visible = False
    word.DisplayAlerts = 0
    try:
        doc = word.Documents.Open(str(DOCX))
        doc.Fields.Update()
        for t in doc.TablesOfContents:
            t.Update()
        doc.Repaginate()
        for t in doc.TablesOfContents:
            t.Update()
        pages = doc.ComputeStatistics(2)  # wdStatisticPages
        doc.Save()
        doc.ExportAsFixedFormat(str(PDF), 17)  # wdExportFormatPDF
        doc.Close(False)
    finally:
        word.Quit()
    return pages


def make_predef():
    word = win32com.client.DispatchEx("Word.Application")
    word.Visible = False
    word.DisplayAlerts = 0
    try:
        doc = word.Documents.Open(str(FULL), ReadOnly=True)
        for t in doc.TablesOfContents:
            t.Range.Fields.Unlink()  # keep the full contents as plain text, never recomputed
        start = next(p.Range.Start for p in doc.Paragraphs  # the heading itself, not its line in the contents
                     if p.OutlineLevel == 1 and p.Range.Text.startswith(CUT_AT))
        doc.Range(start, doc.Content.End).Delete()
        pages = doc.ComputeStatistics(2)
        doc.SaveAs2(str(DOCX), 16)  # wdFormatDocumentDefault
        doc.ExportAsFixedFormat(str(PDF), 17)
        doc.Close(False)
    finally:
        word.Quit()
    return pages


def render_png():
    import fitz
    out = HERE / "pages"
    out.mkdir(exist_ok=True)
    for old in out.glob("*.png"):
        old.unlink()
    pdf = fitz.open(PDF)
    for i, page in enumerate(pdf, 1):
        page.get_pixmap(dpi=70).save(out / f"{i:03d}.png")
    return len(pdf)


if __name__ == "__main__":
    print("pages:", make_predef() if PREDEF else word_update())
    if "--png" in sys.argv:
        print("png:", render_png(), "->", HERE / "pages")


def contact_sheets(per_row=5, rows=2, width=300):
    """pages/sheet_NN.png: pages side by side (5x2) for a quick look."""
    from PIL import Image
    files = sorted((HERE / "pages").glob("[0-9]*.png"))
    per = per_row * rows
    for s in range(0, len(files), per):
        imgs = [Image.open(f) for f in files[s:s + per]]
        h = int(imgs[0].height * width / imgs[0].width)
        sheet = Image.new("RGB", (per_row * (width + 6), rows * (h + 6)), "gray")
        for k, im in enumerate(imgs):
            sheet.paste(im.resize((width, h)), ((k % per_row) * (width + 6), (k // per_row) * (h + 6)))
        sheet.save(HERE / "pages" / f"sheet_{s // per + 1:02d}.png")


if __name__ == "__main__" and "--png" in sys.argv:
    contact_sheets()
