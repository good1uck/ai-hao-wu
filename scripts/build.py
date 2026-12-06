#!/usr/bin/env python3
"""Generate static pages for AI 好物 (GitHub Pages under /ai-hao-wu/)."""
from __future__ import annotations

import json
import re
import shutil
from collections import defaultdict
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
OUT = ROOT / "site"
BASE = "/ai-hao-wu"
DATA = json.loads((ROOT / "data" / "tools.json").read_text(encoding="utf-8"))

SITE = DATA["site"]
CATEGORIES = {c["slug"]: c for c in DATA["categories"]}
TOOLS = DATA["tools"]

# newest first
TOOLS_SORTED = sorted(TOOLS, key=lambda t: t.get("added", ""), reverse=True)

PRICE_LABEL = {
    "Free": "免费",
    "Freemium": "免费增值",
    "Paid": "付费",
    "Contact": "谈判",
}


def esc(s: str) -> str:
    return (
        s.replace("&", "&amp;")
        .replace("<", "&lt;")
        .replace(">", "&gt;")
        .replace('"', "&quot;")
    )


def href(path: str) -> str:
    if not path.startswith("/"):
        path = "/" + path
    return BASE + path


def initial(name: str) -> str:
    # Prefer Latin initial; else first CJK char
    for ch in name:
        if "A" <= ch.upper() <= "Z" or ch.isdigit():
            return ch.upper()
    return name[0]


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


def header(active: str = "") -> str:
    def nav(label: str, path: str, key: str) -> str:
        cur = ' aria-current="page"' if active == key else ''
        return f'<a href="{href(path)}"{cur}>{label}</a>'

    return f"""<header class="site-header">
  <div class="wrap inner">
    <a class="brand" href="{href('/')}">
      <span class="brand-mark" aria-hidden="true">AI</span>
      <span>{esc(SITE['name'])}</span>
    </a>
    <nav class="nav" aria-label="主导航">
      {nav('首页', '/', 'home')}
      {nav('分类', '/#categories', 'cats')}
      {nav('关于', '/about/', 'about')}
    </nav>
  </div>
</header>
"""


def footer() -> str:
    return f"""<footer class="site-footer">
  <div class="wrap inner">
    <div>
      <strong>{esc(SITE['name'])}</strong>
      <p style="margin:.4rem 0 0;max-width:36rem">独立非官方 AI 工具目录。与所列产品厂商无关，亦与 Best AI Things 或其他同名目录无关。描述依据公开信息自行撰写，价格与功能请以各工具官网为准。</p>
    </div>
    <div>
      <a href="{href('/about/')}">关于本站</a>
    </div>
  </div>
</footer>
</body>
</html>
"""


def tool_badges(t: dict, show_cat: bool = True) -> str:
    bits = [f'<span class="badge price">{esc(price_zh(t.get("pricing", "")))}</span>']
    if show_cat and t["category"] in CATEGORIES:
        bits.append(
            f'<span class="badge cat">{esc(CATEGORIES[t["category"]]["name"])}</span>'
        )
    if t.get("api"):
        bits.append('<span class="badge api">API</span>')
    if t.get("mcp"):
        bits.append('<span class="badge mcp">MCP</span>')
    return "".join(bits)


def tool_card(t: dict) -> str:
    cat = CATEGORIES.get(t["category"], {}).get("name", "")
    search = " ".join(
        [
            t["name"],
            t["summary"],
            cat,
            t.get("pricing", ""),
            "api" if t.get("api") else "",
            "mcp" if t.get("mcp") else "",
        ]
    ).lower()
    return f"""<a class="card" href="{href('/tool/' + t['slug'] + '/')}" data-tool
  data-search="{esc(search)}" data-pricing="{esc(t.get('pricing',''))}"
  data-api="{1 if t.get('api') else 0}" data-mcp="{1 if t.get('mcp') else 0}">
  <div class="card-shot" aria-hidden="true">{esc(initial(t['name']))}</div>
  <h3>{esc(t['name'])}</h3>
  <p class="blurb">{esc(t['summary'])}</p>
  <div class="meta">{tool_badges(t)}</div>
</a>
"""


