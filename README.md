# QGIS 卫星影像图源与奥维配置 · Satellite Tile Sources

下载 XML，把卫星与航空影像图源导入 QGIS。也可以用离线网页自选图层，或用 Python 生成奥维互动地图参数。

[下载全部文件 ZIP](https://github.com/NTFUjoecole/map-tile-sources/archive/refs/heads/main.zip) · [English quick start](#english-summary) · [分辨率与申请方法](#分辨率与申请方法) · [奥维互动地图](#奥维互动地图) · [MIT 许可](LICENSE)

[![离线图层选择器，可将自选图层导出为 QGIS 的 XYZ 连接](examples/picker.png)][picker]

## 直接导入 QGIS，无需安装 Python

如果已下载 ZIP，解压后打开 `docs/index.html` 选择图层，也可以直接导入 `examples/` 下的 XML。

| 下载 | 使用方式 |
| --- | --- |
| [Esri World Imagery XML][esri-xml] | 首次试用推荐。只含一个图源，免填密钥。 |
| [全部 5 个图源 XML][all-xml] | 包含 Esri、天地图、星图地球、Mapbox 和 MapTiler。后四项需要自己的密钥。 |
| [离线图层选择器 HTML][picker] | 用浏览器打开保存的文件，勾选影像及天地图注记，下载自定义 XML。网页不收集密钥，不请求瓦片。 |

1. 任选一份下载。如果浏览器直接显示文本，右击链接，选择**链接另存为**，保留 `.xml` 或 `.html` 后缀。
2. 在 QGIS 的**浏览器**面板右击 **XYZ Tiles → 加载连接（Load Connections）**，打开 XML 文件。已有同名连接时，请先备份原配置。
3. 在下图所示的窗口中选中需要的连接，点击 **Import**。展开 **XYZ Tiles**，双击 **Esri World Imagery** 即可尝试加载。使用其他图源前，右击连接并选择编辑，将 URL 中的 `YOUR_…` 替换为[自己的密钥](#密钥替换)。

![QGIS 3.40.6 的 XYZ 连接导入窗口，列出五个可选图源](examples/all-sources-template.png)

**验证范围**　已在 Linux 的 QGIS 3.40.6 中通过 PyQGIS 使用独立临时配置导入上面两份 XML，分别读回 1 条和 5 条连接。名称、URL 和缩放上下限均与模板一致。另已通过选择器导出含天地图注记的全部 6 个图层，并核对导入结果。未联网验证瓦片加载、覆盖范围或密钥有效性。

XML 只含连接配置。浏览地图会访问服务商，请核对[许可、署名及额度](#使用前请注意)，避免公开含个人密钥的配置。

## 用 Python 自定义配置

命令行工具只在本地处理模板，不请求、下载或缓存瓦片。需要 Python 3.10 或更高版本。进入项目目录即可运行，无需 `pip`。Windows 上可将 `python3` 换成 `py -3`。

```sh
python3 tile_sources.py list
python3 tile_sources.py qgis --no-env -o sample.xml
python3 tile_sources.py ovital esri
```

`list` 示例输出（`-` 表示不需要密钥）：

```text
ID         Type  Zoom   Key / Token     Name / 名称
esri       XYZ   0-23   -               Esri World Imagery / Esri 世界影像
tianditu   WMTS  1-18   TIANDITU_KEY    Tianditu Imagery / 天地图影像
geovis     XYZ   1-18   GEOVIS_TOKEN    Geovis Earth / 星图地球数据云
mapbox     XYZ   0-21   MAPBOX_TOKEN    Mapbox Satellite / Mapbox 卫星影像
maptiler   XYZ   0-22   MAPTILER_KEY    MapTiler Satellite / MapTiler 卫星影像
```

`python3 tile_sources.py list --details` 显示完整 URL 模板、申请方法、分辨率、坐标系和署名提示，也列出天地图的其他图层。`list` 和 `ovital` 始终保留占位符，不打印环境变量中的密钥。

## 使用前请注意

- **不要抓取 Google 或 Bing 瓦片。** 未经授权的抓取或批量下载违反服务条款。请参阅 [Google 瓦片政策](https://developers.google.com/maps/documentation/tile/policies)及 [Microsoft 服务协议](https://www.microsoft.com/en-us/servicesagreement)。本项目不提供这些图源。
- **中国境内的底图与 WGS-84 GPS 轨迹可能错位。** 部分图层涉及 GCJ-02 偏移，但不能据此认定所有国内图源都使用 GCJ-02。先核对图层说明和已知控制点。选择 EPSG:3857 只确定瓦片投影，不会消除偏移；本工具不纠偏。
- **遵守各服务商的许可、配额、署名及标志展示要求。** 免费访问不等于可自由商用、离线下载或再分发。XYZ 连接不能自动完成署名，发布前请核对实际区域的影像贡献者，在地图或版面中补全来源。
- **密钥属于个人或应用，不要提交真实密钥。** 导出的 XML、客户端保存的连接及项目文件可能含明文密钥。不要把它们放入仓库、截图或日志；分享模板时用 `--no-env` 且不要传入密钥参数。`.gitignore` 只是额外保护。

## 分辨率与申请方法

下表为近似地面分辨率，随地点、时间、数据版本和账户权限变化。高倍缩放可能只是放大已有像素；**最大级别不代表处处有亚米级原图**。

| 图源 | 影像分辨率参考 | 申请与使用 |
| --- | --- | --- |
| [Esri World Imagery](https://server.arcgisonline.com/ArcGIS/rest/services/World_Imagery/MapServer) | 常见约 0.5–1 米，部分大城市约 0.3 米 | 公开端点免费、免密钥。先确认用途符合 [Esri 授权](https://goto.arcgisonline.com/maps/World_Imagery)。地址末尾是 **`{z}/{y}/{x}`**，即级别、行、列，不要交换行列。 |
| [天地图](https://lbs.tianditu.gov.cn/) | 国内部分地区可达约 0.5 米 | 国家地理信息公共服务平台。注册登录 → 控制台 → 创建应用 → 选择**服务端** → 按要求配置访问限制，获取免费密钥 `tk`。 |
| [星图地球数据云](https://datacloud.geovisearth.com/) | 中国部分地区约 0.5 米；中国大陆最高 18 级 | 免费注册 → 控制台 → 开发者认证 → 我的应用 → 获取 Token。使用[免费存档影像接口](https://datacloud.geovisearth.com/support/map/img/) `tiles.geovisearth.com`，14–18 级限中国大陆，客户端需支持 WebP。 |
| [Mapbox Satellite](https://docs.mapbox.com/data/tilesets/reference/mapbox-satellite/) | 全球约 1–2 米，部分区域约 0.3–0.6 米，局部更精细 | 注册 → [Access Tokens](https://docs.mapbox.com/accounts/guides/tokens/) → 复制或创建具有所需读取权限的公开 Token。Raster Tiles API 有免费额度，注意用量计费。 |
| [MapTiler Satellite](https://docs.maptiler.com/schema-raster/satellite/) | 多数地区约 1–2 米，部分航拍区约 0.05–0.5 米 | 注册 [MapTiler Cloud](https://cloud.maptiler.com/) → API keys → 创建或复制 Key。免费方案有用途和用量限制，须按要求展示 [MapTiler 标志及署名](https://docs.maptiler.com/guides/map-design/attribution/add-attribution/)。 |

## 导出 QGIS 连接

```sh
python3 tile_sources.py qgis --no-env -o sample.xml
python3 tile_sources.py qgis --sources esri mapbox -o imagery.xml
python3 tile_sources.py qgis --sources tianditu tianditu:cia_w -o china.xml
```

第一条命令输出 `Wrote 5 XYZ connections to sample.xml`。不指定 `--sources` 时，每个图源导出一条影像连接；指定时用空格分隔 ID，按顺序去重。`-o`（`--output`）默认是 `tiles.xml`，成功时会替换同名文件。

1. 在 QGIS **浏览器**面板右击 **XYZ Tiles** → **加载连接（Load Connections）**，选择 XML，再勾选需要的连接导入。
2. 如果 URL 中仍有 `YOUR_…`，先右击连接进行编辑，填入自己的密钥，再添加到地图。没有密钥也可先试用 `esri`。
3. 若使用天地图注记，把 `Tianditu Imagery Labels` 放在 `Tianditu Imagery` 上方。注记本身不是影像。

### 密钥替换

导出自用配置时可加 `--require-keys`，例如 `python3 tile_sources.py qgis --sources esri mapbox --require-keys`。如果所选图层需要的密钥缺失或为空白，程序会列出缺少的变量名并保留原文件。此选项只检查是否填写，不联网验证有效性。

`qgis` 按**命令行参数 → 环境变量 → 占位符**的优先级生成 URL。`--no-env` 仅忽略环境变量，仍接受显式参数。程序不读取 `.env`，不验证密钥或联网查询额度。

| 环境变量 | 命令行参数 | 未提供时的占位符 |
| --- | --- | --- |
| `TIANDITU_KEY` | `--tianditu-key` | `YOUR_TIANDITU_KEY` |
| `GEOVIS_TOKEN` | `--geovis-token` | `YOUR_GEOVIS_TOKEN` |
| `MAPBOX_TOKEN` | `--mapbox-token` | `YOUR_MAPBOX_TOKEN` |
| `MAPTILER_KEY` | `--maptiler-key` | `YOUR_MAPTILER_KEY` |

命令行参数可能留在历史记录或进程列表中。实际使用时建议通过环境变量传入，例如在 Bash 中隐藏输入并仅传给一次导出：

```bash
read -rs -p 'Tianditu key: ' tile_key; echo
TIANDITU_KEY="$tile_key" python3 tile_sources.py qgis --sources tianditu tianditu:cia_w -o private.xml
unset tile_key
```

参数用法示例（只用占位符）：

```sh
python3 tile_sources.py qgis --sources geovis --geovis-token YOUR_GEOVIS_TOKEN -o geovis.xml
```

### 天地图：选对瓦片矩阵

天地图的 WMTS `GetTile` 模板用 `TILEMATRIX={z}`、`TILECOL={x}`、`TILEROW={y}` 表示 XYZ 索引。其他四个图源和天地图的 `w` 矩阵都使用 Web Mercator（EPSG:3857）。

| ID | 图层 | 适用方式 |
| --- | --- | --- |
| `tianditu` 或 `tianditu:img_w` | 墨卡托影像底图 | 默认；QGIS XYZ、奥维 |
| `tianditu:cia_w` | 墨卡托影像注记 | 可选；叠加在 `img_w` 上 |
| `tianditu:img_c` | CGCS2000 经纬度影像（EPSG:4490） | 奥维选经纬度投影；QGIS 用 WMS/WMTS，不能当作普通 XYZ 导出 |

QGIS 的 XYZ 连接按 EPSG:3857 解释瓦片。若需要 `img_c`，在 **数据源管理器 → WMS/WMTS** 中新建连接，替换下方占位符后连接并选择 `img` 图层的 `c` 矩阵：

```text
https://t0.tianditu.gov.cn/img_c/wmts?SERVICE=WMTS&REQUEST=GetCapabilities&VERSION=1.0.0&tk=YOUR_TIANDITU_KEY
```

## 奥维互动地图

```sh
python3 tile_sources.py ovital esri
python3 tile_sources.py 奥维 tianditu:img_c
python3 tile_sources.py ovital maptiler > ovital.txt
```

第一条命令的输出节选：

```text
地图名称: Esri 世界影像 / Esri World Imagery
缩放级别 (Zoom): 0-23
投影类型 (Projection): 墨卡托全球 (Web Mercator) · EPSG:3857
协议: HTTPS
主机名: server.arcgisonline.com
端口号: 443
URL: /ArcGIS/rest/services/World_Imagery/MapServer/tile/{$z}/{$y}/{$x}
```

打开奥维的[自定义地图管理 → 添加](https://www.ovital.com/131425-2/)，逐项填写。主机名与 URL 分开时，URL 栏只填以 `/` 开头的路径及查询串；要求整条地址时才用“完整模板”。按需在客户端替换密钥占位符。`{$z}`、`{$x}`、`{$y}` 是奥维变量，须原样保留。输出是填表参考，不是奥维二进制导入文件。

## 测试与许可

```sh
python3 -m unittest discover -v
```

单元测试离线运行，不需要注册、密钥、QGIS 或奥维。测试会核对两份下载模板与 `--no-env` 的导出结果，并检查密钥占位符。更新图源后，运行 `python3 sync_picker.py` 刷新 [离线选择器](docs/index.html) 中的图层数据。项目代码采用 [MIT 许可](LICENSE)，不包含任何影像数据或第三方服务授权。

如果模板帮你省了配置时间，欢迎点 Star 收藏。也欢迎[反馈导入结果](https://github.com/NTFUjoecole/map-tile-sources/issues)，请注明系统和 QGIS 版本，截图前遮住密钥。

## English summary

**Import straight into QGIS without installing Python.**

1. Save [Esri World Imagery XML][esri-xml] for a first try without a key, or [all five sources][all-xml] to choose among providers. For a custom selection including Tianditu labels, save the [offline picker][picker] as HTML and open it locally in your browser. The picker has a Chinese interface and never asks for keys. If the browser displays text, right-click the link and choose **Save Link As**. Keep the `.xml` or `.html` extension.
2. In the QGIS **Browser** panel, right-click **XYZ Tiles → Load Connections** and open the XML file. Back up existing connections with matching names first.
3. [Select the connections](examples/all-sources-template.png) and click **Import**. Double-click **Esri World Imagery** to load the layer. For the other four sources, edit the connection and replace `YOUR_…` with your key before loading.

**Tested on Linux with QGIS 3.40.6.** PyQGIS imported both XML samples into an isolated temporary profile. All names, URLs and zoom limits matched the templates for both the single connection and the five connections. The offline check did not test live tile loading, coverage or credential validity. Viewing layers contacts the providers.

### Imagery sources and optional CLI

Zoom limits describe tile levels. Native resolution varies by location.

| Source | Approximate detail | Access |
| --- | --- | --- |
| `esri` | Typically 0.5–1 m; ~0.3 m in some cities | Free public endpoint, no key. Check licensing. Keep the `z/y/x` order. |
| `tianditu` | Up to ~0.5 m in China | Register with China's official Tianditu portal and create a free server-side app for `TIANDITU_KEY`. |
| `geovis` | ~0.5 m in parts of China; mainland China up to z18 | Register free with Geovis Earth, verify as a developer, and get `GEOVIS_TOKEN` under My Applications. Uses archived WebP tiles. |
| `mapbox` | ~1–2 m globally; ~0.3–0.6 m regionally | Get a public `MAPBOX_TOKEN` from Access Tokens. Free tier with usage limits. |
| `maptiler` | Often 1–2 m; selected aerial areas ~0.05–0.5 m | Get `MAPTILER_KEY` from MapTiler Cloud → API keys. Free tier with usage and logo requirements. |

To customize exports or print Ovital fields, run the CLI with Python 3.10+ and the standard library. The tool makes no network requests.

```sh
python3 tile_sources.py list --details
python3 tile_sources.py qgis --no-env -o sample.xml
python3 tile_sources.py qgis --sources esri tianditu tianditu:cia_w -o selected.xml
python3 tile_sources.py ovital geovis
python3 -m unittest discover -v
```

The default export includes all five imagery sources. Add `tianditu:cia_w` explicitly for labels above `tianditu` (`img_w`). Use QGIS WMS/WMTS or Ovital for geographic `tianditu:img_c`, not Web Mercator XYZ. In Ovital, copy the host and URL path separately and keep the `{$z}`, `{$x}`, `{$y}` variables intact.

`qgis` uses explicit flags before environment variables and leaves missing credentials as `YOUR_…` placeholders. Use `qgis --help` for flags. **Keys are personal.** Never commit real keys or share populated XML, which stores them in plain text. To generate a shareable sample, use `--no-env` without key flags. `list` and `ovital` never substitute credentials.

Use `--require-keys` to stop before overwriting an export if any selected source needs a missing or blank key. This checks presence only.

**Do not scrape Google or Bing tiles.** Unauthorized scraping violates their terms. Respect each provider's licensing, attribution, logos and quotas. Chinese layers may be shifted relative to WGS-84 GPS tracks, including GCJ-02-related offsets. Verify alignment locally. This tool does not transform coordinates. The MIT license covers the code only.

[esri-xml]: https://raw.githubusercontent.com/NTFUjoecole/map-tile-sources/main/examples/esri-world-imagery.xml
[all-xml]: https://raw.githubusercontent.com/NTFUjoecole/map-tile-sources/main/examples/all-sources-template.xml
[picker]: https://raw.githubusercontent.com/NTFUjoecole/map-tile-sources/main/docs/index.html
