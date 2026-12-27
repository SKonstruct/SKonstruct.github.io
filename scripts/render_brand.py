#!/usr/bin/env python3
"""Renders the raster brand assets from brand/icon/logo.svg, the single source of the glyph (needs Pillow and numpy).

    python3 scripts/render_brand.py

Writes, under brand/icon: skonstruct.icon (Icon Composer), icon-1024.png (black gradient ground), icon-1024-light.png
(white ground) and icon-1024-tinted.png (greyscale, for iOS tinted icons), each with a 256 px copy for the brand page,
and android/ic_launcher_foreground.webp and ic_launcher_monochrome.webp.
The logo is flat polygons (M/L/Z only), so it is drawn directly: 8x supersampling with a premultiplied downsample,
exact token colours, no resampling blur. The glyph is centred; the Android layer is sized to the 66 dp safe zone.
"""
import json
import re
import sys
from pathlib import Path

import numpy as np
from PIL import Image, ImageDraw, PngImagePlugin

ROOT = Path(__file__).resolve().parent.parent / "brand"
GROUND = (0x00, 0x00, 0x00)  # tokens ground: the flat black of the Android dark ground and of skonstruct.icon
GROUND_TOP = (0x1F, 0x1F, 0x1F)  # tokens logoGroundTop and logoGroundBottom: the static icons' black, a top-to-bottom
GROUND_BOTTOM = (0x0E, 0x0E, 0x0E)  # gradient like the one the system draws behind the dark layered icon
LIGHT = (0xFF, 0xFF, 0xFF)
FILL = (0xAB, 0x4A, 0x81)  # tokens pink: the glyph's fill
OUTLINE = (0x96, 0x3F, 0x6E)  # tokens pinkPressed: the glyph's outline
TINT_FILL = (0xE6, 0xE6, 0xE6)
TINT_OUTLINE = (0x8C, 0x8C, 0x8C)
GLYPH_W, GLYPH_H = 798, 1105  # the SVG viewBox
SS = 8  # supersampling factor
STRIP = 32  # output rows processed at a time


def centred(size, scale):
    return (size, scale, (size - GLYPH_W * scale) / 2, (size - GLYPH_H * scale) / 2)


# (size px, scale from SVG units to px, x offset, y offset)
ICON = centred(1024, 0.65)  # glyph 70% of the height
ANDROID = centred(432, 0.26)  # the 108 dp adaptive-icon layer at xxxhdpi; 288 px tall = the 66 dp safe zone


def parse(svg):
    """The glyph's polygons as [(fill, [(x, y), ...])] in paint order. Refuses anything but one M/L/Z subpath."""
    paths = []
    for m in re.finditer(r"<path\b([^>]*?)/?>", svg):
        fill = re.search(r'fill="#([0-9A-Fa-f]{6})"', m.group(1))
        d = re.search(r'\sd="([^"]+)"', m.group(1))
        if not fill or not d or set(re.findall(r"[A-Za-z]", d.group(1))) - set("MLZ") or d.group(1).count("M") != 1:
            sys.exit("scripts/render_brand.py: logo.svg must hold plain M/L/Z polygons with a fill")
        pts = [(float(a), float(b)) for a, b in re.findall(r"(-?[\d.]+)[, ]\s*(-?[\d.]+)", d.group(1))]
        paths.append((tuple(int(fill.group(1)[i : i + 2], 16) for i in (0, 2, 4)), pts))
    return paths


