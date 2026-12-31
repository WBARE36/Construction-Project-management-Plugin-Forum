"""Text anchors and image cues on non-destructive review copies."""
import csv
from io import BytesIO, StringIO
import re
import shutil
import subprocess

import numpy as np
import pdfplumber
from PIL import Image, ImageOps
from scipy import ndimage

from .sheets import extract

IMAGE = {".png", ".jpg", ".jpeg"}
SIGNS = {"danger", "warning", "caution", "hazard", "unsafe", "restricted", "ppe", "fall"}
MAX_PIXELS = 28_000_000


def ocr(image):
    path = shutil.which("tesseract")
    if not path:
        return [], "OCR unavailable. Install Tesseract with English data."
    data = BytesIO()
    image.save(data, format="PNG")
    try:
        proc = subprocess.run([path, "stdin", "stdout", "-l", "eng", "--psm", "6", "tsv"],
                              input=data.getvalue(), capture_output=True, timeout=35)
    except (OSError, subprocess.TimeoutExpired):
        return [], "OCR could not run. Read the original."
    if proc.returncode:
        return [], "OCR failed. Check Tesseract and English language data."
    words = []
    for r in csv.DictReader(StringIO(proc.stdout.decode(errors="replace")), delimiter="\t", quoting=csv.QUOTE_NONE):
        if r.get("text", "").strip() and float(r["conf"]) >= 0:
            x, y, w, h = [int(r[k]) for k in ("left", "top", "width", "height")]
            words.append((r["text"], (x, y, x+w, y+h), round(float(r["conf"]), 1)))
    return words, "" if words else "OCR returned no readable text. Inspect the original."


def features(image):
    copy = image.copy()
    copy.thumbnail((900, 900))
    rgb = np.asarray(copy, dtype=np.float32)
    gray = np.asarray(copy.convert("L"), dtype=np.float32)
    grad = np.hypot(ndimage.sobel(gray, 0), ndimage.sobel(gray, 1))
    r, g, b = rgb.transpose(2, 0, 1)
    red = (r > 130) & (r > g * 1.7) & (r > b * 1.6)
    label, _ = ndimage.label(ndimage.binary_closing(red, iterations=3))
    regions = []
    for ys, xs in ndimage.find_objects(label):
        width, height = xs.stop - xs.start, ys.stop - ys.start
        if (width * height > red.size * 0.018 and 0.5 < width / height < 10
                and red[ys, xs].mean() > 0.44):
            regions.append([xs.start / copy.width, ys.start / copy.height,
                            xs.stop / copy.width, ys.stop / copy.height])
    edge = round(float(100 * (grad > 90).mean()), 2)
    return {"edge_pct": edge, "contrast": round(float(gray.std()), 2),
            "red_regions": len(regions), "low_detail": bool(edge < 0.2 or gray.std() < 12)}, regions


def inspect(image, words, ids, vision, native=False, drawing=False):
    stats, regions = features(image)
    problem = ""
    if not native:
        words, problem = ocr(image)
    stats["words"] = words[:25000]
    stats["reading"] = "PDF text" if native else ("Incomplete OCR" if problem else "OCR")
    marks, present = [], set()
    words = words[:25000]
    for word, box, score in words:
        w = word.strip("()[]{}.,:;!?").casefold()
        key = ids.get(w)
        sign = vision and w in SIGNS
        code = drawing and not key and bool(re.fullmatch(r"(?:[a-z]{1,5}[-.]\d{2,6}[a-z]?|[pc]\d{2})", w))
        if not (key or sign or code):
            continue
        coords = [max(0.0, min(1.0, a/b)) for a, b in zip(box, image.size * 2)]
        if coords[2] <= coords[0] or coords[3] <= coords[1]:
            continue
        if key and (native or score >= 75):
            present.add(key)
        text = ("Confirm warning text on site" if sign else "Locate record reference")
        if code:
            text = "Possible identifier. Confirm it against the issue register."
        if score is not None and score < 75:
            text = "Low confidence. Read the original"
        marks.append({"box": coords, "label": word[:80], "kind": "Warning text" if sign else ("Candidate ID" if code else "Record"),
                      "method": "PDF text" if native else "Tesseract", "score": score,
                      "note": text, "ref": key if key in present else ""})
    if vision and not native:
        for box in regions[:3]:
            if not any(box[0] <= (m["box"][0]+m["box"][2])/2 <= box[2]
                       and box[1] <= (m["box"][1]+m["box"][3])/2 <= box[3] for m in marks):
                marks.append({"box": box, "label": "Red region", "kind": "Colour cue",
                              "method": "SciPy components", "score": None, "ref": "",
                              "note": "Inspect the region. Colour alone cannot establish danger."})
    if len(marks) > 30:
        problem += " More than 30 anchors. Split the sheet for full markup."
    text = " ".join(w[0] for w in words)
    return image, text, stats, marks[:30], sorted(present), problem.strip()


def pages(path, ids, vision, drawing=False):
    if path.suffix.casefold() in IMAGE:
        with Image.open(path) as raw:
            if raw.width*raw.height > MAX_PIXELS:
                raise ValueError("image exceeds 28 megapixels")
            im = ImageOps.exif_transpose(raw).convert("RGB")
            im.thumbnail((2800, 2800))
            yield inspect(im, [], ids, vision, drawing=drawing)
    else:
        with pdfplumber.open(path) as doc:
            if len(doc.pages) > 50:
                raise ValueError("split PDF into batches of at most 50 pages")
            for page in doc.pages:
                resolution = min(170, 2800 * 72 / max(page.width, page.height))
                im = page.to_image(resolution=resolution, antialias=True, force_mediabox=True).original.convert("RGB")
                sx, sy = im.width / page.width, im.height / page.height
                x0, top = page.bbox[:2]
                words = [(w["text"], ((w["x0"]-x0)*sx, (w["top"]-top)*sy,
                                      (w["x1"]-x0)*sx, (w["bottom"]-top)*sy), None)
                         for w in extract(page)]
                if len(words) > 25000:
                    raise ValueError("split dense sheet with over 25,000 words")
                yield inspect(im, words, ids, vision, bool(words), drawing=drawing)
                page.close()
