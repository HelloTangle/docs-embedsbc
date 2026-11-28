import sys
from datetime import datetime
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent / '_ext'))

# --- 基础信息：已全部替换为 EmbedSBC ---
project = 'EmbedSBC Documentation'
author = 'EmbedSBC'
copyright = f'{datetime.now().year}, EmbedSBC'

# --- 插件配置 ---
extensions = [
    'myst_parser',
    'sphinx_sitemap',  # 启用 sitemap 生成以配合 SEO
    'recent_socs',
]

templates_path = ['_templates']
exclude_patterns = []

source_suffix = {
    '.rst': 'restructuredtext',
    '.md': 'markdown',
}

# --- 主题与 UI 配置 ---
html_theme = 'pydata_sphinx_theme'
html_static_path = ['_static']
html_css_files = ['custom.css']
html_favicon = '_static/embedsbc.png'

html_theme_options = {
    'logo': {
        'image_light': '_static/brand/embedsbc-nav-light.webp',
        'image_dark': '_static/brand/embedsbc-nav-dark.webp',
        'alt_text': 'EmbedSBC Docs home',
    },
    'show_nav_level': 1,
    'navbar_end': ['theme-switcher'],
    'footer_start': ['copyright', 'embedsbc-links'],
    'footer_end': [],
}

html_show_sourcelink = False

# --- SEO 与抓取配置 ---
html_baseurl = 'https://docs.embedsbc.com/'
sitemap_url_scheme = "{link}"