def build_home() -> None:
    cards = "\n".join(tool_card(t) for t in TOOLS_SORTED)
    cat_tiles = []
    counts = defaultdict(int)
    for t in TOOLS:
        counts[t["category"]] += 1
    for c in DATA["categories"]:
        n = counts.get(c["slug"], 0)
        if n == 0:
            continue
        cat_tiles.append(
            f"""<a class="cat-tile" href="{href('/category/' + c['slug'] + '/')}">
  <strong>{esc(c['name'])}</strong>
  <span>{n} 个工具 · {esc(c['desc'])}</span>
</a>"""
        )

    html = (
        head(f"{SITE['name']} · {SITE['tagline']}", SITE["description"], "/")
        + header("home")
        + f"""
<main>
  <section class="hero wrap">
    <h1>{esc(SITE['name'])}</h1>
    <p>{esc(SITE['description'])}</p>
    <div class="hero-stats">
      <span class="stat-pill"><strong>{len(TOOLS)}</strong> 款工具</span>
      <span class="stat-pill"><strong>{len([c for c in DATA['categories'] if counts[c['slug']]])}</strong> 个分类</span>
      <span class="stat-pill">浅色流光 · 纯静态站</span>
    </div>
    <div class="controls">
      <label class="search" for="q">
        <span aria-hidden="true">⌕</span>
        <input id="q" type="search" placeholder="搜索工具名称或用途…" autocomplete="off">
      </label>
      <div class="filter-row" role="group" aria-label="筛选">
        <button type="button" class="chip active" data-filter="all">全部</button>
        <button type="button" class="chip" data-filter="free">免费 / 免费增值</button>
        <button type="button" class="chip" data-filter="api">有 API</button>
        <button type="button" class="chip" data-filter="mcp">有 MCP</button>
      </div>
    </div>
  </section>

  <section class="section wrap" aria-labelledby="newest">
    <div class="section-head">
      <div>
        <h2 id="newest">工具一览</h2>
        <p>按收录时间新到旧 · 可搜索与筛选</p>
      </div>
    </div>
    <div class="grid" id="tool-grid">
      {cards}
    </div>
    <p id="empty" class="empty hidden">没有匹配的工具，换个关键词试试。</p>
  </section>

  <section class="section wrap" id="categories" aria-labelledby="cats">
    <div class="section-head">
      <div>
        <h2 id="cats">按分类浏览</h2>
        <p>从场景出发挑工具</p>
      </div>
    </div>
    <div class="cat-wall">
      {''.join(cat_tiles)}
    </div>
  </section>
</main>
<script src="{href('/js/app.js')}" defer></script>
"""
        + footer()
    )
    (OUT / "index.html").write_text(html, encoding="utf-8")


