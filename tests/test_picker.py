import unittest
from itertools import combinations

from catalog import LAYERS
from sync_picker import PAGE, picker_data, render_page
from tile_sources import qgis_xml


class PickerTests(unittest.TestCase):
    def test_embedded_catalog_is_current(self):
        self.assertTrue(
            PAGE.read_text(encoding="utf-8") == render_page(),
            "Run python3 sync_picker.py to refresh the embedded catalog",
        )

    def test_all_nonempty_selections_match_exporter(self):
        data = picker_data()
        layers = data["layers"]
        self.assertEqual([layer["id"] for layer in layers], [
            "esri", "tianditu", "geovis", "mapbox", "maptiler", "tianditu:cia_w",
        ])
        for size in range(1, len(layers) + 1):
            for selected in combinations(layers, size):
                sources = [LAYERS[layer["id"]] for layer in selected]
                xml = data["header"] + "".join(layer["xml"] for layer in selected) + data["footer"]
                self.assertEqual(xml.encode("utf-8"), qgis_xml(sources, {}))
