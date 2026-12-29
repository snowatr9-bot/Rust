"""Page furniture for the PDF report: typography, cover and numbered footer."""
from reportlab.lib import colors
from reportlab.lib.units import mm
from reportlab.pdfgen import canvas

NAVY = colors.HexColor("#10233a")
ICE = colors.HexColor("#2f86c5")

COVER = {"en": {"kind": "IMAGE FORENSICS REPORT", "evidence": "Evidence items", "number": "Evidence", "sha": "SHA-256",
                "summary": "Executive summary", "by": "Prepared by"},
         "ar": {"kind": "تقرير التحليل الجنائي للصور", "evidence": "عناصر الأدلة", "number": "الدليل", "sha": "SHA-256",
                "summary": "الملخص التنفيذي", "by": "أعدّه"}}


def style_headings(h1, h2, h3):
    """Room above and below, taller lines for Arabic, and no heading stranded at a page foot."""
    for style, size, before, after in ((h1, 17, 4, 10), (h2, 12.5, 12, 7), (h3, 10.5, 9, 5)):
        style.fontSize, style.leading = size, size * 1.55
        style.spaceBefore, style.spaceAfter, style.keepWithNext = before, after, 1
        style.textColor = NAVY


def numbered_canvas(stamp):
    """Canvas class adding 'generated time' and 'page / total' to every page."""
    class Numbered(canvas.Canvas):
        def __init__(self, *args, **kw):
            super().__init__(*args, **kw)
            self._pages = []

        def showPage(self):
            self._pages.append(dict(self.__dict__))
            self._startPage()

        def save(self):
            total = len(self._pages)
            for state in self._pages:
                self.__dict__.update(state)
                width = self._pagesize[0]
                self.setStrokeColor(ICE)
                self.setLineWidth(0.6)
                self.line(15 * mm, 13 * mm, width - 15 * mm, 13 * mm)
                self.setFont("SnowSans", 7)
                self.setFillColor(colors.grey)
                self.drawString(15 * mm, 9 * mm, stamp)
                self.drawRightString(width - 15 * mm, 9 * mm, f"{self._pageNumber} / {total}")
                super().showPage()
            super().save()

    return Numbered
