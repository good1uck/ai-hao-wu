#!/usr/bin/env python3
"""Generate AI 好物 — BestAIThings-inspired Editorial Directory (GitHub Pages /ai-hao-wu/)."""
from __future__ import annotations

import json
import shutil
import sys
from collections import defaultdict
from pathlib import Path
from urllib.parse import urlparse

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "scripts"))
from icons import ICONS  # noqa: E402

OUT = ROOT
BASE = "/ai-hao-wu"
DATA = json.loads((ROOT / "data" / "tools.json").read_text(encoding="utf-8"))

SITE = DATA["site"]
CATEGORIES = {c["slug"]: c for c in DATA["categories"]}
TOOLS = DATA["tools"]
TOOLS_SORTED = sorted(TOOLS, key=lambda t: t.get("added", ""), reverse=True)
TOOLS_BY_SLUG = {t["slug"]: t for t in TOOLS}

PRICE_ZH = {
    "Free": "免费",
    "Freemium": "免费增值",
    "Paid": "付费",
    "Contact": "企业定制",
}

CATEGORY_ICONS = {
    "ai-assistants": "sparkles",
    "software-dev": "code",
    "image": "image",
    "video": "video",
    "voice": "mic",
    "content": "pen-tool",
    "productivity": "zap",
    "research": "book-open",
    "design": "palette",
    "marketing": "megaphone",
    "meetings": "users",
    "music": "music",
    "presentations": "presentation",
    "translation": "languages",
    "automation": "workflow",
    "data": "chart-column",
    "education": "graduation-cap",
    "customer-support": "life-buoy",
    "sales": "trending-up",
    "security": "shield",
}

POPULAR_SLUGS = ["chatgpt", "claude", "deepseek", "cursor", "midjourney", "perplexity"]


def esc(s: object) -> str:
    return (
        str(s)
        .replace("&", "&amp;")
        .replace("<", "&lt;")
        .replace(">", "&gt;")
        .replace('"', "&quot;")
    )


def href(path: str) -> str:
    if not path.startswith("/"):
        path = "/" + path
    return BASE + path


def initial(name: str) -> str:
    cleaned = name.strip()
    if not cleaned:
        return "?"
    for ch in cleaned:
        if "A" <= ch.upper() <= "Z" or ch.isdigit():
            return ch.upper()
    return cleaned[0]


def host_label(url: str) -> str:
    try:
        host = urlparse(url).netloc.lower()
        if host.startswith("www."):
            host = host[4:]
        return host or url
    except Exception:
        return url


def price_zh(p: str) -> str:
    return PRICE_ZH.get(p, p or "—")


def icon(name: str, cls: str = "h-4 w-4 shrink-0") -> str:
    svg = ICONS.get(name, ICONS["sparkles"])
    if 'class="' in svg:
        return svg.replace('class="', f'class="{cls} ', 1)
    return svg.replace("<svg", f'<svg class="{cls}"', 1)


def cat_icon_name(slug: str) -> str:
    return CATEGORY_ICONS.get(slug, "sparkles")


def counts() -> dict[str, int]:
    c: dict[str, int] = defaultdict(int)
    for t in TOOLS:
        c[t["category"]] += 1
    return c


def ranked_categories() -> list[tuple[int, dict]]:
    c = counts()
    ranked = [(c.get(cat["slug"], 0), cat) for cat in DATA["categories"] if c.get(cat["slug"], 0)]
    ranked.sort(key=lambda x: (-x[0], x[1]["name"]))
    return ranked


def head(title: str, description: str, canonical_path: str) -> str:
    return f"""<!DOCTYPE html>
<html lang="zh-CN">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<meta name="color-scheme" content="light dark">
<script>(function(){{try{{var s=localStorage.getItem("color-scheme");var m=document.querySelector('meta[name="color-scheme"]');if(s==="dark"||s==="light"){{if(m)m.content=s;document.documentElement.classList.toggle("dark",s==="dark");}}else{{var d=window.matchMedia("(prefers-color-scheme: dark)").matches;document.documentElement.classList.toggle("dark",d);}}}}catch(e){{}}}})();</script>
<title>{esc(title)}</title>
<meta name="description" content="{esc(description)}">
<link rel="canonical" href="https://good1uck.github.io{href(canonical_path)}">
<link rel="stylesheet" href="{href('/css/style.css')}">
</head>
<body>
<div class="site-frame">
"""


