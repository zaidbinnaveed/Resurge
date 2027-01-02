"""Typeset this release's report.md using ReportLab. Run from the repository root."""

import re
from pathlib import Path
from urllib.parse import urljoin
from xml.sax.saxutils import escape

from reportlab.lib.colors import HexColor
from reportlab.lib.pagesizes import A4
from reportlab.lib.styles import ParagraphStyle
from reportlab.pdfgen.canvas import Canvas
from reportlab.platypus import Paragraph, Table, TableStyle

root = Path("docs/delivery")
url = "https://github.com/zaidbinnaveed/Resurge/blob/v0.1.0/docs/delivery/"
w, h = A4
margin = 47
width = w - 2 * margin
navy, teal, ink, pale, grey = map(
    HexColor, ["#102C43", "#006E68", "#193245", "#EDF6F5", "#486478"]
)
doc = Canvas(str(root / "Resurge.pdf"), pagesize=A4, invariant=1)
doc.setTitle("Resurge | Evidence-driven Kubernetes investigation and verified recovery")
doc.setAuthor("Zaid Bin Naveed")


def label(x, y, s, size=10, color=ink, font="Helvetica"):
    doc.setFont(font, size)
    doc.setFillColor(color)
    doc.drawString(x, y, s)


def diagram(i, top):
    if i == 2:
        rows = [
            ("01    OBSERVE", ["Gateway", "Checkout", "Payment", "Probe results"]),
            (
                "02    INVESTIGATE",
                ["Detector", "FastAPI / DB", "Reader", "Evidence / defer"],
            ),
            (
                "03    AUTHORIZE SEPARATELY",
                ["Lab approval", "Broker journal", "Argo CD", "Payment sync"],
            ),
            (
                "04    VERIFY",
                ["Fresh receipts", "State checks", "Verifier", "Close / escalate"],
            ),
        ]
    else:
        rows = [
            ("01    TRIGGER", ["Three HTTP 503s", "Two alerts", "One incident"]),
            (
                "02    DIAGNOSTIC PATH",
                ["Gateway evidence", "Unknown mechanism", "Escalated"],
            ),
            (
                "03    SEPARATE AUTHORITY",
                ["Selector drift", "Check grant and state", "Deny or sync"],
            ),
            (
                "04    AFTER SYNC",
                ["New receipts", "Policy check", "Recover or escalate"],
            ),
        ]
    for title, cols in rows:
        label(margin, top - 10, title, 8, teal, "Helvetica-Bold")
        step = (width + 18) / len(cols)
        for n, txt in enumerate(cols):
            x = margin + n * step
            doc.setFillColor(navy if n == len(cols) - 1 else pale)
            doc.roundRect(x, top - 40, step - 18, 24, 4, fill=1, stroke=0)
            doc.setFont("Helvetica-Bold", 9)
            doc.setFillColor(HexColor("#FFFFFF") if n == len(cols) - 1 else ink)
            doc.drawCentredString(x + (step - 18) / 2, top - 31, txt)
            if n:
                doc.setStrokeColor(teal)
                doc.line(x - 15, top - 28, x - 3, top - 28)
                for dy in (-3, 3):
                    doc.line(x - 6, top - 28 + dy, x - 3, top - 28)
        top -= 48
    return top - 6


def typeset(i, body, size, draw):
    y = h - 109
    mode = False
    data = []
    for line in body.splitlines() + [""]:
        if line.startswith("~~~"):
            if mode:
                y = diagram(i, y) if draw else y - 198
            mode = not mode
            continue
        if mode:
            continue
        if line.startswith("|"):
            if not line.startswith("|---"):
                data.append(line.strip("|").split("|"))
            continue
        if data:
            weights = [max(len(r[j]) for r in data) + 5 for j in range(len(data[0]))]
            table = Table(
                data,
                colWidths=[width * x / sum(weights) for x in weights],
                rowHeights=23,
            )
            table.setStyle(
                TableStyle(
                    [
                        ("BACKGROUND", (0, 0), (-1, 0), navy),
                        (
                            "ROWBACKGROUNDS",
                            (0, 1),
                            (-1, -1),
                            [pale, HexColor("#F7F9FA")],
                        ),
                        ("FONTNAME", (0, 0), (-1, 0), "Helvetica-Bold"),
                        ("FONTSIZE", (0, 0), (-1, -1), 8.6),
                        ("TEXTCOLOR", (0, 0), (-1, 0), HexColor("#FFFFFF")),
                        ("TEXTCOLOR", (0, 1), (-1, -1), ink),
                        ("VALIGN", (0, 0), (-1, -1), "MIDDLE"),
                    ]
                )
            )
            y -= table.wrap(width, h)[1] + 3
            if draw:
                table.drawOn(doc, margin, y)
            y -= 14
            data = []
        if not line:
            continue
        heading = line.startswith("### ")
        if heading:
            y -= 5
            line = line[4:]
        content = re.sub(
            r"\[([^\]]+)\]\(([^)]+)\)",
            lambda m: (
                '<link color="#006E68" href="'
                + urljoin(url, m[2])
                + '"><u>'
                + m[1]
                + "</u></link>"
            ),
            escape(line),
        )
        p = Paragraph(
            content,
            ParagraphStyle(
                "p",
                fontName="Helvetica-Bold" if heading else "Helvetica",
                fontSize=13 if heading else size,
                leading=17 if heading else size * 1.37,
                textColor=teal if heading else ink,
            ),
        )
        y -= p.wrap(width, h)[1]
        if draw:
            p.drawOn(doc, margin, y)
        y -= 8 if heading else 10
    return y


parts = (
    (root / "report.md")
    .read_text(encoding="utf8")
    .replace(chr(96) * 3, "~~~")
    .split("\n## ")[1:]
)
for i, part in enumerate(parts):
    title, body = part.split("\n", 1)
    doc.bookmarkPage(str(i))
    doc.addOutlineEntry(title, str(i))
    label(margin, h - 40, "RESURGE    /    TECHNICAL REPORT", 9, teal, "Helvetica-Bold")
    label(w - 125, h - 40, "RELEASE   0.1.0", 9, grey)
    doc.setStrokeColor(teal)
    doc.line(margin, h - 52, w - margin, h - 52)
    if i == 0:
        label(margin, h - 108, "Resurge", 44, navy, "Helvetica-Bold")
        label(margin, h - 140, title, 14, teal, "Helvetica-Bold")
        body = "\n" + body
        doc.translate(0, -56)
    else:
        label(margin, h - 86, title, 17.5, navy, "Helvetica-Bold")
    size = 11.4
    while typeset(i, body, size, False) < (119 if not i else 63):
        size -= 0.15
        if size < 9:
            raise ValueError(title)
    end = typeset(i, body, size, True)
    if not i:
        doc.translate(0, 56)
    print(i, round(size, 2), round(end))
    doc.setStrokeColor(grey)
    doc.line(margin, 48, w - margin, 48)
    label(margin, 30, "Zaid Bin Naveed     /     Isolated educational lab", 9, grey)
    label(w - 90, 30, f"{i + 1:02d}   /   {len(parts):02d}", 9, teal, "Helvetica-Bold")
    doc.showPage()
doc.save()
