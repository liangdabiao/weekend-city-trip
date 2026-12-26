# weekend-newplay-map

面向「常规景区已逛遍」用户的城市周末新玩法路线与可视化地图 Skill。输入城市与日期，自动检索限时新活动、编排路线，并输出可交互的单文件 HTML 地图。

## 是什么

一套可复用的周末出行内容生产流程：元宝搜索（WSA）实时检索 → 筛选新活动/新玩法 → 按日期和地理邻近度排线 → 腾讯地图 GL JS 可视化。只收录首展、首届艺术周、快闪、限定市集、演出、手作体验、新开艺术空间等限时内容，不安排常规景区。

## 能力

- 实时检索指定城市本周末的新活动与限时玩法，原始结果留档可回溯
- 输出「今天 / 明天」分层的文字路线表，突出「今天最后一天 / 首届 / 需预约 / 周日闭馆」等时限标签
- 生成单文件 HTML 地图：多路线分色、编号标记、路线连线、日期切换、卡片与标记双向定位、信息窗详情
- 附带天气、市内交通、穿衣与预算提示

## 安装

1. 将整个目录复制到项目 `.workbuddy/skills/weekend-newplay-map/`（或作为独立 Skill 目录使用）。
2. 在项目根目录 `.env` 写入元宝搜索 Key：

```dotenv
TENCENTCLOUD_WSA_APIKEY=你的Key
```

Key 需在[腾讯云元宝搜索控制台](https://console.cloud.tencent.com/wsapi/index?tab=apikey)开通并创建。不要将 Key 写入 Skill 文件或前端 HTML。

3. 依赖：Python 3、Node.js（仅用于交付前脚本语法校验）。

## 快速开始

对助手说：

> 文艺青年本周末想去佛山，普通景区都去过了，只想玩新活动，给我路线和可视化地图。

或直接执行检索：

```bash
python "D:/weekend-newplay-map/scripts/wsa_search.py" \
  --query="佛山 本周末 活动 市集 演出 展览" \
  --cnt=20 --switch="open_summary" --out="wsa_weekend.md"
```

后续按 `SKILL.md` 的四步流程完成筛选、排线与地图生成，最终用预览打开 HTML。

## 目录

```
weekend-newplay-map/
├── README.md                      # 标准说明
├── SKILL.md                       # 执行主线：输入、流程、验收
├── scripts/wsa_search.py          # 元宝搜索带重试封装
├── references/
│   ├── wsa-search.md              # Key 配置、查询词模板、筛选口径
│   └── map-spec.md                # 地图合规、GCJ-02、API 与校验
├── assets/map-template.html       # 可复用地图模板
└── examples/                      # 佛山完整案例（路线表 + 地图 + 检索原始结果）
```

## 成本与依赖服务

| 项目 | 说明 |
|---|---|
| 元宝搜索 WSA | 按腾讯云实际计费，新账号有免费额度；本流程每次运行 2–3 组查询 |
| 腾讯地图 GL JS | 默认走 WorkBuddy 本地代理模式，前端无需申请 Key、无额外费用 |
| 本地运行 | Python 3、Node.js，无第三方 pip 包依赖 |

## 适用范围

- 中国境内城市的周末/小长假新活动规划
- 需要地图可视化与点位详情的出行路线
- 坐标统一使用 GCJ-02，底图仅使用合规国内地图服务
