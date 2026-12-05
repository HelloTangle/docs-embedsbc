import sys
from pathlib import Path

source = Path(__file__).resolve().parent
sys.path[:0] = [str(source.parent / 'shared'), str(source / '_ext')]

from site_config import *

extensions = [*extensions, 'recent_socs']
templates_path = [*templates_path, '_templates']
html_static_path = [*html_static_path, '_static']
html_css_files = [*html_css_files, 'custom.css']
html_js_files = [('featured-socs.js', {'defer': 'defer'})]
html_theme_options = {
    **html_theme_options,
    'external_links': [
        {'name': 'Processors', 'url': 'processors/index.html'},
        {'name': 'Engineering Guides', 'url': 'guides/index.html'},
        {'name': 'Platform Comparisons', 'url': 'compare/index.html'},
    ],
}


def set_homepage_url(app, pagename, templatename, context, doctree):
    if pagename == "index":
        context["pageurl"] = app.config.html_baseurl


def setup(app):
    app.connect("html-page-context", set_homepage_url)
