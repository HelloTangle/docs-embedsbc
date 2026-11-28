"""Render the cards exported by the independently built knowledge project."""

import json
import os
from pathlib import Path

from docutils import nodes
from sphinx.errors import SphinxError
from sphinx.util.docutils import SphinxDirective


class RecentSoCs(nodes.General, nodes.Element):
    pass


class RecentSoCsDirective(SphinxDirective):
    def run(self):
        filename = self.config.embedsbc_soc_cards
        if not filename:
            return [RecentSoCs(cards=[])]
        manifest = Path(filename).resolve()
        self.env.note_dependency(str(manifest))
        try:
            cards = json.loads(manifest.read_text(encoding="utf-8"))
        except (OSError, ValueError) as exc:
            raise SphinxError(f"Unable to read the SoC cards manifest: {manifest}") from exc
        return [RecentSoCs(cards=cards)]


def visit_recent_socs(translator, node):
    context = {"cards": node["cards"]}
    translator.body.append(translator.builder.templates.render("recent-socs.html", context))
    raise nodes.SkipNode


def setup(app):
    app.add_config_value("embedsbc_soc_cards", os.environ.get("EMBEDSBC_SOC_CARDS", ""), "env")
    app.add_node(RecentSoCs, html=(visit_recent_socs, None))
    app.add_directive("recent-socs", RecentSoCsDirective)
    return {"parallel_read_safe": True, "parallel_write_safe": True}
