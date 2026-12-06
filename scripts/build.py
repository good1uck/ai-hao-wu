#!/usr/bin/env python3
"""Generate AI 好物 static site — Minimalist Directory (GitHub Pages /ai-hao-wu/)."""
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
<meta name="theme-color" content="#fafafa">
<link rel="canonical" href="https://good1uck.github.io{href(canonical_path)}">
<link rel="stylesheet" href="{href('/css/style.css')}">
</head>
<body>
"""


def header() -> str:
    return f"""<header class="site-header">
  <div class="wrap bar">
    <a class="brand" href="{href('/')}" aria-label="{esc(SITE['name'])} 首页">
      <span class="brand-mark" aria-hidden="true">ai</span>
      <span class="brand-name">{esc(SITE['name'])}</span>
    </a>
    <nav class="nav" aria-label="主导航">
      <a href="{href('/#categories')}">分类</a>
      <a href="{href('/about/')}">关于</a>
    </nav>
  </div>
</header>
"""


def footer() -> str:
    return f"""<footer class="site-footer">
  <div class="wrap inner">
    <div>
      <strong style="color:var(--text)">{esc(SITE['name'])}</strong>
      <p>独立非官方 AI 工具目录。与所列产品厂商无关，亦与 Best AI Things 或其他同名目录无关。描述依据公开信息自行撰写，价格与功能请以各工具官网为准。</p>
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


def tool_item(t: dict) -> str:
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
    badges = [f'<span class="badge">{esc(cat_name)}</span>']
    badges.append(f'<span class="badge">{esc(price_zh(t.get("pricing", "")))}</span>')
    if t.get("api"):
        badges.append('<span class="badge">API</span>')
    if t.get("mcp"):
        badges.append('<span class="badge">MCP</span>')
    return f"""<a class="item" href="{href('/tool/' + t['slug'] + '/')}" data-tool
  data-search="{esc(search)}" data-pricing="{esc(t.get('pricing',''))}"
  data-api="{1 if t.get('api') else 0}" data-mcp="{1 if t.get('mcp') else 0}"
  data-category="{esc(t['category'])}">
  <span class="item-mark" aria-hidden="true">{esc(initial(t['name']))}</span>
  <span class="item-body">
    <h3>{esc(t['name'])}</h3>
    <p class="blurb">{esc(t['summary'])}</p>
    <span class="item-meta">{''.join(badges)}</span>
  </span>
</a>
"""


def filter_chips(tools: list, include_cats: bool = False) -> str:
    n = len(tools)
    n_free = sum(1 for t in tools if t.get("pricing") in ("Free", "Freemium"))
    n_paid = sum(1 for t in tools if t.get("pricing") == "Paid")
    n_api = sum(1 for t in tools if t.get("api"))
    n_mcp = sum(1 for t in tools if t.get("mcp"))
    parts = [
        f'<button type="button" class="chip active" data-group="filter" data-filter="all">全部 <span class="n">{n}</span></button>',
        f'<button type="button" class="chip" data-group="filter" data-filter="free">免费/增值 <span class="n">{n_free}</span></button>',
        f'<button type="button" class="chip" data-group="filter" data-filter="paid">付费 <span class="n">{n_paid}</span></button>',
        f'<button type="button" class="chip" data-group="filter" data-filter="api">有 API <span class="n">{n_api}</span></button>',
        f'<button type="button" class="chip" data-group="filter" data-filter="mcp">有 MCP <span class="n">{n_mcp}</span></button>',
    ]
    html = f'<div class="chips" role="group" aria-label="筛选">{"".join(parts)}</div>'
    if include_cats:
        c = counts()
        cat_parts = [
            '<button type="button" class="chip active" data-group="category" data-filter="all">全部分类</button>'
        ]
        for cat in DATA["categories"]:
            ncat = c.get(cat["slug"], 0)
            if not ncat:
                continue
            cat_parts.append(
                f'<a class="chip" href="{href("/category/" + cat["slug"] + "/")}" id="cat-{esc(cat["slug"])}">{esc(cat["name"])} <span class="n">{ncat}</span></a>'
            )
        # For home interactive filter we use buttons that filter in-page; links go to category pages for deep links
        # Also add in-page category filter buttons
        filter_cat = [
            '<button type="button" class="chip active" data-group="category" data-filter="all">全部分类</button>'
        ]
        for cat in DATA["categories"]:
            ncat = c.get(cat["slug"], 0)
            if not ncat:
                continue
            filter_cat.append(
                f'<button type="button" class="chip" data-group="category" data-filter="{esc(cat["slug"])}">{esc(cat["name"])} <span class="n">{ncat}</span></button>'
            )
        html = (
            f'<div class="chips" id="categories" role="group" aria-label="分类">{"".join(filter_cat)}</div>'
            + html
        )
    return html


