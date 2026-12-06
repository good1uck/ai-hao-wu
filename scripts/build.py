#!/usr/bin/env python3
"""Generate static pages for AI 好物 — directory layout (GitHub Pages /ai-hao-wu/)."""
from __future__ import annotations

import json
import shutil
from collections import defaultdict
from pathlib import Path
from urllib.parse import urlparse

ROOT = Path(__file__).resolve().parents[1]
OUT = ROOT / "site"
BASE = "/ai-hao-wu"
DATA = json.loads((ROOT / "data" / "tools.json").read_text(encoding="utf-8"))

SITE = DATA["site"]
CATEGORIES = {c["slug"]: c for c in DATA["categories"]}
TOOLS = DATA["tools"]
TOOLS_SORTED = sorted(TOOLS, key=lambda t: t.get("added", ""), reverse=True)

PRICE_LABEL = {
    "Free": "免费",
    "Freemium": "免费增值",
    "Paid": "付费",
    "Contact": "谈判",
}
# English-ish meta tokens for the mono row (directory convention)
PRICE_META = {
    "Free": "Free",
    "Freemium": "Freemium",
    "Paid": "Paid",
    "Contact": "Contact",
}


def esc(s: str) -> str:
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


def meta_line(t: dict) -> str:
    parts = [PRICE_META.get(t.get("pricing", ""), t.get("pricing", "") or "")]
    if t.get("api"):
        parts.append("API")
    if t.get("mcp"):
        parts.append("MCP")
    return " / ".join(p for p in parts if p)


def price_zh(p: str) -> str:
    return PRICE_LABEL.get(p, p)


def head(title: str, description: str, canonical_path: str) -> str:
    return f"""<!DOCTYPE html>
<html lang="zh-CN">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>{esc(title)}</title>
<meta name="description" content="{esc(description)}">
<meta name="theme-color" content="#f4f4f2">
<link rel="canonical" href="https://good1uck.github.io{href(canonical_path)}">
<link rel="preconnect" href="https://fonts.googleapis.com">
<link rel="preconnect" href="https://fonts.gstatic.com" crossorigin>
<link href="https://fonts.googleapis.com/css2?family=Inter:wght@400;500;600;700;800&family=Noto+Sans+SC:wght@400;500;600;700&display=swap" rel="stylesheet">
<link rel="stylesheet" href="{href('/css/style.css')}">
</head>
<body>
<div class="aurora" aria-hidden="true"></div>
"""


def header(show_search: bool = True) -> str:
    search = ""
    if show_search:
        search = f"""<div class="header-search">
      <span class="ico" aria-hidden="true">⌕</span>
      <input data-search-input id="q-header" type="search" placeholder="搜索 AI 工具…" autocomplete="off" spellcheck="false" aria-label="搜索 AI 工具">
    </div>"""
    return f"""<header class="site-header">
  <div class="container bar">
    <a class="brand" href="{href('/')}" aria-label="{esc(SITE['name'])} 首页">
      <span class="brand-mark" aria-hidden="true">ai</span>
      <span class="brand-name">{esc(SITE['name'])}</span>
    </a>
    {search}
    <nav class="nav" aria-label="主导航">
      <a href="{href('/#categories')}">分类</a>
      <a href="{href('/about/')}">关于</a>
      <a class="btn-ink" href="{href('/')}">全部工具</a>
    </nav>
  </div>
</header>
"""