def build_about() -> None:
    d = OUT / "about"
    d.mkdir(parents=True, exist_ok=True)
    html = (
        head(f"关于 · {SITE['name']}", SITE["description"], "/about/")
        + header("about")
        + f"""
<main class="wrap">
  <article class="about-card">
    <h1>关于 {esc(SITE['name'])}</h1>
    <p>{esc(SITE['description'])}</p>
    <p>本站是一份<strong>手选、可持续扩充</strong>的中文 AI 工具目录：每条都写清它大致做什么、公开可查的收费形态，以及是否常见地提供 API / MCP。我们不爬取、不搬运其他目录的文案或截图，也不伪造评分与用户量。</p>
    <p>链接一律指向各工具官方站点。本站与所列产品<strong>无隶属、无背书</strong>；亦与 Best AI Things 或其他同类站点<strong>无关联</strong>。功能与价格可能随时变化，请以官网为准。</p>
    <p>技术上这是一个托管在 GitHub Pages 上的纯静态站，数据放在 JSON 里，方便以后继续加工具。</p>
    <p><a class="btn btn-primary" href="{href('/')}">返回首页</a></p>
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
            head(
                f"{cat['name']} · {SITE['name']}",
                cat["desc"],
                f"/category/{slug}/",
            )
            + header("cats")
            + f"""
<main class="wrap">
  <nav class="breadcrumb" aria-label="面包屑">
    <a href="{href('/')}">首页</a> <span>/</span> <span>{esc(cat['name'])}</span>
  </nav>
  <section class="section" style="padding-top:0">
    <div class="section-head">
      <div>
        <h2>{esc(cat['name'])}</h2>
        <p>{esc(cat['desc'])} · 共 {len(tools)} 个工具</p>
      </div>
    </div>
    <div class="grid">{cards}</div>
  </section>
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
        api_txt = "有" if t.get("api") else "未见公开 / 未收录"
        mcp_txt = "有" if t.get("mcp") else "未见公开 / 未收录"
        html = (
            head(
                f"{t['name']} · {SITE['name']}",
                t["summary"],
                f"/tool/{t['slug']}/",
            )
            + header("")
            + f"""
<main class="wrap">
  <nav class="breadcrumb" aria-label="面包屑">
    <a href="{href('/')}">首页</a> <span>/</span>
    <a href="{href('/category/' + cat['slug'] + '/')}">{esc(cat['name'])}</a> <span>/</span>
    <span>{esc(t['name'])}</span>
  </nav>
  <section class="tool-hero">
    <div class="card-shot" aria-hidden="true">{esc(initial(t['name']))}</div>
    <div>
      <h1>{esc(t['name'])}</h1>
      <p class="lede">{esc(t['summary'])}</p>
      <div class="meta">{tool_badges(t)}</div>
      <div class="actions">
        <a class="btn btn-primary" href="{esc(t['url'])}" rel="noopener noreferrer" target="_blank">访问官网</a>
        <a class="btn btn-ghost" href="{href('/category/' + cat['slug'] + '/')}">同分类更多</a>
      </div>
    </div>
  </section>
  <article class="prose">
    <h2>它是做什么的</h2>
    <p>{esc(t['body'])}</p>
    <dl class="kv">
      <div><dt>收费形态</dt><dd>{esc(price_zh(t.get('pricing','')))}</dd></div>
      <div><dt>平台</dt><dd>{esc(platforms)}</dd></div>
      <div><dt>公开 API</dt><dd>{api_txt}</dd></div>
      <div><dt>MCP</dt><dd>{mcp_txt}</dd></div>
    </dl>
    <p style="margin-top:1.25rem;font-size:.9rem;color:var(--muted)">信息可能滞后。是否收费、是否提供 API/MCP，请以
      <a href="{esc(t['url'])}" rel="noopener noreferrer" target="_blank">官方站点</a> 为准。
    </p>
  </article>
  <p style="margin:1.5rem 0 3rem"><a href="{href('/')}">← 返回目录</a></p>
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


def write_workflow_and_readme() -> None:
    # workflow lives at repo root (outside site/) — written by deploy step
    readme = f"""# {SITE['name']}

{SITE['description']}

- 本地预览：打开 `site/index.html` 前请用静态服务器，并注意 GitHub Pages 的 base path 为 `{BASE}/`。
- 数据：`data/tools.json`
- 重新生成页面：`python3 scripts/build.py`

Live: https://good1uck.github.io{BASE}/
"""
    (OUT / "README.md").write_text(readme, encoding="utf-8")


def main() -> None:
    if OUT.exists():
        shutil.rmtree(OUT)
    OUT.mkdir(parents=True)
    copy_assets()
    build_home()
    build_about()
    build_categories()
    build_tools()
    write_workflow_and_readme()
    pages = list(OUT.rglob("*.html"))
    print(f"built {len(pages)} html files → {OUT}")


if __name__ == "__main__":
    main()
