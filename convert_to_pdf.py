#!/usr/bin/env python3
"""
convert_to_pdf.py
Converts all supported files in the current directory to PDF,
saves them in a ./PDF subfolder, and writes a conversion report.

Supported formats:
  - Text-based : .txt, .md, .py, .js, .ts, .html, .css, .json,
                  .xml, .csv, .yaml, .yml, .ini, .cfg, .sh, .bat,
                  .java, .c, .cpp, .h, .rb, .go, .rs, .swift, .kt
  - Images     : .png, .jpg, .jpeg, .gif, .bmp, .webp, .tiff
  - PDF        : .pdf  (copied as-is)
  - Office     : .docx, .xlsx, .pptx, .odt, .ods, .odp
                 (requires LibreOffice: `sudo apt install libreoffice`)
"""

import os
import sys
import shutil
from pathlib import Path

# ── third-party imports (install with pip if missing) ────────────────────────
try:
    from reportlab.lib.pagesizes import A4
    from reportlab.lib.styles import getSampleStyleSheet, ParagraphStyle
    from reportlab.lib.units import mm
    from reportlab.platypus import SimpleDocTemplate, Paragraph, Spacer
    from reportlab.lib.enums import TA_LEFT
except ImportError:
    sys.exit("Missing dependency: pip install reportlab")

try:
    from PIL import Image as PILImage
except ImportError:
    sys.exit("Missing dependency: pip install Pillow")

try:
    from pypdf import PdfWriter, PdfReader
except ImportError:
    sys.exit("Missing dependency: pip install pypdf")

import subprocess
import tempfile

# ── constants ─────────────────────────────────────────────────────────────────
TEXT_EXTENSIONS = {
    ".txt", ".md", ".py", ".js", ".ts", ".html", ".htm", ".css",
    ".json", ".xml", ".csv", ".yaml", ".yml", ".ini", ".cfg",
    ".sh", ".bat", ".java", ".c", ".cpp", ".h", ".rb", ".go",
    ".rs", ".swift", ".kt", ".log", ".toml", ".tex",
}
IMAGE_EXTENSIONS = {".png", ".jpg", ".jpeg", ".gif", ".bmp", ".webp", ".tiff", ".tif"}
PDF_EXTENSION    = {".pdf"}
OFFICE_EXTENSIONS = {".docx", ".xlsx", ".pptx", ".odt", ".ods", ".odp", ".doc", ".xls", ".ppt"}

OUTPUT_DIR   = Path("PDF")
REPORT_FILE  = Path("conversion_report.txt")


# ── helpers ───────────────────────────────────────────────────────────────────

def text_to_pdf(src: Path, dest: Path) -> None:
    """Render a plain-text / source-code file to PDF using ReportLab."""
    content = src.read_text(encoding="utf-8", errors="replace")

    doc = SimpleDocTemplate(
        str(dest),
        pagesize=A4,
        leftMargin=15 * mm, rightMargin=15 * mm,
        topMargin=15 * mm,  bottomMargin=15 * mm,
    )
    styles = getSampleStyleSheet()
    mono = ParagraphStyle(
        "Mono",
        parent=styles["Normal"],
        fontName="Courier",
        fontSize=8,
        leading=11,
        alignment=TA_LEFT,
        wordWrap="CJK",
    )
    title_style = ParagraphStyle(
        "FileTitle",
        parent=styles["Heading2"],
        fontSize=11,
        spaceAfter=6,
    )

    story = [
        Paragraph(src.name.replace("<", "&lt;").replace(">", "&gt;"), title_style),
        Spacer(1, 4 * mm),
    ]
    for line in content.splitlines():
        safe = (line
                .replace("&", "&amp;")
                .replace("<", "&lt;")
                .replace(">", "&gt;"))
        story.append(Paragraph(safe if safe.strip() else "&nbsp;", mono))

    doc.build(story)


def image_to_pdf(src: Path, dest: Path) -> None:
    """Embed an image into a PDF page sized to the image."""
    img = PILImage.open(src).convert("RGB")
    img.save(str(dest), "PDF", resolution=150)


