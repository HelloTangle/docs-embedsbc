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


CALCULATORS = {
    'guides/edge-ai/estimate-ram-edge-ai': 'edge-ai-ram.js',
    'guides/storage/emmc-health-on-linux': 'storage-endurance.js',
    'guides/linux/measure-embedded-device-power': 'power-thermal.js',
    'guides/linux/can-fd-socketcan': 'can-fd-busload.js',
    'guides/linux/embedded-linux-offline-telemetry-queue': 'offline-buffer.js',
    'guides/linux/pcie-bandwidth-embedded-ai': 'pcie-bandwidth.js',
    'compare/modbus-rtu-vs-tcp': 'modbus-poll.js',
    'guides/linux/calculate-display-bandwidth': 'display-bandwidth.js',
    'guides/linux/mipi-csi-2-basics': 'vision-calculators.js',
    'guides/linux/size-embedded-vision-buffers': 'vision-calculators.js',
    'guides/linux/ddr-bandwidth-embedded-vision': 'vision-calculators.js',
}


def configure_knowledge_page(app, pagename, templatename, context, doctree):
    if pagename in {
        'compare/can-vs-can-fd', 'compare/can-vs-rs485', 'compare/modbus-rtu-vs-tcp',
        'guides/linux/troubleshoot-rs485',
    }:
        app.add_css_file('fieldbus.css')
    if pagename in CALCULATORS:
        app.add_css_file('engineering-calculators.css')
        app.add_js_file(CALCULATORS[pagename], defer='defer')
    if pagename == 'processors/index':
        app.add_css_file('processor-directory.css')
        app.add_js_file('processor-directory.js', defer='defer')

    if pagename == 'compare/index':
        app.add_css_file('compare-directory.css')
        app.add_js_file('compare-directory.js', defer='defer')

    if pagename == 'guides/calculators':
        app.add_css_file('calculators-hub.css')

    if pagename.startswith('processors/'):
        app.add_js_file('processor-navigation.js', defer='defer')


def setup(app):
    app.connect('html-page-context', configure_knowledge_page)
