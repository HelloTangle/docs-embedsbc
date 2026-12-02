"""Prepare missing knowledge figures for the release workflow."""

import json
import sys
from io import BytesIO
from pathlib import Path
from subprocess import check_output
from urllib.parse import urlsplit
from urllib.request import Request, urlopen

import yaml
from PIL import Image, ImageDraw, ImageFont

NPU_FIGURE = "knowledge/guides/edge-ai/npu-inference-flow.webp"
GENIO_FIGURE = "knowledge/processors/mediatek/genio-pro-5100/official-block-diagram.webp"
BSP_FIGURE = "knowledge/guides/linux/what-is-a-board-support-package/bsp-boot-path.webp"
DEVICE_TREE_FIGURE = "knowledge/guides/linux/device-tree-basics/dts-to-live-tree.webp"
IMX_COMPARISON_FIGURE = "knowledge/compare/imx95-vs-imx952/vision-platform-checks.webp"
CSI_FIGURE = "knowledge/guides/linux/mipi-csi-2-basics/camera-to-capture.webp"
IMX94_FIGURE = "knowledge/processors/nxp/imx94/official-block-diagram.webp"
IMX93_FIGURE = "knowledge/processors/nxp/imx93/official-block-diagram.webp"
TSN_FIGURE = "knowledge/guides/linux/tsn-embedded-linux/tsn-gate-timing.webp"
MEDIA_GRAPH_FIGURE = "knowledge/guides/linux/v4l2-media-graph/media-graph-example.webp"
AB_OTA_FIGURE = "knowledge/guides/linux/ab-ota-updates/ab-update-flow.webp"
THERMAL_FIGURE = "knowledge/guides/linux/sbc-thermal-throttling/thermal-traces.webp"
GATEWAY_FIGURE = "knowledge/compare/imx94-vs-imx95/gateway-port-topologies.webp"
HMI_VISION_FIGURE = "knowledge/compare/am625-vs-am67a/hmi-vision-workflows.webp"
GENIO_PROFILE = Path("knowledge/processors/mediatek/genio-pro-5100.md")
FONT_DIR = Path("/usr/share/fonts/truetype/dejavu")


def save(image, path):
    image.thumbnail((1600, 1450), Image.Resampling.LANCZOS)
    path.parent.mkdir(parents=True, exist_ok=True)
    image.save(path, lossless=True, method=6)
    print(path, image.size, path.stat().st_size, flush=True)


def render_npu_figure(destination):
    canvas = Image.new("RGB", (1050, 1030), "#f2f6fb")
    draw = ImageDraw.Draw(canvas)
    def center(x, y, text, size, bold=False, color="#10283d"):
        font = FONT_DIR / ("DejaVuSans-Bold.ttf" if bold else "DejaVuSans.ttf")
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


def render_bsp_figure(destination):
    render_four_stage_figure(
        destination,
        "Embedded Linux boot path",
        "A typical devicetree-based board",
        (
            ("SoC boot ROM", "Loads the first boot stage"),
            ("Firmware and bootloader", "Initialize hardware and load Linux"),
            ("Linux kernel + board DTB", "Discover hardware and start drivers"),
            ("Root filesystem", "Provides init, services, and apps"),
        ),
        "BSP build metadata selects the components",
    )


def render_device_tree_figure(destination):
    render_four_stage_figure(
        destination,
        "From DTS to the live tree",
        "How Linux receives the board description",
        (
            ("Board DTS and SoC includes", "Describe the hardware and its wiring"),
            ("Compiled DTB", "Build the binary for the target board"),
            ("Bootloader handoff", "Select the DTB and apply any fixups"),
            ("Live Linux tree", "Inspect nodes and check driver binding"),
        ),
        "Verify the live tree on the actual board",
    )


def render_imx_comparison_figure(destination):
    render_four_stage_figure(
        destination,
        "i.MX 95 vs. i.MX 952",
        "Four checks for a vision design",
        (
            ("Camera and ISP", "Check lanes, sensor modes, and RGB-IR"),
            ("Ethernet and PCIe", "Check package limits and shared PHYs"),
            ("Part number and BSP", "Confirm features and release support"),
            ("Concurrent workload", "Test capture, inference, and output"),
        ),
        "Qualify the complete pipeline on the carrier",
    )


def render_csi_figure(destination):
    render_four_stage_figure(
        destination,
        "MIPI CSI-2 camera path",
        "From the sensor to captured frames",
        (
            ("Sensor mode", "Set resolution, frame rate, and format"),
            ("CSI-2 link", "Check lane mapping and link frequency"),
            ("Receiver and optional ISP", "Verify stream routing and formats"),
            ("Linux capture", "Measure the sustained frame rate"),
        ),
        "Test the full path with all cameras active",
    )


def render_media_graph(destination):
    render_four_stage_figure(
        destination,
        "Read a V4L2 media graph",
        "Example processed capture path",
        (
            ("Sensor source pad", "Outputs Bayer data"),
            ("CSI receiver", "Sink pad receives the sensor stream"),
            ("ISP", "Processes Bayer to a YUV media format"),
            ("Processed capture", "Find its video node and memory format"),
        ),
        "Trace enabled links from source to sink",
    )


