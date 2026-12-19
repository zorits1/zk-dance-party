"""A játékba (index.html) másolt MovementSelector azonos az Astra forrásával (tools/choreo/movement_selector.js)."""
import os, unittest
ROOT = os.path.join(os.path.dirname(os.path.abspath(__file__)), '..')


class T(unittest.TestCase):
    def test_same(self):
        src = open(os.path.join(ROOT, 'tools/choreo/movement_selector.js'), encoding='utf8').read()
        src = src.replace("if (typeof module !== 'undefined') module.exports = MovementSelector;", '').strip()
        html = open(os.path.join(ROOT, 'index.html'), encoding='utf8').read()
        self.assertIn(src, html, 'A tools/choreo/movement_selector.js változott – másold át az index.html-be is (KÖZÖS MOZGÁSTÁR blokk).')


if __name__ == '__main__':
    unittest.main()
