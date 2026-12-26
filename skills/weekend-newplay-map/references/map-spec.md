# 腾讯地图 GL JS 可视化规范

## 合规红线

- 只允许腾讯地图 / 高德 / 百度 / 天地图；默认腾讯地图，禁止 Google、OSM、Mapbox、Leaflet+OSM。
- 前端**不得出现任何真实 Key**；SDK URL 不带 `key=`。
- 默认代理模式：`_TMapSecurityConfig` 必须在 SDK `<script>` 之前设置，保留 `__WB_HTTP_PORT__`、`__WB_TMAP_SECRET__` 原样占位符，不额外调用 `TMap.setConfig()`。
- 坐标系 **GCJ-02**；容器需固定高度（`height: 100vh`）；不传 `mapStyleId`（默认矢量底图，自定义样式会导致空白灰底）。

## 合规模板骨架

```html
<script>
  window._TMapSecurityConfig = {
    serviceHost: 'http://127.0.0.1:__WB_HTTP_PORT__/_TMapService/_wbt/__WB_TMAP_SECRET__',
  };
</script>
<script src="https://map.qq.com/api/gljs?v=1.exp"></script>
```

## 数据结构

`assets/map-template.html` 中 `ROUTES` 为唯一数据源：

```js
const ROUTES = [
  {
    id: 'r1', day: 'd1', color: '#d95f3a',   // day: d1 / d2 / d3
    title: '今天 · 主题', meta: '14:30 起',
    stops: [
      { n: 1, time: '14:30', name: '展名', badge: '今天最后一天',
        desc: '看点/票价/时长', addr: '完整地址', lat: 23.0202, lng: 113.1129 }
    ]
  }
];
```

- `badge` 含「首」时自动套用绿色徽章，其余为红色限定徽章。
- `lineLayer` 默认跳过 `id === 'r4'`（平行单点线，不连成路线）；新增平行路线沿用该约定。
- 连线前对重复坐标去重（`|Δlat|<0.0001 && |Δlng|<0.0001`），避免同址多点画零长度线段。

## 关键 API（均已实测）

| 用途 | 用法 |
|---|---|
| 地图 | `new TMap.Map('map', { zoom, center: new TMap.LatLng(lat,lng), pitch: 0, rotation: 0 })` |
| 编号标记 | `new TMap.MarkerStyle({ width:36, height:46, anchor:{x:18,y:45}, src: dataUriSvg })` + `new TMap.MultiMarker({ map, styles, geometries })` |
| 路线连线 | `new TMap.PolylineStyle({ color, width:5, borderWidth:2, borderColor:'#fff', lineCap:'round' })` + `new TMap.MultiPolyline` |
| 信息窗 | `new TMap.InfoWindow({ map, position, offset:{x:0,y:-44}, content })`，`setContent` / `open` / `close` |
| 定位动画 | `map.easeTo({ center: new TMap.LatLng(lat,lng), zoom: 15 }, { duration: 550 })` |
| 筛选刷新 | `markerLayer.setGeometries(...)`、`lineLayer.setGeometries(...)` |
| 点击 | `markerLayer.on('click', evt => ...evt.geometry.properties.key)` |

图层类名带 `Multi` 前缀，样式类名不带；`TMap.service.*` 需 `&libraries=service`。不确定的参数查官方 JSAPI GL 文档，不要臆造。

## 坐标核对

优先来源：腾讯地图 / 高德地点页、场馆官网地址、公开经纬度检索。同一场馆多活动可共用坐标；跨区场馆必须分别核对，宁可少标也不要标错。

## 交付前校验

```bash
python -c "import re;s=open(r'<html>',encoding='utf-8').read();print('placeholders:', '__WB_HTTP_PORT__' in s, '__WB_TMAP_SECRET__' in s, 'key_free:', 'gljs?v=1.exp\"' in s and '?key=' not in s);open(r'_check.js','w',encoding='utf-8').write(re.findall(r'<script>(.*?)</script>',s,re.S)[-1])" && node --check _check.js && rm -f _check.js
```

通过后调用 `present_files(["<html绝对路径>"])` 打开预览；不要用 `python -m http.server`。