def render_ab_ota(destination):
    render_four_stage_figure(
        destination,
        "A/B update and rollback",
        "Example with slot A currently active",
        (
            ("Install to slot B", "Keep slot A bootable during the write"),
            ("Trial boot slot B", "Apply the boot attempt policy"),
            ("Check product health", "Verify the functions required in service"),
            ("Confirm B or return to A", "Pass retains B; failed trials can fall back"),
        ),
        "Shared application data needs its own plan",
    )


def render_tsn_timing(destination):
    canvas = Image.new("RGB", (880, 570), "#eef3f8")
    draw = ImageDraw.Draw(canvas)
    title = ImageFont.truetype(str(FONT_DIR / "DejaVuSans-Bold.ttf"), 43)
    body = ImageFont.truetype(str(FONT_DIR / "DejaVuSans.ttf"), 28)
    draw.text((55, 42), "TSN egress gate schedule", font=title, fill="#10283d")
    draw.text((55, 110), "Illustrative cycle on one Ethernet port", font=body, fill="#355069")
    draw.text((55, 187), "Cycle 1", font=body, fill="#10283d")
    draw.text((440, 187), "Cycle 2", font=body, fill="#10283d")
    phases = ((165, "#7eb2df"), (160, "#8bc7ba"), (60, "#f7cd79"))
    for cycle_start in (55, 440):
        x = cycle_start
        for width, color in phases:
            draw.rectangle((x, 240, x + width - 2, 315), fill=color)
            x += width
    draw.line((55, 354, 821, 354), fill="#386189", width=4)
    draw.polygon(((820, 345), (835, 354), (820, 363)), fill="#386189")
    draw.text((55, 373), "Time", font=body, fill="#355069")
    for x, (_, color), label in zip((55, 345, 590), phases, ("Scheduled traffic", "Other traffic", "Guard interval")):
        draw.rectangle((x, 465, x + 24, 489), fill=color)
        draw.text((x + 36, 461), label, font=body, fill="#10283d")
    save(canvas, destination)


def render_thermal_traces(destination):
    canvas = Image.new("RGB", (880, 750), "#eef3f8")
    draw = ImageDraw.Draw(canvas)
    title = ImageFont.truetype(str(FONT_DIR / "DejaVuSans-Bold.ttf"), 42)
    body = ImageFont.truetype(str(FONT_DIR / "DejaVuSans.ttf"), 29)
    draw.text((55, 40), "Thermal throttling signals", font=title, fill="#10283d")
    draw.text((55, 105), "Illustrative traces, no measured values", font=body, fill="#355069")
    series = (
        ("Temperature", (84, 70, 50, 25, 16, 14, 14), "#a64b37"),
        ("CPU frequency", (16, 16, 16, 16, 62, 68, 68), "#236e9b"),
        ("Throughput", (18, 19, 17, 18, 56, 63, 64), "#287464"),
    )
    x_values = (85, 200, 320, 440, 560, 680, 795)
    for index, (label, values, color) in enumerate(series):
        y = 172 + index * 159
        draw.rounded_rectangle((55, y, 825, y + 145), radius=15, fill="white")
        draw.text((80, y + 8), label, font=body, fill="#10283d")
        draw.line((560, y + 48, 560, y + 130), fill="#a2b6cb", width=2)
        draw.line([(x, y + 43 + offset) for x, offset in zip(x_values, values)], fill=color, width=6, joint="curve")
    draw.text((65, 662), "Cold start", font=body, fill="#355069")
    draw.text((645, 662), "Elapsed time", font=body, fill="#355069")
    save(canvas, destination)


def render_comparison_paths(destination, title_text, paths):
    canvas = Image.new("RGB", (880, 560), "#eef3f8")
    draw = ImageDraw.Draw(canvas)
    title = ImageFont.truetype(str(FONT_DIR / "DejaVuSans-Bold.ttf"), 42)
    body = ImageFont.truetype(str(FONT_DIR / "DejaVuSans.ttf"), 29)
    label = ImageFont.truetype(str(FONT_DIR / "DejaVuSans-Bold.ttf"), 29)
    draw.text((55, 42), title_text, font=title, fill="#10283d")
    for index, (heading, nodes, note) in enumerate(paths):
        y = 124 + index * 190
        draw.rounded_rectangle((55, y, 825, y + 165), radius=18, fill="white", outline="#a2b6cb", width=2)
        draw.text((80, y + 15), heading, font=label, fill="#10283d")
        for step, node in enumerate(nodes):
            x = 80 + step * 245
            draw.rounded_rectangle((x, y + 58, x + 220, y + 109), radius=10, fill="#dceaf8")
            draw.text((x + 110, y + 83), node, font=body, fill="#183953", anchor="mm")
            if step < len(nodes) - 1:
                draw.line((x + 222, y + 83, x + 240, y + 83), width=3, fill="#386189")
                draw.polygon(((x + 235, y + 77), (x + 243, y + 83), (x + 235, y + 89)), fill="#386189")
        draw.text((80, y + 123), note, font=body, fill="#355069")
    save(canvas, destination)


