from pathlib import Path
from PIL import Image, ImageDraw, ImageFont

BG = "#eaf0f7"
PAPER = "#f7faff"
INK = "#14243a"
MUTED = "#415772"
BORDER = "#cbd7e6"
BLUE = "#1554af"
PALE = "#e6effd"
GREEN = "#176856"
MINT = "#e0f3ed"
PLUM = "#68468b"
LILAC = "#f0e8f8"
AMBER = "#835015"
SAND = "#fff1dc"

def page(height, kicker, title, subtitle):
    image = Image.new("RGB", (1440, height), BG)
    draw = ImageDraw.Draw(image)
    draw.rounded_rectangle((20, 20, 1420, height - 20), 36, PAPER)
    draw.rounded_rectangle((66, 62, 84, 82), 5, BLUE)
    txt(draw, (103, 57), kicker, 25, BLUE, strong=True)
    txt(draw, (66, 103), title, 55, INK, strong=True)
    txt(draw, (68, 177), subtitle, 28, MUTED)
    return image, draw

def txt(draw, position, text, size, fill=INK, strong=False):
    font = ImageFont.load_default(size=size)
    stroke = 1 if strong else 0
    x, y = position
    width = draw.textlength(text, font=font) + stroke * 2
    assert x + width < 1390, (text, x + width)
    draw.text((x, y), text, font=font, fill=fill, stroke_width=stroke, stroke_fill=fill)

def box(draw, xy, fill, outline=BORDER, radius=16):
    draw.rounded_rectangle(xy, radius, fill, outline, width=2)

def arrow(draw, x, y, length=42):
    draw.line((x, y, x + length, y), fill=BLUE, width=4)
    draw.polygon(((x + length, y), (x + length - 12, y - 7), (x + length - 12, y + 7)), fill=BLUE)

def footer(draw, y, label):
    draw.line((68, y - 16, 1372, y - 16), fill=BORDER, width=2)
    txt(draw, (68, y), label, 23, MUTED)

def save(image, path):
    target = Path("stage/knowledge", path)
    target.parent.mkdir(parents=True, exist_ok=True)
    image.save(target, "WEBP", lossless=True, method=6)
    print(f"{path}: {image.width}x{image.height}, {target.stat().st_size} bytes")

def linux():
    image, draw = page(770, "RK3588 · LINUX GRAPHICS AND ACCELERATION",
                       "From kernel driver to application",
                       "A detected device is the first check. Confirm the path your application uses.")
    cols = (68, 322, 704, 1076)
    widths = (208, 336, 323, 296)
    headers = ("SUBSYSTEM", "KERNEL", "USERSPACE", "VERIFY")
    for x, name in zip(cols, headers):
        txt(draw, (x + 15, 244), name, 25, BLUE, strong=True)
    rows = [
        ("GPU", "Panthor", "Mesa Panfrost / PanVK", "Hardware renderer"),
        ("Video decode", "rkvdec + V4L2", "GStreamer v4l2codecs", "Decoder selected"),
        ("Camera", "Sensor + CSI + VICAP", "V4L2 / libcamera", "Raw vs. ISP output"),
        ("NPU", "Rocket", "Mesa Teflon delegate", "Delegated operators"),
    ]
    shades = ((PALE, BLUE), (MINT, GREEN), (SAND, AMBER), (LILAC, PLUM))
    for i, (row, shade) in enumerate(zip(rows, shades)):
        y = 288 + i * 96
        for j, (x, width, line) in enumerate(zip(cols, widths, row)):
            box(draw, (x, y, x + width, y + 72), shade[0] if j == 0 else "#ffffff")
            txt(draw, (x + 14, y + 21), line, 27, shade[1] if j == 0 else INK, strong=j == 0)
            assert draw.textlength(line, font=ImageFont.load_default(size=27)) + 26 <= width, line
            if j in (1, 2):
                arrow(draw, x + width + 9, y + 36, 28)
    footer(draw, 708, "Camera ISP support depends on the sensor, board, kernel, and software stack.")
    save(image, "guides/linux/rk3588-mainline-linux-support/driver-to-application.webp")

