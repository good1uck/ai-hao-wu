#!/usr/bin/env python3
"""Capture 16:10 WebP cover screenshots for all tools in data/tools.json."""
from __future__ import annotations

import asyncio
import io
import json
import sys
from pathlib import Path
from PIL import Image, ImageStat
from playwright.async_api import async_playwright

ROOT = Path(__file__).resolve().parents[1]
DATA_PATH = ROOT / "data" / "tools.json"
OUT_DIR = ROOT / "images" / "tools"

BLOCK_MARKERS = (
    "just a moment",
    "attention required",
    "verify you are human",
    "checking your browser",
    "access denied",
    "403 forbidden",
    "cloudflare",
    "ddos-guard",
    "enable javascript and cookies to continue",
)


def is_blank_or_uniform(img: Image.Image) -> bool:
    stat = ImageStat.Stat(img.convert("RGB"))
    # Average stddev across RGB channels; < 6 usually means blank white/black page
    return (sum(stat.stddev) / 3.0) < 6.0


def save_webp(png_bytes: bytes, dest: Path) -> int:
    img = Image.open(io.BytesIO(png_bytes)).convert("RGB")
    img = img.resize((800, 500), Image.Resampling.LANCZOS)
    dest.parent.mkdir(parents=True, exist_ok=True)
    img.save(dest, "WEBP", quality=82, method=5)
    return dest.stat().st_size


async def capture_one(sem: asyncio.Semaphore, context, tool: dict, force: bool) -> tuple[str, str, str]:
    slug = tool["slug"]
    url = tool["url"]
    dest = OUT_DIR / f"{slug}.webp"
    if dest.exists() and not force:
        return slug, "skip", "exists"

    async with sem:
        page = await context.new_page()
        try:
            await page.goto(url, wait_until="domcontentloaded", timeout=20000)
            try:
                await page.wait_for_load_state("networkidle", timeout=5000)
            except Exception:
                pass
            await page.wait_for_timeout(1500)

            title = (await page.title() or "").lower()
            body_head = ""
            try:
                body_head = (await page.evaluate("document.body ? document.body.innerText.slice(0, 400) : ''") or "").lower()
            except Exception:
                pass

            combined = f"{title} {body_head}"
            for marker in BLOCK_MARKERS:
                if marker in combined and len(body_head) < 350:
                    return slug, "blocked", f"matched '{marker}'"

            png = await page.screenshot(type="png", full_page=False)
            img = Image.open(io.BytesIO(png))
            if is_blank_or_uniform(img):
                return slug, "blank", "uniform image"

            size = save_webp(png, dest)
            return slug, "ok", f"{size // 1024}KB"
        except Exception as e:
            return slug, "error", str(e).splitlines()[0][:100]
        finally:
            await page.close()


async def run(force: bool = False, slugs: set[str] | None = None) -> None:
    data = json.loads(DATA_PATH.read_text(encoding="utf-8"))
    tools = data["tools"]
    if slugs:
        tools = [t for t in tools if t["slug"] in slugs]

    OUT_DIR.mkdir(parents=True, exist_ok=True)
    sem = asyncio.Semaphore(6)

    async with async_playwright() as p:
        # Prefer installed Chrome for realistic rendering & codecs
        try:
            browser = await p.chromium.launch(
                channel="chrome",
                headless=True,
                args=[
                    "--disable-blink-features=AutomationControlled",
                    "--no-sandbox",
                ],
            )
        except Exception:
            browser = await p.chromium.launch(headless=True)

        context = await browser.new_context(
            viewport={"width": 1280, "height": 800},
            device_scale_factor=1,
            locale="zh-CN",
            user_agent=(
                "Mozilla/5.0 (Windows NT 10.0; Win64; x64) "
                "AppleWebKit/537.36 (KHTML, like Gecko) "
                "Chrome/131.0.0.0 Safari/537.36"
            ),
            ignore_https_errors=True,
        )

        tasks = [capture_one(sem, context, t, force) for t in tools]
        results = await asyncio.gather(*tasks)
        await browser.close()

    ok = [r for r in results if r[1] in ("ok", "skip")]
    failed = [r for r in results if r[1] not in ("ok", "skip")]
    print(f"Captured/present: {len(ok)}/{len(results)}")
    for slug, status, info in failed:
        print(f"  [{status}] {slug}: {info}")


if __name__ == "__main__":
    force = "--force" in sys.argv
    slugs = {a for a in sys.argv[1:] if not a.startswith("-")} or None
    asyncio.run(run(force=force, slugs=slugs))
