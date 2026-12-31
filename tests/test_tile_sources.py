import os
import subprocess
import sys
import tempfile
import unittest
import xml.etree.ElementTree as ET
from pathlib import Path
from urllib.parse import parse_qs, urlsplit

from catalog import CATALOG, LAYERS
from tile_sources import ovital_text, qgis_xml


SCRIPT = Path(__file__).resolve().parents[1] / "tile_sources.py"
CREDENTIALS = {
    "tianditu": ("tk", "TIANDITU_KEY"),
    "geovis": ("token", "GEOVIS_TOKEN"),
    "mapbox": ("access_token", "MAPBOX_TOKEN"),
    "maptiler": ("key", "MAPTILER_KEY"),
}


class CatalogTests(unittest.TestCase):
    def test_five_complete_sources(self):
        self.assertEqual(set(CATALOG), {"esri", "tianditu", "geovis", "mapbox", "maptiler"})
        for identifier, source in CATALOG.items():
            with self.subTest(source=identifier):
                self.assertRegex(source.name_zh, r"[\u4e00-\u9fff]")
                self.assertTrue(source.name_en.isascii() and source.name_en.strip())
                self.assertIn(source.type, ("XYZ", "WMTS"))
                self.assertEqual(source.key_required, identifier in CREDENTIALS)
                self.assertTrue(0 <= source.min_zoom < source.max_zoom)
                for field in ("how_to_apply", "resolution_note", "attribution", "crs", "coordinate_note"):
                    self.assertTrue(getattr(source, field).strip(), field)
        self.assertEqual(CATALOG["geovis"].max_zoom, 18)

    def test_only_placeholders_in_all_templates(self):
        for identifier, source in LAYERS.items():
            with self.subTest(layer=identifier):
                parts = urlsplit(source.url_template)
                self.assertEqual(parts.scheme, "https")
                self.assertIsNone(parts.username)
                for axis in ("{z}", "{x}", "{y}"):
                    self.assertEqual(source.url_template.count(axis), 1)
                self.assertNotRegex(str(source), r"[\da-fA-F]{24,}|(?:pk|sk|tk)\.[\w-]{10,}\.")
                query = parse_qs(parts.query, keep_blank_values=True)
                if identifier == "esri":
                    self.assertEqual(query, {})
                    continue
                parameter, variable = CREDENTIALS[identifier.split(":")[0]]
                self.assertEqual(source.key_env, variable)
                self.assertEqual(query[parameter], [f"YOUR_{variable}"])

    def test_tianditu_matrices_and_layer_names(self):
        for variant in ("img_w", "img_c", "cia_w"):
            with self.subTest(variant=variant):
                layer, matrix = variant.split("_")
                source = LAYERS[f"tianditu:{variant}"]
                parts = urlsplit(source.url_template)
                self.assertEqual(parts.path, f"/{variant}/wmts")
                query = parse_qs(parts.query)
                self.assertEqual(query["LAYER"], [layer])
                self.assertEqual(query["TILEMATRIXSET"], [matrix])
                self.assertEqual(query["TILEMATRIX"], ["{z}"])
                self.assertEqual(query["TILEROW"], ["{y}"])
                self.assertEqual(query["TILECOL"], ["{x}"])


class ExportTests(unittest.TestCase):
    def test_qgis_import_structure_and_urls(self):
        data = qgis_xml(CATALOG.values(), {})
        root = ET.fromstring(data)
        self.assertEqual(root.tag, "qgsXYZTilesConnections")
        self.assertEqual(root.get("version"), "1.0")
        self.assertEqual(len(root.findall("xyztiles")), 5)
        for element, source in zip(root, CATALOG.values()):
            self.assertEqual(element.get("name"), source.name_en)
            self.assertEqual(element.get("zmin"), str(source.min_zoom))
            self.assertEqual(element.get("zmax"), str(source.max_zoom))
            self.assertEqual(element.get("url"), source.url_template)
        self.assertIn(b"&amp;TILEROW={y}&amp;TILECOL={x}", data)
        self.assertEqual(root[0].get("url"), (
            "https://server.arcgisonline.com/ArcGIS/rest/services/"
            "World_Imagery/MapServer/tile/{z}/{y}/{x}"
        ))
        self.assertIn("t0.tianditu.gov.cn/img_w/wmts?", root[1].get("url"))
        self.assertIn("tiles.geovisearth.com/base/v1/img/{z}/{x}/{y}?format=webp", root[2].get("url"))
        self.assertIn("api.mapbox.com/v4/mapbox.satellite/{z}/{x}/{y}.jpg", root[3].get("url"))
        self.assertIn("api.maptiler.com/tiles/satellite-v2/{z}/{x}/{y}.jpg", root[4].get("url"))

    def test_credential_is_one_query_value_not_new_parameters(self):
        value = 'test &+/#?="{x}'
        data = qgis_xml([CATALOG["tianditu"]], {"TIANDITU_KEY": value})
        url = ET.fromstring(data)[0].get("url")
        self.assertEqual(parse_qs(urlsplit(url).query)["tk"], [value])
        self.assertEqual(url.count("{x}"), 1)
        self.assertNotIn("YOUR_TIANDITU_KEY", url)

    def test_ovital_xyz_and_esri_row_column_order(self):
        text = ovital_text(CATALOG["esri"])
        self.assertIn("主机名: server.arcgisonline.com", text)
        self.assertIn("MapServer/tile/{$z}/{$y}/{$x}", text)
        self.assertIn("Zoom): 0-23", text)
        self.assertIn("EPSG:3857", text)
        self.assertIn("/{$z}/{$x}/{$y}.jpg?key=YOUR_MAPTILER_KEY", ovital_text(CATALOG["maptiler"]))

    def test_ovital_geographic_wmts(self):
        text = ovital_text(LAYERS["tianditu:img_c"])
        self.assertIn("CGCS2000", text)
        self.assertIn("EPSG:4490", text)
        self.assertIn("URL: /img_c/wmts?", text)
        self.assertIn("TILEMATRIX={$z}&TILEROW={$y}&TILECOL={$x}", text)