def copy_pdf(src: Path, dest: Path) -> None:
    """Copy an existing PDF unchanged."""
    shutil.copy2(src, dest)


def office_to_pdf(src: Path, dest: Path) -> None:
    """
    Convert Office files via LibreOffice (headless).
    Raises FileNotFoundError if LibreOffice is not installed.
    """
    lo = shutil.which("libreoffice") or shutil.which("soffice")
    if lo is None:
        raise FileNotFoundError("LibreOffice not found — install it to convert Office files.")

    with tempfile.TemporaryDirectory() as tmpdir:
        result = subprocess.run(
            [lo, "--headless", "--convert-to", "pdf",
             "--outdir", tmpdir, str(src)],
            capture_output=True, text=True, timeout=120,
        )
        if result.returncode != 0:
            raise RuntimeError(result.stderr.strip())

        # LibreOffice names the output file <stem>.pdf
        tmp_pdf = Path(tmpdir) / (src.stem + ".pdf")
        if not tmp_pdf.exists():
            raise FileNotFoundError(f"LibreOffice did not produce {tmp_pdf}")
        shutil.move(str(tmp_pdf), str(dest))


# ── main ──────────────────────────────────────────────────────────────────────

def main() -> None:
    cwd = Path.cwd()
    OUTPUT_DIR.mkdir(exist_ok=True)

    # Gather candidate files (skip the output directory and this script itself)
    candidates = sorted(
        f for f in cwd.iterdir()
        if f.is_file()
        and f.resolve() != Path(__file__).resolve()
        and f.resolve() != REPORT_FILE.resolve()
    )

    converted: list[str] = []
    skipped:   list[str] = []

    for src in candidates:
        ext  = src.suffix.lower()
        dest = OUTPUT_DIR / (src.stem + ".pdf")

        # Avoid clobbering: append a counter if the name already exists
        counter = 1
        base_dest = dest
        while dest.exists():
            dest = OUTPUT_DIR / f"{base_dest.stem}_{counter}.pdf"
            counter += 1

        try:
            if ext in PDF_EXTENSION:
                copy_pdf(src, dest)
            elif ext in TEXT_EXTENSIONS:
                text_to_pdf(src, dest)
            elif ext in IMAGE_EXTENSIONS:
                image_to_pdf(src, dest)
            elif ext in OFFICE_EXTENSIONS:
                office_to_pdf(src, dest)
            else:
                skipped.append(f"  {src.name}  (unsupported format: {ext or 'no extension'})")
                continue

            converted.append(f"  {src.name}  →  PDF/{dest.name}")
            print(f"[OK]    {src.name}")

        except Exception as exc:
            skipped.append(f"  {src.name}  (error: {exc})")
            print(f"[SKIP]  {src.name}  — {exc}")
            # Remove a partially written PDF if it was created
            if dest.exists():
                dest.unlink(missing_ok=True)

    # ── write report ──────────────────────────────────────────────────────────
    lines = []

    lines.append("=" * 60)
    lines.append("  CONVERSION REPORT")
    lines.append("=" * 60)
    lines.append("")

    lines.append("FILES SUCCESSFULLY CONVERTED:")
    lines.append("-" * 40)
    if converted:
        lines.extend(converted)
    else:
        lines.append("  (none)")
    lines.append("")
    lines.append(f"{len(converted)} file(s) were correctly converted to PDF.")
    lines.append("")

    lines.append("FILES NOT CONVERTED:")
    lines.append("-" * 40)
    if skipped:
        lines.extend(skipped)
    else:
        lines.append("  (none)")
    lines.append("")
    lines.append(f"{len(skipped)} file(s) were not converted.")
    lines.append("")
    lines.append("=" * 60)

    report_text = "\n".join(lines)
    REPORT_FILE.write_text(report_text, encoding="utf-8")

    print()
    print(report_text)
    print(f"\nReport saved to: {REPORT_FILE}")


if __name__ == "__main__":
    main()
