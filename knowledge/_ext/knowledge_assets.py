"""Validate knowledge image URLs and export homepage cards."""

import json
from datetime import date
from pathlib import Path
from urllib.parse import urljoin
from xml.etree import ElementTree as ET

from docutils import nodes
from sphinx.errors import SphinxError

from process_md_images import SERVER_BASE_URL


def validate_images(app, doctree):
    for image in doctree.findall(nodes.image):
        uri = image["uri"]
        if not uri.startswith(SERVER_BASE_URL + "/"):
            docname = app.env.current_document.docname
            raise SphinxError(
                f"{docname}: upload the image to R2 and use its {SERVER_BASE_URL}/ URL: {uri}"
            )


def export_soc_cards(app, exception):
    if exception is not None or app.builder.format != "html":
        return

    env = app.env
    profiles = []
    for docname, metadata in env.metadata.items():
        if not docname.startswith("processors/") or "soc_updated" not in metadata:
            continue
        try:
            updated = date.fromisoformat(metadata["soc_updated"])
        except ValueError as exc:
            raise SphinxError(f"{docname}: soc_updated must use YYYY-MM-DD") from exc
        profiles.append((updated, docname, metadata.get("soc_summary", "")))

    profiles.sort(key=lambda profile: (-profile[0].toordinal(), profile[1]))
    cards = []
    for updated, docname, summary in profiles:
        cards.append({
            "title": env.titles[docname].astext(),
            "url": app.builder.get_target_uri(docname),
            "summary": summary,
            "date": updated.isoformat(),
        })
    manifest = Path(app.outdir) / "_soc_cards.json"
    manifest.write_text(json.dumps(cards, ensure_ascii=False), encoding="utf-8")


def add_article_lastmod(app, exception):
    if exception is not None or app.builder.format != "html":
        return

    updated_urls = {}
    for docname, metadata in app.env.metadata.items():
        if "content_updated" not in metadata:
            continue
        value = metadata["content_updated"]
        try:
            updated = date.fromisoformat(value)
        except (TypeError, ValueError) as exc:
            raise SphinxError(f"{docname}: content_updated must use YYYY-MM-DD") from exc
        if value != updated.isoformat():
            raise SphinxError(f"{docname}: content_updated must use YYYY-MM-DD")
        url = urljoin(app.config.html_baseurl, app.builder.get_target_uri(docname))
        updated_urls[url] = value

    if not updated_urls:
        return
    namespace = "http://www.sitemaps.org/schemas/sitemap/0.9"
    ET.register_namespace("", namespace)
    sitemap_path = Path(app.outdir) / app.config.sitemap_filename
    sitemap = ET.parse(sitemap_path)
    for entry in sitemap.getroot():
        url = entry.findtext(f"{{{namespace}}}loc")
        if url in updated_urls:
            lastmod = entry.find(f"{{{namespace}}}lastmod")
            if lastmod is None:
                lastmod = ET.SubElement(entry, f"{{{namespace}}}lastmod")
            lastmod.text = updated_urls[url]
    sitemap.write(sitemap_path, encoding="utf-8", xml_declaration=True)


def setup(app):
    app.connect("doctree-read", validate_images, priority=400)
    app.connect("build-finished", export_soc_cards, priority=800)
    app.connect("build-finished", add_article_lastmod, priority=900)
    return {"parallel_read_safe": True, "parallel_write_safe": True}