class CliTests(unittest.TestCase):
    def setUp(self):
        directory = tempfile.TemporaryDirectory()
        self.addCleanup(directory.cleanup)
        self.directory = Path(directory.name)
        self.env = os.environ.copy()
        for parameter, variable in CREDENTIALS.values():
            self.env[variable] = f"test-{parameter}"

    def cli(self, *arguments, check=True):
        return subprocess.run(
            [sys.executable, "-X", "utf8", SCRIPT, *arguments], cwd=self.directory,
            env=self.env, check=check, capture_output=True, encoding="utf-8",
        )

    def test_downloads_match_no_env_exports(self):
        for filename, options in (
            ("esri-world-imagery.xml", ("--sources", "esri")),
            ("all-sources-template.xml", ()),
        ):
            with self.subTest(filename=filename):
                self.cli("qgis", "--no-env", *options)
                output = (self.directory / "tiles.xml").read_text(encoding="utf-8")
                sample = (SCRIPT.parent / "examples" / filename).read_text(encoding="utf-8")
                self.assertTrue(sample == output, f"Regenerate {filename} with --no-env")

    def test_downloads_have_no_saved_credentials(self):
        for path in (SCRIPT.parent / "examples").glob("*.xml"):
            for connection in ET.parse(path).getroot():
                with self.subTest(filename=path.name, name=connection.get("name")):
                    for field in ("authcfg", "username", "password"):
                        self.assertFalse(connection.get(field))
                    url = urlsplit(connection.attrib["url"])
                    self.assertIsNone(url.username)
                    query = parse_qs(url.query, keep_blank_values=True)
                    for parameter, variable in CREDENTIALS.values():
                        if parameter in query:
                            self.assertTrue(query[parameter] == [f"YOUR_{variable}"])

    def test_require_keys_preserves_previous_file(self):
        path = self.directory / "tiles.xml"
        path.write_bytes(b"previous")
        args = ("qgis", "--require-keys", "--no-env", "--sources", "esri", "mapbox")
        result = self.cli(*args, check=False)
        self.assertEqual(result.returncode, 2)
        self.assertIn("MAPBOX_TOKEN", result.stderr)
        self.assertEqual(path.read_bytes(), b"previous")
        self.cli(*args, "--mapbox-token", "example")
        self.assertEqual(len(ET.parse(path).getroot()), 2)

    def test_list(self):
        output = self.cli("list").stdout.splitlines()
        self.assertEqual([line.split()[0] for line in output[1:]], list(CATALOG))
        self.assertIn("天地图", output[2])
        self.assertIn("Esri World Imagery", output[1])

    def test_text_commands_do_not_print_environment_keys(self):
        for args in (("list", "--details"), ("ovital", "tianditu"), ("奥维", "tianditu:cia_w")):
            text = self.cli(*args).stdout
            self.assertIn("YOUR_TIANDITU_KEY", text)
            self.assertNotIn("test-tk", text)

    def test_all_with_environment_and_cli_override(self):
        result = self.cli("qgis", "--mapbox-token", "cli-example")
        path = self.directory / "tiles.xml"
        root = ET.parse(path).getroot()
        self.assertEqual(len(root), 5)
        for element, identifier in zip(root[1:], CREDENTIALS):
            parameter, variable = CREDENTIALS[identifier]
            expected = "cli-example" if identifier == "mapbox" else self.env[variable]
            self.assertEqual(parse_qs(urlsplit(element.get("url")).query)[parameter], [expected])
            self.assertNotIn(expected, result.stdout + result.stderr)
        if os.name == "posix":
            self.assertEqual(path.stat().st_mode & 0o077, 0)

    def test_selected_layers_without_environment(self):
        self.cli("qgis", "--no-env", "--sources", "tianditu", "tianditu:img_w",
                 "tianditu:cia_w", "-o", "selected.xml")
        root = ET.parse(self.directory / "selected.xml").getroot()
        self.assertEqual(len(root), 2)
        self.assertIn("/img_w/", root[0].get("url"))
        self.assertIn("/cia_w/", root[1].get("url"))
        for element in root:
            self.assertIn("YOUR_TIANDITU_KEY", element.get("url"))

    def test_missing_credentials_are_left_for_manual_entry(self):
        del self.env["MAPTILER_KEY"]
        self.cli("qgis", "--sources", "maptiler", "geovis", "--geovis-token", "example")
        root = ET.parse(self.directory / "tiles.xml").getroot()
        self.assertEqual(len(root), 2)
        self.assertIn("key=YOUR_MAPTILER_KEY", root[0].get("url"))
        self.assertIn("token=example", root[1].get("url"))

    def test_geographic_matrix_does_not_replace_valid_export(self):
        self.cli("qgis", "--sources", "esri")
        path = self.directory / "tiles.xml"
        previous = path.read_bytes()
        result = self.cli("qgis", "--sources", "tianditu:img_c", check=False)
        self.assertNotEqual(result.returncode, 0)
        self.assertIn("WMS/WMTS", result.stderr)
        self.assertEqual(path.read_bytes(), previous)
