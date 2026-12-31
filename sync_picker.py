"""Refresh the offline HTML picker's data from the QGIS XML exporter."""

import json
from pathlib import Path

from catalog import LAYERS
from tile_sources import qgis_xml


PAGE = Path(__file__).parent / "docs" / "index.html"


def picker_data():
    """Keep the first ID for each distinct XYZ-compatible layer."""
    layers = {}
    for identifier, source in LAYERS.items():
        if source.crs == "EPSG:3857":
            layers.setdefault(source, identifier)
    # Ship ready-escaped XML rows. The browser only selects and joins them.
    lines = qgis_xml(layers, {}).decode().splitlines(keepends=True)
    return {
        "header": "".join(lines[:2]),
        "layers": [
            {"id": identifier, "name": source.name_zh, "title": source.name_en,
             "zoom": f"{source.min_zoom}–{source.max_zoom}", "key": source.key_env,
             "xml": line}
            for (source, identifier), line in zip(layers.items(), lines[2:-1], strict=True)
        ],
        "footer": lines[-1],
    }


def render_page():
    page = PAGE.read_text(encoding="utf-8")
    start = '<script type="application/json" id="catalog">'
    before, rest = page.split(start, 1)
    _, after = rest.split("</script>", 1)
    data = json.dumps(picker_data(), ensure_ascii=False, indent=2).replace("<", "\\u003c")
    return f"{before}{start}\n{data}\n</script>{after}"


if __name__ == "__main__":
    PAGE.write_text(render_page(), encoding="utf-8")
