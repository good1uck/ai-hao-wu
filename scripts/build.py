#!/usr/bin/env python3
"""Generate AI 好物 — Editorial Minimalist Directory (GitHub Pages /ai-hao-wu/)."""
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

OUT = ROOT / "site"
BASE = "/ai-hao-wu"
DATA = json.loads((ROOT / "data" / "tools.json").read_text(encoding="utf-8"))

SITE = DATA["site"]
CATEGORIES = {c["slug"]: c for c in DATA["categories"]}
TOOLS = DATA["tools"]
TOOLS_SORTED = sorted(TOOLS, key=lambda t: t.get("added", ""), reverse=True)

PRICE_ZH = {
    "Free": "免费",
    "Freemium": "免费增值",
    "Paid": "付费",
    "Contact": "谈判",
}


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
    for ch in name:
        if "A" <= ch.upper() <= "Z" or ch.isdigit():
            return ch.upper()
    return name[0]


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
    svg = ICONS[name]
    if 'class="' in svg:
        return svg.replace('class="', f'class="{cls} ', 1)
    return svg.replace("<svg", f'<svg class="{cls}"', 1)


def counts() -> dict[str, int]:
    c: dict[str, int] = defaultdict(int)
    for t in TOOLS:
        c[t["category"]] += 1
    return c


def head(title: str, description: str, canonical_path: str) -> str:
    return f"""<!DOCTYPE html>
<html lang="zh-CN">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>{esc(title)}</title>
<meta name="description" content="{esc(description)}">
<meta name="theme-color" content="#FAFAFA">
<link rel="canonical" href="https://good1uck.github.io{href(canonical_path)}">
<link rel="stylesheet" href="{href('/css/style.css')}">
</head>
<body class="min-h-screen flex flex-col bg-page text-ink">
"""


def header() -> str:
    return f"""<header class="sticky top-0 z-40 border-b border-line bg-white/80 backdrop-blur-md">
  <div class="mx-auto flex max-w-shell items-center justify-between gap-3 px-4 py-3 sm:px-6">
    <a class="inline-flex min-w-0 items-center gap-2 no-underline" href="{href('/')}" aria-label="{esc(SITE['name'])} 首页">
      <span class="inline-grid h-7 w-7 shrink-0 place-items-center rounded-md border border-line bg-white text-[11px] font-semibold tracking-tight text-ink">ai</span>
      <span class="truncate text-sm font-semibold tracking-tight text-ink">{esc(SITE['name'])}</span>
    </a>
    <div class="flex items-center gap-2 sm:gap-3">
      <button type="button" id="cmd-open" class="hidden sm:inline-flex items-center gap-2 rounded-card border border-line bg-white px-3 py-1.5 text-sm text-mute transition-colors hover:border-hoverb hover:text-ink" aria-haspopup="dialog" aria-controls="cmdk">
        {icon('search', 'h-3.5 w-3.5')}
        <span>搜索工具…</span>
        <span class="ml-2 inline-flex items-center gap-1">
          <kbd class="kbd">⌘</kbd><kbd class="kbd">K</kbd>
        </span>
      </button>
      <button type="button" id="cmd-open-mobile" class="inline-flex h-9 w-9 items-center justify-center rounded-card border border-line bg-white text-mute transition-colors hover:border-hoverb hover:text-ink sm:hidden" aria-label="打开搜索" aria-haspopup="dialog" aria-controls="cmdk">
        {icon('search', 'h-4 w-4')}
      </button>
      <nav class="flex items-center gap-3 text-sm font-medium text-mute" aria-label="主导航">
        <a class="hover:text-ink no-underline" href="{href('/#categories')}">分类</a>
        <a class="hover:text-ink no-underline" href="{href('/about/')}">关于</a>
      </nav>
    </div>
  </div>
</header>
"""


