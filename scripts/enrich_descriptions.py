#!/usr/bin/env python3
"""Enrich templated tool descriptions in data/tools.json using each tool's official website tagline."""
from __future__ import annotations

import concurrent.futures
import html
import json
import re
import ssl
import sys
import urllib.parse
import urllib.request
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
TOOLS_JSON = ROOT / "data" / "tools.json"

PRICE_ZH = {
    "Free": "免费使用",
    "Freemium": "提供免费版与付费升级方案",
    "Paid": "付费订阅制",
    "Contact": "面向企业提供定制报价",
}

BAD_PATTERNS = (
    "just a moment",
    "attention required",
    "cloudflare",
    "access denied",
    "403 forbidden",
    "404 not found",
    "page not found",
    "enable javascript",
    "verify you are human",
    "bot protection",
    "ddos protection",
    "checking your browser",
    "are you a robot",
)

UA = (
    "Mozilla/5.0 (Windows NT 10.0; Win64; x64) "
    "AppleWebKit/537.36 (KHTML, like Gecko) Chrome/126.0.0.0 Safari/537.36"
)


def is_templated(tool: dict) -> bool:
    s = tool.get("summary", "")
    return s.startswith("面向") and "场景的 AI 工具，聚焦" in s


def clean_text(text: str) -> str:
    text = html.unescape(text or "")
    text = re.sub(r"\s+", " ", text).strip()
    return text


def is_valid_tagline(text: str, name: str) -> bool:
    if not text or len(text) < 12:
        return False
    low = text.lower()
    if any(b in low for b in BAD_PATTERNS):
        return False
    if low.strip(" .|-:") == name.lower().strip():
        return False
    return True


def fetch_official_tagline(url: str, name: str) -> str:
    ctx = ssl.create_default_context()
    req = urllib.request.Request(
        url,
        headers={
            "User-Agent": UA,
            "Accept": "text/html,application/xhtml+xml,application/xml;q=0.9,*/*;q=0.8",
            "Accept-Language": "en-US,en;q=0.9,zh-CN;q=0.8",
        },
    )
    try:
        with urllib.request.urlopen(req, timeout=12, context=ctx) as resp:
            raw = resp.read(250_000).decode("utf-8", errors="replace")
    except Exception:
        return ""

    def meta(attr: str, val: str) -> str:
        pat1 = rf'<meta[^>]+{attr}=["\']{re.escape(val)}["\'][^>]+content=["\']([^"\']+)["\']'
        pat2 = rf'<meta[^>]+content=["\']([^"\']+)["\'][^>]+{attr}=["\']{re.escape(val)}["\']'
        m = re.search(pat1, raw, re.I) or re.search(pat2, raw, re.I)
        return clean_text(m.group(1)) if m else ""

    candidates = [
        meta("property", "og:description"),
        meta("name", "description"),
        meta("name", "twitter:description"),
    ]
    title = meta("property", "og:title")
    if not title:
        mt = re.search(r"<title[^>]*>(.*?)</title>", raw, re.I | re.S)
        title = clean_text(mt.group(1)) if mt else ""
    if title:
        candidates.append(title)

    for c in candidates:
        if is_valid_tagline(c, name):
            return c[:320]
    return ""


def translate_to_zh(text: str) -> str:
    if not text:
        return ""
    # Already mostly Chinese
    zh_chars = len(re.findall(r"[\u4e00-\u9fff]", text))
    if zh_chars >= max(6, len(text) * 0.35):
        return text
    q = urllib.parse.quote(text)
    url = f"https://translate.googleapis.com/translate_a/single?client=gtx&sl=auto&tl=zh-CN&dt=t&q={q}"
    req = urllib.request.Request(url, headers={"User-Agent": UA})
    try:
        with urllib.request.urlopen(req, timeout=10) as resp:
            data = json.loads(resp.read().decode("utf-8"))
        out = "".join(part[0] for part in data[0] if part and part[0])
        return clean_text(out)
    except Exception:
        return text


def build_copy_from_tagline(tool: dict, zh_tagline: str) -> tuple[str, str]:
    tagline = zh_tagline.strip().rstrip("。.;；")
    summary = tagline + "。"
    if len(summary) > 78:
        # Try cutting at first sentence boundary
        for sep in ("。", "！", "!", "；", ";"):
            idx = summary.find(sep)
            if 18 <= idx <= 76:
                summary = summary[: idx + 1]
                break
        else:
            summary = summary[:75].rstrip("，,、 ") + "…"

    price_desc = PRICE_ZH.get(tool.get("pricing", "Freemium"), "提供多种订阅方案")
    plat_str = "、".join(tool.get("platforms") or ["Web"])
    caps = []
    if tool.get("api"):
        caps.append("公开 API")
    if tool.get("mcp"):
        caps.append("MCP 协议")

    body_parts = [f"{tagline}。"]
    body_parts.append(f"定价模式为{price_desc}，支持 {plat_str}。")
    if caps:
        body_parts.append(f"同时提供{'与'.join(caps)}支持，便于开发者集成到现有工作流或智能体中。")
    return summary, "".join(body_parts)


def main() -> int:
    data = json.loads(TOOLS_JSON.read_text(encoding="utf-8"))
    tools: list[dict] = data["tools"]
    targets = [t for t in tools if is_templated(t)]
    print(f"Found {len(targets)} templated tools to enrich from official websites...")
    if not targets:
        return 0

    def process_one(tool: dict) -> tuple[str, str, str] | None:
        raw = fetch_official_tagline(tool["url"], tool["name"])
        if not raw:
            return None
        zh = translate_to_zh(raw)
        if not zh:
            return None
        summary, body = build_copy_from_tagline(tool, zh)
        return tool["slug"], summary, body

    updated = 0
    results: dict[str, tuple[str, str]] = {}
    with concurrent.futures.ThreadPoolExecutor(max_workers=16) as pool:
        for res in pool.map(process_one, targets):
            if res:
                slug, summary, body = res
                results[slug] = (summary, body)

    for t in tools:
        if t["slug"] in results:
            t["summary"], t["body"] = results[t["slug"]]
            updated += 1

    TOOLS_JSON.write_text(json.dumps(data, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    print(f"Enriched {updated}/{len(targets)} tools with official website taglines.")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