def header() -> str:
    n = len(TOOLS)
    return f"""<header class="relative z-40 border-b border-[var(--border)] bg-[var(--surface)] py-4">
  <div class="site-container flex items-center justify-between gap-4">
    <a class="inline-flex shrink-0 items-center gap-2.5 no-underline" href="{href('/')}" aria-label="{esc(SITE['name'])} 首页">
      <span class="ai-badge" aria-hidden="true">ai</span>
      <span class="text-[1.0625rem] font-semibold tracking-[-0.03em] text-[var(--ink)]">{esc(SITE['name'])}</span>
    </a>

    <div class="hidden max-w-sm flex-1 md:block">
      <button type="button" id="cmd-open" class="relative flex w-full items-center rounded-md border border-[var(--border)] bg-[var(--subtle)] py-2 pl-9 pr-14 text-left text-sm text-[var(--ink-faint)] transition-colors hover:border-[var(--ink-faint)] hover:text-[var(--ink)]" aria-haspopup="dialog" aria-controls="cmdk">
        <span class="pointer-events-none absolute left-3 top-1/2 -translate-y-1/2">{icon('search', 'h-4 w-4')}</span>
        <span class="truncate">搜索 {n} 款 AI 工具…</span>
        <span class="pointer-events-none absolute right-2.5 top-1/2 flex -translate-y-1/2 items-center gap-0.5">
          <kbd class="kbd">⌘K</kbd>
        </span>
      </button>
    </div>

    <nav class="hidden items-center gap-5 md:flex" aria-label="主导航">
      <a class="text-[0.9375rem] text-[var(--ink-muted)] underline decoration-[var(--border)] underline-offset-4 transition-colors hover:text-[var(--ink)] hover:decoration-[var(--ink)]" href="{href('/#directory')}">全部目录</a>
      <a class="text-[0.9375rem] text-[var(--ink-muted)] underline decoration-[var(--border)] underline-offset-4 transition-colors hover:text-[var(--ink)] hover:decoration-[var(--ink)]" href="{href('/about/')}">关于</a>
      <a class="inline-flex items-center rounded-lg bg-[var(--ink)] px-4 py-2 text-sm font-medium text-[var(--surface)] no-underline transition-opacity hover:opacity-85" href="{href('/?pricing=free#directory')}">免费工具</a>
    </nav>

    <div class="flex items-center gap-2 md:hidden">
      <button type="button" id="cmd-open-mobile" class="inline-flex h-9 w-9 items-center justify-center rounded-md border border-[var(--border)] bg-[var(--subtle)] text-[var(--ink-muted)] transition-colors hover:text-[var(--ink)]" aria-label="打开搜索" aria-haspopup="dialog" aria-controls="cmdk">
        {icon('search', 'h-4 w-4')}
      </button>
      <button type="button" id="mobile-menu-btn" class="inline-flex h-9 w-9 items-center justify-center rounded-md border border-[var(--border)] bg-[var(--subtle)] text-[var(--ink-muted)] transition-colors hover:text-[var(--ink)]" aria-label="打开菜单" aria-expanded="false" aria-controls="mobile-menu">
        {icon('menu', 'h-4 w-4')}
      </button>
    </div>
  </div>

  <div id="mobile-menu" class="hidden border-t border-[var(--border)] bg-[var(--surface)] px-5 py-4 md:hidden">
    <nav class="flex flex-col gap-3 text-sm" aria-label="移动端导航">
      <a class="py-1 font-medium text-[var(--ink)] no-underline" href="{href('/#directory')}">全部目录</a>
      <a class="py-1 font-medium text-[var(--ink)] no-underline" href="{href('/?pricing=free#directory')}">免费工具</a>
      <a class="py-1 font-medium text-[var(--ink)] no-underline" href="{href('/about/')}">关于本站</a>
    </nav>
  </div>
</header>
"""


def cmd_palette() -> str:
    options = []
    for t in TOOLS_SORTED:
        cat = CATEGORIES.get(t["category"], {}).get("name", "")
        options.append(
            {
                "name": t["name"],
                "summary": t["summary"],
                "href": href("/tool/" + t["slug"] + "/"),
                "category": cat,
                "pricing": price_zh(t.get("pricing", "")),
                "search": " ".join(
                    [
                        t["name"],
                        t["summary"],
                        cat,
                        t.get("pricing", ""),
                        price_zh(t.get("pricing", "")),
                        "api" if t.get("api") else "",
                        "mcp" if t.get("mcp") else "",
                    ]
                ).lower(),
            }
        )
    payload = json.dumps(options, ensure_ascii=False)
    return f"""<div id="cmdk" class="fixed inset-0 z-50 hidden" role="dialog" aria-modal="true" aria-label="搜索工具">
  <div class="absolute inset-0 bg-black/50 backdrop-blur-[1px]" data-cmd-dismiss></div>
  <div class="relative mx-auto mt-[10vh] w-[min(100%-1.5rem,580px)] overflow-hidden rounded-lg border border-[var(--border)] bg-[var(--surface)] shadow-2xl">
    <div class="flex items-center gap-2.5 border-b border-[var(--border)] px-4">
      {icon('search', 'h-4 w-4 text-[var(--ink-faint)]')}
      <input id="cmd-input" type="search" class="h-12 w-full border-0 bg-transparent text-sm text-[var(--ink)] outline-none placeholder:text-[var(--ink-faint)]" placeholder="搜索工具名称、分类、API 或 MCP…" autocomplete="off" spellcheck="false" aria-label="搜索工具" aria-controls="cmd-list" aria-autocomplete="list">
      <kbd class="kbd hidden sm:inline-flex">Esc</kbd>
      <button type="button" class="inline-flex h-8 w-8 items-center justify-center rounded-md text-[var(--ink-faint)] hover:bg-[var(--hover)] hover:text-[var(--ink)] sm:hidden" data-cmd-dismiss aria-label="关闭">{icon('x','h-4 w-4')}</button>
    </div>
    <ul id="cmd-list" class="max-h-[54vh] overflow-y-auto divide-y divide-[var(--border-soft)] p-1.5" role="listbox" aria-label="搜索结果"></ul>
    <div id="cmd-empty" class="hidden px-4 py-10 text-center text-sm text-[var(--ink-faint)]">没有匹配的工具</div>
    <div class="flex items-center justify-between border-t border-[var(--border)] bg-[var(--subtle)] px-4 py-2 font-mono text-[0.6875rem] text-[var(--ink-faint)]">
      <span>↑↓ 选择 · Enter 打开</span>
      <span>⌘K 搜索 · ⌘⇧D 切换主题</span>
    </div>
  </div>
</div>
<script type="application/json" id="cmd-data">{payload}</script>
"""


