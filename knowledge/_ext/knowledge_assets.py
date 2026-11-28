"""Validate knowledge image URLs and export homepage cards."""

import json
from datetime import date
from pathlib import Path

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


def card_art(env, docname):
    for image in env.get_doctree(docname).findall(nodes.image):
        if "soc-architecture" not in image["classes"]:
            continue
        return image["uri"], image.get("alt", "")
    return None, ""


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
    for updated, docname, summary in profiles[:2]:
        image, alt = card_art(env, docname)
        cards.append({
            "title": env.titles[docname].astext(),
            "url": app.builder.get_target_uri(docname),
            "summary": summary,
            "date": updated.isoformat(),
            "image": image,
            "alt": alt,
        })
    manifest = Path(app.outdir) / "_soc_cards.json"
    manifest.write_text(json.dumps(cards, ensure_ascii=False), encoding="utf-8")


def setup(app):
    app.connect("doctree-read", validate_images, priority=400)
    app.connect("build-finished", export_soc_cards, priority=800)
    return {"parallel_read_safe": True, "parallel_write_safe": True}