def cmd_palette() -> str:
    # options injected via data attributes on body or script JSON
    options = []
    for t in TOOLS_SORTED:
        cat = CATEGORIES.get(t["category"], {}).get("name", "")
        options.append(
            {
                "name": t["name"],
                "summary": t["summary"],
                "href": href("/tool/" + t["slug"] + "/"),
                "category": cat,
                "search": " ".join(
                    [t["name"], t["summary"], cat, t.get("pricing", "")]
                ).lower(),
            }
        )
    # embed as JSON in script type=application/json
    payload = json.dumps(options, ensure_ascii=False)
    return f"""<div id="cmdk" class="fixed inset-0 z-50 hidden" role="dialog" aria-modal="true" aria-label="搜索工具">
  <div class="absolute inset-0 bg-ink/40" data-cmd-dismiss></div>
  <div class="relative mx-auto mt-[12vh] w-[min(100%-1.5rem,560px)] overflow-hidden rounded-card border border-line bg-white">
    <div class="flex items-center gap-2 border-b border-line px-3">
      {icon('search', 'h-4 w-4 text-mute')}
      <input id="cmd-input" type="search" class="h-12 w-full border-0 bg-transparent text-sm text-ink outline-none placeholder:text-mute" placeholder="搜索工具名称或用途…" autocomplete="off" spellcheck="false" aria-label="搜索工具" aria-controls="cmd-list" aria-autocomplete="list">
      <kbd class="kbd hidden sm:inline-flex">Esc</kbd>
      <button type="button" class="inline-flex h-8 w-8 items-center justify-center rounded-md text-mute hover:bg-soft hover:text-ink sm:hidden" data-cmd-dismiss aria-label="关闭">{icon('x','h-4 w-4')}</button>
    </div>
    <ul id="cmd-list" class="max-h-[50vh] overflow-y-auto p-1" role="listbox" aria-label="搜索结果"></ul>
    <div id="cmd-empty" class="hidden px-4 py-8 text-center text-sm text-mute">没有匹配的工具</div>
    <div class="flex items-center justify-between border-t border-line px-3 py-2 text-[11px] text-mute">
      <span>↑↓ 选择 · Enter 打开</span>
      <span class="inline-flex items-center gap-1">{icon('command','h-3 w-3')}K 打开</span>
    </div>
  </div>
</div>
<script type="application/json" id="cmd-data">{payload}</script>
"""


def footer() -> str:
    return f"""{cmd_palette()}
<footer class="mt-auto border-t border-line bg-white">
  <div class="mx-auto flex max-w-shell flex-wrap items-start justify-between gap-4 px-4 py-8 text-sm text-mute sm:px-6">
    <div class="max-w-xl">
      <div class="mb-2 inline-flex items-center gap-2 text-ink">
        <span class="inline-grid h-6 w-6 place-items-center rounded-md border border-line text-[10px] font-semibold">ai</span>
        <strong class="text-sm font-semibold tracking-tight">{esc(SITE['name'])}</strong>
      </div>
      <p class="m-0 leading-relaxed">独立非官方 AI 工具目录。与所列产品厂商无关，亦与 Best AI Things 或其他同名目录无关。描述依据公开信息自行撰写，请以各工具官网为准。</p>
    </div>
    <div class="flex flex-wrap gap-4">
      <a class="hover:text-ink no-underline" href="{href('/')}">首页</a>
      <a class="hover:text-ink no-underline" href="{href('/#categories')}">分类</a>
      <a class="hover:text-ink no-underline" href="{href('/about/')}">关于</a>
    </div>
  </div>
</footer>
<script src="{href('/js/app.js')}" defer></script>
</body>
</html>
"""


def tool_card(t: dict) -> str:
    cat = CATEGORIES.get(t["category"], {})
    cat_name = cat.get("name", "")
    search = " ".join(
        [
            t["name"],
            t["summary"],
            cat_name,
            t.get("pricing", ""),
            "api" if t.get("api") else "",
            "mcp" if t.get("mcp") else "",
        ]
    ).lower()
    badges = [
        f'<span class="badge badge-cat">{esc(cat_name)}</span>',
        f'<span class="badge badge-price">{esc(price_zh(t.get("pricing", "")))}</span>',
    ]
    if t.get("pricing") == "Free":
        badges.append('<span class="badge badge-price">Free</span>')
    if t.get("api"):
        badges.append('<span class="badge badge-tech">API</span>')
    if t.get("mcp"):
        badges.append('<span class="badge badge-tech">MCP</span>')
    return f"""<a class="card-link no-underline" href="{href('/tool/' + t['slug'] + '/')}" data-tool
  data-search="{esc(search)}" data-pricing="{esc(t.get('pricing',''))}"
  data-api="{1 if t.get('api') else 0}" data-mcp="{1 if t.get('mcp') else 0}"
  data-category="{esc(t['category'])}">
  <div class="flex items-start gap-3">
    <span class="mono-mark" aria-hidden="true">{esc(initial(t['name']))}</span>
    <div class="min-w-0 flex-1">
      <h3 class="m-0 truncate text-sm font-semibold tracking-tight text-ink">{esc(t['name'])}</h3>
      <p class="mt-1 line-clamp-2 text-[13px] leading-relaxed text-mute">{esc(t['summary'])}</p>
    </div>
  </div>
  <div class="mt-auto flex flex-wrap items-center gap-1.5">{''.join(badges)}</div>
</a>
"""


