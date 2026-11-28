"""Publish knowledge images through the docs CDN and export homepage cards."""

import json
import os
import shutil
from datetime import date
from pathlib import Path, PurePosixPath
from urllib.parse import quote, unquote, urlsplit

from docutils import nodes
from sphinx.errors import SphinxError

from process_md_images import SERVER_BASE_URL, get_clean_filename


def stage_images(app, doctree):
    stage = app.config.embedsbc_r2_stage
    if not stage:
        return

    env = app.env
    docname = env.current_document.docname
    source_dir = Path(app.srcdir).resolve()
    staged = {}
    for image in doctree.findall(nodes.image):
        uri = image["uri"]
        if uri.startswith(SERVER_BASE_URL + "/"):
            continue
        if urlsplit(uri).scheme or uri.startswith("//"):
            raise SphinxError(f"{docname}: use a local image or an existing docs CDN URL: {uri}")

        dependency, source = env.relfn2path(unquote(uri), docname)
        source = Path(source).resolve()
        if not source.is_relative_to(source_dir) or not source.is_file():
            raise SphinxError(f"{docname}: image is missing from the knowledge project: {uri}")
        if source.suffix.lower() not in {".png", ".jpg", ".jpeg", ".gif", ".webp"}:
            raise SphinxError(f"{docname}: unsupported docs CDN image type: {uri}")

        env.note_dependency(dependency)
        key = PurePosixPath("knowledge", docname, get_clean_filename(source.name))
        if key in staged and staged[key] != source:
            raise SphinxError(f"{docname}: two images map to {key}")
        staged[key] = source
        target = Path(stage).joinpath(*key.parts)
        target.parent.mkdir(parents=True, exist_ok=True)
        shutil.copy2(source, target)
        image["uri"] = f"{SERVER_BASE_URL}/{quote(key.as_posix())}"


def card_art(env, docname):
    for image in env.get_doctree(docname).findall(nodes.image):
        if "soc-architecture" not in image["classes"]:
            continue
        uri = image["uri"]
        if uri.startswith(SERVER_BASE_URL + "/"):
            return uri, image.get("alt", "")
        if uri in env.images:
            return f"_images/{quote(env.images[uri][1])}", image.get("alt", "")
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
    app.add_config_value("embedsbc_r2_stage", os.environ.get("EMBEDSBC_R2_STAGE", ""), "env")
    app.connect("doctree-read", stage_images, priority=400)
    app.connect("build-finished", export_soc_cards, priority=800)
    return {"parallel_read_safe": False, "parallel_write_safe": True}
