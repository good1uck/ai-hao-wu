#!/usr/bin/env python3
"""Sync newly discovered AI tools into data/tools.json using public factual metadata only.

Fetches category & tool listings from the public MCP endpoint, extracts only
factual fields (name, official URL, category, pricing, platforms, API/MCP flags),
deduplicates against existing entries in data/tools.json, generates original
Simplified Chinese summaries/descriptions, and optionally captures covers and
rebuilds the static site.
"""
from __future__ import annotations

import argparse
import concurrent.futures
import datetime as dt
import json
import os
import re
import subprocess
import sys
import time
import urllib.error
import urllib.request
from pathlib import Path
from urllib.parse import urlparse

ROOT = Path(__file__).resolve().parents[1]
TOOLS_JSON = ROOT / "data" / "tools.json"
MCP_URL = "https://bestaithings.com/mcp"
SITEMAP_URL = "https://bestaithings.com/sitemap.xml"

# Map upstream category slugs to ai-hao-wu's 20 categories
CATEGORY_MAP = {
    "ai-assistants": "ai-assistants",
    "software-development": "software-dev",
    "software-dev": "software-dev",
    "image": "image",
    "video": "video",
    "voice": "voice",
    "podcasting": "voice",
    "content-creation": "content",
    "content": "content",
    "productivity": "productivity",
    "business": "productivity",
    "human-resources": "productivity",
    "research": "research",
    "healthcare": "research",
    "legal": "research",
    "design": "design",
    "3d": "design",
    "marketing": "marketing",
    "e-commerce": "marketing",
    "meetings": "meetings",
    "music": "music",
    "presentations": "presentations",
    "translation": "translation",
    "automation": "automation",
    "data": "data",
    "finance": "data",
    "education": "education",
    "customer-support": "customer-support",
    "sales": "sales",
    "real-estate": "sales",
    "security": "security",
}

CATEGORY_ZH_HINTS = {
    "ai-assistants": ("AI 助手", "日常问答、对话协作与通用任务处理"),
    "software-dev": ("软件开发", "代码编写、调试、审查与应用构建"),
    "image": ("图像生成与编辑", "文生图、修图与视觉素材创作"),
    "video": ("视频创作", "视频生成、剪辑与数字人制作"),
    "voice": ("语音与音频", "语音合成、克隆、识别与播客音频处理"),
    "content": ("内容创作", "文章写作、文案生成与多媒体内容生产"),
    "productivity": ("效率与办公", "个人效率提升、文档协作与日常事务管理"),
    "research": ("研究与检索", "信息检索、文献整理与深度专题调研"),
    "design": ("创意与设计", "界面设计、视觉海报与 3D 创意资产制作"),
    "marketing": ("营销与增长", "营销文案、电商素材与获客增长辅助"),
    "meetings": ("会议转写", "会议录音转写、纪要提炼与行动项跟踪"),
    "music": ("音乐创作", "AI 作曲、编曲与人声分离"),
    "presentations": ("演示文稿", "幻灯片自动排版与演示内容生成"),
    "translation": ("翻译与多语言", "多语种机器翻译与双语阅读辅助"),
    "automation": ("自动化工作流", "跨应用工作流编排与智能体自动化执行"),
    "data": ("数据分析", "数据处理、可视化分析与业务洞察"),
    "education": ("教育与学习", "学习辅导、知识梳理与教学辅助"),
    "customer-support": ("客户支持", "智能客服应答、工单分流与售后支持"),
    "sales": ("销售辅助", "线索挖掘、外呼跟进与客户关系管理"),
    "security": ("安全与合规", "安全检测、风险评估与合规防护"),
}

PRICE_ZH = {
    "Free": "免费使用",
    "Freemium": "提供免费版与付费升级方案",
    "Paid": "付费订阅制",
    "Contact": "面向企业提供定制报价",
}

