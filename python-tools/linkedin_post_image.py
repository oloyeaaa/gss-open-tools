"""
LinkedIn Post Image Generator — GTM Signal Studio
Dimensions: 1200x628px (LinkedIn feed optimal)
Renders HTML to PNG via Playwright
Usage: python linkedin_post_image.py --stat "3/10" --caption "firms cited by AI" --slug "..." [--subtext "..."]
"""

import asyncio
import argparse
from pathlib import Path


def build_html(stat: str, caption: str, subtext: str = "") -> str:
    subtext_html = f'<div class="subtext">{subtext}</div>' if subtext else ""
    return f"""<!DOCTYPE html>
<html>
<head>
<meta charset="UTF-8">
<link rel="preconnect" href="https://fonts.googleapis.com">
<link rel="preconnect" href="https://fonts.gstatic.com" crossorigin>
<link href="https://fonts.googleapis.com/css2?family=Roboto+Mono:wght@300;400;500;600;700&family=Montserrat:wght@300;400;500;600;700;800;900&display=swap" rel="stylesheet">
<style>
  * {{ margin: 0; padding: 0; box-sizing: border-box; }}

  body {{
    width: 1200px;
    height: 628px;
    background-color: #07202b;
    font-family: 'Roboto Mono', monospace;
    overflow: hidden;
    position: relative;
  }}

  body::after {{
    content: '';
    position: absolute;
    inset: 0;
    background-image:
      linear-gradient(rgba(255,255,255,0.015) 1px, transparent 1px),
      linear-gradient(90deg, rgba(255,255,255,0.015) 1px, transparent 1px);
    background-size: 80px 80px;
    pointer-events: none;
  }}

  .accent-left {{
    position: absolute;
    left: 0;
    top: 0;
    width: 6px;
    height: 100%;
    background: #f17021;
  }}

  .accent-bottom {{
    position: absolute;
    left: 0;
    bottom: 0;
    width: 100%;
    height: 4px;
    background: linear-gradient(90deg, #f17021 0%, transparent 50%);
  }}

  .glow {{
    position: absolute;
    left: 50%;
    top: 45%;
    transform: translate(-50%, -50%);
    width: 500px;
    height: 500px;
    border-radius: 50%;
    background: radial-gradient(circle, rgba(241, 112, 33, 0.08) 0%, transparent 70%);
    pointer-events: none;
  }}

  .container {{
    position: absolute;
    inset: 0;
    display: flex;
    flex-direction: column;
    align-items: center;
    justify-content: center;
    padding: 48px 80px;
    text-align: center;
    gap: 16px;
  }}

  .brand {{
    position: absolute;
    top: 32px;
    left: 48px;
    display: flex;
    align-items: center;
    gap: 10px;
  }}

  .brand-name {{
    font-family: 'Roboto Mono', monospace;
    font-size: 13px;
    font-weight: 500;
    color: #b4c7cf;
    letter-spacing: 2px;
    text-transform: uppercase;
  }}

  .brand-dot {{
    width: 5px;
    height: 5px;
    border-radius: 50%;
    background: #f17021;
  }}

  .stat {{
    font-family: 'Montserrat', sans-serif;
    font-size: 140px;
    font-weight: 900;
    color: #f17021;
    line-height: 1;
    letter-spacing: -4px;
  }}

  .caption {{
    font-family: 'Montserrat', sans-serif;
    font-size: 36px;
    font-weight: 700;
    color: #ffffff;
    line-height: 1.3;
    max-width: 800px;
  }}

  .divider {{
    width: 80px;
    height: 3px;
    background: #f17021;
    border-radius: 2px;
  }}

  .subtext {{
    font-family: 'Roboto Mono', monospace;
    font-size: 16px;
    font-weight: 400;
    color: #94a3b8;
    max-width: 700px;
    line-height: 1.5;
    letter-spacing: 0.5px;
  }}

  .url {{
    position: absolute;
    bottom: 24px;
    right: 48px;
    font-family: 'Roboto Mono', monospace;
    font-size: 12px;
    color: rgba(241, 112, 33, 0.6);
    letter-spacing: 1px;
  }}
</style>
</head>
<body>

  <div class="accent-left"></div>
  <div class="accent-bottom"></div>
  <div class="glow"></div>

  <div class="brand">
    <span class="brand-name">GTM Signal Studio</span>
    <div class="brand-dot"></div>
  </div>

  <div class="container">
    <div class="stat">{stat}</div>
    <div class="divider"></div>
    <div class="caption">{caption}</div>
    {subtext_html}
  </div>

  <div class="url">gtmsignalstudio.com</div>

</body>
</html>"""


async def generate_image(stat: str, caption: str, slug: str, subtext: str = ""):
    try:
        from playwright.async_api import async_playwright
    except ImportError:
        print("Playwright not installed. Run: pip install playwright && playwright install chromium")
        return

    output_dir = Path(__file__).parent.parent.parent.parent / "outputs" / "linkedin" / "images"
    output_dir.mkdir(parents=True, exist_ok=True)
    output_path = output_dir / f"{slug}.png"

    html_content = build_html(stat, caption, subtext)

    html_path = Path(__file__).parent / "_linkedin_image_temp.html"
    html_path.write_text(html_content, encoding="utf-8")

    async with async_playwright() as p:
        browser = await p.chromium.launch()
        page = await browser.new_page(viewport={"width": 1200, "height": 628})
        await page.goto(f"file:///{html_path.as_posix()}")
        await page.wait_for_timeout(1500)
        await page.screenshot(
            path=str(output_path),
            clip={"x": 0, "y": 0, "width": 1200, "height": 628}
        )
        await browser.close()

    html_path.unlink()
    print(f"LinkedIn image saved: {output_path}")
    return output_path


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description="Generate LinkedIn post image")
    parser.add_argument("--stat", required=True, help="The big number/stat (e.g. '3/10', '85%', '39')")
    parser.add_argument("--caption", required=True, help="One-line caption below the stat")
    parser.add_argument("--slug", required=True, help="Filename slug")
    parser.add_argument("--subtext", default="", help="Optional smaller text below caption")
    args = parser.parse_args()

    asyncio.run(generate_image(args.stat, args.caption, args.slug, args.subtext))
