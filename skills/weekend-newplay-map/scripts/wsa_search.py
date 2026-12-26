#!/usr/bin/env python3
"""元宝搜索（WSA）自包含带重试封装：自动读项目 .env，落盘 markdown。

接口：POST https://api.wsa.cloud.tencent.com/SearchPro
环境变量：TENCENTCLOUD_WSA_APIKEY
"""
import argparse
import json
import os
import sys
import time
import urllib.request
from pathlib import Path

HOST = "https://api.wsa.cloud.tencent.com/SearchPro"


def load_key():
    key = os.getenv("TENCENTCLOUD_WSA_APIKEY")
    if key:
        return key
    for base in [Path.cwd(), *Path.cwd().parents]:
        env = base / ".env"
        if env.exists():
            for line in env.read_text(encoding="utf-8").splitlines():
                if line.strip().startswith("TENCENTCLOUD_WSA_APIKEY="):
                    return line.split("=", 1)[1].strip().strip('"').strip("'")
    return None


def request(query, key, cnt, switch, freshness, site=""):
    body = {"Query": query, "Cnt": cnt}
    if switch:
        body["Switch"] = switch
    if freshness:
        body["Freshness"] = freshness
    if site:
        body["Site"] = site
    req = urllib.request.Request(
        HOST,
        data=json.dumps(body).encode("utf-8"),
        headers={
            "Authorization": "Bearer " + key,
            "Content-Type": "application/json; charset=utf-8",
        },
        method="POST",
    )
    with urllib.request.urlopen(req, timeout=30) as resp:
        data = json.loads(resp.read().decode("utf-8"))["Response"]
    if data.get("Error"):
        return None, data["Error"].get("Message", "unknown error")
    return data.get("Pages", []), None


def format_pages(query, pages):
    lines = [f"## 查询词:{query}, 搜索结果:{len(pages)}条"]
    for idx, raw in enumerate(pages, 1):
        try:
            p = json.loads(raw) if isinstance(raw, str) else raw
        except ValueError:
            continue
        display = p.get("display") or {}
        title = display.get("title") or p.get("title") or ""
        url = display.get("url") or p.get("url") or ""
        snippet = p.get("passage") or p.get("content") or ""
        content = p.get("content") or ""
        date = display.get("date") or p.get("date") or ""
        site = p.get("site") or ""
        score = p.get("score") or 0.0
        if not title or not snippet:
            continue
        line = (
            f"{idx}. [{title}]({url})\n"
            f"    - 摘要: {snippet}\n"
            f"    - 内容发布时间: {date}\n"
            f"    - 网站: {site}"
        )
        if content and content != snippet:
            line += f"\n    - 正文: {content}"
        if score:
            line += f"\n    - 相关性得分: {score}"
        lines.append(line)
    return "\n".join(lines)


def main():
    p = argparse.ArgumentParser(description="元宝搜索（WSA）带重试封装")
    p.add_argument("--query", required=True)
    p.add_argument("--cnt", type=int, default=20, choices=[10, 20, 30, 40, 50])
    p.add_argument("--switch", default="open_summary")
    p.add_argument("--freshness", default="")
    p.add_argument("--site", default="")
    p.add_argument("--out", default="")
    p.add_argument("--retries", type=int, default=10)
    a = p.parse_args()

    key = load_key()
    if not key:
        print("MISSING_KEY: 请在项目根目录 .env 写入 TENCENTCLOUD_WSA_APIKEY")
        sys.exit(2)

    last_err = ""
    for i in range(1, a.retries + 1):
        try:
            pages, err = request(a.query, key, a.cnt, a.switch, a.freshness, a.site)
            if err is None:
                out = format_pages(a.query, pages)
                if a.out:
                    Path(a.out).write_text(out, encoding="utf-8")
                print(f"OK on try {i}: {len(out)} chars -> {a.out or 'stdout'}")
                return
            last_err = err
        except Exception as e:  # noqa: BLE001
            last_err = str(e)
        time.sleep(0.4)
    print(f"FAILED after {a.retries} tries. Last error: {last_err}")
    sys.exit(1)


if __name__ == "__main__":
    main()
