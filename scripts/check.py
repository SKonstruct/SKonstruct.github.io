#!/usr/bin/env python3
"""CI check for the site, standard library only: python3 scripts/check.py

Fails on: a page without the disclaimer, a broken internal link or anchor, an image without alt, a stylesheet, script,
font or image that is missing or loaded from another site, a release version number in the copy, a mention of SEGA or KnightLauncher,
a header or footer that differs between pages, and an llms.txt that lacks the disclaimer or links to a missing page."""
import pathlib
import re
import sys
from html.parser import HTMLParser
from urllib.parse import urlparse

ROOT = pathlib.Path(__file__).resolve().parent.parent
SITE = "https://skonstruct.github.io"
DISCLAIMER = "Unofficial fan project. Not affiliated with Grey Havens. Spiral Knights © Grey Havens, LLC."
SKIP = {"starter.reference.html"}
pages = sorted(
    p
    for p in ROOT.rglob("*.html")
    # gethooked/api is written by javadoc
    if p.name not in SKIP
    and not p.is_relative_to(ROOT / "gethooked" / "api")
    and not any(x in p.parts for x in ("assets", ".taste-skill", "shots", "node_modules"))
)
errors = []


class P(HTMLParser):
    def __init__(self):
        super().__init__(convert_charrefs=True)
        self.ids, self.links, self.imgs, self.loads, self.text = set(), [], [], [], []
        self.prose = []  # the text outside code samples, which may name a version
        self.skip = self.pre = 0
        self.header = self.footer = None
        self.depth = []

    def handle_starttag(self, tag, a):
        a = dict(a)
        if "id" in a:
            self.ids.add(a["id"])
        if tag == "a" and "href" in a:
            self.links.append(a["href"])
        if tag == "img":
            self.imgs.append(a)
            self.loads += [a[k] for k in ("src", "data-full") if a.get(k)]
        if (
            tag in ("script", "link", "source", "video")
            and (a.get("src") or a.get("href"))
            and not (tag == "link" and a.get("rel") in ("canonical", "icon"))
        ):
            if tag != "link" or a.get("rel") in ("stylesheet", "preload", "modulepreload"):
                self.loads.append(a.get("src") or a.get("href"))
        if tag in ("script", "style"):
            self.skip += 1
        self.pre += tag == "pre"

    def handle_endtag(self, tag):
        if tag in ("script", "style"):
            self.skip -= 1
        self.pre -= tag == "pre"

    def handle_data(self, d):
        if not self.skip:
            self.text.append(d)
            if not self.pre:
                self.prose.append(d)


def region(src, tag):
    m = re.search(r"<%s\b.*?</%s>" % (tag, tag), src, re.S)
    return m.group(0) if m else ""


def norm(frag, page):
    prefix = "../" * len(page.relative_to(ROOT).parts[:-1])
    if page.name == "404.html":  # served from any depth, so its links start at the site root
        frag = frag.replace('href="/"', 'href="HOME"').replace('="/', '="')
    frag = frag.replace('href="#top"', 'href="HOME"')
    if prefix:
        frag = frag.replace('href="%s"' % prefix, 'href="HOME"').replace(prefix, "")
    frag = re.sub(r' aria-current="page"', "", frag)
    # the formatter wraps tags differently per page: compare without the whitespace around tags
    return re.sub(r"\s*([<>])\s*", r"\1", re.sub(r"\s+", " ", frag))


parsed = {}
for page in pages:
    src = page.read_text()
    p = P()
    p.feed(src)
    parsed[page] = (p, src)

heads = {}
for page, (p, src) in parsed.items():
    rel = page.relative_to(ROOT)
    text = " ".join(p.text)
    if DISCLAIMER not in re.sub(r"\s+", " ", text):
        errors.append(f"{rel}: the disclaimer line is missing")
    for bad in ("SEGA", "KnightLauncher", "Knight Launcher"):
        if bad.lower() in src.lower():
            errors.append(f"{rel}: mentions {bad}")
    for m in re.finditer(r"\bv?\d+\.\d+\.\d+\b", " ".join(p.prose)):
        errors.append(f"{rel}: release number in the copy: {m.group(0)}")
    for img in p.imgs:
        if "alt" not in img:
            errors.append(f'{rel}: image without alt: {img.get("src")}')
    for ref in p.loads:
        if urlparse(ref).scheme in ("http", "https") or ref.startswith("//"):
            errors.append(f"{rel}: loads from another site: {ref}")
        elif not ref.startswith("data:"):
            path = urlparse(ref).path
            if not (ROOT / path.lstrip("/") if path.startswith("/") else page.parent / path).exists():
                errors.append(f"{rel}: missing file {ref} (scripts/fetch_images.py gets the ones other repos maintain)")
    for href in p.links:
        u = urlparse(href)
        if u.scheme in ("http", "https", "mailto"):
            continue
        base = ROOT if u.path.startswith("/") else page.parent
        target = page if not u.path else (base / u.path.lstrip("/"))
        if u.path and (u.path.endswith("/") or (target.exists() and target.is_dir())):
            target = target / "index.html"
        if u.path == "/":
            target = ROOT / "index.html"
        if not target.exists():
            errors.append(f"{rel}: broken link {href} (scripts/fetch_gethooked.py writes gethooked/api)")
            continue
        if u.fragment and target.suffix == ".html":
            t = parsed.get(target)
            if t and u.fragment not in t[0].ids and u.fragment != "top":
                errors.append(f"{rel}: broken anchor {href}")
    heads[page] = (norm(region(src, "header"), page), norm(region(src, "footer"), page))

ref = next(iter(heads.values()), None)
for page, (h, f) in heads.items():
    if ref and (h != ref[0] or f != ref[1]):
        errors.append(f"{page.relative_to(ROOT)}: header or footer differs from the first page")

llms = ROOT / "llms.txt"
if not llms.exists():
    errors.append("llms.txt is missing")
else:
    src = llms.read_text()
    if not src.startswith("# "):
        errors.append("llms.txt: must start with an H1")
    if DISCLAIMER not in src:
        errors.append("llms.txt: the disclaimer line is missing")
    for bad in ("SEGA", "KnightLauncher", "Knight Launcher"):
        if bad.lower() in src.lower():
            errors.append(f"llms.txt: mentions {bad}")
    for m in re.finditer(r"\bv?\d+\.\d+\.\d+\b", src):
        errors.append(f"llms.txt: release number in the copy: {m.group(0)}")
    for url in re.findall(r"\]\((https://[^)]+)\)", src):
        if url.startswith(SITE):
            target = ROOT / (urlparse(url).path.lstrip("/") or "index.html")
            if target.is_dir():
                target = target / "index.html"
            if not target.exists():
                errors.append(f"llms.txt: broken link {url}")

for e in errors:
    print("FAIL", e)
print(f"{len(pages)} pages checked, {len(errors)} problems")
sys.exit(1 if errors else 0)
