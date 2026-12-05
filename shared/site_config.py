from datetime import datetime
from pathlib import Path

shared = Path(__file__).resolve().parent
static = shared / '_static'

project = 'EmbedSBC Documentation'
author = 'EmbedSBC'
copyright = f'{datetime.now().year}, EmbedSBC'
extensions = ['myst_parser', 'sphinx_sitemap']
templates_path = [str(shared / '_templates')]
source_suffix = {'.rst': 'restructuredtext', '.md': 'markdown'}
html_theme = 'pydata_sphinx_theme'
html_title = 'EmbedSBC Docs'
html_static_path = [str(static)]
html_css_files = ['site.css']
html_favicon = str(static / 'embedsbc.png')
html_theme_options = {
    'logo': {
        'image_light': str(static / 'brand/embedsbc-nav-light.webp'),
        'image_dark': str(static / 'brand/embedsbc-nav-dark.webp'),
        'alt_text': 'EmbedSBC Docs home',
        'link': '/',
    },
    'show_nav_level': 1,
    'navbar_end': ['theme-switcher'],
    'footer_start': ['copyright', 'embedsbc-links'],
    'footer_end': [],
}
html_show_sourcelink = False
html_baseurl = 'https://docs.embedsbc.com/'
sitemap_url_scheme = '{link}'

__all__ = [
    'project', 'author', 'copyright', 'extensions', 'templates_path',
    'source_suffix', 'html_theme', 'html_title', 'html_static_path', 'html_css_files',
    'html_favicon', 'html_theme_options', 'html_show_sourcelink',
    'html_baseurl', 'sitemap_url_scheme',
]