def filter_bar(tools: list, with_categories: bool = False) -> str:
    n = len(tools)
    n_free = sum(1 for t in tools if t.get("pricing") in ("Free", "Freemium"))
    n_paid = sum(1 for t in tools if t.get("pricing") == "Paid")
    n_api = sum(1 for t in tools if t.get("api"))
    n_mcp = sum(1 for t in tools if t.get("mcp"))
    def seg(label: str, filt: str, count: int, active: bool = False) -> str:
        cls = "seg chip-active" if active else "seg"
        return (
            f'<button type="button" class="{cls}" data-group="filter" data-filter="{filt}">'
            f'{label} <span class="chip-count">{count}</span></button>'
        )
    filters = f"""<div class="seg-bar" role="group" aria-label="筛选">
  {seg("全部", "all", n, True)}
  {seg("免费/增值", "free", n_free)}
  {seg("付费", "paid", n_paid)}
  {seg("有 API", "api", n_api)}
  {seg("有 MCP", "mcp", n_mcp)}
</div>"""
    if not with_categories:
        return filters
    c = counts()
    ranked = []
    for cat in DATA["categories"]:
        ncat = c.get(cat["slug"], 0)
        if ncat:
            ranked.append((ncat, cat))
    ranked.sort(key=lambda x: (-x[0], x[1]["name"]))
    lead_n = 9
    cats = [
        '<button type="button" class="chip chip-active" data-group="category" data-filter="all">全部分类</button>'
    ]
    extras = []
    for i, (ncat, cat) in enumerate(ranked):
        btn = (
            f'<button type="button" class="chip" data-group="category" data-filter="{esc(cat["slug"])}">'
            f'{esc(cat["name"])} <span class="chip-count">{ncat}</span></button>'
        )
        if i < lead_n:
            cats.append(btn)
        else:
            extras.append(btn.replace('class="chip"', 'class="chip cat-extra hidden"', 1))
    more = ""
    if extras:
        more = (
            '<button type="button" id="cat-expand" class="chip shrink-0" aria-expanded="false">'
            "展开全部</button>"
        )
    return f"""<div id="categories" class="cat-row" data-expanded="false" role="group" aria-label="分类">{''.join(cats)}{more}{''.join(extras)}</div>
{filters}"""


def build_home() -> None:
    cards = "\n".join(tool_card(t) for t in TOOLS_SORTED)
    n = len(TOOLS)
    html = (
        head(f"{SITE['name']} · {SITE['tagline']}", SITE["description"], "/")
        + header()
        + f"""
<main class="grow">
  <div class="mx-auto max-w-shell px-4 pb-16 pt-4 sm:px-6 sm:pt-5">
    <div class="mb-3">
      <h1 class="m-0 text-lg font-semibold tracking-tight text-ink sm:text-xl">{esc(SITE['name'])}</h1>
      <p class="mt-1 text-[13px] leading-snug text-mute"><span class="font-mono tabular-nums">{n}</span> 款工具，按收录新到旧，标注收费、API 与 MCP</p>
    </div>
    <div class="mb-4 flex flex-col gap-3">
      {filter_bar(TOOLS_SORTED, with_categories=True)}
    </div>
    <div class="grid grid-cols-1 gap-3 sm:grid-cols-2 lg:grid-cols-3 xl:grid-cols-4" id="tool-list">
      {cards}
    </div>
    <p id="empty" class="mt-6 hidden rounded-card border border-dashed border-line bg-white px-4 py-10 text-center text-sm text-mute">没有匹配的工具，换个关键词试试。</p>
  </div>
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
  <article class="mx-auto max-w-2xl px-4 py-10 sm:px-6">
    <div class="rounded-card border border-line bg-white p-6 sm:p-8">
      <h1 class="m-0 text-xl font-semibold tracking-tight">关于 {esc(SITE['name'])}</h1>
      <p class="mt-4 text-sm leading-relaxed text-mute">{esc(SITE['description'])}</p>
      <p class="mt-3 text-sm leading-relaxed text-mute">本站是手选、可持续扩充的中文 AI 工具目录。文案自行撰写，不爬取其他目录，不伪造评分与用户量。</p>
      <p class="mt-3 text-sm leading-relaxed text-mute">与所列产品无隶属、无背书；亦与 Best AI Things 或其他同类站点无关联。</p>
      <p class="mt-6"><a class="inline-flex items-center rounded-card bg-btn px-4 py-2 text-sm font-medium text-white no-underline hover:bg-ink" href="{href('/')}">返回目录</a></p>
    </div>
  </article>
</main>
"""
        + footer()
    )
    (d / "index.html").write_text(html, encoding="utf-8")


