from concurrent.futures import ThreadPoolExecutor
from hashlib import sha256
from io import BytesIO
import json
from pathlib import Path
import sys
from urllib.request import Request, urlopen

from PIL import Image
import pymupdf

SOURCES = [
    ("nxp/imx952/official-block-diagram.webp", "imx952.pdf", "https://cache.nxp.com/docs/en/data-sheet/IMX952IEC.pdf", (53, 73, 559, 639)),
    ("nxp/imx95/official-block-diagram-2026-11.webp", "imx95-official.jpg", "https://cache.nxp.com/assets/images/en/block-diagrams/iMX95-FAMILYBD.jpg", None),
    ("mediatek/genio-720/official-block-diagram.webp", "genio720.png", "https://genio.mediatek.com/getContentAsset/18d712e8-5879-4c43-b594-34240041ac87/bb3b3afb-22bd-4001-bd3c-74091b9fe131/Genio-720(MT8391)-Block-Diagram_260115-(for-web).png?language=en", None),
    ("mediatek/genio-520/official-block-diagram.webp", "genio520.png", "https://genio.mediatek.com/getContentAsset/6242420a-1896-4a0b-af81-e51b7fc76460/bb3b3afb-22bd-4001-bd3c-74091b9fe131/Genio-520(MT8371)-Block-Diagram_260115-(for-web).png?language=en", None),
    ("qualcomm/dragonwing-iq10/official-block-diagram.webp", "iq10.jpg", "https://s7d1.scene7.com/is/image/dmqualcommprod/IQ-10800-diagram-new?wid=1800", (295, 90, 1505, 936)),
]

local = "--local" in sys.argv
digests_path = Path("source-sha256.json")
if local:
    digests_path.write_text(json.dumps({name: sha256(Path(name).read_bytes()).hexdigest() for _, name, _, _ in SOURCES}, indent=2))
digests = json.loads(digests_path.read_text())

def build(entry):
    target, name, url, box = entry
    if local:
        source = Path(name).read_bytes()
    else:
        with urlopen(Request(url, headers={"User-Agent": "Mozilla/5.0"}), timeout=35) as response:
            source = response.read()
    if sha256(source).hexdigest() != digests[name]:
        raise ValueError(f"{name} differs from the reviewed source")
    if name.endswith(".pdf"):
        with pymupdf.open(stream=source, filetype="pdf") as pdf:
            assert "Rev. 4.0" in pdf[0].get_text() and "November 2026" in pdf[0].get_text()
            pix = pdf[6].get_pixmap(matrix=pymupdf.Matrix(3, 3), clip=pymupdf.Rect(box), alpha=False)
            img = Image.frombytes("RGB", (pix.width, pix.height), pix.samples)
    else:
        with Image.open(BytesIO(source)) as original:
            rgba = original.convert("RGBA")
            img = Image.new("RGB", rgba.size, "white")
            img.paste(rgba, mask=rgba.getchannel("A"))
            if box:
                img = img.crop(box)
    img.thumbnail((1600, 1500), Image.Resampling.LANCZOS)
    output = Path("stage/knowledge/processors", target)
    output.parent.mkdir(parents=True, exist_ok=True)
    img.save(output, "WEBP", lossless=True, method=6)
    print(target, img.size, output.stat().st_size, flush=True)

with ThreadPoolExecutor(max_workers=5) as pool:
    list(pool.map(build, SOURCES))