def footer() -> str:
    return f"""<footer class="site-footer">
  <div class="container inner">
    <div>
      <div class="brand" style="margin-bottom:.6rem">
        <span class="brand-mark" aria-hidden="true">ai</span>
        <strong>{esc(SITE['name'])}</strong>
      </div>
      <p style="margin:0;max-width:34rem">独立非官方 AI 工具目录：按收录时间新到旧浏览，并标注公开可查的收费形态、API 与 MCP。与所列产品厂商无关，亦与 Best AI Things 或其他同名目录无关。描述自行撰写，请以各工具官网为准。</p>
    </div>
    <div class="foot-links">
      <a href="{href('/')}">首页</a>
      <a href="{href('/#categories')}">分类</a>
      <a href="{href('/about/')}">关于</a>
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
    return f"""<a class="card" href="{href('/tool/' + t['slug'] + '/')}" data-tool
  data-search="{esc(search)}" data-pricing="{esc(t.get('pricing',''))}"
  data-api="{1 if t.get('api') else 0}" data-mcp="{1 if t.get('mcp') else 0}">
  <div class="card-top">
    <span class="truncate">{esc(cat_name)}</span>
    <span class="ext" aria-hidden="true">↗</span>
  </div>
  <div class="card-shot" aria-hidden="true"><span>{esc(initial(t['name']))}</span></div>
  <h3>{esc(t['name'])}</h3>
  <p class="blurb">{esc(t['summary'])}</p>
  <p class="meta-line">{esc(meta_line(t))}</p>
</a>
"""


def counts() -> dict[str, int]:
    c: dict[str, int] = defaultdict(int)
    for t in TOOLS:
        c[t["category"]] += 1
    return c


def browse_panels() -> str:
    c = counts()
    featured = [
        "software-dev",
        "ai-assistants",
        "content",
        "productivity",
        "image",
        "video",
        "design",
        "research",
        "marketing",
        "automation",
    ]
    feat_items = []
    for slug in featured:
        if slug not in CATEGORIES or not c.get(slug):
            continue
        cat = CATEGORIES[slug]
        feat_items.append(
            f'<li><a href="{href("/category/" + slug + "/")}">'
            f'<span>{esc(cat["name"])}</span>'
            f'<span class="count">{c[slug]}</span></a></li>'
        )
    all_items = []
    for cat in DATA["categories"]:
        n = c.get(cat["slug"], 0)
        if not n:
            continue
        all_items.append(
            f'<li><a href="{href("/category/" + cat["slug"] + "/")}">'
            f'<span>{esc(cat["name"])}</span>'
            f'<span class="count">{n}</span></a></li>'
        )
    return f"""<section class="browse container" id="categories" aria-label="分类浏览">
  <div class="browse-panel">
    <h2>热门分类</h2>
    <ul>{''.join(feat_items)}</ul>
    <a class="all" href="#directory">查看下方全部工具</a>
  </div>
  <div class="browse-panel">
    <h2>全部分类</h2>
    <ul>{''.join(all_items)}</ul>
  </div>
</section>
"""


def filter_bar(tools: list, prefix: str = "") -> str:
    n = len(tools)
    n_free = sum(1 for t in tools if t.get("pricing") in ("Free", "Freemium"))
    n_freemium = sum(1 for t in tools if t.get("pricing") == "Freemium")
    n_paid = sum(1 for t in tools if t.get("pricing") == "Paid")
    n_api = sum(1 for t in tools if t.get("api"))
    n_mcp = sum(1 for t in tools if t.get("mcp"))
    return f"""<div class="filters" role="group" aria-label="筛选">
  <button type="button" class="chip active" data-filter="all">全部 <span class="n">{n}</span></button>
  <button type="button" class="chip" data-filter="free">免费/增值 <span class="n">{n_free}</span></button>
  <button type="button" class="chip" data-filter="freemium">Freemium <span class="n">{n_freemium}</span></button>
  <button type="button" class="chip" data-filter="paid">付费 <span class="n">{n_paid}</span></button>
  <button type="button" class="chip" data-filter="api">有 API <span class="n">{n_api}</span></button>
  <button type="button" class="chip" data-filter="mcp">有 MCP <span class="n">{n_mcp}</span></button>
</div>
"""


def build_home() -> None:
    cards = "\n".join(tool_card(t) for t in TOOLS_SORTED)
    n = len(TOOLS)
    html = (
        head(f"{SITE['name']} · {SITE['tagline']}", SITE["description"], "/")
        + header(True)
        + f"""
