"""Offline satellite tile catalog and QGIS/Ovital configuration generator."""

import argparse
import os
import tempfile
import xml.etree.ElementTree as ET
from collections import ChainMap
from collections.abc import Iterable, Mapping
from pathlib import Path
from urllib.parse import quote, urlsplit

from catalog import CATALOG, LAYERS, Source


def print_catalog(details: bool) -> None:
    print(f"{'ID':10} {'Type':5} {'Zoom':6} {'Key / Token':15} Name / 名称")
    for identifier, source in CATALOG.items():
        zoom = f"{source.min_zoom}-{source.max_zoom}"
        print(
            f"{identifier:10} {source.type:5} {zoom:6} {source.key_env or '-':15} "
            f"{source.name_en} / {source.name_zh}"
        )
    if details:
        for identifier, source in LAYERS.items():
            if identifier == "tianditu:img_w":
                continue
            print(f"\n{identifier} — {source.name_zh} / {source.name_en}")
            print(f"  URL: {source.url_template}")
            print(f"  Access: {source.how_to_apply}")
            print(f"  Resolution: {source.resolution_note}")
            print(f"  CRS: {source.crs} — {source.coordinate_note}")
            print(f"  Attribution: {source.attribution}")


def qgis_xml(sources: Iterable[Source], keys: Mapping[str, str]) -> bytes:
    root = ET.Element("qgsXYZTilesConnections", version="1.0")
    for source in sources:
        if source.crs != "EPSG:3857":
            raise ValueError(f"{source.name_en}: use QGIS WMS/WMTS, not XYZ, for {source.crs}")
        url = source.url_template
        if source.key_env and keys.get(source.key_env):
            encoded = quote(keys[source.key_env], safe="")
            url = url.replace(f"YOUR_{source.key_env}", encoded)
        ET.SubElement(
            root, "xyztiles", name=source.name_en, url=url,
            zmin=str(source.min_zoom), zmax=str(source.max_zoom),
            authcfg="", username="", password="", tilePixelRatio="1",
        )
    ET.indent(root, space="  ")
    return ET.tostring(root, encoding="utf-8", xml_declaration=True) + b"\n"


def write_xml(path: Path, data: bytes) -> None:
    """Replace the destination only after writing a private, complete file."""
    stream = tempfile.NamedTemporaryFile(dir=path.parent, delete=False)
    try:
        with stream:
            stream.write(data)
        os.replace(stream.name, path)
    finally:
        Path(stream.name).unlink(missing_ok=True)


def ovital_text(source: Source) -> str:
    template = source.url_template.format(z="{$z}", x="{$x}", y="{$y}")
    parts = urlsplit(template)
    path = parts.path + (f"?{parts.query}" if parts.query else "")
    projection = "经纬度投影 (CGCS2000)" if source.crs == "EPSG:4490" else "墨卡托全球 (Web Mercator)"
    return "\n".join((
        f"地图名称: {source.name_zh} / {source.name_en}",
        f"缩放级别 (Zoom): {source.min_zoom}-{source.max_zoom}",
        f"投影类型 (Projection): {projection} · {source.crs}",
        f"协议: {parts.scheme.upper()}",
        f"主机名: {parts.hostname}",
        "端口号: 443",
        f"URL: {path}",
        f"完整模板: {template}",
        f"署名: {source.attribution}",
    ))


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    commands = parser.add_subparsers(dest="command", required=True)
    listing = commands.add_parser("list", help="List the five imagery sources")
    listing.add_argument("--details", action="store_true", help="Include templates and usage notes")

    qgis = commands.add_parser("qgis", help="Write QGIS XYZ Tiles connections")
    qgis.add_argument(
        "-o", "--output", type=Path, default=Path("tiles.xml"),
        help="XML file to replace (default: tiles.xml)",
    )
    qgis.add_argument(
        "--sources", nargs="+", metavar="ID", choices=LAYERS, default=list(CATALOG),
        help="IDs from list (default: all five); add tianditu:cia_w for labels. img_c needs WMTS.",
    )
    qgis.add_argument("--no-env", action="store_true", help="Ignore environment credentials")
    qgis.add_argument("--require-keys", action="store_true",
                      help="Fail before writing if selected layers lack credentials")
    for source in CATALOG.values():
        if source.key_env:
            option = "--" + source.key_env.lower().replace("_", "-")
            qgis.add_argument(
                option, dest=source.key_env, metavar="VALUE", default=argparse.SUPPRESS,
                help=f"Override {source.key_env} in the output URL",
            )

    ovital = commands.add_parser("ovital", aliases=["奥维"], help="Print Ovital custom map fields")
    ovital.add_argument("source", choices=LAYERS)
    args = parser.parse_args()
    if args.command == "list":
        print_catalog(args.details)
    elif args.command == "qgis":
        sources = list(dict.fromkeys(LAYERS[identifier] for identifier in args.sources))
        keys = ChainMap(vars(args), {} if args.no_env else os.environ)
        if args.require_keys:
            missing = sorted({
                source.key_env for source in sources
                if source.key_env and not keys.get(source.key_env, "").strip()
            })
            if missing:
                qgis.error("Missing credentials: " + ", ".join(missing))
        try:
            write_xml(args.output, qgis_xml(sources, keys))
        except (OSError, ValueError) as error:
            qgis.error(str(error))
        noun = "connection" if len(sources) == 1 else "connections"
        print(f"Wrote {len(sources)} XYZ {noun} to {args.output}")
    else:
        print(ovital_text(LAYERS[args.source]))


if __name__ == "__main__":
    main()