PLATFORM_MAP = {
    "web": "Web",
    "ios": "iOS",
    "android": "Android",
    "macos": "macOS",
    "mac": "macOS",
    "windows": "Windows",
    "linux": "Linux",
    "desktop": "桌面端",
    "command line": "CLI",
    "cli": "CLI",
    "chrome": "浏览器插件",
    "browser extension": "浏览器插件",
    "api": "API",
    "slack": "Slack",
    "vscode": "IDE 插件",
    "vs code": "IDE 插件",
}


def mcp_call(tool_name: str, arguments: dict | None = None, retries: int = 5) -> str:
    payload = {
        "jsonrpc": "2.0",
        "id": 1,
        "method": "tools/call",
        "params": {"name": tool_name, "arguments": arguments or {}},
    }
    data = json.dumps(payload).encode("utf-8")
    for attempt in range(retries):
        try:
            req = urllib.request.Request(
                MCP_URL,
                data=data,
                headers={
                    "Content-Type": "application/json",
                    "Accept": "application/json, text/event-stream",
                    "User-Agent": "ai-hao-wu-sync/1.0",
                },
                method="POST",
            )
            with urllib.request.urlopen(req, timeout=25) as resp:
                raw = resp.read().decode("utf-8", errors="replace")
            parsed = None
            for line in raw.splitlines():
                if line.startswith("data: "):
                    parsed = json.loads(line[6:])
                    break
            if parsed is None:
                parsed = json.loads(raw)
            content = parsed.get("result", {}).get("content", [])
            return content[0].get("text", "") if content else ""
        except urllib.error.HTTPError as e:
            if attempt == retries - 1:
                raise
            wait = 15.0 * (attempt + 1) if e.code == 429 else 1.5 * (attempt + 1)
            time.sleep(wait)
        except Exception:
            if attempt == retries - 1:
                raise
            time.sleep(1.5 * (attempt + 1))
    return ""


def normalize_host(url: str) -> str:
    try:
        host = urlparse(url).netloc.lower()
        if host.startswith("www."):
            host = host[4:]
        return host
    except Exception:
        return ""


def normalize_pricing(raw: str) -> str:
    low = raw.lower()
    if "freemium" in low:
        return "Freemium"
    if "contact" in low or "sales" in low or "custom" in low:
        return "Contact"
    if "free" in low and "paid" not in low and "$" not in low:
        return "Free"
    if "paid" in low or "$" in low or "/month" in low or "/year" in low:
        return "Paid"
    return "Freemium"


def normalize_platforms(raw: str) -> list[str]:
    result: list[str] = []
    for part in re.split(r"[,/|]", raw):
        token = part.strip().lower()
        if not token:
            continue
        mapped = PLATFORM_MAP.get(token)
        if not mapped:
            for k, v in PLATFORM_MAP.items():
                if k in token:
                    mapped = v
                    break
        if mapped and mapped not in result:
            result.append(mapped)
    return result or ["Web"]


def parse_factual_metadata(slug: str, raw_text: str, fallback_cat: str) -> dict | None:
    """Extract only structured factual metadata lines; ignore prose paragraphs."""
    name = ""
    url = ""
    pricing = "Freemium"
    platforms: list[str] = ["Web"]
    api = False
    mcp = False
    added = dt.date.today().isoformat()
    category = CATEGORY_MAP.get(fallback_cat, "productivity")

    for line in raw_text.splitlines():
        s = line.strip()
        if not name and s.startswith("# "):
            name = s[2:].strip()
        elif s.startswith("Website:"):
            url = s.split(":", 1)[1].strip()
        elif s.startswith("Categories:"):
            cats_raw = s.split(":", 1)[1].strip()
            first_cat = cats_raw.split(",")[0].strip().lower().replace(" ", "-")
            if first_cat in CATEGORY_MAP:
                category = CATEGORY_MAP[first_cat]
        elif s.startswith("Pricing:"):
            pricing = normalize_pricing(s.split(":", 1)[1].strip())
        elif s.startswith("Runs on:"):
            platforms = normalize_platforms(s.split(":", 1)[1].strip())
        elif s.startswith("Public API:"):
            api = "yes" in s.split(":", 1)[1].strip().lower()
        elif s.startswith("MCP server:"):
            mcp = "yes" in s.split(":", 1)[1].strip().lower()
        elif s.startswith("Listing updated:"):
            val = s.split(":", 1)[1].strip()
            if re.fullmatch(r"\d{4}-\d{2}-\d{2}", val):
                added = val

    if not name or not url or not url.startswith(("http://", "https://")):
        return None

    return {
        "slug": slug,
        "name": name,
        "url": url,
        "category": category,
        "pricing": pricing,
        "api": api,
        "mcp": mcp,
        "platforms": platforms,
        "added": added,
    }


