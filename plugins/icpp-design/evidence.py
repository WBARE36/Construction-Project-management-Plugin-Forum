"""Read a selected source locally before a guided ICPP review."""
import argparse
import csv
from hashlib import sha256
from importlib.metadata import version
import json
from pathlib import Path
import platform
import sys
from zipfile import ZipFile

LIMIT = 32 * 1024 * 1024


def read_source(path):
    if path.is_symlink() or not path.is_file() or not 0 < path.stat().st_size <= LIMIT:
        raise ValueError("Select a regular, nonempty file of at most 32 MiB.")
    fingerprint = sha256(path.read_bytes()).hexdigest()
    result = dict(source=path.name, sha256=fingerprint, python=platform.python_version(),
                  libraries=[], evidence=[], gaps=[])
    ext = path.suffix.lower()

    def add(place, value):
        if len(result["evidence"]) >= 10000 or len(value) > 50000:
            raise ValueError("Split this source into smaller sections.")
        if value.strip():
            result["evidence"].append(dict(location=place, text=value))

    def used(*names):
        result["libraries"].extend(f"{name} {version(name)}" for name in names)

    def visual(image, place):
        import numpy as np
        from scipy import ndimage
        if image.width * image.height > 28000000:
            raise ValueError("Supply an image below 28 megapixels.")
        image = image.convert("L")
        image.thumbnail((1024, 1024))
        a = np.asarray(image, dtype=np.float32)
        edges = np.hypot(ndimage.sobel(a, 0), ndimage.sobel(a, 1))
        add(place, f"Mean edge strength {edges.mean():.2f}. Image detail only. Verify visible conditions on site.")

    if ext in (".docx", ".xlsx"):
        with ZipFile(path) as z:
            if sum(i.file_size for i in z.infolist()) > 64 * 1024 * 1024:
                raise ValueError("Split the office document into smaller files.")
    if ext == ".csv":
        result["libraries"].append("csv")
        with path.open(encoding="utf-8-sig", newline="") as f:
            for i, row in enumerate(csv.reader(f, strict=True), 1):
                add(f"Record {i}", " | ".join(row))
    elif ext in (".txt", ".md"):
        result["libraries"].append("pathlib")
        for i, line in enumerate(path.read_text(encoding="utf-8-sig").splitlines(), 1):
            add(f"Line {i}", line)
    elif ext == ".xlsx":
        import openpyxl
        used("openpyxl")
        book = openpyxl.load_workbook(path, read_only=True, data_only=False, keep_links=False)
        try:
            for sheet in book:
                if sheet.sheet_state != "visible":
                    result["gaps"].append("Skipped hidden sheet " + sheet.title)
                    continue
                if (sheet.max_row or 0) > 10000 or (sheet.max_column or 0) > 256:
                    raise ValueError("Split the sheet into smaller ranges.")
                for i, row in enumerate(sheet.iter_rows(), 1):
                    if any(c.data_type in ("e","f") for c in row):
                        result["gaps"].append(f"{sheet.title} row {i} contains a formula or error. Export verified values.")
                        continue
                    add(f"{sheet.title} row {i}", " | ".join(str(c.value) for c in row if c.value is not None))
        finally:
            book.close()
    elif ext == ".docx":
        from docx import Document
        used("python-docx")
        doc = Document(path)
        for i, p in enumerate(doc.paragraphs, 1):
            add(f"Paragraph {i}", p.text)
        for n, table in enumerate(doc.tables, 1):
            for i, row in enumerate(table.rows, 1):
                add(f"Table {n} row {i}", " | ".join(c.text for c in row.cells))
    elif ext in (".jpg", ".jpeg", ".png"):
        from PIL import Image, ImageOps
        used("Pillow", "numpy", "scipy")
        with Image.open(path) as im:
            if im.width * im.height > 28000000:
                raise ValueError("Supply an image below 28 megapixels.")
            visual(ImageOps.exif_transpose(im), "Image 1")
        result["gaps"].append("Visual inspection required. No hazard or safety conclusion.")
    elif ext == ".pdf":
        import pdfplumber
        used("pdfplumber", "Pillow", "numpy", "scipy")
        with pdfplumber.open(path) as doc:
            if len(doc.pages) > 50:
                raise ValueError("Split the PDF into sections of 50 pages or fewer.")
            for i, page in enumerate(doc.pages, 1):
                label = f"Page {i}"
                content = page.extract_text() or ""
                add(label, content)
                visual(page.to_image(width=max(1, int(1200*page.width/max(page.width,page.height)))).original, label)
                if not content.strip():
                    result["gaps"].append(label+" requires OCR and verification against the drawing.")
                page.close()
    else:
        raise ValueError("Export as CSV, XLSX, DOCX, PDF, PNG, JPEG or plain text.")
    if not result["evidence"]:
        result["gaps"].append("No usable evidence recovered.")
    if sha256(path.read_bytes()).hexdigest() != fingerprint:
        raise ValueError("Source changed during processing.")
    return result


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("file", type=Path)
    args = parser.parse_args()
    try:
        report = read_source(args.file)
    except Exception as exc:
        print(json.dumps(dict(source=args.file.name, status="blocked", error=str(exc)[:240])))
        sys.exit(2)
    report["status"] = "partial" if report["gaps"] else "read"
    print(json.dumps(report, ensure_ascii=True))