<main class="grow">
  <section class="hero container">
    <h1>值得先看一眼的 AI 工具</h1>
    <p class="sub">手选目录共 <strong>{n}</strong> 款，按收录时间<strong>新到旧</strong>排列；卡片上标注收费形态、API 与 MCP。</p>
    <div class="mobile-search">
      <label class="sr-only" for="q-mobile">搜索</label>
      <input data-search-input id="q-mobile" type="search" placeholder="搜索 AI 工具…" autocomplete="off">
    </div>
  </section>

  {browse_panels()}

  <section class="container" id="directory" style="padding:1.5rem 0 3rem" aria-labelledby="dir-label">
    <div class="section-label">
      <h2 id="dir-label">最新收录</h2>
      <span style="font-size:.85rem;color:var(--muted)">{n} tools</span>
    </div>
    {filter_bar(TOOLS_SORTED)}
    <div class="tool-grid" id="tool-grid">
      {cards}
    </div>
    <p id="empty" class="empty hidden">没有匹配的工具，换个关键词试试。</p>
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
        + header(False)
        + f"""
<main class="grow">
  <article class="about-card container">
    <h1>关于 {esc(SITE['name'])}</h1>
    <p>{esc(SITE['description'])}</p>
    <p>本站是一份<strong>手选、可持续扩充</strong>的中文 AI 工具目录：布局参考常见「目录型」站点的信息架构（首页网格 → 分类 → 工具详情），文案与品牌均为原创。我们不爬取、不搬运其他目录的介绍或截图，也不伪造评分与用户量。</p>
    <p>链接一律指向各工具官方站点。本站与所列产品<strong>无隶属、无背书</strong>；亦与 Best AI Things 或其他同类站点<strong>无关联</strong>。</p>
    <p><a class="btn btn-ink" href="{href('/')}">返回目录</a></p>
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
        # mini category nav
        c = counts()
        nav_items = []
        for other in DATA["categories"]:
            n = c.get(other["slug"], 0)
            if not n:
                continue
            active = ' aria-current="page"' if other["slug"] == slug else ""
            nav_items.append(
                f'<a href="{href("/category/" + other["slug"] + "/")}"{active}>'
                f'{esc(other["name"])} <span class="count">{n}</span></a>'
            )
        html = (
            head(f"{cat['name']} · {SITE['name']}", cat["desc"], f"/category/{slug}/")
            + header(True)
            + f"""
