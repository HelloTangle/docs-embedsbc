from hashlib import sha256
from io import BytesIO
import json
from pathlib import Path
from urllib.request import Request, urlopen

from PIL import Image

for slug, url, digest, xref in json.loads(Path("expansion-assets.json").read_text()):
    request = Request(url, headers={"User-Agent": "Mozilla/5.0"})
    with urlopen(request, timeout=30) as response:
        data = response.read()
    if sha256(data).hexdigest() != digest:
        raise SystemExit(f"{slug}: source differs from the verified original")
    if xref:
        import pymupdf
        with pymupdf.open(stream=data, filetype="pdf") as pdf:
            data = pdf.extract_image(xref)["image"]
    with Image.open(BytesIO(data)) as original:
        rgba = original.convert("RGBA")
        image = Image.new("RGB", rgba.size, "white")
        image.paste(rgba, mask=rgba.getchannel("A"))
    image.thumbnail((1600, 1500), Image.Resampling.LANCZOS)
    output = Path("stage/knowledge/processors", slug, "official-block-diagram.webp")
    output.parent.mkdir(parents=True, exist_ok=True)
    image.save(output, "WEBP", lossless=True, method=6)
    print(slug, image.size, output.stat().st_size, flush=True)