def build_categories() -> None:
    by_cat: dict[str, list] = defaultdict(list)
    for t in TOOLS_SORTED:
        by_cat[t["category"]].append(t)
    for slug, cat in CATEGORIES.items():
        tools = by_cat.get(slug, [])
        if not tools:
            continue
        d = OUT / "category" / slug
        d.mkdir(parents=True, exist_ok=True)
        cards = "\n".join(tool_card(t) for t in tools)
        html = (
            head(f"{cat['name']} · {SITE['name']}", cat["desc"], f"/category/{slug}/")
            + header()
            + f"""
<main class="grow">
  <div class="mx-auto max-w-shell px-4 pb-16 pt-4 sm:px-6 sm:pt-5">
    <nav class="mb-3 flex flex-wrap items-center gap-1.5 text-sm text-mute" aria-label="面包屑">
      <a class="hover:text-ink no-underline" href="{href('/')}">首页</a>
      <span>/</span>
      <span class="text-ink">{esc(cat['name'])}</span>
    </nav>
    <h1 class="m-0 text-lg font-semibold tracking-tight sm:text-xl">{esc(cat['name'])}</h1>
    <p class="mt-1 text-[13px] leading-snug text-mute">{esc(cat['desc'])} · <span class="font-mono tabular-nums">{len(tools)}</span> 个工具</p>
    <div class="mb-4 mt-3">{filter_bar(tools, with_categories=False)}</div>
    <div class="grid grid-cols-1 gap-3 sm:grid-cols-2 lg:grid-cols-3 xl:grid-cols-4" id="tool-list">
      {cards}
    </div>
    <p id="empty" class="mt-6 hidden rounded-card border border-dashed border-line bg-white px-4 py-10 text-center text-sm text-mute">没有匹配的工具。</p>
  </div>
</main>
"""
            + footer()
        )
        (d / "index.html").write_text(html, encoding="utf-8")