def render(paths, layout, background=None, only_colour=None, colour=None, remap=None):
    """RGBA image (straight alpha). `only_colour` keeps just the polygons of that fill and paints them in `colour`;
    `remap` swaps fills ({from: to})."""
    size, scale, ox, oy = layout
    big = Image.new("RGBA", (size * SS, size * SS), (0, 0, 0, 0))
    draw = ImageDraw.Draw(big)
    for fill, pts in paths:
        if only_colour is not None and fill != only_colour:
            continue
        poly = [((x * scale + ox) * SS, (y * scale + oy) * SS) for x, y in pts]
        draw.polygon(poly, fill=(colour or (remap or {}).get(fill, fill)) + (255,))
    out = np.empty((size, size, 4), np.uint8)
    for y0 in range(0, size, STRIP):
        rows = np.asarray(big.crop((0, y0 * SS, size * SS, min(y0 + STRIP, size) * SS)), dtype=np.float32)
        h = rows.shape[0] // SS
        alpha = rows[..., 3:4] / 255.0
        premult = np.concatenate([rows[..., :3] * alpha, rows[..., 3:4]], axis=-1)
        premult = premult.reshape(h, SS, size, SS, 4).mean(axis=(1, 3))
        a = premult[..., 3:4]
        rgb = np.where(a > 0, premult[..., :3] / np.maximum(a / 255.0, 1e-6), 0)
        out[y0 : y0 + h] = np.rint(np.concatenate([rgb, a], axis=-1)).clip(0, 255).astype(np.uint8)
    image = Image.fromarray(out, "RGBA")
    if background is not None:
        if background == GROUND:
            ramp = np.linspace(GROUND_TOP, GROUND_BOTTOM, size, dtype=np.float32)
            flat = Image.fromarray(np.repeat(ramp[:, None, :], size, axis=1).round().astype(np.uint8), "RGB").convert(
                "RGBA"
            )
        else:
            flat = Image.new("RGBA", image.size, background + (255,))
        flat.alpha_composite(image)
        return flat.convert("RGB")
    # Keep a real colour where nothing is drawn: filtering at the edge must not pull it dark.
    arr = np.asarray(image).copy()
    arr[arr[..., 3] == 0, :3] = colour or OUTLINE
    return Image.fromarray(arr, "RGBA")


def write_icon_composer(svg):
    """icon/skonstruct.icon: the layered icon for macOS 26 and iOS 26 (open it in Icon Composer). The ground is white,
    and black in dark mode; the system adds the glass and the tinted and clear looks."""
    doc = ROOT / "icon/skonstruct.icon"
    (doc / "Assets").mkdir(parents=True, exist_ok=True)
    body = re.search(r"<svg[^>]*>(.*)</svg>", svg, re.S).group(1)
    body = re.sub(r"<title>.*?</title>", "", body)
    scale = ICON[1]
    tx, ty = (1024 - GLYPH_W * scale) / 2, (1024 - GLYPH_H * scale) / 2
    (doc / "Assets/glyph.svg").write_text(
        f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 1024 1024" width="1024" height="1024">'
        f'<g transform="translate({tx:.2f} {ty:.2f}) scale({scale})">{body}</g></svg>\n',
        encoding="utf-8",
    )

    def ground(c):
        return {"solid": "srgb:%.5f,%.5f,%.5f,1.00000" % tuple(v / 255 for v in c)}

    icon = {
        "fill": ground(LIGHT),
        "fill-specializations": [{"appearance": "dark", "value": ground(GROUND)}],
        "groups": [
            {
                "layers": [{"glass": True, "image-name": "glyph.svg", "name": "glyph"}],
                "shadow": {"kind": "neutral", "opacity": 0.5},
                "translucency": {"enabled": False, "value": 0.5},
            }
        ],
        "supported-platforms": {"squares": "shared"},
    }
    (doc / "icon.json").write_text(json.dumps(icon, indent=2) + "\n", encoding="utf-8")


def main():
    svg = (ROOT / "icon/logo.svg").read_text(encoding="utf-8")
    paths = parse(svg)
    write_icon_composer(svg)

    info = PngImagePlugin.PngInfo()
    info.add(b"sRGB", b"\x00")  # perceptual rendering intent: the pixels are sRGB, as the tokens are
    tint = {FILL: TINT_FILL, OUTLINE: TINT_OUTLINE}
    for name, kwargs in {
        "icon-1024": {"background": GROUND},
        "icon-1024-light": {"background": LIGHT},
        "icon-1024-tinted": {"background": GROUND, "remap": tint},
    }.items():
        image = render(paths, ICON, **kwargs)
        image.save(ROOT / f"icon/{name}.png", pnginfo=info, optimize=True)
        small = image.resize((256, 256), Image.Resampling.LANCZOS)
        small.save(ROOT / f"icon/{name.replace('1024', '256')}.png", pnginfo=info, optimize=True)

    for name, kwargs in {
        "ic_launcher_foreground": {},
        # Android 13 themed icons use only alpha: the whole silhouette, pieces still apart.
        "ic_launcher_monochrome": {"only_colour": OUTLINE, "colour": (0, 0, 0)},
    }.items():
        render(paths, ANDROID, **kwargs).save(
            ROOT / f"icon/android/{name}.webp", lossless=True, exact=True, quality=100, method=6
        )
    print("rendered the icon PNGs, the Android layers and skonstruct.icon")


if __name__ == "__main__":
    main()
