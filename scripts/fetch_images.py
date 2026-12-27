#!/usr/bin/env python3
"""Fetches the images that other SKonstruct repos maintain, so the site never keeps its own copy of them.

    python3 scripts/fetch_images.py             from each repo's main branch on GitHub
    python3 scripts/fetch_images.py --local ..  from checkouts next to this one, uncommitted changes included

Needs Pillow. The results are git-ignored; the deploy runs this before the check. Any missing file stops it, so a renamed
source fails the deploy instead of publishing a page with a hole in it."""
import argparse
import io
import pathlib
import time
import urllib.request

from PIL import Image

ROOT = pathlib.Path(__file__).resolve().parent.parent
RAW = "https://raw.githubusercontent.com/SKonstruct/{repo}/main/{path}"

# (repo, path there, path here, width to scale to or None). A .webp made from another format is converted.
IMAGES = [
    *(
        ("SKradle", f"docs/images/{name}.png", f"assets/img/skradle-{name}.webp", None)
        for name in ("home-dark", "servers", "mods", "tools", "settings")
    ),
    ("SKapsule", "docs/images/home.webp", "assets/img/cap-android-home.webp", None),
    *(
        ("SKapsule-iOS", f"docs/images/{name}.webp", f"assets/img/cap-ios-{name}.webp", None)
        for name in ("home", "controls-r", "mods", "server")
    ),
    *(
        ("SKapsule-iOS", f"docs/images/lang-{code}.webp", f"assets/img/lang-{code}.webp", None)
        for code in "en de es et fr it ja pl pt-BR ru zh-Hans zh-Hant ar".split()
    ),
]


def read(repo, path, local):
    if local:
        return (local / repo / path).read_bytes()
    for attempt in range(3):
        try:
            with urllib.request.urlopen(RAW.format(repo=repo, path=path), timeout=30) as r:
                return r.read()
        except OSError as e:
            if attempt == 2:
                raise SystemExit(f"{repo}/{path}: {e}") from e
            time.sleep(3 * (attempt + 1))


def convert(data, source, target, width):
    if source.suffix == target.suffix and not width:
        return data
    image = Image.open(io.BytesIO(data))
    if width:
        image = image.resize((width, round(image.height * width / image.width)), Image.Resampling.LANCZOS)
    out = io.BytesIO()
    if target.suffix == ".webp":
        image.convert("RGB").save(out, "WEBP", quality=88, method=6)
    else:
        image.save(out, "PNG", optimize=True)
    return out.getvalue()


def main():
    parser = argparse.ArgumentParser(description="Fetch the images other SKonstruct repos maintain.")
    parser.add_argument("--local", type=pathlib.Path, help="folder that holds the other repos' checkouts")
    local = parser.parse_args().local
    sources = {}
    for repo, path, target, width in IMAGES:
        if (repo, path) not in sources:
            sources[repo, path] = read(repo, path, local)
        out = ROOT / target
        out.parent.mkdir(parents=True, exist_ok=True)
        out.write_bytes(convert(sources[repo, path], pathlib.PurePath(path), out, width))
        print(f"{target}  <-  {repo}/{path}  {out.stat().st_size // 1024} KB")


if __name__ == "__main__":
    main()
