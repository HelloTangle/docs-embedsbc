from io import BytesIO
from pathlib import Path
from urllib.request import Request, urlopen

import pymupdf
from PIL import Image, ImageChops

TI = "https://www.ti.com/lit/ds/symlink/am67a.pdf"
SAMSUNG = "https://img.global.news.samsung.com/global/wp-content/uploads/2023/06/Samsung_Hyundai_Exynos-Auto-V920_Main_FF.jpg"


def download(url):
    with urlopen(Request(url, headers={"User-Agent": "Mozilla/5.0"}), timeout=45) as response:
        return response.read()


def ti_diagram(data):
    with pymupdf.open(stream=data, filetype="pdf") as doc:
        page = doc[5]
        text = " ".join(page.get_text().replace("\xa0", " ").split())
        for expected in ("SPRSPA3B", "Figure 3-1. Functional Block Diagram", "AM67x", "VPAC"):
            if expected not in text:
                raise ValueError(f"TI page 6 is missing {expected}")
        labels = page.search_for("AM67x")
        captions = page.search_for("Figure 3-1. Functional Block Diagram")
        if len(labels) != 1 or len(captions) != 1:
            raise ValueError("Unable to identify the diagram boundaries")
        crop = pymupdf.Rect(0, max(0, labels[0].y0 - 14), page.rect.width, captions[0].y0)
        pix = page.get_pixmap(matrix=pymupdf.Matrix(3, 3), clip=crop, alpha=False)
    image = Image.frombytes("RGB", (pix.width, pix.height), pix.samples)
    mask = ImageChops.difference(image, Image.new("RGB", image.size, "white")).convert("L")
    bbox = mask.point(lambda n: 255 if n > 16 else 0).getbbox()
    if not bbox:
        raise ValueError("The TI diagram raster is empty")
    left, top, right, bottom = bbox
    return image.crop((max(0, left - 10), max(0, top - 10), min(image.width, right + 10), min(image.height, bottom + 10)))


def save(image, key, lossless):
    image.thumbnail((1600, 1450), Image.Resampling.LANCZOS)
    if min(image.size) < 300:
        raise ValueError(f"Insufficient source resolution for {key}: {image.size}")
    target = Path("stage/knowledge/processors", key)
    target.parent.mkdir(parents=True, exist_ok=True)
    options = {"lossless": True} if lossless else {"quality": 88}
    image.save(target, "WEBP", method=6, **options)
    print(key, image.size, target.stat().st_size, flush=True)


save(ti_diagram(download(TI)), "ti/am67a/official-block-diagram.webp", True)
with Image.open(BytesIO(download(SAMSUNG))) as product:
    save(product.convert("RGB"), "samsung/exynos-auto-v920/official-product-image.webp", False)