def generate_chinese_copy_template(meta: dict) -> tuple[str, str]:
    """Generate original Simplified Chinese summary and body from factual metadata."""
    cat_label, cat_focus = CATEGORY_ZH_HINTS.get(
        meta["category"], ("AI 工具", "智能辅助与效率提升")
    )
    price_desc = PRICE_ZH.get(meta["pricing"], "提供多种订阅方案")
    plat_str = "、".join(meta["platforms"])

    cap_parts = []
    if meta["api"]:
        cap_parts.append("开放 API")
    if meta["mcp"]:
        cap_parts.append("支持 MCP")
    cap_suffix = f"，{'且'.join(cap_parts)}" if cap_parts else ""

    summary = f"面向{cat_label}场景的 AI 工具，聚焦{cat_focus}，{price_desc}{cap_suffix}。"

    body_parts = [
        f"{meta['name']} 是一款定位于{cat_label}方向的 AI 产品，主要服务于{cat_focus}等高频需求。",
        f"定价模式为{price_desc}，目前支持 {plat_str} 等使用方式。",
    ]
    if meta["api"] and meta["mcp"]:
        body_parts.append("同时提供公开 API 与 MCP 协议支持，便于开发者集成到现有工作流或 AI 智能体中。")
    elif meta["api"]:
        body_parts.append("提供公开 API 接口，适合有自动化或二次开发需求的团队接入。")
    elif meta["mcp"]:
        body_parts.append("支持 MCP 协议，可直接接入支持 MCP 的桌面端或编程助手。")
    else:
        body_parts.append("产品以开箱即用的客户端/网页体验为主，具体功能与最新套餐以官网说明为准。")

    return summary, "".join(body_parts)


def discover_upstream_slugs() -> list[tuple[str, str]]:
    """Return list of (slug, fallback_category_slug) from sitemap.xml (with MCP fallback)."""
    for attempt in range(3):
        try:
            req = urllib.request.Request(
                SITEMAP_URL,
                headers={"User-Agent": "ai-hao-wu-sync/1.0"},
            )
            with urllib.request.urlopen(req, timeout=25) as resp:
                xml = resp.read().decode("utf-8", errors="replace")
            slugs = sorted(set(re.findall(r"https://bestaithings\.com/tool/([a-z0-9-]+)", xml)))
            if slugs:
                return [(s, "productivity") for s in slugs]
        except Exception as e:
            if attempt == 2:
                print(f"[warn] sitemap fetch failed ({e}), falling back to MCP browse_category", file=sys.stderr)
            else:
                time.sleep(1.0 * (attempt + 1))

    cats_text = mcp_call("list_categories")
    categories: list[str] = []
    for line in cats_text.splitlines():
        m = re.match(r"^([a-z0-9-]+):", line.strip())
        if m:
            categories.append(m.group(1))

    discovered: dict[str, str] = {}
    for cat in categories:
        try:
            text = mcp_call("browse_category", {"category": cat, "limit": 20})
        except Exception as e:
            print(f"[warn] browse_category({cat}) failed: {e}", file=sys.stderr)
            continue
        for m in re.finditer(r"https://bestaithings\.com/tool/([a-z0-9-]+)", text):
            slug = m.group(1)
            if slug not in discovered:
                discovered[slug] = cat
    return list(discovered.items())


