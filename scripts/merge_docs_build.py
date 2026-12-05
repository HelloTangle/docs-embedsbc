"""Assemble the homepage and knowledge builds at their existing public URLs."""

import argparse
import shutil
from pathlib import Path
from urllib.parse import urlsplit, urlunsplit
from xml.etree import ElementTree as ET


def merge_sitemaps(homepage, knowledge):
    namespace = "http://www.sitemaps.org/schemas/sitemap/0.9"
    ET.register_namespace("", namespace)
    destination = homepage / "sitemap.xml"
    sitemap = ET.parse(destination)
    root = sitemap.getroot()
    location = f"{{{namespace}}}loc"
    entries = [*root, *ET.parse(knowledge / "sitemap.xml").getroot()]
    root[:] = []
    seen = set()
    for entry in entries:
        loc = entry.find(location)
        if loc is None or not loc.text:
            continue
        url = urlsplit(loc.text)
        if url.path in {"/search.html", "/genindex.html"}:
            continue
        if url.path == "/index.html":
            loc.text = urlunsplit(url._replace(path="/"))
        if loc.text not in seen:
            root.append(entry)
            seen.add(loc.text)
    sitemap.write(destination, encoding="utf-8", xml_declaration=True)


def merge_builds(homepage, knowledge):
    for entry in knowledge.iterdir():
        if entry.name.startswith(".") or entry.name in {"index.html", "sitemap.xml", "_soc_cards.json"}:
            continue
        target = homepage / entry.name
        if entry.is_dir():
            shutil.copytree(entry, target, dirs_exist_ok=True)
        else:
            shutil.copy2(entry, target)
    merge_sitemaps(homepage, knowledge)


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("homepage", type=Path)
    parser.add_argument("knowledge", type=Path)
    args = parser.parse_args()
    merge_builds(args.homepage, args.knowledge)
