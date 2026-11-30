import colorsys
import random
import re
import sys
import tempfile
import webbrowser
from pathlib import Path

HEX_PATTERN = re.compile(r"^#?([0-9a-fA-F]{3}|[0-9a-fA-F]{6})$")


def parse_color(value):
    match = HEX_PATTERN.fullmatch(value.strip())
    if not match:
        raise ValueError(f"Invalid color: {value}")
    raw = match.group(1)
    if len(raw) == 3:
        raw = "".join(char * 2 for char in raw)
    return tuple(int(raw[index:index + 2], 16) for index in (0, 2, 4))


def to_hex(rgb):
    return "#{:02X}{:02X}{:02X}".format(*rgb)

def clamp(value):
    return max(0, min(255, round(value)))

def rgb_to_hsl(rgb):
    red, green, blue = (channel / 255 for channel in rgb)
    hue, lightness, saturation = colorsys.rgb_to_hls(red, green, blue)
    return round(hue * 360), round(saturation * 100), round(lightness * 100)

def hsl_to_rgb(hue, saturation, lightness):
    red, green, blue = colorsys.hls_to_rgb(
            (hue % 360) / 360,
            max(0, min(100, lightness)) / 100,
            max(0, min(100, saturation)) / 100,
    )
    return tuple(clamp(channel * 255) for channel in (red, green, blue))

def make_palette(base, scheme):
    hue, saturation, lightness = rgb_to_hsl(base)
    schemes = {
        "complementary": [hue, hue + 180],
        "analogous": [hue - 30, hue, hue + 30, hue + 60],
        "triadic": [hue, hue + 120, hue + 240],
        "split": [hue, hue + 150, hue + 210],
        "tetradic":[hue, hue + 90, hue + 180, hue + 270],
    }
    if scheme not in schemes:
        raise ValueError("Unknown scheme. Choose complementary, analogous, triadic, split, or tetradic.")
    return [hsl_to_rgb(item, saturation, lightness) for item in schemes[scheme]]

def show_color(rgb):
    red, green, blue = rgb
    hue, saturation, lightness = rgb_to_hsl(rgb)
    print(f"HEX  {to_hex(rgb)}")
    print(f"RGB  {red}, {green}, {blue}")
    print(f"HSL  {hue}°, {saturation}%, {lightness}%")
    print(f"ANSI \033[48;2;{red};{green};{blue}m    \033[0m")


def show_palette(colors):
    for index, color in enumerate(colors, start=1):
        red, green, blue = color
        print(f"{index:>2}.{to_hex(color)}   \033[48;2;{red};{green};{blue}m      \033[0m")