def render_gateway_topologies(destination):
    render_comparison_paths(destination, "Two gateway port topologies", (
        ("i.MX 94 — switched gateway", ("Field link", "On-chip switch", "Field link"),
         "Check switch, endpoint, and EtherCAT port sharing."),
        ("i.MX 95 — high-speed host path", ("External switch", "Host Ethernet", "Linux services"),
         "Check package, host-link rate, and switch support."),
    ))


def render_hmi_vision(destination):
    render_comparison_paths(destination, "HMI and edge vision paths", (
        ("AM625 — dual-display HMI candidate", ("UI workload", "Render pipeline", "Two displays"),
         "Check route compatibility and frame pacing."),
        ("AM67A — vision inspection candidate", ("Camera ingest", "ISP + inference", "Decision"),
         "Check sustained capture and end-to-end latency."),
    ))


def render_four_stage_figure(destination, title_text, subtitle, stages, footer):
    canvas = Image.new("RGB", (880, 910), "#eef3f8")
    draw = ImageDraw.Draw(canvas)
    title = ImageFont.truetype(str(FONT_DIR / "DejaVuSans-Bold.ttf"), 47)
    heading = ImageFont.truetype(str(FONT_DIR / "DejaVuSans-Bold.ttf"), 39)
    body = ImageFont.truetype(str(FONT_DIR / "DejaVuSans.ttf"), 30)

    draw.text((60, 42), title_text, font=title, fill="#10283d")
    draw.text((60, 106), subtitle, font=body, fill="#355069")

    for index, (label, detail) in enumerate(stages):
        fill = "#dceaf8" if index in (1, 2) else "#ffffff"
        y = 172 + index * 159
        if index:
            draw.line((440, y - 37, 440, y - 9), fill="#386189", width=5)
            draw.polygon(((429, y - 15), (451, y - 15), (440, y - 2)), fill="#386189")
        draw.rounded_rectangle((60, y, 820, y + 122), radius=20, fill=fill, outline="#a2b6cb", width=2)
        draw.text((88, y + 14), label, font=heading, fill="#10283d")
        draw.text((88, y + 67), detail, font=body, fill="#355069")

    draw.rounded_rectangle((60, 801, 820, 867), radius=15, fill="#183953")
    draw.text((440, 834), footer, font=body, fill="#ffffff", anchor="mm")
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


def prepare_imx94_figure(destination):
    prepare_nxp_svg(destination, "i.MX-94-BD.svg")


def prepare_imx93_figure(destination):
    prepare_nxp_svg(destination, "IMX93-BD.svg")


def prepare_nxp_svg(destination, filename):
    import pymupdf

    url = f"https://www.nxp.com/assets/images/en/block-diagrams/{filename}"
    with urlopen(url, timeout=40) as response:
        if response.headers.get_content_type() != "image/svg+xml":
            raise ValueError("NXP did not return the expected SVG block diagram")
        source = response.read()
    with pymupdf.open(stream=source, filetype="svg") as document:
        page = document[0]
        scale = 1600 / page.rect.width
        raster = page.get_pixmap(matrix=pymupdf.Matrix(scale, scale), colorspace=pymupdf.csRGB)
        save(Image.frombytes("RGB", (raster.width, raster.height), raster.samples), destination)


def r2_has_webp(endpoint, key):
    object_key = f"docs/{key}"
    command = [
        "aws", "s3api", "--endpoint-url", endpoint, "--no-cli-pager", "--output", "json",
    ]
    bucket = ["--bucket", "embedsbc-images"]
    listing = json.loads(check_output(
        [*command, "list-objects-v2", *bucket, "--prefix", object_key],
        text=True,
    ))
    if not any(item["Key"] == object_key for item in listing.get("Contents", [])):
        return False

    metadata = json.loads(check_output(
        [*command, "head-object", *bucket, "--key", object_key],
        text=True,
    ))
    return metadata["ContentType"] == "image/webp" and metadata["ContentLength"] > 12


def main(staging_directory, endpoint):
    figures = (
        (NPU_FIGURE, render_npu_figure),
        (GENIO_FIGURE, prepare_genio_figure),
        (BSP_FIGURE, render_bsp_figure),
        (DEVICE_TREE_FIGURE, render_device_tree_figure),
        (IMX_COMPARISON_FIGURE, render_imx_comparison_figure),
        (CSI_FIGURE, render_csi_figure),
        (IMX94_FIGURE, prepare_imx94_figure),
        (IMX93_FIGURE, prepare_imx93_figure),
        (TSN_FIGURE, render_tsn_timing),
        (MEDIA_GRAPH_FIGURE, render_media_graph),
        (AB_OTA_FIGURE, render_ab_ota),
        (THERMAL_FIGURE, render_thermal_traces),
        (GATEWAY_FIGURE, render_gateway_topologies),
        (HMI_VISION_FIGURE, render_hmi_vision),
    )
    for key, prepare in figures:
        if r2_has_webp(endpoint, key):
            print(f"Already available on R2: {key}", flush=True)
        else:
            prepare(staging_directory / key)


if __name__ == "__main__":
    main(Path(sys.argv[1]), sys.argv[2])