def footer() -> str:
    ranked = ranked_categories()[:12]
    cat_links = "".join(
        f'<a class="truncate transition-colors hover:text-white no-underline" href="{href("/category/" + cat["slug"] + "/")}">{esc(cat["name"])}</a>'
        for _, cat in ranked
    )
    return f"""{cmd_palette()}
<footer class="mt-auto border-t border-[#ffffff14] bg-[#0b0b0f] py-14 text-sm text-[#a1a1aa] md:py-16">
  <div class="site-container">
    <div class="grid gap-10 md:grid-cols-12">
      <div class="md:col-span-4">
        <div class="flex items-center justify-between gap-3">
          <a class="inline-flex items-center gap-2.5 text-white no-underline" href="{href('/')}">
            <span class="ai-badge" aria-hidden="true">ai</span>
            <span class="text-[1.0625rem] font-semibold tracking-[-0.03em] text-white">{esc(SITE['name'])}</span>
          </a>
          <button type="button" data-theme-toggle class="inline-flex h-8 items-center gap-1.5 rounded-md border border-[#ffffff1f] bg-[#141418] px-2.5 font-mono text-[0.6875rem] text-[#d4d4d8] transition-colors hover:border-[#ffffff3d] hover:text-white" aria-label="切换深色或浅色模式" title="切换主题 (⌘⇧D)">
            <span class="theme-icon-moon items-center gap-1.5">{icon('moon', 'h-3.5 w-3.5')}<span>深色</span></span>
            <span class="theme-icon-sun items-center gap-1.5">{icon('sun', 'h-3.5 w-3.5 text-spark')}<span>浅色</span></span>
          </button>
        </div>
        <p class="mt-4 leading-relaxed text-[#a1a1aa]">独立非官方中文 AI 工具目录。与所列产品厂商无关，亦与 Best AI Things 或其他同名目录无关。内容基于公开信息人工整理，请以各工具官网为准。</p>
      </div>

      <div class="md:col-span-2">
        <h2 class="font-mono text-[0.6875rem] uppercase tracking-[0.12em] text-[#71717a]">站点</h2>
        <ul class="mt-4 space-y-2.5">
          <li><a class="transition-colors hover:text-white no-underline" href="{href('/')}">首页</a></li>
          <li><a class="transition-colors hover:text-white no-underline" href="{href('/#directory')}">全部目录</a></li>
          <li><a class="transition-colors hover:text-white no-underline" href="{href('/?pricing=free#directory')}">免费工具</a></li>
          <li><a class="transition-colors hover:text-white no-underline" href="{href('/?mcp=1#directory')}">支持 MCP</a></li>
          <li><a class="transition-colors hover:text-white no-underline" href="{href('/about/')}">关于本站</a></li>
        </ul>
      </div>

      <div class="md:col-span-6">
        <h2 class="font-mono text-[0.6875rem] uppercase tracking-[0.12em] text-[#71717a]">热门分类</h2>
        <div class="mt-4 grid grid-cols-2 gap-x-6 gap-y-2.5 sm:grid-cols-3">
          {cat_links}
        </div>
      </div>
    </div>

    <div class="mt-12 flex flex-wrap items-center justify-between gap-4 border-t border-[#ffffff1a] pt-6 font-mono text-[0.6875rem] tracking-[0.08em] text-[#71717a]">
      <span>{esc(SITE['name'])} · 收录 {len(TOOLS)} 款工具 · {len(CATEGORIES)} 个分类</span>
      <span>⌘K 搜索 · ⌘⇧D 切换主题</span>
    </div>
  </div>
</footer>
</div>
<script src="{href('/js/app.js')}" defer></script>
</body>
</html>
"""


def cover_path(slug: str) -> str | None:
    if (ROOT / "images" / "tools" / f"{slug}.webp").exists():
        return href(f"/images/tools/{slug}.webp")
    return None


def tool_card(t: dict, index: int = 0, paginate: bool = False) -> str:
    cat = CATEGORIES.get(t["category"], {})
    cat_name = cat.get("name", "")
    host = host_label(t["url"])
    meta_parts = [price_zh(t.get("pricing", ""))]
    if t.get("api"):
        meta_parts.append("API")
    if t.get("mcp"):
        meta_parts.append("MCP")
    meta_str = " / ".join(meta_parts)

    extra_cls = " hidden" if (paginate and index >= 24) else ""
    img_src = cover_path(t["slug"])
    if img_src:
        loading = "eager" if index < 6 else "lazy"
        fetch_prio = ' fetchpriority="high"' if index < 3 else ""
        preview_html = f"""  <div class="relative aspect-[16/10] overflow-hidden border border-[var(--border)] bg-[var(--subtle)]">
    <img src="{img_src}" alt="{esc(t['name'])} 首页封面" width="800" height="500" loading="{loading}" decoding="async"{fetch_prio} class="h-full w-full object-cover object-top transition-transform duration-300 group-hover:scale-[1.02]">
  </div>"""
    else:
        cat_svg = icon(cat_icon_name(t["category"]), "h-4 w-4 text-[var(--ink-faint)]")
        big_svg = icon(cat_icon_name(t["category"]), "h-12 w-12 text-[var(--ink)] opacity-[0.06]")
        preview_html = f"""  <div class="relative aspect-[16/10] overflow-hidden border border-[var(--border)] bg-[var(--subtle)]" aria-hidden="true">
    <div class="flex items-center justify-between border-b border-[var(--border)] bg-[var(--surface)] px-2.5 py-1.5">
      <div class="flex items-center gap-1">
        <span class="h-1.5 w-1.5 rounded-full bg-[var(--border)]"></span>
        <span class="h-1.5 w-1.5 rounded-full bg-[var(--border)]"></span>
        <span class="h-1.5 w-1.5 rounded-full bg-[var(--border)]"></span>
      </div>
      <span class="max-w-[75%] truncate font-mono text-[0.6875rem] text-[var(--ink-faint)]">{esc(host)}</span>
    </div>
    <div class="bg-dot-grid relative flex h-[calc(100%-25px)] flex-col items-center justify-center px-4 text-center">
      <div class="pointer-events-none absolute right-3 bottom-2">{big_svg}</div>
      <div class="flex items-center gap-2">
        <span class="inline-grid h-8 w-8 place-items-center rounded border border-[var(--border)] bg-[var(--surface)] font-mono text-xs font-bold text-[var(--ink)] transition-transform duration-200 group-hover:-translate-y-0.5">{esc(initial(t['name']))}</span>
        <span class="inline-grid h-8 w-8 place-items-center rounded border border-[var(--border)] bg-[var(--surface)]">{cat_svg}</span>
      </div>
      <span class="mt-2.5 max-w-full truncate font-display text-sm font-semibold tracking-tight text-[var(--ink)]">{esc(t['name'])}</span>
    </div>
  </div>"""

    return f"""<article class="tool-card group{extra_cls}" data-tool data-index="{index}"
  data-pricing="{esc(t.get('pricing','').lower())}"
  data-api="{1 if t.get('api') else 0}"
  data-mcp="{1 if t.get('mcp') else 0}"
  data-category="{esc(t['category'])}">
  <div class="mb-3 flex items-center justify-between gap-2">
    <span class="truncate font-mono text-[0.6875rem] uppercase tracking-[0.08em] text-[var(--ink-faint)]">{esc(cat_name)}</span>
    <a class="relative z-10 inline-flex h-6 w-6 shrink-0 items-center justify-center rounded text-[var(--ink-faint)] transition-colors hover:bg-[var(--subtle)] hover:text-[var(--ink)]" href="{esc(t['url'])}" target="_blank" rel="noopener noreferrer" aria-label="访问 {esc(t['name'])} 官网" title="访问官网">
      {icon('arrow-up-right', 'h-3.5 w-3.5')}
    </a>
  </div>

{preview_html}

  <h3 class="mt-4 text-lg font-semibold tracking-tight text-[var(--ink)]">
    <a class="no-underline after:absolute after:inset-0" href="{href('/tool/' + t['slug'] + '/')}">{esc(t['name'])}</a>
  </h3>
  <p class="mt-1.5 line-clamp-2 text-sm leading-relaxed text-[var(--ink-muted)]">{esc(t['summary'])}</p>
  <p class="mt-auto pt-4 font-mono text-[0.6875rem] uppercase tracking-[0.08em] text-[var(--ink-faint)]">{esc(meta_str)}</p>
</article>
"""