def build_preview(colors):
    values = [to_hex(color) for color in colors]
    primary = values[0]
    secondary = values [1] if len(values) > 1 else primary
    accent = values[2] if len(values) > 2 else primary
    supporting = values[3] if len(values) > 3 else secondary
    swatches = "\n".join(
            f'<div class="swatch"><div class="swatch-color" style="background:{color}"></div><code>{color}</code></div>'
            for color in values
    )
    return f'''<!doctype html>
<html lang="en">
<head>
<meta charset="utf-8"><meta name="viewport" content="width=device-width, initial-scale=1">
<title>DEV Color Preview</title>
<style>
:root {{ --primary:{primary}; --secondary:{secondary}; --accent:{accent}; --supporting:{supporting}; --ink:#202522; --paper:#f5f4ef; }}
* {{ box-sizing:border-box; }} body {{ margin:0; background:var(--paper); color:var(--ink); font:15px/1.5 -apple-system,BlinkMacSystemFont, "Segoe UI", sans-serif; }}
header {{ padding:22px 6vw; display:flex; justify-content:space-between; border-bottom:1px solid #0001; }}
.logo {{ font-weight:750; letter-spacing:-.04em; font-size:20px; }} nav {{ display:flex; gap:22px; color:#626963; }}
.hero {{ padding:clamp(64px, 11vw, 130px) 6vw; background:var(--primary); color:white; }}
.eyebrow {{ text-transform:uppercase; letter-spacing:.16em; font-size:11px; opacity:.8; }}
h1 {{ font-size:clamp(42px,7vw,86px); line-height:.98; letter-spacing:-.065em; max-width:760px; margin:22px 0; }}
.hero p {{ max-width:510px; font-size:17px; opacity:.88 }}
.button {{ display:inline-block; margin-top:20px; padding:13px 19px;  border-radius:6px; background:var(--accent); color:white; text-decoration:none; font-weight:650; }}
main {{ max-width:1100px; margin:auto; padding:65px 24px; }} .section-head {{ display:flex; justify-content:space-between; align-items:end; margin-bottom:25px; }}
h2 {{ font-size:30px; letter-spacing:-.04em; margin:0; }} .muted {{ color:#727a73 }}
.swatches {{ display:grid; grid-template-columns:repeat(auto-fit,minmax(145px,1fr)); gap:14px; }}
.swatch {{ background:white; border:1px solid #0001; border-radius:10px; overflow:hidden; }} .swatch-color {{ height:115px }} .swatch code {{ display:block; padding:12px }}
.cards {{ display:grid; grid-template-columns:repeat(3,1fr); gap:15px; margin-top:50px; }}
.card {{ background:white; padding:24px; border-radius:10px; border-top:4px solid var(--secondary); }} .card:nth-child(2) {{ border-color:var(--accent); }} .card:nth-child(3) {{ border-color:var(--supporting); }}
footer {{ padding:28px 6vw; color:#727a73; border-top:1px solid #0001; }}
@media(max-width:650px) {{ nav {{ display:none; }} .cards {{ grid-template-columns:1fr; }} }}
</style></head><body>
<header><div class="logo">STUDIO / COLOR</div><nav><a href="#palette">Palette</a><a href="#about">About</a><a href="#contact">Contact</a></nav></header>
<section class="hero"><div class="eyebrow">A palette in context</div><h1>Good colors make good things.</h1>
<p>A sample landing page generated from your color palette. Change the colors and see how it looks</p>
<a class="button" href="#palette">Explore the palette</a></section>
<main id="palette"><div class="section-head"><div><div class="eyebrow muted">01 / Color system</div><h2>The palette</h2></div><div class="muted">{len(values)} colors</div></div>
<div class="swatches">{swatches}</div><div class="cards"><article class="card"><h3>Foundation</h3><p class="muted">The foundation for defining moments and major surfaces.</p></article>
<article class="card"><h3>Accent</h3><p class="muted">Use contrast for actions and emphasis.</p></article>
<article class="card"><h3>Supporting</h3><p class="muted">Supporting tones bring flexibility and depth</p></article></div></main>
<footer>Generated locally by DEV - Color Preview</footer></body></html>'''

def preview(colors):
    with tempfile.NamedTemporaryFile(mode="w", suffix=".html", prefix="dev-color-", encoding="utf-8", delete=False) as file:
        file.write(build_preview(colors))
        path = Path(file.name)
    print(f"Preview file: {path}")
    if webbrowser.open(path.as_uri()):
        print("Opened preview in your browser.")
    else:
        print("Open the HTML file above in your browser.")


def usage():
    print("Usage")
    print("  color <hex>                    Convert HEX to RGB/HSL")
    print("  color palette <hex> [scheme]   Generate a color palette")
    print("  color preview <hex> [hex...]   Open a sample website")
    print("  color random [count]           Generate random colors")
    print("Schemes: complementary, analogous, triadic, split, tetradic")

def run(args):
    if not args or args[0] in ("help", "--help", "-h"):
        usage()
        return
    command = args[0].lower()
    try:
        if command == "palette":
            if len(args) not in (2, 3):
                print("Usage, color palette <hex> [scheme]")
                return
            scheme = args[2].lower() if len(args) == 3 else "complementary"
            colors = make_palette(parse_color(args[1]), scheme)
            print(f"{scheme.title()} palette:")
            show_palette(colors)
        elif command == "preview":
            if len(args) < 2:
                print("Usage: color preview <hex> [hex...]")
                return
            preview([parse_color(value) for value in args[1:]])
        elif command == "random":
            if len(args) > 2:
                print("Usage: color random [count]")
                return
            count = int(args[1]) if len(args) == 2 else 5
            if not 1 <= count <= 20:
                print("Count must be between 1 and 20.")
                return
            show_palette([(random.randrange(256), random.randrange(256), random.randrange(256)) for _ in range(count)])
        else:
            if len(args) != 1:
                print("Usage color <hex>")
                return
            show_color(parse_color(args[0]))
    except ValueError as error:
        print(error)

if __name__ == "__main__":
    run(sys.argv[1:])