def main() -> int:
    parser = argparse.ArgumentParser(description="Sync new AI tools into data/tools.json")
    parser.add_argument("--max-new", type=int, default=0, help="Max new tools to add (0 = unlimited)")
    parser.add_argument("--workers", type=int, default=3, help="Concurrent metadata fetch workers")
    parser.add_argument("--delay", type=float, default=0.35, help="Per-request politeness delay in seconds")
    parser.add_argument("--capture-covers", action="store_true", help="Capture covers for newly added tools")
    parser.add_argument("--build", action="store_true", help="Run npm run build after syncing")
    parser.add_argument("--dry-run", action="store_true", help="Only report missing tools without writing")
    args = parser.parse_args()

    data = json.loads(TOOLS_JSON.read_text(encoding="utf-8"))
    existing_tools: list[dict] = data["tools"]
    existing_slugs = {t["slug"] for t in existing_tools}
    existing_hosts = {normalize_host(t["url"]) for t in existing_tools if t.get("url")}

    print("Discovering upstream catalog...")
    upstream = discover_upstream_slugs()
    candidates = [(s, c) for s, c in upstream if s not in existing_slugs]
    print(f"Upstream total: {len(upstream)} | Existing: {len(existing_tools)} | New candidates: {len(candidates)}")

    if args.max_new > 0:
        candidates = candidates[: args.max_new]

    if args.dry_run:
        for s, c in candidates[:20]:
            print(f"  + {s} ({c})")
        if len(candidates) > 20:
            print(f"  ... and {len(candidates) - 20} more")
        return 0

    if not candidates:
        print("Catalog is already up to date.")
        return 0

    def fetch_one(item: tuple[str, str]) -> dict | None:
        slug, up_cat = item
        if args.delay > 0:
            time.sleep(args.delay)
        try:
            raw = mcp_call("get_tool", {"tool": slug})
            return parse_factual_metadata(slug, raw, up_cat)
        except Exception as e:
            print(f"[warn] get_tool({slug}) failed: {e}", file=sys.stderr)
            return None

    added_tools: list[dict] = []
    with concurrent.futures.ThreadPoolExecutor(max_workers=args.workers) as pool:
        for meta in pool.map(fetch_one, candidates):
            if not meta:
                continue
            host = normalize_host(meta["url"])
            if host and host in existing_hosts:
                continue
            if host:
                existing_hosts.add(host)
            summary, body = generate_chinese_copy_template(meta)
            entry = {
                "slug": meta["slug"],
                "name": meta["name"],
                "url": meta["url"],
                "category": meta["category"],
                "pricing": meta["pricing"],
                "api": meta["api"],
                "mcp": meta["mcp"],
                "platforms": meta["platforms"],
                "summary": summary,
                "body": body,
                "added": meta["added"],
            }
            added_tools.append(entry)

    if not added_tools:
        print("No net-new unique tools to add.")
        return 0

    data["tools"].extend(added_tools)
    TOOLS_JSON.write_text(json.dumps(data, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    new_slugs = [t["slug"] for t in added_tools]
    print(f"Added {len(added_tools)} new tools (total now: {len(data['tools'])}).")

    print("Enriching newly added tools with official website taglines...")
    subprocess.run(
        [sys.executable, str(ROOT / "scripts" / "enrich_descriptions.py")],
        cwd=str(ROOT),
        check=False,
    )

    if args.capture_covers:
        print(f"Capturing covers for {len(new_slugs)} new tools...")
        subprocess.run(
            [sys.executable, str(ROOT / "scripts" / "capture_covers.py"), *new_slugs],
            cwd=str(ROOT),
            check=False,
        )

    if args.build:
        print("Rebuilding static HTML and CSS...")
        npm_cmd = "npm.cmd" if os.name == "nt" else "npm"
        subprocess.run([npm_cmd, "run", "build"], cwd=str(ROOT), check=True)

    return 0


if __name__ == "__main__":
    raise SystemExit(main())