def directory_sidebar(tools_scope: list[dict], active_category: str = "all") -> str:
    ranked = ranked_categories()
    all_active = ' data-active="true"' if active_category == "all" else ""
    cat_items = [
        f'<a class="sidebar-item no-underline"{all_active} href="{href("/#directory")}">'
        f'<span class="flex min-w-0 items-center gap-2">{icon("layout-grid", "sidebar-icon h-4 w-4 shrink-0")}<span class="truncate">全部工具</span></span>'
        f'<span class="font-mono text-[0.6875rem] tabular-nums text-[var(--ink-faint)]">{len(TOOLS)}</span></a>'
    ]

    lead_n = 10
    extra_count = max(0, len(ranked) - lead_n)
    active_in_extra = any(
        cat["slug"] == active_category for _, cat in ranked[lead_n:]
    )

    for i, (ncat, cat) in enumerate(ranked):
        is_active = cat["slug"] == active_category
        act = ' data-active="true"' if is_active else ""
        hidden_cls = " md:hidden" if (i >= lead_n and not active_in_extra) else ""
        extra_attr = ' data-cat-extra="1"' if i >= lead_n else ""
        cat_items.append(
            f'<a class="sidebar-item no-underline{hidden_cls}"{act}{extra_attr} href="{href("/category/" + cat["slug"] + "/")}">'
            f'<span class="flex min-w-0 items-center gap-2">{icon(cat_icon_name(cat["slug"]), "sidebar-icon h-4 w-4 shrink-0")}<span class="truncate">{esc(cat["name"])}</span></span>'
            f'<span class="font-mono text-[0.6875rem] tabular-nums text-[var(--ink-faint)]">{ncat}</span></a>'
        )

    more_btn = ""
    if extra_count > 0:
        expanded = "true" if active_in_extra else "false"
        label = "收起分类" if active_in_extra else f"展开更多 (+{extra_count})"
        more_btn = (
            f'<button type="button" id="sidebar-cat-more" class="mt-2 hidden w-full items-center gap-1 py-1 text-left font-mono text-[0.6875rem] text-[var(--ink-faint)] transition-colors hover:text-[var(--ink)] md:inline-flex" aria-expanded="{expanded}">'
            f'<span>{label}</span>{icon("chevron-down", "h-3.5 w-3.5")}</button>'
        )

    n_all = len(tools_scope)
    n_free = sum(1 for t in tools_scope if t.get("pricing") == "Free")
    n_freemium = sum(1 for t in tools_scope if t.get("pricing") == "Freemium")
    n_paid = sum(1 for t in tools_scope if t.get("pricing") == "Paid")
    n_api = sum(1 for t in tools_scope if t.get("api"))
    n_mcp = sum(1 for t in tools_scope if t.get("mcp"))

    def fbtn(label: str, key: str, count: int, active: bool = False) -> str:
        act = ' data-active="true"' if active else ""
        return (
            f'<button type="button" class="sidebar-item w-auto text-left md:w-full"{act} data-filter-btn="{key}">'
            f'<span class="truncate">{label}</span>'
            f'<span class="font-mono text-[0.6875rem] tabular-nums text-[var(--ink-faint)]">{count}</span></button>'
        )

    return f"""<aside class="min-w-0" aria-label="目录筛选">
  <div class="space-y-6 md:sticky md:top-6 md:space-y-8">
    <nav aria-label="分类">
      <h2 class="label mb-2.5">分类</h2>
      <div class="scrollbar-none -mx-5 flex gap-4 overflow-x-auto border-b border-[var(--border)] px-5 md:mx-0 md:block md:space-y-0.5 md:overflow-visible md:border-b-0 md:px-0">
        {''.join(cat_items)}
      </div>
      {more_btn}
    </nav>

    <div role="group" aria-label="筛选条件">
      <h2 class="label mb-2.5">筛选</h2>
      <div class="scrollbar-none -mx-5 flex gap-4 overflow-x-auto border-b border-[var(--border)] px-5 md:mx-0 md:block md:space-y-0.5 md:overflow-visible md:border-b-0 md:px-0">
        {fbtn("全部", "all", n_all, True)}
        {fbtn("免费", "free", n_free)}
        {fbtn("免费增值", "freemium", n_freemium)}
        {fbtn("付费", "paid", n_paid)}
        {fbtn("有 API", "api", n_api)}
        {fbtn("有 MCP", "mcp", n_mcp)}
      </div>
    </div>
  </div>
</aside>
"""