def boot():
    image, draw = page(752, "RADXA ROCK 5B · NVME COLD BOOT",
                       "Follow the boot chain",
                       "Separate firmware, SSD detection, and the final Linux root mount.")
    stages = [
        ("01", "Boot ROM", ["Starts the firmware", "in onboard SPI NOR."], ["Evidence", "Serial output from power-on"]),
        ("02", "Bootloader", ["Initializes PCIe and finds", "the NVMe system image."], ["Evidence", "NVMe detected before Linux"]),
        ("03", "Linux", ["Mounts the root filesystem", "from the SSD."], ["Evidence", "findmnt and lsblk agree"]),
    ]
    shades = ((PALE, BLUE), (MINT, GREEN), (LILAC, PLUM))
    for i, ((number, title, lines, evidence), shade) in enumerate(zip(stages, shades)):
        x = 68 + i * 450
        box(draw, (x, 253, x + 404, 608), "#ffffff", radius=22)
        box(draw, (x + 20, 277, x + 74, 326), shade[0], shade[0], radius=9)
        txt(draw, (x + 29, 285), number, 26, shade[1], strong=True)
        txt(draw, (x + 21, 347), title, 40, INK, strong=True)
        for row, line in enumerate(lines):
            txt(draw, (x + 23, 409 + row * 37), line, 28, MUTED)
        draw.line((x + 22, 500, x + 382, 500), fill=BORDER, width=2)
        txt(draw, (x + 23, 519), evidence[0], 24, shade[1], strong=True)
        txt(draw, (x + 23, 555), evidence[1], 24, INK)
        if i < 2:
            arrow(draw, x + 410, 425, 32)
    footer(draw, 673, "Cold-boot without microSD, then trace the root mount to NVMe.")
    save(image, "guides/storage/rock-5b-nvme-boot/spi-to-nvme-boot-chain.webp")

def pcie():
    image, draw = page(760, "RK3588 VS. RK3576 · BOARD-LEVEL PCIE",
                       "From SoC lanes to board connectors",
                       "Three documented boards show which links a peripheral can actually use.")
    rows = [
        ("ROCK 5B", "RK3588", "PCIe 3.0", [(4, "One M.2 M-key slot")]),
        ("ROCK 5B+", "RK3588", "PCIe 3.0", [(2, "M.2 M-key slot 1"), (2, "M.2 M-key slot 2")]),
        ("ROCK 4D", "RK3576 / RK3576J", "PCIe 2.1", [(1, "Single FPC connection")]),
    ]
    txt(draw, (90, 242), "BOARD AND SOC", 24, BLUE, strong=True)
    txt(draw, (395, 242), "WIRED LANES", 24, BLUE, strong=True)
    txt(draw, (943, 242), "PHYSICAL CONNECTION", 24, BLUE, strong=True)
    for i, (name, soc, gen, links) in enumerate(rows):
        y = 286 + i * 119
        box(draw, (69, y, 1371, y + 105), "#ffffff")
        txt(draw, (89, y + 15), name, 31, INK, strong=True)
        txt(draw, (89, y + 58), soc, 24, MUTED)
        txt(draw, (390, y + 37), gen, 27, INK)
        for j, (lanes, destination) in enumerate(links):
            padding = 14 if len(links) == 1 else 0
            mark_y = y + 15 + j * 46 + padding
            color = BLUE if i != 2 else GREEN
            for lane in range(lanes):
                x = 523 + lane * 51
                draw.rounded_rectangle((x, mark_y, x + 41, mark_y + 27), 5, color)
            txt(draw, (747, mark_y - 1), "x" + str(lanes), 29, color, strong=True)
            arrow(draw, 831, mark_y + 13, 63)
            txt(draw, (936, mark_y - 1), destination, 27, INK)
    footer(draw, 698, "Each colored block represents one lane. Check negotiated speed and width on the board.")
    save(image, "compare/rk3588-vs-rk3576/pcie-board-routing.webp")

if __name__ == "__main__":
    linux()
    boot()
    pcie()
