"""Render ALT_STORES_defense.pptx to PDF (Microsoft PowerPoint) and every slide to PNG in preview/.

Run from the repository root:  py -3.12 docs/presentation/render_preview.py
Needs Microsoft PowerPoint (Windows) and: pip install pymupdf
"""
import subprocess
import sys
from pathlib import Path

import pymupdf as fitz

HERE = Path(__file__).resolve().parent
DECK = Path(sys.argv[sys.argv.index("--deck") + 1]) if "--deck" in sys.argv else HERE.parents[1] / "документы" / "Презентация" / "ALT_STORES_defense.pptx"
PREVIEW = HERE / "preview"
PDF = DECK.with_suffix(".pdf")


def export_pdf():
    """Ask PowerPoint to save the deck as PDF (format 32 = ppSaveAsPDF), the same engine the jury will use."""
    if sys.platform != "win32":
        sys.exit("PowerPoint is needed (Windows)")
    ps = ("$pp = New-Object -ComObject PowerPoint.Application; "
          f"$p = $pp.Presentations.Open('{DECK}', -1, 0, 0); "
          f"$p.SaveAs('{PDF}', 32); $p.Close(); "
          "if ($pp.Presentations.Count -eq 0) { $pp.Quit() }")  # never close the user's open decks
    r = subprocess.run(["powershell", "-NoProfile", "-Command", ps], timeout=300, capture_output=True)
    if r.returncode or not PDF.exists():
        sys.exit("PowerPoint could not export the PDF (is PowerPoint installed? close the PDF if it is open)")


def main():
    PDF.unlink(missing_ok=True)
    export_pdf()
    PREVIEW.mkdir(exist_ok=True)
    for old in PREVIEW.glob("slide-*.png"):
        old.unlink()
    doc = fitz.open(PDF)
    for i, page in enumerate(doc, 1):
        page.get_pixmap(dpi=110).save(PREVIEW / f"slide-{i:02d}.png")
    print(f"{PDF.name}: {len(doc)} pages -> {PREVIEW}")


if __name__ == "__main__":
    main()