def hero_widget() -> str:
    popular = [TOOLS_BY_SLUG[s] for s in POPULAR_SLUGS if s in TOOLS_BY_SLUG]
    if len(popular) < 6:
        seen = {t["slug"] for t in popular}
        for t in TOOLS_SORTED:
            if t["slug"] not in seen:
                popular.append(t)
                seen.add(t["slug"])
            if len(popular) == 6:
                break

    pop_rows = "".join(
        f'<a class="flex items-center justify-between gap-3 border-b border-[var(--border-soft)] px-4 py-3 text-sm transition-colors last:border-b-0 hover:bg-[var(--hover)] no-underline" href="{href("/tool/" + t["slug"] + "/")}">'
        f'<span class="flex min-w-0 items-center gap-2.5"><span class="inline-grid h-6 w-6 shrink-0 place-items-center rounded border border-[var(--border)] bg-[var(--subtle)] font-mono text-[0.6875rem] font-semibold text-[var(--ink)]">{esc(initial(t["name"]))}</span>'
        f'<span class="truncate font-medium text-[var(--ink)]">{esc(t["name"])}</span></span>'
        f'<span class="shrink-0 font-mono text-[0.6875rem] text-[var(--ink-faint)]">{esc(CATEGORIES.get(t["category"], {}).get("name", ""))}</span></a>'
        for t in popular[:6]
    )

    top_cats = ranked_categories()[:6]
    cat_rows = "".join(
        f'<a class="flex items-center justify-between gap-3 border-b border-[var(--border-soft)] px-4 py-3 text-sm transition-colors last:border-b-0 hover:bg-[var(--hover)] no-underline" href="{href("/category/" + cat["slug"] + "/")}">'
        f'<span class="flex min-w-0 items-center gap-2.5 text-[var(--ink)]">{icon(cat_icon_name(cat["slug"]), "h-4 w-4 shrink-0 text-[var(--ink-faint)]")}<span class="truncate font-medium">{esc(cat["name"])}</span></span>'
        f'<span class="shrink-0 font-mono text-[0.6875rem] tabular-nums text-[var(--ink-faint)]">{ncat}</span></a>'
        for ncat, cat in top_cats
    )

    n_free = sum(1 for t in TOOLS if t.get("pricing") == "Free")
    n_freemium = sum(1 for t in TOOLS if t.get("pricing") == "Freemium")
    n_paid = sum(1 for t in TOOLS if t.get("pricing") == "Paid")
    n_api = sum(1 for t in TOOLS if t.get("api"))
    n_mcp = sum(1 for t in TOOLS if t.get("mcp"))

    features = [
        ("完全免费", "free", n_free),
        ("免费增值", "freemium", n_freemium),
        ("付费专业版", "paid", n_paid),
        ("开放 API", "api", n_api),
        ("支持 MCP 协议", "mcp", n_mcp),
        ("浏览全部工具", "all", len(TOOLS)),
    ]
    feat_rows = "".join(
        f'<button type="button" data-jump-filter="{key}" class="flex w-full items-center justify-between gap-3 border-b border-[var(--border-soft)] px-4 py-3 text-left text-sm transition-colors last:border-b-0 hover:bg-[var(--hover)]">'
        f'<span class="truncate font-medium text-[var(--ink)]">{label}</span>'
        f'<span class="shrink-0 font-mono text-[0.6875rem] tabular-nums text-[var(--ink-faint)]">{cnt}</span></button>'
        for label, key, cnt in features
    )

    return f"""<div class="border border-[var(--border)] bg-[var(--surface)]">
  <div class="grid grid-cols-3 border-b border-[var(--border)]" role="tablist" aria-label="快速浏览">
    <button type="button" class="hero-tab" role="tab" id="tab-popular" aria-controls="panel-popular" aria-selected="true">精选热门</button>
    <button type="button" class="hero-tab" role="tab" id="tab-category" aria-controls="panel-category" aria-selected="false">按分类</button>
    <button type="button" class="hero-tab" role="tab" id="tab-feature" aria-controls="panel-feature" aria-selected="false">按特性</button>
  </div>
  <div id="panel-popular" role="tabpanel" aria-labelledby="tab-popular">
    {pop_rows}
  </div>
  <div id="panel-category" role="tabpanel" aria-labelledby="tab-category" class="hidden">
    {cat_rows}
  </div>
  <div id="panel-feature" role="tabpanel" aria-labelledby="tab-feature" class="hidden">
    {feat_rows}
  </div>
</div>"""


def build_home() -> None:
    cards = "\n".join(
        tool_card(t, index=i, paginate=True) for i, t in enumerate(TOOLS_SORTED)
    )
    n = len(TOOLS)
    remaining = max(0, n - 24)
    load_more = (
        f'<button type="button" id="load-more" data-batch="24" class="mt-6 block w-full border border-[var(--border)] bg-[var(--surface)] py-3 text-center font-mono text-xs tracking-[0.08em] text-[var(--ink-muted)] transition-colors hover:bg-[var(--hover)] hover:text-[var(--ink)]">加载更多工具（剩余 {remaining} 款）</button>'
        if remaining > 0
        else ""
    )

    html = (
        head(f"{SITE['name']} · {SITE['tagline']}", SITE["description"], "/")
        + header()
        + f"""
<main class="grow">
  <section class="border-b border-[var(--border)]">
    <div class="site-container grid grid-cols-[minmax(0,1fr)] gap-10 py-14 md:py-20 lg:grid-cols-[minmax(0,1fr)_380px] lg:items-start">
      <div>
        <p class="label mb-4">AI 好物 · 独立中文目录</p>
        <h1 class="font-display text-[2.5rem] font-bold leading-[1.06] text-[var(--ink)] sm:text-5xl lg:text-[4rem]">发现真正好用的<br>AI 工具与产品</h1>
        <p class="mt-5 max-w-xl text-base leading-relaxed text-[var(--ink-muted)] md:text-lg">手选收录 <span class="font-mono font-medium tabular-nums text-[var(--ink)]">{n}</span> 款 AI 工具，覆盖 {len(CATEGORIES)} 个常见场景。不刷榜、不搬运，一页看清定位、收费模式、API 与 MCP 支持情况。</p>
        <div class="mt-8 flex flex-wrap items-center gap-5">
          <a class="inline-flex items-center gap-2 rounded-lg bg-[var(--ink)] px-5 py-2.5 text-sm font-medium text-[var(--surface)] no-underline transition-opacity hover:opacity-85" href="#directory">浏览全部工具 {icon('chevron-right', 'h-4 w-4')}</a>
          <a class="text-sm font-medium text-[var(--ink-muted)] underline decoration-[var(--border)] underline-offset-4 transition-colors hover:text-[var(--ink)] hover:decoration-[var(--ink)]" href="{href('/about/')}">了解收录原则</a>
        </div>
      </div>
      {hero_widget()}
    </div>
  </section>

  <section id="directory" class="site-container scroll-mt-4 py-12">
    <div class="grid gap-8 md:grid-cols-[190px_minmax(0,1fr)] md:gap-10">
      {directory_sidebar(TOOLS_SORTED, active_category="all")}
      <div class="min-w-0">
        <div class="mb-4 flex items-center justify-between gap-3">
          <p id="result-status" class="label">共 {n} 款工具 · 按收录时间排序</p>
          <button type="button" id="filter-reset" class="hidden font-mono text-[0.6875rem] text-[var(--ink-muted)] underline underline-offset-4 hover:text-[var(--ink)]">重置筛选</button>
        </div>
        <div id="tool-list" data-paginate="1" class="grid grid-cols-1 border-l border-t border-[var(--border)] sm:grid-cols-2 xl:grid-cols-3">
          {cards}
        </div>
        {load_more}
        <p id="empty" class="mt-6 hidden border border-dashed border-[var(--border)] bg-[var(--subtle)] px-4 py-12 text-center text-sm text-[var(--ink-faint)]">没有符合当前条件的工具，换个筛选试试。</p>
      </div>
    </div>
  </section>
</main>
"""
        + footer()
    )
    (OUT / "index.html").write_text(html, encoding="utf-8")


