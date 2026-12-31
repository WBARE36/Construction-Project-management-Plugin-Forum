"""Append a rendered copy and a numbered evidence key to the review PDF."""
from reportlab.lib.colors import HexColor
from reportlab.lib.utils import ImageReader, simpleSplit
from reportlab.pdfgen.canvas import Canvas
from . import MAINTAINER, PRODUCT, VERSION

NAVY = "#102F41"
TEAL = "#02665D"
RED = "#BE4327"


def text(c, x, y, value, size=12, color=NAVY, bold=False, width=0):
    face = "Times-Bold" if bold else "Times-Roman"
    c.setFillColor(HexColor(color))
    c.setFont(face, size)
    line = str(value).encode("cp1252", "replace").decode("cp1252")
    if width and c.stringWidth(line, face, size) > width:
        while line and c.stringWidth(line+"...", face, size) > width:
            line = line[:-1]
        line += "..."
    c.drawString(x, y, line)


def block(c, x, y, w, h, color):
    c.setFillColor(HexColor(color))
    c.rect(x, y, w, h, stroke=0, fill=1)


class Proof:
    def __init__(self, target, run, day):
        self.run, self.day = run, day
        self.pdf = Canvas(str(target), pagesize=(1190, 842), invariant=True, pageCompression=1)
        self.pdf.setAuthor(MAINTAINER + " / ICPP software")
        self.pdf.setTitle("ICPP review copies / " + run)
        self.pdf.setSubject(PRODUCT + " " + VERSION + " / Review only")
        self.count = 0

    def draw(self, image, source, page, eid, sha, stats, marks, issue):
        for i in range(0, max(1, len(marks)), 6):
            group = marks[i:i+6]
            self.count += 1
            c = self.pdf
            block(c, 0, 0, 1190, 842, "#F3F6F5")
            block(c, 0, 757, 1190, 85, NAVY)
            block(c, 37, 784, 6, 33, "#4DDCB5")
            text(c, 56, 797, "ICPP     /     EVIDENCE REVIEW", 14, "#73E1C3", True)
            text(c, 56, 772, source, 17, "#FFFFFF", True, 760)
            text(c, 885, 799, f"DRAFT     /     {self.day}", 13, "#FFFFFF", True)
            text(c, 885, 776, f"Review page {self.count:02}     /     Source page {page}", 12, "#D7E7EE")
            block(c, 34, 95, 812, 633, "#FFFFFF")
            scale = min(770/image.width, 592/image.height)
            w, h = image.width*scale, image.height*scale
            left, bottom = 440-w/2, 411-h/2
            c.drawImage(ImageReader(image), left, bottom, w, h)
            text(c, 872, 704, f"{eid}    /    {len(marks)} source anchors", 16, NAVY, True)
            text(c, 872, 683, "Match each ID to the Marks sheet in Excel.", 12)
            if not marks:
                text(c, 872, 641, "No reliable location to mark.", 14, RED, True)
                text(c, 872, 621, "Review the original manually.", 12)
            occupied = []
            for n, m in enumerate(group):
                m["pdf_page"] = self.count
                color = TEAL if m["kind"] in ("Record", "Title block") else RED
                x0, y0, x1, y1 = m["box"]
                x, y = left+w*x0, bottom+h*(1-y1)
                rw, rh = w*(x1-x0), h*(y1-y0)
                c.setStrokeColor(HexColor(color))
                c.setLineWidth(2.1)
                c.rect(x-3, y-3, rw+6, rh+6, fill=0)
                lx, ly = max(37, min(x-3, 794)), min(704, y+rh+5)
                while any(abs(lx-a) < 49 and abs(ly-b) < 19 for a,b in occupied):
                    ly -= 20
                if ly < 98:
                    ly = 98 + n*20
                occupied.append((lx,ly))
                c.line(lx+5, ly, x, y+rh+3)
                block(c, lx, ly, 46, 17, color)
                text(c, lx+4, ly+4, m["id"], 10, "#FFFFFF", True)
                y = 637 - 78*n
                block(c, 872, y, 49, 19, color)
                text(c, 877, y+5, m["id"], 10, "#FFFFFF", True)
                text(c, 933, y+4, m["label"], 14, color, True, 213)
                confidence = "" if m["score"] is None else f"    /    OCR score {m['score']:.1f}"
                text(c, 872, y-15, m["method"] + confidence + f"    /    Evidence {m['confidence']}/3", 10, "#4A6670", width=275)
                for j, line in enumerate(simpleSplit(m["note"], "Times-Roman", 11, 275)[:2]):
                    text(c, 872, y-31-13*j, line, 11)
            if issue:
                text(c, 872, 167, "Check gaps in Excel", 12, RED, True)
            text(c, 872, 142, f"Edge pixels {stats['edge_pct']}%   /   Contrast {stats['contrast']}", 10)
            text(c, 872, 121, "Scores rate evidence only. No site clearance.", 12, RED, True)
            text(c, 34, 62, f"File SHA-256    {sha}", 11, "#45616A")
            text(c, 34, 38, "Rendered copy for review only. Use the original for dimensions, signatures and issue status.", 12, NAVY, True)
            text(c, 872, 62, "ICPP    /    Wahid Billah", 12, TEAL, True)
            text(c, 872, 38, "Run " + self.run, 11)
            c.showPage()

    def close(self):
        if self.count:
            self.pdf.save()
