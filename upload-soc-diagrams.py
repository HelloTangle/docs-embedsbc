from base64 import b64decode
from hashlib import sha256
from io import BytesIO
import json
from pathlib import Path
import sys
from urllib.request import Request, urlopen
from concurrent.futures import ThreadPoolExecutor

from bs4 import BeautifulSoup
from PIL import Image

def render(source, kind):
    if kind == "intel":
        page = BeautifulSoup(source, "html.parser")
        heading = page.find(string=lambda s: s and s.strip() == "Processor Line Platform Diagram")
        obj = heading.parent.find_next_sibling("object")
        data = obj["data"]
        assert data.startswith("data:image/svg+xml;base64,")
        source = b64decode(data.split(",", 1)[1], validate=True)
    if kind in {"svg", "intel"}:
        import cairosvg
        source = cairosvg.svg2png(bytestring=source, output_width=750 if kind == "intel" else 1500)
    with Image.open(BytesIO(source)) as opened:
        image = Image.new("RGB", opened.size, "white")
        rgba = opened.convert("RGBA")
        image.paste(rgba, mask=rgba.getchannel("A"))
        image.thumbnail((1600, 1500), Image.Resampling.LANCZOS)
        return image

def build(entry):
    slug, url, kind, digest = entry
    with urlopen(Request(url, headers={"User-Agent": "Mozilla/5.0"}), timeout=30) as response:
        source = response.read()
    # The Intel HTML wrapper can vary. Verify the exact embedded graphic.
    if kind == "intel":
        doc = BeautifulSoup(source, "html.parser")
        heading = doc.find(string=lambda s: s and s.strip() == "Processor Line Platform Diagram")
        original = heading.parent.find_next_sibling("object")["data"]
        assert sha256(b64decode(original.split(",", 1)[1], validate=True)).hexdigest() == digest, slug
    else:
        assert sha256(source).hexdigest() == digest, slug
    image = render(source, kind)
    output = Path("stage/knowledge/processors", slug, "official-block-diagram.webp")
    output.parent.mkdir(parents=True, exist_ok=True)
    image.save(output, "WEBP", lossless=True, method=6)
    print(f"{slug}: {image.width}x{image.height}, {output.stat().st_size} bytes", flush=True)
    return slug

manifest = json.loads(Path("soc-diagrams.json").read_text(encoding="utf-8"))
with ThreadPoolExecutor(max_workers=5) as pool:
    futures = [(entry[0], pool.submit(build, entry)) for entry in manifest]
    failed = []
    for slug, future in futures:
        try:
            future.result()
        except Exception as error:
            failed.append(slug)
            print(f"{slug}: {type(error).__name__} {error}", flush=True)
if failed:
    print("Could not verify or render: " + ", ".join(failed), file=sys.stderr)
    if len(failed) == len(manifest):
        raise SystemExit(1)