def build_about() -> None:
    d = OUT / "about"
    d.mkdir(parents=True, exist_ok=True)
    html = (
        head(f"关于 · {SITE['name']}", SITE["description"], "/about/")
        + header()
        + f"""
<main class="grow">
  <section class="border-b border-[var(--border)]">
    <div class="site-container py-14 md:py-20">
      <p class="label mb-4">ABOUT</p>
      <h1 class="font-display text-4xl font-bold leading-[1.08] text-[var(--ink)] md:text-5xl">关于 {esc(SITE['name'])}</h1>
      <p class="mt-5 max-w-2xl text-lg leading-relaxed text-[var(--ink-muted)]">{esc(SITE['description'])}</p>
    </div>
  </section>

  <section class="site-container divide-y divide-[var(--border)]">
    <div class="grid gap-4 py-10 md:grid-cols-[190px_minmax(0,1fr)] md:gap-10">
      <h2 class="label pt-1">收录标准</h2>
      <div class="max-w-2xl space-y-4 text-base leading-relaxed text-[var(--ink-muted)]">
        <p>本站是手选、可持续扩充的中文 AI 工具目录，覆盖通用助手、软件开发、图像视频、语音音乐、研究与自动化等 {len(CATEGORIES)} 个方向。</p>
        <p>每个工具页面均由人工整理核心定位、收费档位、开放 API 与 MCP 支持状态以及可用平台，不爬取其他目录，不伪造评分与用户量。</p>
      </div>
    </div>

    <div class="grid gap-4 py-10 md:grid-cols-[190px_minmax(0,1fr)] md:gap-10">
      <h2 class="label pt-1">独立声明</h2>
      <div class="max-w-2xl space-y-4 text-base leading-relaxed text-[var(--ink-muted)]">
        <p>与所列产品及厂商均无隶属或商业背书关系；亦与 Best AI Things 或其他同类目录站点无关。各工具的功能与定价变化较快，请以官方网站最新说明为准。</p>
      </div>
    </div>

    <div class="grid gap-4 py-10 md:grid-cols-[190px_minmax(0,1fr)] md:gap-10">
      <h2 class="label pt-1">快捷操作</h2>
      <div class="max-w-2xl space-y-3 text-sm text-[var(--ink-muted)]">
        <p class="flex items-center gap-3"><kbd class="kbd">⌘K</kbd><span>在任意页面快速打开全局工具搜索</span></p>
        <p class="flex items-center gap-3"><kbd class="kbd">⌘⇧D</kbd><span>一键切换浅色 / 深色阅读主题</span></p>
        <div class="pt-4">
          <a class="inline-flex items-center gap-2 rounded-lg bg-[var(--ink)] px-5 py-2.5 text-sm font-medium text-[var(--surface)] no-underline transition-opacity hover:opacity-85" href="{href('/')}">返回工具目录 {icon('chevron-right', 'h-4 w-4')}</a>
        </div>
      </div>
    </div>
  </section>
</main>
"""
        + footer()
    )
    (d / "index.html").write_text(html, encoding="utf-8")


def build_categories() -> None:
    cat_root = OUT / "category"
    if cat_root.exists():
        shutil.rmtree(cat_root)
    by_cat: dict[str, list] = defaultdict(list)
    for t in TOOLS_SORTED:
        by_cat[t["category"]].append(t)

    for slug, cat in CATEGORIES.items():
        tools = by_cat.get(slug, [])
        if not tools:
            continue
        d = cat_root / slug
        d.mkdir(parents=True, exist_ok=True)
        cards = "\n".join(tool_card(t, index=i, paginate=False) for i, t in enumerate(tools))
        html = (
            head(f"{cat['name']} · {SITE['name']}", cat["desc"], f"/category/{slug}/")
            + header()
            + f"""
<main class="grow">
  <section class="border-b border-[var(--border)]">
    <div class="site-container py-12 md:py-16">
      <nav class="mb-5 flex flex-wrap items-center gap-1.5 font-mono text-xs text-[var(--ink-faint)]" aria-label="面包屑">
        <a class="transition-colors hover:text-[var(--ink)] no-underline" href="{href('/')}">首页</a>
        {icon('chevron-right', 'h-3.5 w-3.5')}
        <span class="text-[var(--ink)]">{esc(cat['name'])}</span>
      </nav>
      <div class="flex items-center gap-3">
        <span class="inline-grid h-10 w-10 place-items-center rounded-md border border-[var(--border)] bg-[var(--subtle)] text-[var(--ink)]">{icon(cat_icon_name(slug), 'h-5 w-5')}</span>
        <h1 class="font-display text-4xl font-bold tracking-[-0.03em] text-[var(--ink)] md:text-5xl">{esc(cat['name'])}</h1>
      </div>
      <p class="mt-4 max-w-2xl text-base leading-relaxed text-[var(--ink-muted)] md:text-lg">{esc(cat['desc'])} · 共收录 <span class="font-mono tabular-nums text-[var(--ink)]">{len(tools)}</span> 款工具。</p>
    </div>
  </section>

  <section id="directory" class="site-container scroll-mt-4 py-12">
    <div class="grid gap-8 md:grid-cols-[190px_minmax(0,1fr)] md:gap-10">
      {directory_sidebar(tools, active_category=slug)}
      <div class="min-w-0">
        <div class="mb-4 flex items-center justify-between gap-3">
          <p id="result-status" class="label">{esc(cat['name'])} · 共 {len(tools)} 款工具</p>
          <button type="button" id="filter-reset" class="hidden font-mono text-[0.6875rem] text-[var(--ink-muted)] underline underline-offset-4 hover:text-[var(--ink)]">重置筛选</button>
        </div>
        <div id="tool-list" class="grid grid-cols-1 border-l border-t border-[var(--border)] sm:grid-cols-2 xl:grid-cols-3">
          {cards}
        </div>
        <p id="empty" class="mt-6 hidden border border-dashed border-[var(--border)] bg-[var(--subtle)] px-4 py-12 text-center text-sm text-[var(--ink-faint)]">该分类下没有符合当前筛选的工具。</p>
      </div>
    </div>
  </section>
</main>
"""
            + footer()
        )
        (d / "index.html").write_text(html, encoding="utf-8")


