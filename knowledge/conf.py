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