<main class="grow">
  <div class="container">
    <nav class="breadcrumb" aria-label="面包屑">
      <a href="{href('/')}">首页</a> <span>/</span>
      <span class="current">{esc(cat['name'])}</span>
    </nav>
    <header class="cat-head">
      <h1>{esc(cat['name'])}</h1>
      <p class="sub">AI 工具，新到旧 · {esc(cat['desc'])} · 共 {len(tools)} 个</p>
    </header>
    <div class="browse-panel" style="margin-bottom:1.25rem">
      <h2>Categories</h2>
      <ul>
        <li><a href="{href('/')}">全部 <span class="count">{len(TOOLS)}</span></a></li>
        {''.join(f'<li>{x}</li>' for x in nav_items)}
      </ul>
    </div>
    {filter_bar(tools)}
    <div class="tool-grid" id="tool-grid" style="margin-bottom:3rem">
      {cards}
    </div>
    <p id="empty" class="empty hidden">没有匹配的工具。</p>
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
        cat = CATEGORIES.get(t["category"], {"name": t["category"], "slug": t["category"]})
        platforms = "、".join(t.get("platforms") or []) or "—"
        api_txt = "Yes" if t.get("api") else "—"
        mcp_txt = "Yes" if t.get("mcp") else "—"
        site = host_label(t["url"])
        html = (
            head(f"{t['name']} · {SITE['name']}", t["summary"], f"/tool/{t['slug']}/")
            + header(False)
            + f"""
<main class="grow">
  <div class="container">
    <nav class="breadcrumb" aria-label="面包屑">
      <a href="{href('/')}">首页</a> <span>/</span>
      <a href="{href('/category/' + cat['slug'] + '/')}">{esc(cat['name'])}</a> <span>/</span>
      <span class="current">{esc(t['name'])}</span>
    </nav>
  </div>
  <section class="tool-hero">
    <div class="container" style="display:contents">
      <div class="container" style="display:grid;gap:2rem;grid-column:1/-1">
        <div class="tool-hero" style="border:0;padding:1.75rem 0 2.5rem;display:grid;gap:2rem;{''}">
        </div>
      </div>
    </div>
  </section>
</main>
"""
        )
        # cleaner structure without nested mess
        html = (
            head(f"{t['name']} · {SITE['name']}", t["summary"], f"/tool/{t['slug']}/")
            + header(False)
            + f"""
<main class="grow">
  <div class="container">
    <nav class="breadcrumb" aria-label="面包屑">
      <a href="{href('/')}">首页</a> <span>/</span>
      <a href="{href('/category/' + cat['slug'] + '/')}">{esc(cat['name'])}</a> <span>/</span>
      <span class="current">{esc(t['name'])}</span>
    </nav>
    <section class="tool-hero">
      <div>
        <h1>{esc(t['name'])}</h1>
        <p class="lede">{esc(t['summary'])}</p>
        <div class="actions">
          <a class="btn btn-ink" href="{esc(t['url'])}" rel="noopener noreferrer" target="_blank">访问 {esc(site)}</a>
          <a class="btn btn-ghost" href="{href('/category/' + cat['slug'] + '/')}">同分类</a>
        </div>
      </div>
      <dl class="meta-box">
        <div class="row"><dt>Website</dt><dd><a href="{esc(t['url'])}" rel="noopener noreferrer" target="_blank">{esc(site)}</a></dd></div>
        <div class="row"><dt>Category</dt><dd><a href="{href('/category/' + cat['slug'] + '/')}">{esc(cat['name'])}</a></dd></div>
        <div class="row"><dt>Pricing</dt><dd>{esc(price_zh(t.get('pricing','')))} <span style="color:var(--muted);font-family:var(--mono);font-size:11px;letter-spacing:.06em">({esc(PRICE_META.get(t.get('pricing',''), t.get('pricing','')))})</span></dd></div>
        <div class="row"><dt>API</dt><dd>{api_txt}</dd></div>
        <div class="row"><dt>MCP</dt><dd>{mcp_txt}</dd></div>
        <div class="row"><dt>Platforms</dt><dd>{esc(platforms)}</dd></div>
      </dl>
    </section>
    <section class="tool-body">
      <div class="tool-shot" aria-hidden="true"><span>{esc(initial(t['name']))}</span></div>
      <article class="prose">
        <h2>What it does</h2>
        <p>{esc(t['body'])}</p>
        <p style="margin-top:1.25rem;font-size:.9rem;color:var(--muted)">信息可能滞后，请以
          <a href="{esc(t['url'])}" rel="noopener noreferrer" target="_blank">官方站点</a> 为准。
        </p>
      </article>
    </section>
  </div>
</main>
"""
            + footer()
        )
        (d / "index.html").write_text(html, encoding="utf-8")


def copy_assets() -> None:
    for name in ("css", "js", "data"):
        src = ROOT / name
        dst = OUT / name
        if dst.exists():
            shutil.rmtree(dst)
        shutil.copytree(src, dst)


def main() -> None:
    if OUT.exists():
        shutil.rmtree(OUT)
    OUT.mkdir(parents=True)
    copy_assets()
    build_home()
    build_about()
    build_categories()
    build_tools()
    readme = f"""# {SITE['name']}

{SITE['description']}

- 数据：`data/tools.json`
- 生成：`python3 scripts/build.py`
- Live: https://good1uck.github.io{BASE}/
"""
    (OUT / "README.md").write_text(readme, encoding="utf-8")
    shutil.copy2(ROOT / "scripts" / "build.py", OUT / "scripts" / "build.py") if False else None
    # keep scripts in output for maintainability
    (OUT / "scripts").mkdir(exist_ok=True)
    shutil.copy2(ROOT / "scripts" / "build.py", OUT / "scripts" / "build.py")
    print(f"built {len(list(OUT.rglob('*.html')))} html → {OUT}")


if __name__ == "__main__":
    main()
