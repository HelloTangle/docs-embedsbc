"""Build the home page cards from SoC profile metadata."""

import posixpath
from datetime import date
from urllib.parse import quote

from docutils import nodes
from sphinx.errors import SphinxError
from sphinx.util.docutils import SphinxDirective


class RecentSoCs(nodes.General, nodes.Element):
    pass


class RecentSoCsDirective(SphinxDirective):
    def run(self):
        return [RecentSoCs(docname=self.env.docname)]


def rebuild_home_for_processor_changes(app, env, added, changed, removed):
    if any(name.startswith("processors/") for name in added | changed | removed):
        return [env.config.root_doc]
    return []


def profile_art(builder, docname):
    for image in builder.env.get_doctree(docname).findall(nodes.image):
        uri = image["uri"]
        if "soc-architecture" in image["classes"] and uri in builder.env.images:
            filename = builder.env.images[uri][1]
            builder.images[uri] = filename
            return posixpath.join(builder.imgpath, quote(filename)), image.get("alt", "")
    return None, ""


def visit_recent_socs(translator, node):
    builder = translator.builder
    env = builder.env
    profiles = []
    for docname, metadata in env.metadata.items():
        if not docname.startswith("processors/") or "soc_updated" not in metadata:
            continue
        try:
            updated = date.fromisoformat(metadata["soc_updated"])
        except ValueError as exc:
            raise SphinxError(f"{docname}: soc_updated must use YYYY-MM-DD") from exc
        summary = metadata.get("soc_summary", "")
        profiles.append((updated, docname, summary))

    profiles.sort(key=lambda profile: (-profile[0].toordinal(), profile[1]))
    cards = []
    for updated, docname, summary in profiles[:2]:
        image, alt = profile_art(builder, docname)
        cards.append({
            "title": env.titles[docname].astext(),
            "url": builder.get_relative_uri(node["docname"], docname),
            "summary": summary,
            "date": updated.isoformat(),
            "image": image,
            "alt": alt,
        })

    translator.body.append(builder.templates.render("recent-socs.html", {"cards": cards}))
    raise nodes.SkipNode


def setup(app):
    app.add_node(RecentSoCs, html=(visit_recent_socs, None))
    app.add_directive("recent-socs", RecentSoCsDirective)
    app.connect("env-get-outdated", rebuild_home_for_processor_changes)
    return {"parallel_read_safe": True, "parallel_write_safe": False}
