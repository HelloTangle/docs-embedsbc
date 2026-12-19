import sys
from pathlib import Path

source = Path(__file__).resolve().parent
sys.path[:0] = [
    str(source.parent / 'shared'),
    str(source.parent / 'scripts'),
    str(source / '_ext'),
]

from site_config import *

extensions = [*extensions, 'knowledge_assets']
html_copy_source = False
html_static_path = [*html_static_path, '_static']
html_css_files = [*html_css_files, 'selection-map.css']
html_theme_options = {
    **html_theme_options,
    'show_nav_level': 0,
    'article_footer_items': [],
}


def configure_knowledge_page(app, pagename, templatename, context, doctree):
    if pagename == 'guides/linux/calculate-display-bandwidth':
        app.add_css_file('display-bandwidth.css')
        app.add_js_file('display-bandwidth.js', defer='defer')
    if pagename.startswith('processors/'):
        app.add_js_file('processor-navigation.js', defer='defer')


def setup(app):
    app.connect('html-page-context', configure_knowledge_page)
