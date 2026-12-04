#!/usr/bin/env -S uv run --script
# /// script
# requires-python = ">=3.11"
# dependencies = ["pyyaml", "playwright"]
# ///
"""Render branded 1200×630 previews with the same local fonts as the page.

Set CHROME_PATH to an installed Chrome, or install Playwright Chromium once.
Rendering in a browser avoids a silent system-font fallback in SVG rasterizers.
"""
from __future__ import annotations

import asyncio
import base64
import html
import os
import shutil
from pathlib import Path

import yaml
from playwright.async_api import async_playwright

ROOT = Path(__file__).resolve().parent.parent
ASSETS = ROOT / "public" / "assets"


def data_url(path: Path, mime: str) -> str:
    return f"data:{mime};base64," + base64.b64encode(path.read_bytes()).decode("ascii")


def card(content: dict) -> str:
    heading_font = data_url(ASSETS / "fonts/manrope-latin-800-normal.woff2", "font/woff2")
    body_font = data_url(ASSETS / "fonts/ibm-plex-sans-latin-400-normal.woff2", "font/woff2")
    logo = data_url(ASSETS / "lufox_horizontal_schwarz-blau.svg", "image/svg+xml")
    return f"""<!doctype html><html lang="{content['lang']}"><meta charset="utf-8"><style>
@font-face{{font-family:Manrope;src:url('{heading_font}');font-weight:800}}
@font-face{{font-family:'IBM Plex Sans';src:url('{body_font}');font-weight:400}}
*{{box-sizing:border-box}}body{{margin:0;width:1200px;height:630px;background:#F5F3EE;color:#15171C;font:26px/1.45 'IBM Plex Sans';position:relative}}
header{{height:108px;background:#FFFFFF;display:flex;align-items:center;padding:16px 64px;border-bottom:1px solid #15171C1F}}
header img{{height:44px;width:auto}}main{{padding:42px 64px}}.eyebrow{{font:800 22px Manrope;display:flex;align-items:center;gap:12px}}.eyebrow::before{{content:'';width:10px;height:10px;border-radius:50%;background:#2563EB}}
h1{{font:800 64px/1.1 Manrope;letter-spacing:-.03em;margin:20px 0;max-width:1000px}}p{{margin:0;max-width:1050px;color:#3D4048}}footer{{position:absolute;bottom:0;left:0;width:100%;height:58px;background:#15171C;color:#F5F3EE;display:flex;align-items:center;justify-content:space-between;padding:0 64px;font-size:18px}}
</style><header><img src="{logo}" alt="Lufox"></header><main><div class="eyebrow">Open Source · TYPO3</div><h1>{html.escape(content['meta']['og_title'])}</h1><p>{html.escape(content['meta']['og_description'])}</p></main><footer><span>Lufox Digital GmbH</span><span>lufox-digital.github.io</span></footer></html>"""


async def main() -> None:
    async with async_playwright() as playwright:
        browser = await playwright.chromium.launch(executable_path=os.environ.get("CHROME_PATH") or shutil.which("google-chrome"))
        page = await browser.new_page(viewport={"width": 1200, "height": 630}, device_scale_factor=1)
        for lang in ("de", "en"):
            content = yaml.safe_load((ROOT / "content" / f"{lang}.yaml").read_text(encoding="utf-8"))
            await page.set_content(card(content), wait_until="load")
            await page.evaluate("document.fonts.ready")
            target = ASSETS / f"og-ki-stack-{lang}.png"
            await page.screenshot(path=str(target))
            print(f"Wrote {target.relative_to(ROOT)}")
        await browser.close()


if __name__ == "__main__":
    asyncio.run(main())
