"""Draw two fictional fixtures without photos or client data."""
from pathlib import Path
import io
from reportlab.pdfgen.canvas import Canvas
from reportlab.lib.colors import HexColor
import pdfplumber

TARGET = Path(__file__).resolve().parents[1] / "examples" / "cedar-quay"
NAVY, BLUE, GREY = "#182E3E", "#077C85", "#8DA3AA"


def label(x, y, s, size=12, color=NAVY, face="Times-Bold"):
    c.setFillColor(HexColor(color))
    c.setFont(face, size)
    c.drawString(x, y, s)


def box(x, y, w, h, color):
    c.setFillColor(HexColor(color))
    c.rect(x, y, w, h, fill=1, stroke=0)


if __name__ == "__main__":
    c = Canvas(str(TARGET / "Corridor-C.pdf"), pagesize=(900, 650), invariant=1)
    c.setTitle("Cedar Quay Clinic / Training sheet")
    c.setAuthor("ICPP / Wahid Billah")
    label(38, 608, "CEDAR QUAY CLINIC", 20)
    label(641, 610, "TRAINING ONLY   /   NO SCALE", 13, BLUE)
    box(38, 590, 820, 2, NAVY)
    for k, x in enumerate((100, 335, 570, 805)):
        c.setStrokeColor(HexColor(GREY))
        c.setDash(7, 5)
        c.line(x, 114, x, 550)
        c.setDash()
        c.circle(x, 560, 12)
        label(x-3, 556, str(k+1), 11)
    for y in (139, 306, 418, 520):
        box(97, y, 712, 5, NAVY)
        for x in (100, 335, 570, 805):
            box(x-8, y-7, 16, 18, NAVY)
    for x in (100, 335, 570, 805):
        for y in (140, 420):
            box(x-2, y, 5, 168 if y == 140 else 100, NAVY)
    for x, s in [(169,"Treatment 01"),(401,"Treatment 02"),(648,"Treatment 03")]:
        label(x, 463, s, 14, GREY)
        box(x, 418, 40, 5, "#FFFFFF")
        c.setStrokeColor(HexColor(GREY))
        c.line(x, 418, x, 458)
        c.arc(x-40, 378, x+40, 458, 0, 90)
    box(108, 349, 685, 21, "#BAE6E3")
    box(108, 349, 685, 1, BLUE)
    box(108, 369, 685, 1, BLUE)
    box(450, 422, 25, -110, "#E8B281")
    label(123, 387, "Corridor C", 15)
    label(124, 355, "Supply air duct", 11, BLUE)
    label(143, 226, "Waiting", 15, GREY)
    label(640, 226, "Storage", 15, GREY)
    c.setStrokeColor(HexColor(NAVY))
    c.circle(462, 360, 24)
    c.line(462, 336, 428, 249)
    c.line(428, 249, 380, 249)
    label(380, 222, "RFI-17", 15)
    label(380, 192, "Beam and duct conflict", 12)
    box(38, 94, 820, 2, NAVY)
    label(38, 65, "MECHANICAL   /   LEVEL 01", 12, BLUE)
    label(38, 39, "Ceiling coordination", 19)
    label(540, 65, "SHEET", 10, BLUE)
    label(540, 36, "M-204", 20)
    label(675, 65, "SITE COPY", 10, BLUE)
    label(675, 36, "C03", 20)
    label(785, 65, "AREA", 10, BLUE)
    label(785, 36, "C", 20)
    c.save()

    stream = io.BytesIO()
    c = Canvas(stream, pagesize=(860, 550), invariant=1)
    box(0, 0, 860, 550, "#D6DFDC")
    for x in range(0, 860, 43):
        box(x, 0, 2, 550, "#BBCDCB")
    box(133, 59, 594, 432, NAVY)
    box(139, 65, 582, 420, "#FFFFFF")
    box(156, 335, 548, 133, "#BA2417")
    label(234, 376, "DANGER", 90, "#FFFFFF")
    label(199, 226, "OPEN EDGE", 77)
    label(245, 143, "KEEP CLEAR", 56)
    label(267, 86, "ICPP    /    SYNTHETIC TEST SIGN", 19, BLUE)
    c.save()
    stream.seek(0)
    with pdfplumber.open(stream) as pdf:
        pdf.pages[0].to_image(resolution=145, antialias=True).original.save(TARGET / "Safety-sign.png")