def build_tools() -> None:
    tool_root = OUT / "tool"
    if tool_root.exists():
        shutil.rmtree(tool_root)
    by_cat: dict[str, list] = defaultdict(list)
    for t in TOOLS_SORTED:
        by_cat[t["category"]].append(t)

    for t in TOOLS:
        d = tool_root / t["slug"]
        d.mkdir(parents=True, exist_ok=True)
        cat = CATEGORIES.get(
            t["category"], {"name": t["category"], "slug": t["category"]}
        )
        platforms = "、".join(t.get("platforms") or []) or "—"
        api_txt = "支持" if t.get("api") else "未收录"
        mcp_txt = "支持" if t.get("mcp") else "未收录"
        site = host_label(t["url"])
        added = t.get("added", "—")

        related = [x for x in by_cat.get(t["category"], []) if x["slug"] != t["slug"]][:3]
        related_html = ""
        if related:
            rel_cards = "\n".join(tool_card(x, index=i, paginate=False) for i, x in enumerate(related))
            related_html = f"""
  <section class="site-container py-12">
    <div class="mb-6 flex items-center justify-between gap-4">
      <h2 class="label">同分类更多工具 · {esc(cat['name'])}</h2>
      <a class="font-mono text-xs text-[var(--ink-muted)] underline decoration-[var(--border)] underline-offset-4 hover:text-[var(--ink)]" href="{href('/category/' + cat['slug'] + '/')}">查看全部</a>
    </div>
    <div class="grid grid-cols-1 border-l border-t border-[var(--border)] sm:grid-cols-2 lg:grid-cols-3">
      {rel_cards}
    </div>
  </section>"""

        cap_pills = [
            f'<span class="inline-flex items-center rounded border border-[var(--border)] bg-[var(--surface)] px-2.5 py-1 font-mono text-xs text-[var(--ink)]">{esc(price_zh(t.get("pricing","")))}</span>'
        ]
        if t.get("api"):
            cap_pills.append('<span class="inline-flex items-center rounded border border-[var(--border)] bg-[var(--surface)] px-2.5 py-1 font-mono text-xs text-[var(--ink)]">API</span>')
        if t.get("mcp"):
            cap_pills.append('<span class="inline-flex items-center rounded border border-[var(--border)] bg-[var(--surface)] px-2.5 py-1 font-mono text-xs text-[var(--ink)]">MCP</span>')

        img_src = cover_path(t["slug"])
        if img_src:
            detail_preview_body = f'<img src="{img_src}" alt="{esc(t["name"])} 官网截图" width="800" height="500" decoding="async" fetchpriority="high" class="block aspect-[16/10] w-full object-cover object-top">'
        else:
            detail_preview_body = f"""        <div class="bg-dot-grid flex flex-col items-center justify-center px-6 py-14 text-center sm:py-16">
          <div class="flex items-center gap-3">
            <span class="inline-grid h-12 w-12 place-items-center rounded-md border border-[var(--border)] bg-[var(--surface)] font-mono text-lg font-bold text-[var(--ink)]">{esc(initial(t['name']))}</span>
            <span class="inline-grid h-12 w-12 place-items-center rounded-md border border-[var(--border)] bg-[var(--surface)] text-[var(--ink-muted)]">{icon(cat_icon_name(cat['slug']), 'h-5 w-5')}</span>
          </div>
          <p class="mt-4 font-display text-2xl font-bold text-[var(--ink)] sm:text-3xl">{esc(t['name'])}</p>
          <p class="mt-2 max-w-lg text-sm text-[var(--ink-muted)]">{esc(t['summary'])}</p>
          <div class="mt-5 flex flex-wrap items-center justify-center gap-2">
            {''.join(cap_pills)}
          </div>
        </div>"""

        html = (
            head(f"{t['name']} · {SITE['name']}", t["summary"], f"/tool/{t['slug']}/")
            + header()
            + f"""
<main class="grow">
  <div class="site-container pt-8">
    <nav class="flex flex-wrap items-center gap-1.5 font-mono text-xs text-[var(--ink-faint)]" aria-label="面包屑">
      <a class="transition-colors hover:text-[var(--ink)] no-underline" href="{href('/')}">首页</a>
      {icon('chevron-right', 'h-3.5 w-3.5')}
      <a class="transition-colors hover:text-[var(--ink)] no-underline" href="{href('/category/' + cat['slug'] + '/')}">{esc(cat['name'])}</a>
      {icon('chevron-right', 'h-3.5 w-3.5')}
      <span class="text-[var(--ink)]">{esc(t['name'])}</span>
    </nav>
  </div>

  <section class="border-b border-[var(--border)]">
    <div class="site-container grid gap-10 pb-12 pt-6 lg:grid-cols-[minmax(0,1fr)_360px] lg:items-start">
      <div>
        <h1 class="font-display text-4xl font-bold leading-[1.08] text-[var(--ink)] md:text-5xl">{esc(t['name'])}</h1>
        <p class="mt-4 max-w-2xl text-lg leading-relaxed text-[var(--ink-muted)] md:text-xl">{esc(t['summary'])}</p>
        <div class="mt-7 flex flex-wrap items-center gap-3">
          <a class="inline-flex items-center gap-2 rounded-lg bg-[var(--ink)] px-5 py-2.5 text-sm font-medium text-[var(--surface)] no-underline transition-opacity hover:opacity-85" href="{esc(t['url'])}" rel="noopener noreferrer" target="_blank">访问 {esc(site)} {icon('arrow-up-right','h-4 w-4')}</a>
          <a class="inline-flex items-center gap-1.5 rounded-lg border border-[var(--border)] bg-[var(--surface)] px-4 py-2.5 text-sm font-medium text-[var(--ink)] no-underline transition-colors hover:bg-[var(--hover)]" href="{href('/category/' + cat['slug'] + '/')}">{icon(cat_icon_name(cat['slug']), 'h-4 w-4 text-[var(--ink-faint)]')} {esc(cat['name'])}</a>
        </div>
      </div>

      <dl class="divide-y divide-[var(--border)] border border-[var(--border)] bg-[var(--surface)] text-sm">
        <div class="grid grid-cols-[96px_minmax(0,1fr)] gap-3 px-4 py-3">
          <dt class="label self-center">网站</dt>
          <dd class="m-0 min-w-0 break-words"><a class="text-[var(--ink)] underline decoration-[var(--border)] underline-offset-4 hover:decoration-[var(--ink)]" href="{esc(t['url'])}" rel="noopener noreferrer" target="_blank">{esc(site)}</a></dd>
        </div>
        <div class="grid grid-cols-[96px_minmax(0,1fr)] gap-3 px-4 py-3">
          <dt class="label self-center">分类</dt>
          <dd class="m-0"><a class="text-[var(--ink)] underline decoration-[var(--border)] underline-offset-4 hover:decoration-[var(--ink)]" href="{href('/category/' + cat['slug'] + '/')}">{esc(cat['name'])}</a></dd>
        </div>
        <div class="grid grid-cols-[96px_minmax(0,1fr)] gap-3 px-4 py-3">
          <dt class="label self-center">收费</dt>
          <dd class="m-0 text-[var(--ink)]">{esc(price_zh(t.get('pricing','')))}</dd>
        </div>
        <div class="grid grid-cols-[96px_minmax(0,1fr)] gap-3 px-4 py-3">
          <dt class="label self-center">API</dt>
          <dd class="m-0 font-mono text-xs text-[var(--ink)]">{api_txt}</dd>
        </div>
        <div class="grid grid-cols-[96px_minmax(0,1fr)] gap-3 px-4 py-3">
          <dt class="label self-center">MCP</dt>
          <dd class="m-0 font-mono text-xs text-[var(--ink)]">{mcp_txt}</dd>
        </div>
        <div class="grid grid-cols-[96px_minmax(0,1fr)] gap-3 px-4 py-3">
          <dt class="label self-center">平台</dt>
          <dd class="m-0 break-words text-[var(--ink)]">{esc(platforms)}</dd>
        </div>
        <div class="grid grid-cols-[96px_minmax(0,1fr)] gap-3 px-4 py-3">
          <dt class="label self-center">收录日期</dt>
          <dd class="m-0 font-mono text-xs text-[var(--ink-muted)]">{esc(added)}</dd>
        </div>
      </dl>
    </div>
  </section>

  <section class="border-b border-[var(--border)] bg-[var(--subtle)]">
    <div class="site-container py-10">
      <div class="mx-auto max-w-4xl overflow-hidden border border-[var(--border)] bg-[var(--surface)]">
        <div class="flex items-center justify-between border-b border-[var(--border)] bg-[var(--subtle)] px-4 py-2.5">
          <div class="flex items-center gap-1.5">
            <span class="h-2.5 w-2.5 rounded-full bg-[var(--border)]"></span>
            <span class="h-2.5 w-2.5 rounded-full bg-[var(--border)]"></span>
            <span class="h-2.5 w-2.5 rounded-full bg-[var(--border)]"></span>
          </div>
          <a class="max-w-[75%] truncate font-mono text-xs text-[var(--ink-faint)] no-underline hover:text-[var(--ink)]" href="{esc(t['url'])}" rel="noopener noreferrer" target="_blank">{esc(t['url'])}</a>
          <span class="w-10"></span>
        </div>
        {detail_preview_body}
      </div>
    </div>
  </section>

  <section class="border-b border-[var(--border)]">
    <div class="site-container grid gap-4 py-10 md:grid-cols-[190px_minmax(0,1fr)] md:gap-10">
      <h2 class="label pt-1">它是做什么的</h2>
      <div class="max-w-2xl">
        <p class="text-base leading-relaxed text-[var(--ink)]">{esc(t['body'])}</p>
        <p class="mt-5 font-mono text-xs text-[var(--ink-faint)]">产品功能与定价可能随版本更新，请以 <a class="underline underline-offset-4 hover:text-[var(--ink)]" href="{esc(t['url'])}" rel="noopener noreferrer" target="_blank">{esc(site)}</a> 官方页面为准。</p>
      </div>
    </div>
  </section>
  {related_html}
</main>
"""
            + footer()
        )
        (d / "index.html").write_text(html, encoding="utf-8")


def main() -> None:
    (OUT / "css").mkdir(parents=True, exist_ok=True)
    build_home()
    build_about()
    build_categories()
    build_tools()
    html_count = (
        1
        + 1
        + len(list((OUT / "category").rglob("*.html")))
        + len(list((OUT / "tool").rglob("*.html")))
    )
    print(f"built {html_count} html files in {OUT}")


if __name__ == "__main__":
    main()
