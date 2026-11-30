"""Prepare missing knowledge figures for the release workflow."""

import sys
from io import BytesIO
from pathlib import Path
from urllib.error import HTTPError
from urllib.parse import urlsplit
from urllib.request import Request, urlopen

import yaml
from PIL import Image, ImageDraw, ImageFont

from process_md_images import SERVER_BASE_URL


NPU_FIGURE = "knowledge/guides/edge-ai/npu-inference-flow.webp"
GENIO_FIGURE = "knowledge/processors/mediatek/genio-pro-5100/official-block-diagram.webp"
GENIO_PROFILE = Path("knowledge/processors/mediatek/genio-pro-5100.md")


def save(image, path):
    image.thumbnail((1600, 1450), Image.Resampling.LANCZOS)
    path.parent.mkdir(parents=True, exist_ok=True)
    image.save(path, lossless=True, method=6)
    print(path, image.size, path.stat().st_size, flush=True)


def render_npu_figure(destination):
    canvas = Image.new("RGB", (1050, 1030), "#f2f6fb")
    draw = ImageDraw.Draw(canvas)
    font_dir = Path("/usr/share/fonts/truetype/dejavu")

    def center(x, y, text, size, bold=False, color="#10283d"):
        font = font_dir / ("DejaVuSans-Bold.ttf" if bold else "DejaVuSans.ttf")
        draw.text((x, y), text, font=ImageFont.truetype(str(font), size), fill=color, anchor="mm")

    def box(coords, title, subtitle, fill="#ffffff"):
        draw.rounded_rectangle(coords, radius=24, fill=fill, outline="#a6b8cb", width=3)
        x, y = (coords[0] + coords[2]) // 2, coords[1]
        center(x, y + 48, title, 33, True)
        center(x, y + 92, subtitle, 23, color="#355069")

    def line(points, arrow=True):
        draw.line(points, fill="#3d638a", width=6, joint="curve")
        if arrow:
            x, y = points[-1]
            draw.polygon([(x-12, y-15), (x+12, y-15), (x, y+2)], fill="#3d638a")

    center(525, 51, "How an embedded NPU runs a model", 40, True)
    box((163, 106, 887, 239), "Prepare the model", "Export operators, input shape and precision")
    line([(525, 239), (525, 292)])
    box((163, 295, 887, 428), "Assign operators", "Check backend support and partition the graph")
    line([(525, 428), (525, 473), (260, 473), (260, 544)])
    line([(525, 473), (790, 473), (790, 544)])
    box((35, 547, 485, 680), "NPU provider", "Supported subgraphs", "#dfeefc")
    box((565, 547, 1015, 680), "Fallback provider", "Other operators, if configured", "#fff8e7")
    line([(260, 680), (260, 748), (525, 748), (525, 809)])
    line([(790, 680), (790, 748), (525, 748)], arrow=False)
    box((163, 812, 887, 945), "Produce the result", "Include copies and postprocessing in timing")
    center(525, 987, "Execution order depends on the model graph and runtime.", 24, color="#355069")
    save(canvas, destination)


def prepare_genio_figure(destination):
    _, front_matter, _ = GENIO_PROFILE.read_text(encoding="utf-8").split("---", 2)
    source = yaml.safe_load(front_matter)["soc_diagram_source"]
    url = urlsplit(source)
    if url.scheme != "https" or url.netloc != "genio.mediatek.com":
        raise ValueError("The Genio block diagram source must be an HTTPS MediaTek URL")
    with urlopen(Request(source, headers={"User-Agent": "Mozilla/5.0"}), timeout=40) as response:
        data = response.read()
    with Image.open(BytesIO(data)) as original:
        if original.format != "PNG" or original.width < 1000:
            raise ValueError("MediaTek did not return the expected high-resolution PNG")
        rgba = original.convert("RGBA")
        background = Image.new("RGB", rgba.size, "white")
        background.paste(rgba, mask=rgba.getchannel("A"))
        save(background, destination)


def cdn_has_webp(key):
    url = f"{SERVER_BASE_URL}/{key}"
    try:
        with urlopen(url, timeout=30) as response:
            header = response.read(12)
            return (
                response.headers.get_content_type() == "image/webp"
                and header[:4] == b"RIFF"
                and header[8:] == b"WEBP"
            )
    except HTTPError as error:
        if error.code != 404:
            raise
        return False


def main(staging_directory):
    for key, prepare in ((NPU_FIGURE, render_npu_figure), (GENIO_FIGURE, prepare_genio_figure)):
        if cdn_has_webp(key):
            print(f"Already available on R2: {key}", flush=True)
        else:
            prepare(staging_directory / key)


if __name__ == "__main__":
    main(Path(sys.argv[1]))
