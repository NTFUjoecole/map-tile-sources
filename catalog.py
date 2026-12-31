"""Five imagery sources and their selectable tile layers. No credentials or I/O."""

from dataclasses import dataclass, replace


@dataclass(frozen=True)
class Source:
    name_zh: str
    name_en: str
    type: str
    url_template: str
    key_env: str | None
    how_to_apply: str
    min_zoom: int
    max_zoom: int
    resolution_note: str
    attribution: str
    coordinate_note: str
    crs: str = "EPSG:3857"

    @property
    def key_required(self) -> bool:
        return self.key_env is not None


def tianditu_url(layer: str, matrix: str) -> str:
    return (
        f"https://t0.tianditu.gov.cn/{layer}_{matrix}/wmts?SERVICE=WMTS"
        f"&REQUEST=GetTile&VERSION=1.0.0&LAYER={layer}&STYLE=default"
        f"&TILEMATRIXSET={matrix}&FORMAT=tiles"
        "&TILEMATRIX={z}&TILEROW={y}&TILECOL={x}&tk=YOUR_TIANDITU_KEY"
    )


CATALOG = {
    "esri": Source(
        name_zh="Esri 世界影像",
        name_en="Esri World Imagery",
        type="XYZ",
        url_template=(
            "https://server.arcgisonline.com/ArcGIS/rest/services/"
            "World_Imagery/MapServer/tile/{z}/{y}/{x}"
        ),
        key_env=None,
        how_to_apply="Free public endpoint, no key. Check Esri licensing for your use.",
        min_zoom=0,
        max_zoom=23,
        resolution_note="Typically 0.5–1 m; ~0.3 m in some large cities. Coverage varies.",
        attribution="Source: Esri, Vantor, Earthstar Geographics, and the GIS User Community",
        coordinate_note="WGS 84 / Web Mercator; ArcGIS path order is zoom/row/column (z/y/x).",
    ),
    "tianditu": Source(
        name_zh="天地图影像",
        name_en="Tianditu Imagery",
        type="WMTS",
        url_template=tianditu_url("img", "w"),
        key_env="TIANDITU_KEY",
        how_to_apply=(
            "China's official map service: sign in at https://lbs.tianditu.gov.cn/ "
            "and create a server-side (服务端) application for a free key (tk)."
        ),
        min_zoom=1,
        max_zoom=18,
        resolution_note="Up to ~0.5 m in parts of China.",
        attribution="天地图 · 国家地理信息公共服务平台",
        coordinate_note="Web Mercator matrix w. Check alignment with WGS-84 GPS tracks.",
    ),
    "geovis": Source(
        name_zh="星图地球数据云",
        name_en="Geovis Earth",
        type="XYZ",
        url_template=(
            "https://tiles.geovisearth.com/base/v1/img/{z}/{x}/{y}"
            "?format=webp&tmsIds=w&token=YOUR_GEOVIS_TOKEN"
        ),
        key_env="GEOVIS_TOKEN",
        how_to_apply=(
            "Register for free at https://datacloud.geovisearth.com/, verify as a "
            "developer and get an app token under 我的应用 for the archive tiles."
        ),
        min_zoom=1,
        max_zoom=18,
        resolution_note="~0.5 m in parts of China; levels 14–18 limited to mainland China.",
        attribution="© 中科星图 · 星图地球数据云 (GEOVIS Earth)",
        coordinate_note="Web Mercator (tmsIds=w). Check alignment with WGS-84 GPS tracks.",
    ),
    "mapbox": Source(
        name_zh="Mapbox 卫星影像",
        name_en="Mapbox Satellite",
        type="XYZ",
        url_template=(
            "https://api.mapbox.com/v4/mapbox.satellite/{z}/{x}/{y}.jpg"
            "?access_token=YOUR_MAPBOX_TOKEN"
        ),
        key_env="MAPBOX_TOKEN",
        how_to_apply="Create a public access token at https://account.mapbox.com/ (free tier).",
        min_zoom=0,
        max_zoom=21,
        resolution_note="~1–2 m globally; ~0.3–0.6 m regionally, finer in select cities.",
        attribution="© Mapbox © Maxar and applicable imagery providers",
        coordinate_note="WGS 84 / Web Mercator, XYZ (origin at top left).",
    ),
    "maptiler": Source(
        name_zh="MapTiler 卫星影像",
        name_en="MapTiler Satellite",
        type="XYZ",
        url_template=(
            "https://api.maptiler.com/tiles/satellite-v2/{z}/{x}/{y}.jpg"
            "?key=YOUR_MAPTILER_KEY"
        ),
        key_env="MAPTILER_KEY",
        how_to_apply="Sign in at https://cloud.maptiler.com/ and open API keys (free tier).",
        min_zoom=0,
        max_zoom=22,
        resolution_note="~1–2 m in many regions; ~0.05–0.5 m in selected aerial coverage.",
        attribution="© MapTiler and imagery providers; include the MapTiler logo on the free plan",
        coordinate_note="WGS 84 / Web Mercator, XYZ (origin at top left).",
    ),
}

LAYERS = {
    **CATALOG,
    "tianditu:img_w": CATALOG["tianditu"],
    "tianditu:img_c": replace(
        CATALOG["tianditu"],
        name_zh="天地图影像（经纬度）",
        name_en="Tianditu Imagery (CGCS2000)",
        url_template=tianditu_url("img", "c"),
        crs="EPSG:4490",
        coordinate_note="CGCS2000 geographic matrix c. Use WMTS, not Web Mercator XYZ, in QGIS.",
    ),
    "tianditu:cia_w": replace(
        CATALOG["tianditu"],
        name_zh="天地图影像注记",
        name_en="Tianditu Imagery Labels",
        url_template=tianditu_url("cia", "w"),
        resolution_note="Labels only; overlay on img_w at the same zoom.",
    ),
}
