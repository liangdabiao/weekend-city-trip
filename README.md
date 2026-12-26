# Weekend City Trip · 城市周末玩法 Skill 合集

一个仓库，两套互补的 AI Skill：把「周末去哪玩」变成一句话的事，并输出可执行的路线报告与可视化地图。

- 在线演示：https://weekend-city-trip-agent.liangdabiao.com/
- 适用 Agent：Claude Code / Codex / WorkBuddy 等支持 Skill 目录的 AI 编码助手
- 适用地区：中国大陆城市

---

## 目录

- [两个 Skill 怎么选](#两个-skill-怎么选)
- [能力总览](#能力总览)
- [安装](#安装)
- [快速开始](#快速开始)
- [API Key 配置](#api-key-配置)
- [仓库结构](#仓库结构)
- [案例展示](#案例展示)
- [成本与耗时](#成本与耗时)
- [地图合规说明](#地图合规说明)
- [许可与致谢](#许可与致谢)

---

## 两个 Skill 怎么选

| 维度 | `weekend-city-trip` | `weekend-newplay-map` |
|---|---|---|
| 定位 | **全量深度调研**：吃喝玩乐行住 11 个方向全覆盖 | **只追新活动**：首展、首届、快闪、限定市集、演出、手作 |
| 适合谁 | 第一次去某城市、需要完整攻略的人 | 常规景区早就逛遍、只要新鲜玩法的人 |
| 搜索后端 | anysearch WebSearch API（JSON-RPC 2.0） | 腾讯元宝搜索 WSA（SearchPro） |
| 输出物 | 10 节 Markdown 报告 + 可选 HTML 报告 + 可选高德地图面板 | 分日路线表 + 腾讯地图 GL JS 交互地图（单文件 HTML） |
| 地图底图 | 高德 JS API 2.0（需自备高德 Key） | 腾讯地图 GL JS（WorkBuddy 本地代理模式，前端免 Key） |
| 质量机制 | 5 维度自动质检 + 最多 2 轮补查询迭代 | 时限标签高亮 + 坐标逐点核对 + 脚本/占位符校验 |
| 单次调用 | 11–15 次 query | 2–3 组 query（带自动重试） |
| 详细文档 | [`skills/weekend-city-trip/README.md`](skills/weekend-city-trip/README.md) | [`skills/weekend-newplay-map/README.md`](skills/weekend-newplay-map/README.md) |

**组合用法**：先用 `weekend-city-trip` 摸清城市全貌（交通、美食、景点、住宿），再用 `weekend-newplay-map` 锁定本周末独有的新展与限时活动，最后按新活动排线。

---

## 能力总览

### Skill 1 · `weekend-city-trip`（全量城市周末调研）

- 一次覆盖 11 个方向：小红书近期活动、演唱会、集市、球赛、博物馆、优惠门票、喜茶门店、美食街、city walk、5A 景区、地铁路线
- 3 路并行批次查询（5+4+2），整合为 10 节标准 Markdown 攻略
- **质量闭环**：完整性 / 准确性 / 丰富度 / 可执行性 / 信源多样性 5 维度检查，不达标自动补查询（最多 2 轮）
- 可选输出单文件 HTML 报告（GFM 完整支持、打印友好）
- 可选输出高德地图面板：11 类分类标记、搜索、分类筛选、卡片与标记双向联动，坐标预编码、无需 HTTP 服务

### Skill 2 · `weekend-newplay-map`（新活动路线 + 可视化地图）

- 严格排除常规景区，只收录首展 / 巡展首站 / 首届艺术周 / 快闪 / 限定市集 / 演出 / 非遗手作 / 新开艺术空间
- 按「今天 / 明天」分层编排主线、备选线与平行单点，突出 `今天最后一天` / `首届` / `需预约` / `周日闭馆` 等时限标签
- 单文件 HTML 地图：多路线分色、SVG 编号水滴标记、路线连线、日期切换、卡片与标记双向定位、信息窗详情、窄屏自适应
- 元宝搜索偶发「服务未开通」自动重试；坐标使用 GCJ-02 并逐点核对

---

## 安装

### 方式 A：安装整套（两个 Skill 都要）

```bash
# Claude Code / Codex 项目级
cd your-project/
mkdir -p .claude/skills/
git clone https://github.com/liangdabiao/weekend-city-trip.git .claude/skills/weekend-city-trip-suite
```

然后把 `skills/weekend-city-trip/` 与 `skills/weekend-newplay-map/` 两个目录复制到 `.claude/skills/`（或建立软链接）即可。

### 方式 B：只装其中一个

```bash
# 克隆后仅复制需要的子目录
cp -r weekend-city-trip/skills/weekend-newplay-map/ your-project/.workbuddy/skills/
# 或
cp -r weekend-city-trip/skills/weekend-city-trip/ your-project/.claude/skills/
```

也可以用 GitHub Sparse Checkout 只拉取单个子目录：

```bash
git clone --filter=blob:none --sparse https://github.com/liangdabiao/weekend-city-trip.git
cd weekend-city-trip
git sparse-checkout set skills/weekend-newplay-map
```

### 验证安装

在 Agent 中输入 `/skills`，应能看到 `weekend-city-trip` 和 `weekend-newplay-map`。

---

## 快速开始

### 全量调研（Skill 1）

> "利用 city skill 调研下周末广州有什么好玩的，要 HTML 报告"

> "调研上海 7 月 4–5 日，带娃亲子向，并生成地图"

详见 [`skills/weekend-city-trip/README.md`](skills/weekend-city-trip/README.md)。

### 只追新活动 + 地图（Skill 2）

> "文艺青年本周末想去佛山，普通景区早就去过了，只玩新活动和新玩法，给我路线和可视化地图"

直接执行检索：

```bash
python "skills/weekend-newplay-map/scripts/wsa_search.py" \
  --query="佛山 本周末 活动 市集 演出 展览" \
  --cnt=20 --switch="open_summary" --out="wsa_weekend.md"
```

详见 [`skills/weekend-newplay-map/README.md`](skills/weekend-newplay-map/README.md)。

---

## API Key 配置

两个 Skill 均**不内置任何 Key**，需自行申请并写入项目根目录 `.env`（或环境变量）。

| Skill | 变量名 | 申请入口 | 用途 | 是否必需 |
|---|---|---|---|---|
| `weekend-city-trip` | `ANYSEARCH_API_KEY` | https://anysearch.com/console/api-keys | 网页搜索（支持 anonymous 低 QPS） | 可选 |
| `weekend-city-trip` | `AMAP_KEY` | https://console.amap.com/dev/key/app | Web 服务地理编码 | 仅地图生成 |
| `weekend-city-trip` | `AMAP_JS_KEY` | 同上，Web 端（JS API） | 浏览器加载高德底图 | 仅地图生成 |
| `weekend-city-trip` | `AMAP_SECURITY` | 同上，Key 详情页 | JS API 安全密钥 | 仅地图生成 |
| `weekend-newplay-map` | `TENCENTCLOUD_WSA_APIKEY` | https://console.cloud.tencent.com/wsapi/index?tab=apikey | 腾讯元宝搜索 | 必需 |

```dotenv
# 项目根目录 .env（按实际使用的 Skill 填写）
ANYSEARCH_API_KEY=as_sk-xxx
AMAP_KEY=...
AMAP_JS_KEY=...
AMAP_SECURITY=...
TENCENTCLOUD_WSA_APIKEY=...
```

> 高德「Web 端（JS API）Key」与「Web 服务 Key」不能互通；`AMAP_SECURITY` 会出现在生成的高德地图 HTML 中，属高德常规用法，商用请通过后端代理隐藏。

---

## 仓库结构

```
weekend-city-trip/
├── README.md                          # 本文件：合集总览
├── skills/
│   ├── weekend-city-trip/             # Skill 1：全量城市周末调研
│   │   ├── README.md                  # 原版详细 README
│   │   ├── SKILL.md                   # 10 步法主流程
│   │   ├── .env.example / requirements.txt
│   │   ├── references/                # query 模板、报告模板、质检规则、地图生成
│   │   ├── scripts/                   # anysearch CLI、MD→HTML、geocode、inject、validate
│   │   ├── templates/                 # 高德地图面板模板
│   │   └── example/                   # 广州完整产出（报告 MD/HTML、地图、places.json）
│   └── weekend-newplay-map/           # Skill 2：新活动路线 + 腾讯地图可视化
│       ├── README.md                  # 原版 README
│       ├── SKILL.md                   # 4 步主流程 + 验收清单
│       ├── scripts/wsa_search.py      # 元宝搜索自包含带重试封装
│       ├── references/                # WSA 检索细则、地图规范
│       ├── assets/map-template.html   # 可复用地图模板
│       └── examples/                  # 佛山完整案例（路线表 + 地图 + 检索原始结果）
```

---

## 案例展示

| 案例 | 所属 Skill | 内容 |
|---|---|---|
| [广州本周末调查报告](skills/weekend-city-trip/example/广州本周末调查报告_Anysearch版.md) | `weekend-city-trip` | 11 方向 10 节完整调研报告 |
| [广州地图 HTML](skills/weekend-city-trip/example/广州地图_Anysearch版.html) | `weekend-city-trip` | 高德 11 类分类地图面板 |
| [佛山周末新玩法路线](skills/weekend-newplay-map/examples/foshan-weekend-route.md) | `weekend-newplay-map` | 今天/明天分层 + 时限标签 + 速查表 |
| [佛山周末新玩法地图](skills/weekend-newplay-map/examples/foshan-weekend-map.html) | `weekend-newplay-map` | 4 条路线、15+ 点位、腾讯地图交互 |
| [佛山元宝检索原始结果](skills/weekend-newplay-map/examples/wsa_weekend.md) | `weekend-newplay-map` | WSA 查询词与召回内容样本 |

---

## 成本与耗时

| 项目 | `weekend-city-trip` | `weekend-newplay-map` |
|---|---|---|
| 耗时 | 7–15 分钟（含质检与可选地图） | 3–8 分钟 |
| 搜索调用 | anysearch 11–15 次 query | WSA 2–3 组 query |
| 地图服务 | 高德地理编码 30–70 次/城市 + JS 底图（个人免费额度充足） | 腾讯地图 WorkBuddy 本地代理，前端免 Key |
| 本地依赖 | Python 3.7+；可选 `markdown`、`pymdown-extensions` | Python 3、Node.js（仅语法校验） |

---

## 地图合规说明

- 底图仅使用国内合规地图服务：`weekend-city-trip` 使用高德，`weekend-newplay-map` 使用腾讯地图。
- 腾讯地图默认走 WorkBuddy 本地代理模式（`_TMapSecurityConfig` + 无 `key` 的 SDK URL），前端不暴露任何 Key；坐标为 GCJ-02。
- 生成地图后须用 `present_files` 打开预览，不依赖自建 HTTP 服务。

---

## 许可与致谢

MIT License。报告与地图内容来自公开网页，仅供个人参考，商用请自行核实版权。

特别感谢：[linux.do](https://linux.do) 社区、[anysearch](https://anysearch.com/)、腾讯云元宝搜索（WSA）、高德开放平台、腾讯位置服务。
