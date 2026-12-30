#!/usr/bin/env python3
"""Puts gethooked's API docs in gethooked/api/ and its packages in maven/, so mod authors can build against them.

    python3 scripts/fetch_gethooked.py             every release on GitHub that has the packages
    python3 scripts/fetch_gethooked.py --local ..  out/release of the checkout next to this one (build.sh and package.sh first)

Standard library only. The results are git-ignored; the deploy runs this before the check. Every file is compared with the
SHA-256 that GitHub keeps for it."""
import argparse
import hashlib
import io
import json
import os
import pathlib
import re
import shutil
import urllib.request
import zipfile

ROOT = pathlib.Path(__file__).resolve().parent.parent
RELEASES = "https://api.github.com/repos/SKonstruct/gethooked/releases?per_page=100"
GROUP = "io/github/skonstruct"
NAME = re.compile(r"(gethooked(?:-api)?)-(\d+\.\d+\.\d+)((?:-sources|-javadoc)?\.jar|\.pom)")


def get(url, kind="application/octet-stream"):
    request = urllib.request.Request(url, headers={"Accept": kind})
    if os.environ.get("GITHUB_TOKEN"):
        request.add_unredirected_header("Authorization", f"Bearer {os.environ['GITHUB_TOKEN']}")
    with urllib.request.urlopen(request, timeout=60) as r:
        return r.read()


def released():
    """The files of each release by name, the newest version first."""
    found = []
    for release in json.loads(get(RELEASES, "application/vnd.github+json")):
        assets = {a["name"]: a for a in release["assets"]}
        if release["draft"] or not any(NAME.fullmatch(n) for n in assets):
            continue
        files = {}
        for name, a in assets.items():
            if name != "gethooked.jar" and not NAME.fullmatch(name):
                continue
            files[name] = get(a["url"])
            if a["digest"] != "sha256:" + hashlib.sha256(files[name]).hexdigest():
                raise SystemExit(f"{release['tag_name']}/{name} is not what GitHub says it is")
        found.append((release["tag_name"].lstrip("v"), files))
    return sorted(found, key=lambda r: [int(n) for n in r[0].split(".")], reverse=True)


def local(folder):
    there = folder / "gethooked" / "loader" / "out" / "release"
    return [((folder / "gethooked" / "VERSION").read_text().strip(), {p.name: p.read_bytes() for p in there.iterdir()})]


def main():
    parser = argparse.ArgumentParser(description="Fetch gethooked's API docs and packages.")
    parser.add_argument("--local", type=pathlib.Path, help="folder that holds the gethooked checkout")
    args = parser.parse_args()
    versions = local(args.local) if args.local else released()
    if not versions:
        raise SystemExit("no gethooked release has packages")
    maven, docs = ROOT / "maven", ROOT / "gethooked" / "api"
    for old in (maven, docs):
        shutil.rmtree(old, ignore_errors=True)
    for version, files in versions:
        # launchers want one plain name, Maven wants the version in it
        files[f"gethooked-{version}.jar"] = files.pop("gethooked.jar")
        for name, data in files.items():
            m = NAME.fullmatch(name)
            if not m:
                continue
            out = maven / GROUP / m[1] / version / name
            out.parent.mkdir(parents=True, exist_ok=True)
            out.write_bytes(data)
            for kind in ("sha1", "sha256"):
                out.with_name(f"{name}.{kind}").write_text(hashlib.new(kind, data).hexdigest())
    for package in ("gethooked", "gethooked-api"):
        (maven / GROUP / package / "maven-metadata.xml").write_text(
            f"<metadata><groupId>io.github.skonstruct</groupId><artifactId>{package}</artifactId><versioning>"
            f"<release>{versions[0][0]}</release><versions>"
            + "".join(f"<version>{v}</version>" for v, _ in reversed(versions))
            + "</versions></versioning></metadata>\n"
        )
    newest, files = versions[0]
    with zipfile.ZipFile(io.BytesIO(files[f"gethooked-api-{newest}-javadoc.jar"])) as z:
        z.extractall(docs)
    print(f"gethooked {', '.join(v for v, _ in versions)}: maven/ and gethooked/api/")


if __name__ == "__main__":
    main()