def build_tools() -> None:
    for t in TOOLS:
        d = OUT / "tool" / t["slug"]
        d.mkdir(parents=True, exist_ok=True)
        cat = CATEGORIES.get(
            t["category"], {"name": t["category"], "slug": t["category"]}
        )
        platforms = "、".join(t.get("platforms") or []) or "—"
        api_txt = "有" if t.get("api") else "未见公开 / 未收录"
        mcp_txt = "有" if t.get("mcp") else "未见公开 / 未收录"
        site = host_label(t["url"])
        html = (
            head(f"{t['name']} · {SITE['name']}", t["summary"], f"/tool/{t['slug']}/")
            + header()
            + f"""
<main class="grow">
  <div class="mx-auto max-w-shell px-4 pb-16 pt-4 sm:px-6 sm:pt-5">
    <nav class="mb-3 flex flex-wrap items-center gap-1.5 text-sm text-mute" aria-label="面包屑">
      <a class="hover:text-ink no-underline" href="{href('/')}">首页</a>
      <span>/</span>
      <a class="hover:text-ink no-underline" href="{href('/category/' + cat['slug'] + '/')}">{esc(cat['name'])}</a>
      <span>/</span>
      <span class="text-ink">{esc(t['name'])}</span>
    </nav>
    <div class="grid gap-8 lg:grid-cols-[minmax(0,1fr)_280px]">
      <div>
        <h1 class="m-0 text-2xl font-semibold tracking-tight sm:text-3xl">{esc(t['name'])}</h1>
        <p class="mt-3 max-w-2xl text-base leading-relaxed text-mute">{esc(t['summary'])}</p>
        <div class="mt-6 flex flex-wrap gap-2">
          <a class="inline-flex items-center gap-1.5 rounded-card bg-btn px-4 py-2 text-sm font-medium text-white no-underline hover:bg-ink" href="{esc(t['url'])}" rel="noopener noreferrer" target="_blank">访问官网 {icon('arrow-up-right','h-3.5 w-3.5')}</a>
          <a class="inline-flex items-center rounded-card border border-line bg-white px-4 py-2 text-sm font-medium text-ink no-underline hover:border-hoverb" href="{href('/category/' + cat['slug'] + '/')}">同分类</a>
        </div>
        <article class="mt-10">
          <h2 class="m-0 text-xs font-semibold uppercase tracking-wider text-mute">它是做什么的</h2>
          <p class="mt-3 max-w-2xl text-sm leading-relaxed text-ink">{esc(t['body'])}</p>
          <p class="mt-4 text-xs text-mute">信息可能滞后，请以 <a class="underline underline-offset-2" href="{esc(t['url'])}" rel="noopener noreferrer" target="_blank">官方站点</a> 为准。</p>
        </article>
      </div>
      <dl class="h-fit overflow-hidden rounded-card border border-line bg-white">
        <div class="grid grid-cols-[4.5rem_minmax(0,1fr)] gap-3 border-b border-line px-4 py-3 text-sm"><dt class="text-mute">网站</dt><dd class="m-0 min-w-0 break-words"><a class="underline underline-offset-2" href="{esc(t['url'])}" rel="noopener noreferrer" target="_blank">{esc(site)}</a></dd></div>
        <div class="grid grid-cols-[4.5rem_minmax(0,1fr)] gap-3 border-b border-line px-4 py-3 text-sm"><dt class="text-mute">分类</dt><dd class="m-0"><a class="underline underline-offset-2" href="{href('/category/' + cat['slug'] + '/')}">{esc(cat['name'])}</a></dd></div>
        <div class="grid grid-cols-[4.5rem_minmax(0,1fr)] gap-3 border-b border-line px-4 py-3 text-sm"><dt class="text-mute">收费</dt><dd class="m-0">{esc(price_zh(t.get('pricing','')))}</dd></div>
        <div class="grid grid-cols-[4.5rem_minmax(0,1fr)] gap-3 border-b border-line px-4 py-3 text-sm"><dt class="text-mute">API</dt><dd class="m-0">{api_txt}</dd></div>
        <div class="grid grid-cols-[4.5rem_minmax(0,1fr)] gap-3 border-b border-line px-4 py-3 text-sm"><dt class="text-mute">MCP</dt><dd class="m-0">{mcp_txt}</dd></div>
        <div class="grid grid-cols-[4.5rem_minmax(0,1fr)] gap-3 px-4 py-3 text-sm"><dt class="text-mute">平台</dt><dd class="m-0 break-words">{esc(platforms)}</dd></div>
      </dl>
    </div>
  </div>
</main>
"""
            + footer()
        )
        (d / "index.html").write_text(html, encoding="utf-8")


def copy_js() -> None:
    js_dir = OUT / "js"
    js_dir.mkdir(parents=True, exist_ok=True)
    shutil.copy2(ROOT / "js" / "app.js", js_dir / "app.js")
    data_dir = OUT / "data"
    if data_dir.exists():
        shutil.rmtree(data_dir)
    shutil.copytree(ROOT / "data", data_dir)
    scripts = OUT / "scripts"
    scripts.mkdir(exist_ok=True)
    shutil.copy2(ROOT / "scripts" / "build.py", scripts / "build.py")
    shutil.copy2(ROOT / "scripts" / "icons.py", scripts / "icons.py")


def main() -> None:
    if OUT.exists():
        shutil.rmtree(OUT)
    OUT.mkdir(parents=True)
    (OUT / "css").mkdir(parents=True, exist_ok=True)
    # placeholder css so pages link before compile; compile overwrites
    (OUT / "css" / "style.css").write_text("/* pending tailwind */\n", encoding="utf-8")
    copy_js()
    build_home()
    build_about()
    build_categories()
    build_tools()
    (OUT / "README.md").write_text(
        f"""# {SITE['name']}

{SITE['description']}

Editorial Minimalist Directory · Tailwind + Lucide · GitHub Pages

- Data: `data/tools.json`
- Build: `python3 scripts/build.py && npm run build:css`
- Live: https://good1uck.github.io{BASE}/
""",
        encoding="utf-8",
    )
    print(f"built {len(list(OUT.rglob('*.html')))} html → {OUT}")


if __name__ == "__main__":
    main()
