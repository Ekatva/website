#!/usr/bin/env python3
"""Generate the social preview images (Open Graph, 1200x630) in assets/og/.

Run from anywhere:  python3 tools/og/generate.py
Needs Google Chrome installed and a network connection, to load the web fonts.

Each image is built as a small HTML page in the site's style, then saved as a
PNG with headless Chrome. Product icons are read from each product page, so a
new icon on a page shows up in its image the next time this runs. To take a
"Coming soon" label off, set "soon" to False below and run it again.
"""
import html
import pathlib
import re
import subprocess
import sys
import tempfile

ROOT = pathlib.Path(__file__).resolve().parents[2]
OUT = ROOT / "assets" / "og"
LOGO = ROOT / "assets" / "brand" / "ekatva-logo.svg"
CHROME = "/Applications/Google Chrome.app/Contents/MacOS/Google Chrome"

# name -> (product page, category, tagline for the image, coming soon?)
PRODUCTS = {
    "ninewalk": ("Ninewalk", "Health",      "Nine months. Every step, together.",                True),
    "asmite":  ("Asmité",  "Identity",      "Decentralized identity and secure data storage.",   True),
    "spoke":   ("Spoke",   "Communication", "Seamless multichannel communication.",              True),
    "reticle": ("Reticle", "Observability", "Unified logs, traces and metrics.",                 True),
    "galaxy":  ("Galaxy",  "Distribution",  "A universal multiplatform app store.",              True),
}
# name -> smaller line under the tagline (optional)
SUPPORT = {
    "ninewalk": "The pregnancy app built for both parents.",
}
HOME_HEADLINE = "Software centered on you."
HOME_LINE = "Health, identity, communication, observability and app distribution."

FONTS = ("https://fonts.googleapis.com/css2?family=Inter:wght@400;500;600"
         "&family=Source+Serif+4:opsz,wght@8..60,400;8..60,500&display=block")

CSS = """
* { margin: 0; box-sizing: border-box; }
html, body { width: 1200px; height: 630px; overflow: hidden; }
body {
  background: #F6F5F2; color: #14142B;
  font-family: Inter, system-ui, sans-serif;
  display: flex; flex-direction: column; justify-content: space-between;
  padding: 64px 80px;
}
.logo { height: 56px; width: auto; display: block; align-self: flex-start; }
.main { display: flex; align-items: center; justify-content: space-between; gap: 48px; }
.text { max-width: 760px; }
.home .text { max-width: 1040px; }
.meta { display: flex; align-items: center; gap: 16px; margin-bottom: 22px;
  font-size: 22px; font-weight: 600; letter-spacing: 0.08em; text-transform: uppercase; color: #A8461B; }
.pill { border: 2px solid currentColor; border-radius: 999px; padding: 4px 14px;
  font-size: 17px; font-weight: 500; letter-spacing: 0.06em; }
h1 { font-family: "Source Serif 4", Georgia, serif; font-weight: 400;
  letter-spacing: -0.02em; line-height: 1.02; }
.product h1 { font-size: 132px; }
.home h1 { font-size: 92px; line-height: 1.05; }
.tagline { margin-top: 22px; font-size: 38px; line-height: 1.25; color: #5B5A66; }
.home .tagline { font-size: 30px; }
.support { margin-top: 14px; font-size: 27px; line-height: 1.3; color: #5B5A66; }
.icon { width: 250px; height: 250px; color: #E8743B; flex: none; }
.icon svg { width: 100%; height: 100%; }
.foot { display: flex; justify-content: space-between; align-items: center;
  border-top: 1.5px solid #DEDBD1; padding-top: 24px; font-size: 22px; color: #5B5A66; }
"""


def page(body_class, inner):
    return f"""<!DOCTYPE html><html><head><meta charset="utf-8">
<link rel="stylesheet" href="{html.escape(FONTS)}"><style>{CSS}</style></head>
<body class="{body_class}">
<img class="logo" src="{LOGO.as_uri()}" alt="">
{inner}
<div class="foot"><span>ekatva.net</span></div>
</body></html>"""


def product_icon(slug):
    """Return the inline SVG icon from the product page's hero."""
    src = (ROOT / f"{slug}.html").read_text(encoding="utf-8")
    m = re.search(r'<div class="page-hero__top">.*?(<svg class="icon[^"]*".*?</svg>)', src, re.S)
    if not m:
        sys.exit(f"No hero icon found in {slug}.html")
    return re.sub(r'class="icon[^"]*" ', "", m.group(1), count=1)


def render(html_text, out_png):
    with tempfile.NamedTemporaryFile("w", suffix=".html", delete=False, encoding="utf-8") as f:
        f.write(html_text)
        tmp = pathlib.Path(f.name)
    try:
        subprocess.run([CHROME, "--headless=new", "--disable-gpu", "--hide-scrollbars",
                        "--allow-file-access-from-files", "--force-device-scale-factor=1",
                        "--window-size=1200,630", "--virtual-time-budget=5000",
                        f"--screenshot={out_png}", tmp.as_uri()],
                       check=True, capture_output=True)
    finally:
        tmp.unlink()
    print("wrote", out_png.relative_to(ROOT))


def main():
    OUT.mkdir(parents=True, exist_ok=True)
    render(page("home", f"""<div class="main"><div class="text">
<h1>{html.escape(HOME_HEADLINE)}</h1>
<p class="tagline">{html.escape(HOME_LINE)}</p></div></div>"""), OUT / "ekatva.png")

    for slug, (name, category, tagline, soon) in PRODUCTS.items():
        pill = '<span class="pill">Coming soon</span>' if soon else ""
        support = f'<p class="support">{html.escape(SUPPORT[slug])}</p>' if slug in SUPPORT else ""
        inner = f"""<div class="main"><div class="text">
<p class="meta"><span>{html.escape(category)}</span>{pill}</p>
<h1>{html.escape(name)}</h1>
<p class="tagline">{html.escape(tagline)}</p>{support}</div>
<div class="icon">{product_icon(slug)}</div></div>"""
        render(page("product", inner), OUT / f"{slug}.png")


if __name__ == "__main__":
    main()