def build_home() -> None:
    items = "\n".join(tool_item(t) for t in TOOLS_SORTED)
    n = len(TOOLS)
    html = (
        head(f"{SITE['name']} · {SITE['tagline']}", SITE["description"], "/")
        + header()
        + f"""
<main class="grow">
  <section class="hero wrap">
    <h1>{esc(SITE['name'])}</h1>
    <p class="sub">手选 {n} 款 AI 工具 · 新到旧 · 标注收费 / API / MCP</p>
    <div class="search">
      <label class="sr-only" for="q" style="position:absolute;width:1px;height:1px;overflow:hidden;clip:rect(0,0,0,0)">搜索</label>
      <input data-search-input id="q" type="search" placeholder="搜索工具名称或用途…" autocomplete="off" spellcheck="false">
    </div>
    {filter_chips(TOOLS_SORTED, include_cats=True)}
  </section>
  <section class="section wrap" aria-labelledby="list-label">
    <p class="section-label" id="list-label">工具列表</p>
    <div class="list" id="tool-list">
      {items}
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
        + header()
        + f"""
<main class="grow">
  <article class="about wrap">
    <h1>关于 {esc(SITE['name'])}</h1>
    <p>{esc(SITE['description'])}</p>
    <p>本站是一份手选、可持续扩充的中文 AI 工具目录。文案自行撰写，不爬取其他目录，不伪造评分与用户量。链接指向各工具官网。</p>
    <p>与所列产品无隶属、无背书；亦与 Best AI Things 或其他同类站点无关联。</p>
    <p><a class="btn btn-primary" href="{href('/')}">返回目录</a></p>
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
        items = "\n".join(tool_item(t) for t in tools)
        html = (
            head(f"{cat['name']} · {SITE['name']}", cat["desc"], f"/category/{slug}/")
            + header()
            + f"""
<main class="grow">
  <div class="wrap">
    <nav class="breadcrumb" aria-label="面包屑">
      <a href="{href('/')}">首页</a> <span>/</span>
      <span class="current">{esc(cat['name'])}</span>
    </nav>
    <header class="page-head">
      <h1>{esc(cat['name'])}</h1>
      <p class="sub">{esc(cat['desc'])} · {len(tools)} 个工具</p>
      <div class="search" style="margin-top:1rem">
        <input data-search-input type="search" placeholder="在此分类中搜索…" autocomplete="off" spellcheck="false" aria-label="搜索">
      </div>
      {filter_chips(tools, include_cats=False)}
    </header>
    <section class="section" style="padding-top:0.75rem">
      <div class="list" id="tool-list">
        {items}
      </div>
      <p id="empty" class="empty hidden">没有匹配的工具。</p>
    </section>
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
  <div class="wrap">
    <nav class="breadcrumb" aria-label="面包屑">
      <a href="{href('/')}">首页</a> <span>/</span>
      <a href="{href('/category/' + cat['slug'] + '/')}">{esc(cat['name'])}</a> <span>/</span>
      <span class="current">{esc(t['name'])}</span>
    </nav>
    <header class="tool-head">
      <h1>{esc(t['name'])}</h1>
      <p class="lede">{esc(t['summary'])}</p>
      <div class="actions">
        <a class="btn btn-primary" href="{esc(t['url'])}" rel="noopener noreferrer" target="_blank">访问官网</a>
        <a class="btn btn-ghost" href="{href('/category/' + cat['slug'] + '/')}">同分类</a>
      </div>
      <dl class="kv">
        <div class="row"><dt>网站</dt><dd><a href="{esc(t['url'])}" rel="noopener noreferrer" target="_blank">{esc(site)}</a></dd></div>
        <div class="row"><dt>分类</dt><dd><a href="{href('/category/' + cat['slug'] + '/')}">{esc(cat['name'])}</a></dd></div>
        <div class="row"><dt>收费</dt><dd>{esc(price_zh(t.get('pricing','')))}</dd></div>
        <div class="row"><dt>API</dt><dd>{api_txt}</dd></div>
        <div class="row"><dt>MCP</dt><dd>{mcp_txt}</dd></div>
        <div class="row"><dt>平台</dt><dd>{esc(platforms)}</dd></div>
      </dl>
    </header>
    <article class="prose">
      <h2>它是做什么的</h2>
      <p>{esc(t['body'])}</p>
      <p class="note">信息可能滞后，请以 <a href="{esc(t['url'])}" rel="noopener noreferrer" target="_blank">官方站点</a> 为准。</p>
    </article>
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
    scripts = OUT / "scripts"
    scripts.mkdir(exist_ok=True)
    shutil.copy2(ROOT / "scripts" / "build.py", scripts / "build.py")


def main() -> None:
    if OUT.exists():
        shutil.rmtree(OUT)
    OUT.mkdir(parents=True)
    copy_assets()
    build_home()
    build_about()
    build_categories()
    build_tools()
    (OUT / "README.md").write_text(
        f"""# {SITE['name']}

{SITE['description']}

Minimalist directory static site for GitHub Pages.

- Data: `data/tools.json`
- Build: `python3 scripts/build.py`
- Live: https://good1uck.github.io{BASE}/
""",
        encoding="utf-8",
    )
    print(f"built {len(list(OUT.rglob('*.html')))} html → {OUT}")


if __name__ == "__main__":
    main()
