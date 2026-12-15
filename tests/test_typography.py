import unittest
from base64 import b64decode
from xml.etree import ElementTree

from renderer.export import svg
from renderer.layout import Canvas
from renderer.typography import PIXEL_FONT, font


class Typography(unittest.TestCase):
    def test_embedded_pixel_font(self):
        card = Canvas({}, {}, False)
        card.text(50, 100, "A & B", 48, "#ffffff", pixel=True, shadow="#123456")
        card.text(50, 150, "Normal", 32, "#ffffff")
        doc = ElementTree.fromstring(svg(card))
        pixel, normal = doc.findall(".//{*}text")
        self.assertEqual(pixel.text, "A & B")
        self.assertIn("DPPt", pixel.get("font-family"))
        self.assertIn("Source", normal.get("font-family"))
        self.assertIn("aztecwarrior28", doc.find("{*}metadata").text)
        css = doc.find("{*}style").text
        data = css.split("font/ttf;base64,")[1].split(")")[0]
        self.assertEqual(b64decode(data), PIXEL_FONT.read_bytes())

    def test_measurement(self):
        card = Canvas({}, {}, False)
        card.text(200, 100, "TRAINER", 64, "#ffffff", align="r", width=140, pixel=True)
        line = card.lines[0]
        self.assertEqual(line.x + font(line.size, pixel=True).getlength(line.value), 200)
        self.assertGreaterEqual(line.x, 60)
