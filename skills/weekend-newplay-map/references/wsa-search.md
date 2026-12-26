# 元宝搜索（WSA）执行细则

## 1. Key 配置

- 变量名：`TENCENTCLOUD_WSA_APIKEY`。
- 存放位置：**当前项目根目录 `.env`**（不放用户目录、不放 skill 目录、不进 git）。
- 开通入口：https://console.cloud.tencent.com/wsapi/index?tab=apikey

`scripts/wsa_search.py` 按「环境变量 → 当前目录及各级父目录 `.env`」顺序读取，无需手动 export。

## 2. 一键检索

```bash
python "D:/weekend-newplay-map/scripts/wsa_search.py" \
  --query="佛山 2026年12月26日 12月27日 周末 活动 市集 演出 展览" \
  --cnt=20 --switch="open_summary" --out="wsa_weekend.md"
```

参数：`--cnt` 取 10/20/30/40/50；`--switch=open_summary` 让 passage 升级为模型友好摘要；`--freshness=d7` / `m1` 限时效；`--retries` 默认 10。

脚本自包含，直接请求 `POST https://api.wsa.cloud.tencent.com/SearchPro`，无需额外安装元宝搜索官方 Skill。

## 3. 查询词模板（至少跑 2–3 组）

以 `{city}`、`{date_expr}` 替换：

1. `{city} {date_expr} 周末 活动 市集 演出 展览` — 抓本周末全量活动
2. `{city} {date_expr} 首展 快闪 沉浸式 新玩法 手作 青年` — 抓「新」与「限时」
3. `{city} 新玩法 沉浸式体验 非遗手作 陶艺 艺术空间 小众 2026` — 抓常设新空间做补充
4. 对高价值线索做定向复核：`{city} {活动名} 时间 票价 地址`

`--switch=open_summary` 输出很长（20 条可达 150KB+），先 `grep -n "^[0-9]*\. \[" <file>` 列标题，再按行号 `sed -n 'a,bp'` 精读，不要全文塞进上下文。

## 4. 错误与重试

- 「服务未开通」为接口偶发抖动，不是 Key 无效；重试 3–10 次通常恢复。
- `MISSING_KEY` → 检查 `.env` 是否在**运行工作目录**或其父目录。
- 若持续失败，确认腾讯云控制台已开通 WSA 服务且 Key 有额度；仍失败才降级为公开网页搜索，并在交付中注明。

## 5. 筛选口径

从结果中提炼时，只保留同时满足以下条件的条目：

- 有明确时间（日期 / 场次 / 展期）和地点；
- 属于「新开 / 首届 / 首展 / 巡展首站 / 限定 / 快闪 / 市集 / 演出 / 体验」；
- 与人群偏好匹配（文艺青年优先：当代展、艺术空间、小剧场、手作、独立书店、音乐现场）。

丢弃：常规 5A/4A 景区、常年开放园林寺庙、纯商业促销、无日期的老旧攻略。
