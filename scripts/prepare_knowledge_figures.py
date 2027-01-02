"""Prepare missing knowledge figures for the release workflow."""

import hashlib
import json
import sys
from functools import partial
from io import BytesIO
from pathlib import Path
from subprocess import check_output
from urllib.parse import urlsplit
from urllib.request import Request, urlopen

import yaml
from PIL import Image, ImageDraw, ImageFont

PRODUCTION_FIGURES = (
    ("processors/rockchip/rk3572/rk3572-video-routing",
     "Map the RK3572 video path", "Trace each stage on the chosen image",
     (("Camera routes", "Confirm CSI lane and sensor mapping"),
      ("Image processing", "Measure simultaneous ISP output"),
      ("Codec execution", "Verify the exact profile and decoder"),
      ("Production load", "Count usable recording and display frames")),
     "Qualify capture, decode and encode separately"),
    ("processors/amd/ryzen-ai-embedded-x100/x100-embedded-deployment",
     "Qualify an X100 deployment", "Keep chip, module and carrier distinct",
     (("Processor SKU", "Record cores, power and thermal grade"),
      ("Module and carrier", "Map memory and routed connectors"),
      ("Software image", "Pin drivers and inference runtime"),
      ("Production workload", "Measure accuracy, latency and system power")),
     "Use the exact orderable configuration"),
    ("processors/amlogic/a123x-c305x2/a123x-c305x2-camera-selection",
     "Qualify a camera workload", "Use the required modes on either SoC",
     (("Sensor input", "Confirm links, sensor modes and HDR"),
      ("ISP output", "Check delivered images and timing"),
      ("NPU assignment", "Measure work on the selected engine"),
      ("Recording and wake", "Verify output, pre-roll and power")),
     "Record concurrent modes and their limits"),
    ("processors/amlogic/a311y3/a311y3-platform-qualification",
     "Qualify the A311Y3 platform", "Test capture and inference together",
     (("Camera inputs", "Map the sensor and CSI lane routes"),
      ("Media and display", "Verify ISP, codec and display modes"),
      ("Model placement", "Pin the artifact, compiler and runtime"),
      ("Sustained workload", "Count retained frames and usable results")),
     "Validate all required outputs on the same image"),
    ("guides/linux/verify-hardware-video-decoding/hardware-video-decode-path",
     "Verify hardware decoding", "Follow the actual stream on the target image",
     (("Parse the stream", "Record codec, profile and bit depth"),
      ("Select a decoder", "Match the driver and userspace API"),
      ("Verify device work", "Trace the decoder the application uses"),
      ("Check frame delivery", "Count output and drops under load")),
     "Check encoding as a separate path"),
    ("guides/linux/validate-recording-integrity-after-power-loss/recording-persistence-boundaries",
     "Verify retained footage", "Follow a segment across power loss",
     (("Encode frames", "Keep stream and frame identity"),
      ("Finalize the segment", "Record the completed muxer boundary"),
      ("Sync file and directory", "Track the recorder's commit result"),
      ("Decode after reboot", "Measure lost footage and restart time")),
     "Check the last committed and interrupted segments"),
    ("guides/linux/verify-multi-camera-recording-after-reconnect/recording-reconnect-evidence",
     "Verify saved video", "Follow the same stream across recovery",
     (("Log stream identity", "Record source, sequence and epoch"),
      ("Close the segment", "Capture recorder and muxer status"),
      ("Decode saved frames", "Check segment boundaries and order"),
      ("Reconcile the timeline", "Count missing and duplicate frames")),
     "Check every unaffected camera too"),
    ("guides/linux/test-ptp-clock-loss-and-recovery/ptp-loss-recovery-timeline",
     "Qualify the clock again", "Measure trust across source loss",
     (("Baseline", "Record parent and reference error"),
      ("Timing source lost", "Mark output using the degraded policy"),
      ("Clock relocks", "Measure error on the application clock"),
      ("Restore trust", "Check the error window before resuming")),
     "Record elapsed time on a monotonic clock"),
    ("guides/linux/build-embedded-linux-peripheral-support-matrix/peripheral-support-evidence",
     "Qualify one peripheral", "Apply each gate to the exact image",
     (("Detected", "Confirm route, device and driver"),
      ("Function passed", "Exercise the required operating mode"),
      ("Concurrent passed", "Add shared loads and measure outputs"),
      ("Upgrade retested", "Pin the new build and repeat the gates")),
     "Keep the evidence for each gate"),
    ("guides/linux/troubleshoot-ethernet-link-flaps/ethernet-link-evidence",
     "Find the first link fault", "Compare counters and events on both ends",
      (("Watch carrier", "Record down and up events"),
       ("Check the peer", "Align switch and device logs"),
       ("Compare counters", "Check errors and speed changes"),
       ("Repeat under load", "Keep the same cable and settings")),
     "Compare deltas over a shared time window"),
    ("guides/linux/measure-packet-loss-and-latency/packet-measurement-boundaries",
     "Define the packet measurement", "Keep the path, clock and deadline visible",
      (("Offered traffic", "Record size, rate and traffic class"),
       ("Send point", "Log the sequence and timestamp"),
       ("Receive point", "Match each packet at the peer"),
       ("Compute results", "Report loss, RTT or one-way delay")),
     "Budget clock error for one-way delay"),
    ("guides/linux/network-outage-recovery-test/network-recovery-timeline",
     "Measure outage recovery", "Record each milestone in the same run",
      (("Outage starts", "Keep producing numbered records"),
       ("Path is restored", "Record the carrier or route event"),
       ("Delivery resumes", "Verify the first durable receipt"),
       ("Backlog drains", "Reconcile IDs and verify live delivery")),
     "Time reconnection and delivery separately"),
    ("guides/linux/diagnose-camera-dropped-frames/camera-loss-boundaries",
     "Locate the first missing frame", "Compare frame evidence at each boundary",
      (("Sensor and receiver", "Check link errors and mode"),
       ("Capture node", "Log sequence, flags and time"),
       ("Processing", "Track input IDs and completions"),
       ("Application output", "Count delivered and discarded frames")),
     "Account for resets and sequence wraparound"),
    ("guides/linux/size-embedded-vision-buffers/vision-queue-budget",
     "Set a bounded queue budget", "Count both frame age and reserved memory",
      (("Capture pool", "Record stride and plane sizes"),
       ("Shared in-flight frame", "Track owner and release time"),
       ("Consumer queue", "Set a frame or age limit"),
       ("Overload policy", "Count drops and verify recovery")),
     "Count each unique surface once"),
    ("guides/linux/embedded-vision-acceptance-checklist/vision-acceptance-flow",
     "Qualify the complete vision path", "Save evidence from each test gate",
      (("Pin the configuration", "Record mode, routing and software"),
       ("Test capture alone", "Check rates and frame continuity"),
       ("Run all outputs", "Measure drops, latency and load"),
       ("Fault and recover", "Verify output and buffer release")),
     "Record pass limits and run duration with each result"),
    ("guides/linux/embedded-linux-read-only-root-filesystem/readonly-root-layout",
     "Plan a read-only root", "Assign every write a lifetime",
     (("System image", "Keep release binaries on the read-only root"),
      ("Volatile runtime data", "Recreate temporary files after boot"),
      ("Persistent state", "Mount application data explicitly"),
      ("Recovery test", "Check writable paths after slot rollback")),
     "Verify the effective mounts under failure"),
    ("guides/linux/validate-embedded-linux-kernel-bsp-upgrade/bsp-upgrade-regression",
     "Qualify a BSP upgrade", "Compare two images on the same board",
     (("Pin both releases", "Record kernel, firmware, DTB and image"),
      ("Run the same gates", "Check boot, peripherals and the workload"),
      ("Isolate the first difference", "Save the logs and binding evidence"),
      ("Verify recovery", "Restore service and check shared data")),
     "Keep baseline and candidate results together"),
    ("guides/linux/staged-ota-rollouts-embedded-linux/staged-rollout-gates",
     "Stage a device rollout", "Decide when to expand or pause",
     (("Select a pilot", "Cover hardware and starting versions"),
      ("Observe the trial", "Count confirmed and unreported devices"),
      ("Expand or pause", "Apply the limits defined before rollout"),
      ("Verify recovery", "Track release, slot and readiness")),
     "A pause does not undo an in-progress update"),
    ("guides/linux/embedded-linux-offline-telemetry-queue/offline-queue-recovery",
     "Recover an offline queue", "Track the event through reconnect",
     (("Commit the event locally", "Assign an ID that survives a restart"),
      ("Hold it during the outage", "Track storage use and overflow"),
      ("Replay after reconnect", "Retry with the same event ID"),
      ("Confirm and retire", "Use the required receiver acknowledgement")),
     "Measure net drain while new events arrive"),
    ("guides/linux/embedded-linux-offline-timekeeping/offline-clock-domains",
     "Keep time during an outage", "Record timing and clock quality together",
     (("Identify this boot", "Retain the boot ID and event sequence"),
      ("Capture elapsed time", "Use the appropriate monotonic clock"),
      ("Record wall-clock quality", "Identify the clock source and its state"),
      ("Mark synchronization", "Retain the original time and any correction")),
     "Use event IDs to order retries"),
    ("guides/linux/measure-embedded-linux-scheduling-latency/scheduling-latency-boundaries",
     "Measure scheduling latency", "Keep each timestamp boundary distinct",
     (("Expected expiry", "Start from the scheduled timer time"),
      ("Interrupt observed", "Capture delay in interrupt context"),
      ("Thread observed", "Match the same timer activation"),
      ("Application completes", "Measure the real task separately")),
     "Repeat under the expected concurrent load"),
    ("guides/linux/measure-embedded-linux-boot-time/boot-time-boundaries",
     "Measure time to readiness", "Use an external timeline",
     (("Power-on", "Mark the start edge"),
      ("Kernel starts", "Capture a recognizable serial marker"),
      ("Userspace begins", "Identify the init boundary"),
      ("First valid response", "Confirm the product works externally")),
     "Repeat cold, warm and recovery boots separately"),
    ("guides/linux/persistent-logs-embedded-linux/log-retention-path",
     "Retain evidence across boots", "Track one diagnostic event",
     (("Tag the event", "Record its boot ID and event ID"),
      ("Keep bounded local logs", "Set retention and write budgets"),
      ("Record critical events", "Use an independent recorder if needed"),
      ("Compare after reboot", "Measure the last event that survives")),
     "Test clean and abrupt resets separately"),
    ("guides/linux/diagnose-embedded-linux-oom/oom-diagnostic-path",
     "Diagnose memory failures", "Collect evidence before changing limits",
     (("Identify the process", "Match the exit to a time window"),
      ("Find the memory group", "Collect limits and counter deltas"),
      ("Check host pressure", "Read the kernel record for that window"),
      ("Confirm the cause", "Repeat the workload after one change")),
     "Keep scope, victim and event evidence together"),
    ("guides/linux/measure-embedded-device-power/power-measurement-boundaries",
     "Measure device input power", "Align electrical and workload events",
     (("Set the boundary", "State which loads the meter includes"),
      ("Sample voltage and current", "Use pairs from the same time"),
      ("Mark the workload window", "Count valid completed tasks"),
      ("Report power and energy", "Include the sample rate and run state")),
     "Keep startup, idle and sustained runs distinct"),
    ("compare/emmc-vs-nvme-embedded-linux/storage-qualification-path",
     "Qualify embedded storage", "Apply the same gates to each medium",
     (("Boot path", "Prove cold boot and the correct root device"),
      ("Sustained writes", "Measure latency at the intended fill level"),
      ("Durability", "Verify externally recorded acknowledgements"),
      ("Field recovery", "Time the actual replacement procedure")),
     "Use the shipping image and workload"),
    ("compare/mqtt-vs-http-device-telemetry/telemetry-ack-boundaries",
     "Confirm telemetry delivery", "Test an interruption and reconnect",
     (("Queue locally", "Assign an event ID"),
      ("Send and retry", "Retain the event during ambiguous delivery"),
      ("Check acceptance", "Use the acknowledgement the design requires"),
      ("Remove the local copy", "Confirm the receiver handled duplicates")),
     "A transport reply has a defined scope"),
    ("guides/linux/embedded-linux-production-acceptance/production-acceptance-flow",
     "Qualify a production release", "Record evidence for each mandatory gate",
     (("Pin the release", "Record hardware, image and configuration"),
      ("Set the limits", "Choose thresholds before testing"),
      ("Run acceptance tests", "Record evidence and measurement conditions"),
      ("Decide and record", "Resolve open mandatory tests")),
     "Repeat affected tests after a release change"),
)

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
SUSTAINED_VISION_FIGURE = "knowledge/guides/linux/validate-sustained-embedded-vision-performance/vision-sustained-performance-trends.webp"
GATEWAY_FIGURE = "knowledge/compare/imx94-vs-imx95/gateway-forwarding-paths.webp"
VISION_SOC_PATHS_FIGURE = "knowledge/compare/camera-soc-vs-general-purpose-soc/vision-soc-paths.webp"
CAMERA_INTERFACE_FIGURE = "knowledge/compare/mipi-csi-2-vs-usb-vs-gige-cameras/camera-interface-topologies.webp"
GATEWAY_SWITCH_PATHS_FIGURE = "knowledge/compare/integrated-vs-external-ethernet-switch/gateway-switch-topologies.webp"
CAMERA_RESTART_FIGURE = "knowledge/compare/camera-reconnect-stream-vs-pipeline/camera-restart-boundaries.webp"
GATEWAY_VLAN_FIGURE = "knowledge/guides/linux/validate-vlan-segmentation-embedded-linux-gateway/gateway-vlan-validation.webp"
LINUX_STACK_FIGURE = "knowledge/compare/mainline-linux-vs-vendor-bsp/linux-stack-qualification.webp"
HMI_VISION_FIGURE = "knowledge/compare/am625-vs-am67a/hmi-vision-workflows.webp"
PTP_FIGURE = "knowledge/guides/linux/linux-ptp-hardware-timestamping/ptp-clock-domains.webp"
VIRTUAL_CHANNEL_FIGURE = "knowledge/guides/linux/csi2-virtual-channels/virtual-channel-routing.webp"
NPU_BENCHMARK_FIGURE = "knowledge/guides/edge-ai/benchmark-an-npu/npu-benchmark-boundaries.webp"
INFERENCE_ENERGY_FIGURE = "knowledge/guides/edge-ai/measure-energy-per-inference/inference-energy-window.webp"
INFERENCE_BACKENDS_FIGURE = "knowledge/compare/cpu-vs-gpu-vs-npu-embedded-inference/inference-backend-paths.webp"
CPU_FALLBACK_FIGURE = "knowledge/guides/edge-ai/diagnose-cpu-fallback-edge-inference/cpu-fallback-graph.webp"
TOPS_FIGURE = "knowledge/guides/edge-ai/understanding-tops/tops-comparison-checks.webp"
EMMC_FIGURE = "knowledge/guides/storage/emmc-health-on-linux/emmc-health-check.webp"
GENIO_COMPARISON_FIGURE = "knowledge/compare/genio-520-vs-720/genio-camera-paths.webp"
IMX93_COMPARISON_FIGURE = "knowledge/compare/imx93-vs-imx95/imx-edge-device-paths.webp"
IMX8MP_FIGURE = "knowledge/processors/nxp/imx8m-plus/official-block-diagram.webp"
DMABUF_FIGURE = "knowledge/guides/linux/v4l2-dmabuf-zero-copy/camera-buffer-handoff.webp"
CAMERA_TIMESTAMP_FIGURE = "knowledge/guides/linux/camera-timestamp-skew/camera-timing-boundaries.webp"
CAMERA_TRIGGER_FIGURE = "knowledge/guides/linux/hardware-trigger-vs-timestamp-matching/trigger-and-match-timing.webp"
CONCURRENT_VISION_FIGURE = "knowledge/guides/linux/validate-concurrent-camera-capture-encoding-inference/concurrent-vision-measurement.webp"
QUANTIZATION_FIGURE = "knowledge/guides/edge-ai/int8-quantization-for-npus/int8-validation-flow.webp"
POWER_LOSS_FIGURE = "knowledge/guides/storage/emmc-power-loss-recovery/emmc-durability-path.webp"
AM62A7_FIGURE = "knowledge/processors/ti/am62a7/official-block-diagram.webp"
TI_VISION_COMPARISON_FIGURE = "knowledge/compare/am62a7-vs-am67a/ti-camera-selection.webp"
IMX8MP_COMPARISON_FIGURE = "knowledge/compare/imx8m-plus-vs-imx93/imx-vision-control-paths.webp"
BOOT_CHAIN_FIGURE = "knowledge/guides/linux/embedded-linux-boot-chain/boot-handoffs.webp"
BOOT_TRUST_FIGURE = "knowledge/guides/linux/secure-boot-vs-verified-boot/boot-trust-chain.webp"
WATCHDOG_FIGURE = "knowledge/guides/linux/linux-hardware-watchdog/watchdog-timing.webp"
CAN_FD_FIGURE = "knowledge/guides/linux/can-fd-socketcan/can-fd-bench-bus.webp"
SOC_IO_FIGURE = "knowledge/guides/linux/embedded-soc-io-planning/gateway-io-budget.webp"
GATEWAY_MIGRATION_FIGURE = "knowledge/compare/industrial-gateway-platform-migration/gateway-migration-paths.webp"
HMI_SELECTION_FIGURE = "knowledge/compare/industrial-hmi-platform-selection/hmi-control-paths.webp"
MEDIATEK_PROFILES = Path("knowledge/processors/mediatek")
FONT_DIR = Path("/usr/share/fonts/truetype/dejavu")


def save(image, path, *, lossless=True, quality=80):
    image.thumbnail((1600, 1450), Image.Resampling.LANCZOS)
    path.parent.mkdir(parents=True, exist_ok=True)
    image.save(path, lossless=lossless, method=6, quality=quality)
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


def render_sustained_vision_trends(destination):
    canvas = Image.new("RGB", (880, 865), "#eef3f8")
    draw = ImageDraw.Draw(canvas)
    title = ImageFont.truetype(str(FONT_DIR / "DejaVuSans-Bold.ttf"), 43)
    label = ImageFont.truetype(str(FONT_DIR / "DejaVuSans-Bold.ttf"), 30)
    body = ImageFont.truetype(str(FONT_DIR / "DejaVuSans.ttf"), 26)
    draw.text((55, 39), "Sustained vision performance", font=title, fill="#10283d")
    draw.text((55, 100), "Illustrative traces on a shared time axis", font=body, fill="#355069")
    panel_data = (
        ("Temperature (°C)", (42, 59, 71, 77, 78), 40, 80, None),
        ("Reported clock (MHz)", (1200, 1200, 1100, 900, 900), 800, 1300, None),
        ("Retained frames/s", (30, 30, 29.8, 29.1, 28.5), 28, 31, 29.5),
        ("Inference p95 (ms)", (25, 29, 34, 43, 49), 20, 55, 40),
    )
    x_values = (148, 307, 466, 625, 784)
    for index, (name, values, lower, upper, limit) in enumerate(panel_data):
        y = 151 + 164 * index
        draw.rounded_rectangle((55, y, 825, y + 149), radius=16, fill="#ffffff")
        draw.text((80, y + 10), name, font=label, fill="#10283d")
        for x in x_values:
            draw.line((x, y + 54, x, y + 129), fill="#dceaf8", width=2)
        draw.text((135, y + 54), str(upper), font=body, fill="#355069", anchor="rm")
        draw.text((135, y + 128), str(lower), font=body, fill="#355069", anchor="rm")
        points = [(x, y + 129 - round(75 * (value - lower) / (upper - lower)))
                  for x, value in zip(x_values, values)]
        if limit is not None:
            limit_y = y + 129 - round(75 * (limit - lower) / (upper - lower))
            for x in range(x_values[0], x_values[-1], 20):
                draw.line((x, limit_y, x + 10, limit_y), fill="#a64935", width=2)
            draw.text((796, y + 12), f"Limit {limit}", font=body, fill="#a64935", anchor="rt")
        draw.line(points, fill="#236e9b", width=5, joint="curve")
        for x, point_y in points:
            draw.ellipse((x - 5, point_y - 5, x + 5, point_y + 5), fill="#236e9b")
    for minute, x in zip((0, 10, 20, 30, 40), x_values):
        draw.text((x, 819), str(minute), font=body, fill="#355069", anchor="mm")
    draw.text((466, 847), "Elapsed time (min)", font=body, fill="#355069", anchor="mm")
    save(canvas, destination)


def render_inference_backend_paths(destination):
    render_comparison_paths(destination, "Three inference paths", (
        ("CPU", ("Inputs ready", "CPU kernels", "Usable result"),
         "Measure under the intended host workload."),
        ("GPU", ("Input buffers", "GPU dispatch", "Wait for output"),
         "Include dispatch, synchronization and any copies."),
        ("NPU", ("Input tensors", "NPU subgraph", "Usable result"),
         "Check graph coverage and host transitions."),
    ))


def render_cpu_fallback_paths(destination):
    render_comparison_paths(destination, "Find CPU fallback in the graph", (
        ("Accelerated run with fallback", ("Accelerator", "CPU partition", "Accelerator"),
         "Trace both transitions and any conversions."),
        ("CPU-only reference", ("Input tensors", "CPU graph", "Model output"),
         "Compare output quality and completed latency."),
    ))


def render_inference_energy_window(destination):
    canvas = Image.new("RGB", (880, 590), "#eef3f8")
    draw = ImageDraw.Draw(canvas)
    title = ImageFont.truetype(str(FONT_DIR / "DejaVuSans-Bold.ttf"), 43)
    label = ImageFont.truetype(str(FONT_DIR / "DejaVuSans-Bold.ttf"), 29)
    body = ImageFont.truetype(str(FONT_DIR / "DejaVuSans.ttf"), 27)
    draw.text((55, 38), "Measure energy per result", font=title, fill="#10283d")
    draw.text((55, 98), "Align the meter and request logs", font=body, fill="#355069")
    draw.rounded_rectangle((55, 153, 825, 413), radius=18, fill="#ffffff")
    draw.rectangle((361, 209, 790, 352), fill="#dceaf8")
    draw.text((76, 171), "Power", font=label, fill="#10283d")
    draw.text((580, 184), "Integrate this window", font=body, fill="#355069", anchor="mm")
    draw.line((90, 352, 790, 352), fill="#a2b6cb", width=3)
    draw.line((90, 311, 190, 311, 228, 267, 279, 251, 321, 278, 361, 239,
               422, 258, 479, 228, 552, 250, 613, 229, 670, 248, 731, 267, 790, 311),
              fill="#236e9b", width=5, joint="curve")
    draw.line((707, 209, 707, 352), fill="#6c8aa4", width=2)
    for x, name in ((134, "Idle"), (275, "Warm-up"), (526, "Admit requests"), (750, "Drain")):
        draw.text((x, 381), name, font=body, fill="#355069", anchor="mm")
    draw.rounded_rectangle((55, 433, 825, 508), radius=16, fill="#183953")
    draw.text((440, 471), "Measured joules ÷ accepted results", font=label, fill="white", anchor="mm")
    draw.text((440, 548), "Report late, dropped and timed-out requests", font=body, fill="#355069", anchor="mm")
    save(canvas, destination)


def render_comparison_paths(destination, title_text, paths):
    canvas = Image.new("RGB", (880, 180 + 190 * len(paths)), "#eef3f8")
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
        ("Integrated forwarding", ("External PHYs", "On-chip switch", "Host path"),
         "Verify egress scheduling in the switch."),
        ("External fabric with host uplink", ("Switch + PHYs", "Host Ethernet", "Linux services"),
         "Check the external switch and its TSN support."),
    ))


def render_vision_soc_paths(destination):
    render_comparison_paths(destination, "Two vision processing paths", (
        ("Camera-focused SoC", ("Raw sensor", "Dedicated ISP", "App outputs"),
         "Test tuning, recording and inference together."),
        ("General-purpose host", ("Video frames", "Host ingest", "App outputs"),
         "Check conversion, load and result latency."),
    ))


def render_camera_interface_paths(destination):
    render_comparison_paths(destination, "Three camera interfaces", (
        ("Direct MIPI CSI-2", ("Raw sensor", "CSI receiver", "Capture path"),
         "Check lane routing and the sensor driver."),
        ("USB camera", ("USB camera", "USB host", "Capture app"),
         "Check protocol, bus capacity and power."),
        ("GigE cameras", ("GigE cameras", "Switch", "Host NIC"),
         "Check the uplink with all streams active."),
    ))


def render_camera_restart(destination):
    render_comparison_paths(destination, "Camera restart boundaries", (
        ("Restart one stream", ("Stop input", "Reopen route", "Verify output"),
         "Check continuity on the other inputs."),
        ("Rebuild the pipeline", ("Stop all", "Reset state", "Verify outputs"),
         "Measure the outage across every stream."),
    ))


def render_gateway_vlan(destination):
    render_comparison_paths(destination, "Three gateway VLAN paths", (
        ("Management", ("Untagged port", "VLAN 10", "Tagged uplink"),
         "Check the management service path."),
        ("Control", ("Untagged port", "VLAN 20", "Tagged uplink"),
         "Verify both reachability and isolation."),
        ("Collection", ("Untagged port", "VLAN 30", "Tagged uplink"),
         "Check forwarding on the actual peer."),
    ))


def render_linux_stack(destination):
    render_comparison_paths(destination, "Qualify both Linux stacks", (
        ("Upstream-based distribution", ("Kernel + DTB", "Firmware", "Release tests"),
         "Record the exact packages and board revision."),
        ("Vendor BSP image", ("Board kernel", "Runtime", "Same tests"),
         "Verify features, maintenance, and rollback."),
    ))


def render_gateway_switch_paths(destination):
    render_comparison_paths(destination, "Two ways to reach host services", (
        ("Integrated switch", ("Field ports", "On-chip fabric", "Internal path"),
         "Check the internal host path and its limits."),
        ("External managed switch", ("Field ports", "Switch fabric", "CPU link"),
         "Budget traffic using the switch-to-host link."),
    ))


def render_hmi_vision(destination):
    render_comparison_paths(destination, "HMI and edge vision paths", (
        ("AM625 — dual-display HMI candidate", ("UI workload", "Render pipeline", "Two displays"),
         "Check route compatibility and frame pacing."),
        ("AM67A — vision inspection candidate", ("Camera ingest", "ISP + inference", "Decision"),
         "Check sustained capture and end-to-end latency."),
    ))


def render_ptp_clock_path(destination):
    render_comparison_paths(destination, "Linux PTP clock domains", (
        ("Raw packet timestamp", ("NIC PHC", "Raw stamp", "Packet log"),
         "ptp4l can align the PHC to network time."),
        ("Application wall-clock timestamp", ("NIC PHC", "System clock", "App reads time"),
         "phc2sys applies the configured timescale offset."),
    ))


def render_virtual_channels(destination):
    canvas = Image.new("RGB", (880, 660), "#eef3f8")
    draw = ImageDraw.Draw(canvas)
    title = ImageFont.truetype(str(FONT_DIR / "DejaVuSans-Bold.ttf"), 43)
    label = ImageFont.truetype(str(FONT_DIR / "DejaVuSans-Bold.ttf"), 32)
    body = ImageFont.truetype(str(FONT_DIR / "DejaVuSans.ttf"), 29)
    draw.text((55, 39), "CSI-2 virtual channels", font=title, fill="#10283d")
    draw.text((55, 104), "Two logical streams on one physical link", font=body, fill="#355069")

    def box(x1, y1, x2, y2, text, fill):
        draw.rounded_rectangle((x1, y1, x2, y2), radius=16, fill=fill, outline="#a2b6cb", width=2)
        draw.text(((x1 + x2) // 2, (y1 + y2) // 2), text, font=label, fill="#10283d", anchor="mm")

    blue, green = "#236e9b", "#287464"
    box(75, 171, 395, 243, "Camera A", "#dceaf8")
    box(485, 171, 805, 243, "Camera B", "#d9eee8")
    draw.line((235, 243, 235, 286, 335, 286, 335, 320), width=5, fill=blue)
    draw.line((645, 243, 645, 286, 545, 286, 545, 320), width=5, fill=green)
    box(145, 320, 735, 391, "Aggregator assigns VC 0 and VC 1", "white")
    draw.line((432, 392, 432, 469), width=5, fill=blue)
    draw.line((449, 392, 449, 469), width=5, fill=green)
    draw.text((474, 413), "Shared CSI-2 link", font=body, fill="#355069")
    box(145, 470, 735, 540, "Receiver routes A and B", "white")
    draw.line((335, 540, 335, 566, 235, 566, 235, 589), width=5, fill=blue)
    draw.line((545, 540, 545, 566, 645, 566, 645, 589), width=5, fill=green)
    draw.text((235, 614), "Capture A", font=label, fill=blue, anchor="mm")
    draw.text((645, 614), "Capture B", font=label, fill=green, anchor="mm")
    save(canvas, destination)


def render_npu_benchmark(destination):
    render_four_stage_figure(
        destination, "NPU benchmark boundaries", "One request from input to result",
        (
            ("Prepare the input", "Record layout and conversion"),
            ("Execute the model", "Account for offload and CPU fallback"),
            ("Wait for the result", "Include transfers and postprocessing"),
            ("Report the run", "Record accuracy, latency, and drops"),
        ),
        "Measure both the backend and whole request",
    )


def render_emmc_health(destination):
    render_four_stage_figure(
        destination, "Check eMMC health", "Read the device and track change",
        (
            ("Identify the eMMC", "Confirm the whole device and part"),
            ("Read EXT_CSD", "Collect A/B wear and pre-EOL fields"),
            ("Record the baseline", "Keep firmware and host write totals"),
            ("Compare over time", "Look for changes and storage errors"),
        ),
        "Wear bands are coarse device estimates",
    )


def render_genio_camera_paths(destination):
    render_comparison_paths(destination, "Genio 520 vs. Genio 720", (
        ("Genio 520", ("One sensor", "Single ISP", "Processed feed"),
         "Verify the required sensor and mode."),
        ("Genio 720", ("Two sensors", "Dual ISPs", "Two feeds"),
         "Test both pipelines under the shipping load."),
    ))


def render_imx93_comparison(destination):
    render_comparison_paths(destination, "i.MX 93 vs. i.MX 95", (
        ("i.MX 93 — control node", ("Local I/O", "M33 + Linux", "Control loop"),
         "Check ownership and recovery."),
        ("i.MX 95 — vision gateway", ("Camera inputs", "ISP + NPU", "Host uplink"),
         "Check concurrent routing and model support."),
    ))


def render_dmabuf_handoff(destination):
    render_four_stage_figure(
        destination, "Share a camera buffer", "One V4L2 DMA-BUF handoff",
        (
            ("Capture writes a frame", "The producer owns the backing buffer"),
            ("Export a DMA-BUF", "Pass a descriptor and describe layout"),
            ("Import and consume", "Wait for the captured frame to be ready"),
            ("Reuse after completion", "Return the buffer to the capture queue"),
        ),
        "Check each handoff for a hidden copy",
    )


def render_camera_timestamp_boundaries(destination):
    canvas = Image.new("RGB", (880, 660), "#eef3f8")
    draw = ImageDraw.Draw(canvas)
    title = ImageFont.truetype(str(FONT_DIR / "DejaVuSans-Bold.ttf"), 43)
    label = ImageFont.truetype(str(FONT_DIR / "DejaVuSans-Bold.ttf"), 30)
    body = ImageFont.truetype(str(FONT_DIR / "DejaVuSans.ttf"), 28)
    draw.text((55, 42), "Camera timestamp boundaries", font=title, fill="#10283d")
    draw.text((55, 109), "Pair the same event across both cameras", font=body, fill="#355069")
    events = ("Start of exposure", "End of frame", "Buffer dequeued")
    for y, name, positions, color in (
        (265, "Camera A", (180, 445, 675), "#236e9b"),
        (452, "Camera B", (212, 487, 735), "#287464"),
    ):
        draw.text((55, y - 100), name, font=label, fill="#10283d")
        draw.line((55, y, 826, y), fill="#a2b6cb", width=4)
        for x, event in zip(positions, events):
            draw.ellipse((x - 9, y - 9, x + 9, y + 9), fill=color)
            draw.text((x, y + 34), event, font=body, fill="#10283d", anchor="mm")
    draw.line((55, 559, 816, 559), fill="#386189", width=4)
    draw.polygon(((815, 550), (833, 559), (815, 568)), fill="#386189")
    draw.text((55, 579), "Time — illustrative, not to scale", font=body, fill="#355069")
    save(canvas, destination)


def render_camera_trigger_timing(destination):
    canvas = Image.new("RGB", (880, 660), "#eef3f8")
    draw = ImageDraw.Draw(canvas)
    title = ImageFont.truetype(str(FONT_DIR / "DejaVuSans-Bold.ttf"), 43)
    label = ImageFont.truetype(str(FONT_DIR / "DejaVuSans-Bold.ttf"), 30)
    body = ImageFont.truetype(str(FONT_DIR / "DejaVuSans.ttf"), 28)
    draw.text((55, 42), "Triggering and frame matching", font=title, fill="#10283d")
    draw.rounded_rectangle((55, 118, 825, 354), radius=18, fill="#ffffff")
    draw.text((80, 137), "Shared trigger and exposures", font=label, fill="#10283d")
    draw.line((290, 200, 290, 326), fill="#a2b6cb", width=4)
    draw.text((290, 184), "Trigger", font=body, fill="#355069", anchor="mm")
    for y, start, color, name in ((235, 348, "#236e9b", "Camera A"), (302, 388, "#287464", "Camera B")):
        draw.text((80, y), name, font=body, fill="#10283d", anchor="lm")
        draw.line((235, y, 790, y), fill="#a2b6cb", width=3)
        draw.rounded_rectangle((start, y - 20, start + 176, y + 20), radius=9, fill=color)
        draw.text((start + 88, y), "Exposure", font=body, fill="white", anchor="mm")
    draw.rounded_rectangle((55, 376, 825, 608), radius=18, fill="#ffffff")
    draw.text((80, 393), "Matching independent frames", font=label, fill="#10283d")
    draw.rounded_rectangle((306, 445, 560, 554), radius=10, fill="#dceaf8")
    for y, name in ((465, "Camera A"), (530, "Camera B")):
        draw.text((80, y), name, font=body, fill="#10283d", anchor="lm")
        draw.line((235, y, 790, y), fill="#a2b6cb", width=3)
    for x, y, color in ((433, 465, "#236e9b"), (488, 530, "#287464"), (726, 530, "#a64935")):
        draw.ellipse((x - 10, y - 10, x + 10, y + 10), fill=color)
    draw.text((433, 577), "Matching window", font=body, fill="#355069", anchor="mm")
    draw.text((726, 577), "Outside", font=body, fill="#355069", anchor="mm")
    draw.text((55, 625), "Time runs left to right", font=body, fill="#355069")
    save(canvas, destination)


def render_concurrent_vision_measurement(destination):
    canvas = Image.new("RGB", (880, 620), "#eef3f8")
    draw = ImageDraw.Draw(canvas)
    title = ImageFont.truetype(str(FONT_DIR / "DejaVuSans-Bold.ttf"), 43)
    label = ImageFont.truetype(str(FONT_DIR / "DejaVuSans-Bold.ttf"), 30)
    body = ImageFont.truetype(str(FONT_DIR / "DejaVuSans.ttf"), 28)
    draw.text((55, 42), "Concurrent vision measurements", font=title, fill="#10283d")
    draw.rounded_rectangle((220, 118, 660, 218), radius=18, fill="#dceaf8")
    draw.text((440, 147), "Capture and ISP", font=label, fill="#10283d", anchor="mm")
    draw.text((440, 187), "Sequence and capture time", font=body, fill="#355069", anchor="mm")
    draw.line((440, 220, 440, 258), fill="#386189", width=5)
    draw.line((232, 258, 648, 258), fill="#386189", width=5)
    for x, queue, output, evidence in (
        (232, "Recording queue", "Encode and save", "Count retained frames"),
        (648, "Inference queue", "Run model", "Count on-time results"),
    ):
        for top, bottom in ((258, 294), (388, 438)):
            draw.line((x, top, x, bottom - 8), fill="#386189", width=5)
            draw.polygon(((x - 8, bottom - 13), (x + 8, bottom - 13), (x, bottom)), fill="#386189")
        draw.rounded_rectangle((x - 176, 296, x + 176, 388), radius=18, fill="#ffffff")
        draw.text((x, 322), queue, font=label, fill="#10283d", anchor="mm")
        draw.text((x, 359), "Track age and drops", font=body, fill="#355069", anchor="mm")
        draw.rounded_rectangle((x - 176, 440, x + 176, 532), radius=18, fill="#dceaf8")
        draw.text((x, 466), output, font=label, fill="#10283d", anchor="mm")
        draw.text((x, 504), evidence, font=body, fill="#355069", anchor="mm")
    draw.text((55, 566), "Keep a frame ID through each branch", font=body, fill="#355069")
    save(canvas, destination)


def render_quantization_validation(destination):
    render_four_stage_figure(
        destination, "Validate an INT8 model", "Keep evidence at each stage",
        (
            ("Start with a reference", "Record floating-point task accuracy"),
            ("Calibrate INT8", "Use representative deployment inputs"),
            ("Compile for the NPU", "Check operator placement and fallback"),
            ("Validate on the device", "Measure accuracy and request latency"),
        ),
        "Use a separate evaluation set",
    )


def render_emmc_durability(destination):
    render_four_stage_figure(
        destination, "eMMC durability path", "What a power-loss test must verify",
        (
            ("Application record", "Write an ID and validate each sync"),
            ("Filesystem", "Apply the intended durability policy"),
            ("Block layer and eMMC", "Require cache flushes to reach storage"),
            ("Recover after reboot", "Compare with an external record log"),
        ),
        "Verify each acknowledged record",
    )


def render_ti_vision_comparison(destination):
    render_comparison_paths(destination, "TI camera path choices", (
        ("AM62A7 — shared-link candidate", ("Camera feeds", "One CSI input", "ISP + model"),
         "Qualify aggregate transport and ISP load."),
        ("AM67A — direct multi-camera candidate", ("Direct links", "CSI receivers", "ISP + model"),
         "Qualify concurrent streams and encoding."),
    ))


def render_imx8mp_comparison(destination):
    render_comparison_paths(destination, "Vision and control paths", (
        ("i.MX 8M Plus — camera pipeline", ("Camera inputs", "ISP + NPU", "Vision output"),
         "Check sensor tuning, capture, and inference."),
        ("i.MX 93 — control node", ("Local I/O", "M33 + Linux", "Control task"),
         "Check ownership, real-time load, and recovery."),
    ))


def render_boot_chain(destination):
    render_four_stage_figure(
        destination,
        "Embedded Linux boot chain",
        "Example board using U-Boot SPL",
        (
            ("Boot ROM", "Selects a source and loads SPL"),
            ("U-Boot SPL", "Prepares DRAM and loads full firmware"),
            ("Full U-Boot", "Selects the kernel, DTB and boot arguments"),
            ("Linux and userspace", "Reach the root filesystem and start init"),
        ),
        "Find the last handoff confirmed in the log",
    )


def render_boot_trust(destination):
    render_four_stage_figure(
        destination,
        "A boot trust chain",
        "Example with signed FIT and dm-verity",
        (
            ("Hardware trust anchor", "Boot ROM authenticates first mutable firmware"),
            ("Trusted bootloader", "Enforces the selected FIT signature"),
            ("Kernel and root digest", "Receive authenticated release metadata"),
            ("Root filesystem reads", "dm-verity checks data against the digest"),
        ),
        "Test signed recovery under the same policy",
    )


def render_watchdog_timing(destination):
    canvas = Image.new("RGB", (880, 480), "#eef3f8")
    draw = ImageDraw.Draw(canvas)
    title = ImageFont.truetype(str(FONT_DIR / "DejaVuSans-Bold.ttf"), 43)
    heading = ImageFont.truetype(str(FONT_DIR / "DejaVuSans-Bold.ttf"), 30)
    body = ImageFont.truetype(str(FONT_DIR / "DejaVuSans.ttf"), 26)
    draw.text((55, 42), "Hardware watchdog timing", font=title, fill="#10283d")
    draw.text((55, 105), "Illustrative, with two successful refreshes", font=body, fill="#355069")
    draw.rounded_rectangle((55, 160, 825, 413), radius=20, fill="white")
    draw.line((110, 260, 785, 260), fill="#386189", width=5)
    draw.polygon(((774, 249), (793, 260), (774, 271)), fill="#386189")
    for x, label in ((140, "Refresh"), (365, "Last refresh"), (750, "Reset")):
        draw.line((x, 240, x, 280), fill="#386189", width=5)
        draw.text((x, 207), label, font=heading, fill="#183953", anchor="mm")
    draw.line((365, 307, 750, 307), fill="#a64b37", width=5)
    draw.text((558, 355), "Effective hardware timeout", font=body, fill="#843a2b", anchor="mm")
    save(canvas, destination)


def render_can_fd_bus(destination):
    canvas = Image.new("RGB", (880, 595), "#eef3f8")
    draw = ImageDraw.Draw(canvas)
    title = ImageFont.truetype(str(FONT_DIR / "DejaVuSans-Bold.ttf"), 43)
    heading = ImageFont.truetype(str(FONT_DIR / "DejaVuSans-Bold.ttf"), 29)
    body = ImageFont.truetype(str(FONT_DIR / "DejaVuSans.ttf"), 25)
    draw.text((55, 42), "Two-node CAN FD bench bus", font=title, fill="#10283d")
    for x, label in ((203, "Linux node A"), (677, "Linux node B")):
        draw.rounded_rectangle((x - 146, 127, x + 146, 235), radius=16, fill="white")
        draw.text((x, 158), label, font=heading, fill="#183953", anchor="mm")
        draw.text((x, 198), "CAN FD controller", font=body, fill="#355069", anchor="mm")
        draw.line((x, 235, x, 274), fill="#386189", width=4)
        draw.rounded_rectangle((x - 121, 274, x + 121, 332), radius=12, fill="#dceaf8")
        draw.text((x, 303), "Transceiver", font=body, fill="#183953", anchor="mm")
        draw.line((x - 24, 332, x - 24, 410), fill="#386189", width=4)
        draw.line((x + 24, 332, x + 24, 402), fill="#287464", width=4)
        draw.line((x + 24, 418, x + 24, 470), fill="#287464", width=4)
    for y, label, color in ((410, "CAN_H", "#386189"), (470, "CAN_L", "#287464")):
        draw.line((100, y, 780, y), fill=color, width=5)
        draw.text((440, y - 22), label, font=body, fill=color, anchor="mm")
    for x, y, color in ((179, 410, "#386189"), (653, 410, "#386189"),
                        (227, 470, "#287464"), (701, 470, "#287464")):
        draw.ellipse((x - 5, y - 5, x + 5, y + 5), fill=color)
    for x in (100, 780):
        draw.line((x, 410, x, 470), fill="#183953", width=3)
        draw.rectangle((x - 8, 427, x + 8, 453), fill="white", outline="#183953", width=3)
        draw.text((x, 509), "120 Ω", font=body, fill="#183953", anchor="mm")
    draw.text((440, 554), "Use the reference or isolation specified by the hardware.", font=body,
              fill="#355069", anchor="mm")
    save(canvas, destination)


def render_soc_io_budget(destination):
    render_four_stage_figure(
        destination,
        "Gateway I/O budget",
        "Trace each required port on the carrier",
        (
            ("Controller", "Select the required interface function"),
            ("PHY and lane", "Record shared resources and mode selection"),
            ("Carrier routing", "Trace the lane or bus to the connector"),
            ("Linux and load test", "Check link mode and simultaneous traffic"),
        ),
        "Qualify the complete interface combination",
    )


def render_gateway_migration(destination):
    render_comparison_paths(destination, "Gateway migration checks", (
        ("Existing NVMe path", ("SoC controller", "Board routing", "SSD"), "Record link width and sustained writes."),
        ("Target CAN FD path", ("CAN controller", "Transceiver", "Physical peer"), "Check reception and errors at both configured rates."),
    ))


def render_hmi_selection(destination):
    render_comparison_paths(destination, "Industrial HMI checks", (
        ("Display path", ("UI workload", "Display output", "Panel"), "Check display timing, carrier routing and the driver."),
        ("Scoring path", ("Input data", "Model runtime", "Output check"), "Measure delegated work and CPU fallback under load."),
    ))


def render_tops_comparison(destination):
    render_four_stage_figure(
        destination,
        "How to compare TOPS ratings",
        "Start with the conditions behind the number",
        (
            ("Arithmetic precision", "Match the input and weight formats"),
            ("Sparsity", "Check the required zero pattern"),
            ("Operation count", "Verify how the source counts a MAC"),
            ("Application measurements", "Compare latency, accuracy and throughput"),
        ),
        "Keep peak ratings tied to their conditions",
    )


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


def prepare_mediatek_figure(destination, profile):
    _, front_matter, _ = (MEDIATEK_PROFILES / profile).read_text(encoding="utf-8").split("---", 2)
    source = yaml.safe_load(front_matter)["soc_diagram_source"]
    url = urlsplit(source)
    if profile == "mt8883.md":
        if source != "https://www.mediatek.com/hubfs/Block-Diagram-MT-8883-3.png":
            raise ValueError("Unexpected MT8883 block diagram source")
    elif url.scheme != "https" or url.netloc != "genio.mediatek.com":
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


def prepare_imx8mp_figure(destination):
    prepare_nxp_svg(destination, "i.MX-8M-Plus-BD-NEW.svg")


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


def prepare_ti_diagram(destination, model, page_number):
    import pymupdf

    url = f"https://www.ti.com/lit/ds/symlink/{model}.pdf"
    with urlopen(url, timeout=40) as response:
        source = response.read()
    with pymupdf.open(stream=source, filetype="pdf") as document:
        page = document[page_number - 1]
        captions = page.search_for("Figure 3-1. Functional Block Diagram")
        if not captions:
            raise ValueError(f"Missing {model} diagram on page {page_number}")
        drawings = [item["rect"] for item in page.get_drawings()]
        candidates = [
            rect for rect in drawings
            if rect.width > page.rect.width * 0.6
            and rect.height > page.rect.height * 0.5
            and rect.y1 < captions[-1].y0
        ]
        if not candidates:
            raise ValueError(f"Unable to identify the {model} diagram boundary")
        bounds = max(candidates, key=lambda rect: rect.get_area()) + (-5, -5, 5, 5)
        scale = min(1600 / bounds.width, 1450 / bounds.height)
        raster = page.get_pixmap(matrix=pymupdf.Matrix(scale, scale), clip=bounds, colorspace=pymupdf.csRGB)
        save(Image.frombytes("RGB", (raster.width, raster.height), raster.samples), destination)


def prepare_r128_diagram(destination):
    url = "https://docs.aw-ol.com/r128/assets/post/README/R128%E6%A1%86%E5%9B%BE25.png"
    with urlopen(Request(url, headers={"User-Agent": "Mozilla/5.0"}), timeout=40) as response:
        source = response.read()
    with Image.open(BytesIO(source)) as diagram:
        if diagram.format != "PNG" or diagram.size != (1574, 1095):
            raise ValueError("Unexpected R128 architecture diagram")
        save(diagram.convert("RGB"), destination)


def prepare_bcm2712_photo(destination):
    url = ("https://www.raspberrypi.com/app/uploads/2023/09/"
           "76f84f73-4b69-4eea-8bd3-6ab0dc0cd835.png")
    with urlopen(Request(url, headers={"User-Agent": "Mozilla/5.0"}), timeout=40) as response:
        source = response.read()
    with Image.open(BytesIO(source)) as photo:
        if photo.format != "PNG" or photo.size != (3104, 2083):
            raise ValueError("Unexpected source image for the BCM2712 package photograph")
        save(photo.convert("RGB"), destination, lossless=False, quality=86)


# Some product briefs have outlined text. Verify the reviewed PDF before cropping.
ALLWINNER_BRIEFS = {
    "t536": (
        "https://raw.githubusercontent.com/DeciHD/allwinner_docs/main/t536/T536_Brief_V1.00_cleaned.pdf",
        4, (20,88,562,646),
        "56798292ca597142a5902adf7269b4867d9b690fe2630c55daa0409776e02e64",
    ),
    "d1": (
        "https://www.allwinnertech.com/uploads/pdf/2021070515231402.pdf",
        3, (21,133,575,558),
        "9f905cc903094f7e582c44fa12d5a176455cf2bdaf6f97e7bedda54955e34564",
    ),
    "v853": (
        "https://raw.githubusercontent.com/DeciHD/allwinner_docs/main/v853_v851/V853%20Brief_EN_V1.4.pdf",
        3, (23,83,571,646),
        "94439a0406e9bfc0974574c402a81d5584c7dc4cf0b984b0cf6ddad65481d84b",
    ),
    "v851s": (
        "https://raw.githubusercontent.com/DeciHD/allwinner_docs/main/v853_v851/V851S_Brief_EN_V1.0.pdf",
        3, (23,83,571,646),
        "c59dbd1c779785db1b6e195e7327a50326fd37352a9c764c9c14a9dce54cb87c",
    ),
    "a733": (
        "https://raw.githubusercontent.com/DeciHD/allwinner_docs/main/a733/A733_Brief_V0.92.pdf",
        4, (23, 78, 585, 740),
        "c52c4974023547257ef87dd2f3e4b96e8d02e7395dd58a5654862f6836a34f82",
    ),
    "a523": (
        "https://raw.githubusercontent.com/DeciHD/allwinner_docs/main/a523_a527_t527/A523_Brief_V1.2.pdf",
        3, (29, 210, 569, 766),
        "f2db096816c3fb4cf5b3a7b1f51a43be1c8bc44165e7d4efc0a37de6cc53e0b1",
    ),
    "t113": (
        "https://raw.githubusercontent.com/DeciHD/allwinner_docs/main/t113_d1_f133_h133_r528/T113-S3_Brief.pdf",
        3, (53, 56, 535, 453),
        "a1fdaca76712ae17673a81a008dc0ea7b4af540053ac9e9b41371a9625b6e183",
    ),
    "t527": (
        "https://raw.githubusercontent.com/DeciHD/allwinner_docs/main/a523_a527_t527/T527_Brief_V0.90.pdf",
        3, (29, 210, 569, 766),
        "e7debddc6f30ec18e990eefebe43ee6e7899e1b66ccbd7b00be7b59a05334293",
    ),
}


def prepare_pdf_excerpt(destination, url, page_number, marker, crop, *, sha256=None):
    import pymupdf

    with urlopen(Request(url, headers={"User-Agent": "Mozilla/5.0"}), timeout=40) as response:
        source = response.read()
    if sha256 and hashlib.sha256(source).hexdigest() != sha256:
        raise ValueError(f"Source PDF changed, review block diagram before publishing: {url}")
    with pymupdf.open(stream=source, filetype="pdf") as document:
        page = document[page_number - 1]
        bounds = pymupdf.Rect(crop)
        if not page.rect.contains(bounds) or (not sha256 and not page.search_for(marker)):
            raise ValueError(f"Unexpected figure layout on page {page_number} of {url}")
        scale = min(1600 / bounds.width, 1450 / bounds.height)
        raster = page.get_pixmap(matrix=pymupdf.Matrix(scale, scale), clip=bounds, colorspace=pymupdf.csRGB)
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
        ("knowledge/processors/allwinner/r128/official-block-diagram.webp", prepare_r128_diagram),
        ("knowledge/processors/allwinner/h616/official-block-diagram.webp", partial(
            prepare_pdf_excerpt, url="https://pcminipro.ru/wp-content/uploads/2022/01/H616_Datasheet_V1.0_cleaned.pdf",
            page_number=19, marker="H616 System Block Diagram", crop=(117, 139, 470, 450),
        )),
        ("knowledge/processors/rockchip/rk3506/official-block-diagram.webp", partial(
            prepare_pdf_excerpt, url="https://rockchip.fr/RK3506G1%20datasheet%20V1.5.pdf",
            page_number=14, marker="Fig.1-1 RK3506G1 Block Diagram", crop=(53, 49, 543, 474),
        )),
        ("knowledge/processors/ti/am62l/official-block-diagram.webp", partial(
            prepare_pdf_excerpt, url="https://www.ti.com/lit/ds/symlink/am62l.pdf",
            page_number=4, marker="Figure 3-1. Functional Block Diagram", crop=(112, 172, 500, 579),
        )),
        ("knowledge/processors/ti/am62p/official-block-diagram.webp", partial(
            prepare_pdf_excerpt, url="https://www.ti.com/lit/ds/symlink/am62p.pdf",
            page_number=5, marker="Figure 3-1. Functional Block Diagram", crop=(68, 170, 543, 714),
        )),
        ("knowledge/processors/ti/am64x/official-block-diagram.webp", partial(
            prepare_pdf_excerpt, url="https://www.ti.com/lit/ds/symlink/am6442.pdf",
            page_number=6, marker="Figure 3-1. Functional Block Diagram", crop=(49, 171, 562, 652),
        )),
        ("knowledge/processors/rockchip/rk3566/official-block-diagram.webp", partial(
            prepare_pdf_excerpt, url="https://www.rocktech.com.hk/wp-content/uploads/sbc-datasheet/Rockchip%20RK3566%20Datasheet%20V1.1-20210305.pdf",
            page_number=19, marker="Fig.1-1 Block Diagram", crop=(57, 94, 556, 483),
        )),
        ("knowledge/processors/rockchip/rk3568/official-block-diagram.webp", partial(
            prepare_pdf_excerpt, url="https://rockchip.fr/RK3568%20datasheet%20V2.4.pdf",
            page_number=20, marker="Fig.1-1 Block Diagram", crop=(57, 94, 556, 483),
        )),
        ("knowledge/processors/nxp/imx8mmini/official-block-diagram.webp", partial(
            prepare_pdf_excerpt, url="https://cache.nxp.com/docs/en/data-sheet/IMX8MMCEC.pdf",
            page_number=5, marker="Figure 1. i.MX 8M Mini system block diagram", crop=(61, 118, 551, 637),
        )),
        *((f"knowledge/processors/allwinner/{model}/official-block-diagram.webp",
           partial(prepare_pdf_excerpt, url=url, page_number=page, marker=None, crop=crop, sha256=digest))
          for model, (url, page, crop, digest) in ALLWINNER_BRIEFS.items()),
        (NPU_FIGURE, render_npu_figure),
        (GENIO_FIGURE, partial(prepare_mediatek_figure, profile="genio-pro-5100.md")),
        ("knowledge/processors/mediatek/mt8883/official-block-diagram.webp", partial(
            prepare_mediatek_figure, profile="mt8883.md",
        )),
        ("knowledge/compare/am67a-vs-am68a-vs-am69a/camera-routes.webp", partial(
            render_comparison_paths, title_text="Four cameras, three layouts", paths=(
                ("AM67A", ("4 cameras", "4 direct", "4 receivers"), "One camera per receiver if fully routed."),
                ("AM68A", ("4 cameras", "2 pairs", "2 receivers"), "Each pair shares an aggregated link."),
                ("AM69A", ("4 cameras", "2 + 1 + 1", "3 receivers"), "One pair shares a link in this example."),
            ),
        )),
        ("knowledge/compare/imx91-vs-imx93/gateway-checks.webp", partial(
            render_comparison_paths, title_text="Choose a gateway processor", paths=(
                ("Linux forwarding", ("Two ports", "Load test", "i.MX 91"), "Check packet loss and response time."),
                ("Separate control loop", ("I/O owner", "M33 task", "i.MX 93"), "Measure end-to-end timing under load."),
                ("Local inference", ("Model", "Ethos-U65", "i.MX 93"), "Verify the ordering code and runtime."),
            ),
        )),
        ("knowledge/compare/lpddr4x-vs-lpddr5-vs-lpddr5x/memory-width.webp", partial(
            render_comparison_paths, title_text="Peak bandwidth at two widths", paths=(
                ("LPDDR4X at 4266 MT/s", ("32 bits", "4 bytes", "17.06 GB/s"), "Four bytes move per transfer."),
                ("LPDDR5 at 6400 MT/s", ("32 bits", "4 bytes", "25.60 GB/s"), "Same width, higher transfer rate."),
                ("LPDDR5X at 8533 MT/s", ("16 bits", "2 bytes", "17.07 GB/s"), "Half the width offsets the higher rate."),
            ),
        )),
        ("knowledge/processors/mediatek/genio-700/official-block-diagram.webp",
         partial(prepare_mediatek_figure, profile="genio-700.md")),
        ("knowledge/processors/mediatek/genio-510/official-block-diagram.webp",
         partial(prepare_mediatek_figure, profile="genio-510.md")),
        ("knowledge/processors/mediatek/genio-420/official-block-diagram.webp",
         partial(prepare_mediatek_figure, profile="genio-420.md")),
        ("knowledge/processors/mediatek/genio-360/official-block-diagram.webp",
         partial(prepare_mediatek_figure, profile="genio-360.md")),
        ("knowledge/compare/genio-420-vs-520-vs-720/genio-selection.webp", partial(
            render_comparison_paths, title_text="Genio camera selection", paths=(
                ("Genio 420", ("One sensor", "16 MP30", "6.2 TOPS"), "Measure latency with the display active."),
                ("Genio 520", ("One sensor", "16 MP30", "9 TOPS"), "Retest the same model and input size."),
                ("Genio 720", ("Two sensors", "2 x 16 MP30", "9 TOPS"), "Check both ISP outputs under load."),
            ),
        )),
        ("knowledge/compare/rk3572-vs-rk3576/recording-modes.webp", partial(
            render_comparison_paths, title_text="Check the recording target", paths=(
                ("RK3572 encoder ceiling", ("4K input", "Up to 40 fps", "25 ms"), "Frame interval at 40 fps."),
                ("RK3576 encoder ceiling", ("4K input", "Up to 60 fps", "16.7 ms"), "Frame interval at 60 fps."),
            ),
        )),
        ("knowledge/compare/a311y3-vs-rk3588/vision-load.webp", partial(
            render_comparison_paths, title_text="Two ways to miss a deadline", paths=(
                ("Camera path", ("Capture", "ISP output", "Recording"), "Count missing frames in the saved file."),
                ("Inference path", ("Frame ID", "Model", "Result ID"), "Measure capture-to-result age per stream."),
            ),
        )),
        ("knowledge/compare/rk3588-vs-imx95/architecture-tradeoffs.webp", partial(
            render_comparison_paths, title_text="RK3588 vs. i.MX 95 architecture paths", paths=(
                ("RK3588 (media & NVMe)", ("4xA76 / A55", "64-bit LPDDR", "PCIe 3.0 x4"), "8K codecs and wide memory bus for throughput."),
                ("i.MX 95 (industrial RT)", ("A55 + M7/M33", "32-bit ECC", "TSN / 10 GbE"), "Real-time domains, ECC and EdgeLock security."),
            ),
        )),
        ("knowledge/compare/jetson-orin-vs-thor/architecture-paths.webp", partial(
            render_comparison_paths, title_text="Jetson Orin vs. Jetson Thor", paths=(
                ("Orin (Nano / NX / AGX)", ("Ampere GPU", "4-64 GB DDR5", "34-275 TOPS"), "Compact edge modules with INT8 / TensorRT stack."),
                ("Thor (T4000 / T5000)", ("Blackwell GPU", "64-128 GB", "600-2070 FP4"), "40-130 W, 256-bit LPDDR5X for physical AI & VLMs."),
            ),
        )),
        ("knowledge/compare/bcm2712-vs-rk3588s/architecture-paths.webp", partial(
            render_comparison_paths, title_text="BCM2712 vs. RK3588S routing", paths=(
                ("BCM2712 (Pi 5 / CM5)", ("4xA76 + 32b", "RP1 Gen2 x4", "Ext PCIe x1"), "External PCIe x1 serves NVMe or Hailo AI HAT."),
                ("RK3588S (single SoC)", ("4xA76 / A55", "64-bit LPDDR", "6 TOPS NPU"), "On-die NPU leaves PHY0/PHY2 for storage or USB 3."),
            ),
        )),
        ("knowledge/compare/rk3588-vs-jetson-orin/architecture-paths.webp", partial(
            render_comparison_paths, title_text="RK3588 vs. Jetson Orin", paths=(
                ("RK3588 (6 TOPS NPU)", ("4xA76 / A55", "8K H.265 / AV1", "PCIe 3.0 x4"), "64-bit LPDDR and onboard 8K codecs."),
                ("Jetson Orin (CUDA)", ("Ampere GPU", "34-275 TOPS", "TensorRT SDK"), "Orin Nano uses SW encode; NX/AGX add HW."),
            ),
        )),
        ("knowledge/compare/imx93-vs-am62x/architecture-paths.webp", partial(
            render_comparison_paths, title_text="i.MX 93 vs. TI AM62x", paths=(
                ("NXP i.MX 93 (9352)", ("2xA55 + M33", "Ethos-U65", "16b ECC + TSN"), "Check 9352 vs. 9332 for NPU; EdgeLock."),
                ("TI AM62x (623 / 625)", ("4xA53 + M4F", "3D GPU / PRU", "Dual 1080p60"), "AM625 adds 3D GPU; code C adds PRUs."),
            ),
        )),
        ("knowledge/compare/intel-n100-vs-rk3588/architecture-paths.webp", partial(
            render_comparison_paths, title_text="Intel N100 vs. RK3588", paths=(
                ("Intel N100 (x86)", ("4c x86 3.4G", "1ch (16 GB)", "Quick Sync"), "6 W TDP, up to 9 PCIe 3.0 lanes; client SKU."),
                ("RK3588 (Arm SoC)", ("4xA76 / A55", "64-bit LPDDR", "6 TOPS / 8K"), "Native MIPI cameras, HDMI in and 6 TOPS NPU."),
            ),
        )),
        ("knowledge/compare/spacemit-k3-vs-rk3588/architecture-paths.webp", partial(
            render_comparison_paths, title_text="SpacemiT K3 vs. RK3588", paths=(
                ("SpacemiT K3 (RISC-V)", ("8xX100 RVA23", "60 TOPS A100", "8x PCIe 3.0"), "64-bit LPDDR5 (32 GB); verify RISC-V stack."),
                ("RK3588 (Arm64 SoC)", ("4xA76 / A55", "6 TOPS / 8K", "PCIe 3.0 x4"), "Mature Arm64 ecosystem, HDMI in & 8K codecs."),
            ),
        )),
        ("knowledge/compare/imx95-vs-am67a/architecture-paths.webp", partial(
            render_comparison_paths, title_text="NXP i.MX 95 vs. TI AM67A", paths=(
                ("NXP i.MX 95 (19x19)", ("A55 + M7/M33", "LPDDR5 ECC", "TSN / 10 GbE"), "eIQ Neutron NPU, EdgeLock & 2x PCIe Gen3 x1."),
                ("TI AM67A (A94 / A74)", ("4xA53 + 3xR5F", "4x CSI-2", "4 TOPS C7x"), "Four direct cameras, RGB-IR/DMPAC & 4K60."),
            ),
        )),
        ("knowledge/compare/rv1126b-vs-am62a7/architecture-paths.webp", partial(
            render_comparison_paths, title_text="RV1126B vs. TI AM62A7", paths=(
                ("Rockchip RV1126B", ("4xA53 + MCU", "12MP / AI-ISP", "3 TOPS + 4K45"), "RKNN-Toolkit2, 4K45 encode & USB 3.0 DRD."),
                ("TI AM62A7 (Sitara)", ("4xA53 + R5F", "5MP RGB-IR", "2 TOPS + ECC"), "Inline ECC LPDDR4, 1x CSI-2 & TI Edge AI SDK."),
            ),
        )),
        ("knowledge/compare/genio-720-vs-rk3588/architecture-paths.webp", partial(
            render_comparison_paths, title_text="Genio 720 vs. RK3588", paths=(
                ("Genio 720 (6 nm)", ("2xA78 + 6xA55", "9 TOPS NPU", "UFS 3.1 / TSN"), "Dual 16 MP ISP, 2035 longevity & Yocto/Ubuntu."),
                ("RK3588 (64-bit)", ("4xA76 + 4xA55", "6 TOPS / 8K", "PCIe 3.0 x4"), "HDMI-in, 64-bit LPDDR & broad SBC ecosystem."),
            ),
        )),
        ("knowledge/compare/bcm2712-vs-intel-n100/architecture-paths.webp", partial(
            render_comparison_paths, title_text="BCM2712 vs. Intel N100", paths=(
                ("BCM2712 (Pi 5 / CM5)", ("4xA76 2.4 GHz", "RP1 + MIPI", "PCIe 2.0 x1"), "Native CSI/GPIO, CM5 module & 17 GB/s LPDDR4X."),
                ("Intel N100 (x86-64)", ("4C/4T 3.4 GHz", "Quick Sync", "9x PCIe 3.0"), "6 W TDP, UEFI/Windows & multi-lane NVMe/2.5GbE."),
            ),
        )),
        ("knowledge/compare/am67a-vs-rk3588/architecture-paths.webp", partial(
            render_comparison_paths, title_text="TI AM67A vs. RK3588", paths=(
                ("TI AM67A (A94 / A74)", ("4xA53 + 3xR5F", "4x CSI-2", "4 TOPS + ECC"), "RGB-IR/DMPAC, 4x CAN FD & TI Edge AI SDK."),
                ("RK3588 (64-bit)", ("4xA76 + 4xA55", "6 TOPS / 8K", "PCIe 3.0 x4"), "64-bit LPDDR, HDMI-in & broad SBC ecosystem."),
            ),
        )),
        ("knowledge/compare/jetson-orin-vs-imx95/architecture-paths.webp", partial(
            render_comparison_paths, title_text="Jetson Orin vs. i.MX 95", paths=(
                ("Jetson Orin (CUDA)", ("A78AE + GPU", "34-275 TOPS", "JetPack / TRT"), "High-TOPS Ampere AI modules (4-64 GB LPDDR5)."),
                ("NXP i.MX 95 (19x19)", ("A55 + M7/M33", "LPDDR5 ECC", "10 GbE / TSN"), "Real-time isolation, EdgeLock & Neutron NPU."),
            ),
        )),
        ("knowledge/compare/am69a-vs-jetson-orin/architecture-paths.webp", partial(
            render_comparison_paths, title_text="TI AM69A vs. Jetson Orin", paths=(
                ("TI AM69A (A98 / A78)", ("8xA72 / 2xISP", "32 TOPS C7x", "4ch ECC DDR"), "3x CSI-2, dual 4K60 codecs & TI Edge AI SDK."),
                ("Jetson Orin (CUDA)", ("A78AE + GPU", "34-275 TOPS", "JetPack / TRT"), "Ampere CUDA/TensorRT modules (4-64 GB LPDDR5)."),
            ),
        )),
        ("knowledge/compare/imx93-vs-rk3568/architecture-paths.webp", partial(
            render_comparison_paths, title_text="NXP i.MX 93 vs. RK3568", paths=(
                ("NXP i.MX 93 (9352)", ("2xA55 + M33", "Ethos-U65", "ECC / TSN"), "Inline ECC, EdgeLock & M33; no PCIe or SATA."),
                ("Rockchip RK3568", ("4xA55 + G52", "1 TOPS / 4K", "PCIe 3 / SATA"), "Multi-PHY USB3/SATA, dual GbE & broad SBCs."),
            ),
        )),
        ("knowledge/compare/ryzen-ai-x100-vs-jetson-orin/architecture-paths.webp", partial(
            render_comparison_paths, title_text="AMD X100 vs. Jetson Orin", paths=(
                ("AMD X100 (x86 APU)", ("12-16c Zen 5", "50 NPU TOPS", "16x PCIe 4"), "LPDDR5X-8533 ECC, 45-120 W & UEFI/x86 stack."),
                ("Jetson Orin (Arm)", ("A78AE + GPU", "34-275 TOPS", "CUDA / TRT"), "Production AI modules, CSI-2 & JetPack SDK."),
            ),
        )),
        ("knowledge/compare/dragonwing-iq9-vs-jetson-orin/architecture-paths.webp", partial(
            render_comparison_paths, title_text="Dragonwing IQ9 vs. Orin", paths=(
                ("Dragonwing IQ-9075", ("8x Kryo + 663", "50/100 TOPS", "TSN / CAN FD"), "Dense TOPS (2/4 PMIC), UFS & Qualcomm Linux."),
                ("Jetson Orin (CUDA)", ("A78AE + GPU", "34-275 TOPS", "JetPack / TRT"), "Ampere CUDA/TensorRT modules (4-64 GB LPDDR5)."),
            ),
        )),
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
        (SUSTAINED_VISION_FIGURE, render_sustained_vision_trends),
        (GATEWAY_FIGURE, render_gateway_topologies),
        (VISION_SOC_PATHS_FIGURE, render_vision_soc_paths),
        (CAMERA_INTERFACE_FIGURE, render_camera_interface_paths),
        (GATEWAY_SWITCH_PATHS_FIGURE, render_gateway_switch_paths),
        (CAMERA_RESTART_FIGURE, render_camera_restart),
        (GATEWAY_VLAN_FIGURE, render_gateway_vlan),
        (LINUX_STACK_FIGURE, render_linux_stack),
        (HMI_VISION_FIGURE, render_hmi_vision),
        (PTP_FIGURE, render_ptp_clock_path),
        (VIRTUAL_CHANNEL_FIGURE, render_virtual_channels),
        (NPU_BENCHMARK_FIGURE, render_npu_benchmark),
        (INFERENCE_ENERGY_FIGURE, render_inference_energy_window),
        (INFERENCE_BACKENDS_FIGURE, render_inference_backend_paths),
        (CPU_FALLBACK_FIGURE, render_cpu_fallback_paths),
        (TOPS_FIGURE, render_tops_comparison),
        (EMMC_FIGURE, render_emmc_health),
        (GENIO_COMPARISON_FIGURE, render_genio_camera_paths),
        (IMX93_COMPARISON_FIGURE, render_imx93_comparison),
        (IMX8MP_FIGURE, prepare_imx8mp_figure),
        (DMABUF_FIGURE, render_dmabuf_handoff),
        (CAMERA_TIMESTAMP_FIGURE, render_camera_timestamp_boundaries),
        (CAMERA_TRIGGER_FIGURE, render_camera_trigger_timing),
        (CONCURRENT_VISION_FIGURE, render_concurrent_vision_measurement),
        (QUANTIZATION_FIGURE, render_quantization_validation),
        (POWER_LOSS_FIGURE, render_emmc_durability),
        (AM62A7_FIGURE, partial(prepare_ti_diagram, model="am62a7", page_number=5)),
        ("knowledge/processors/ti/am68a/official-block-diagram.webp",
         partial(prepare_ti_diagram, model="am68a", page_number=4)),
        ("knowledge/processors/ti/am69a/official-block-diagram.webp",
         partial(prepare_ti_diagram, model="am69a", page_number=4)),
        ("knowledge/processors/nxp/imx91/official-block-diagram.webp",
         partial(prepare_nxp_svg, filename="i.MX91-BD.svg")),
        ("knowledge/guides/linux/ddr-bandwidth-embedded-vision/frame-traffic.webp", partial(
            render_comparison_paths, title_text="One 1080p30 NV12 stream", paths=(
                ("Shared frame", ("One write", "Two reads", "280 MB/s"), "Capture, encoder and display at 30 fps."),
                ("With a full copy", ("Two writes", "Three reads", "467 MB/s"), "The copy adds one read and one write."),
            ),
        )),
        ("knowledge/guides/edge-ai/estimate-ram-edge-ai/memory-peaks.webp", partial(
            render_comparison_paths, title_text="Which phase needs more RAM?", paths=(
                ("Model load", ("580 MiB", "+ 240 MiB", "820 MiB"), "Base allocation plus conversion scratch."),
                ("Live inference", ("580 MiB", "+ 200 MiB", "780 MiB"), "Scratch released before capture starts."),
                ("Overlapping phases", ("820 MiB", "+ 200 MiB", "1020 MiB"), "Capture begins while scratch is still live."),
            ),
        )),
        ("knowledge/guides/linux/pcie-bandwidth-embedded-ai/pcie-link-budget.webp", partial(
            render_comparison_paths, title_text="Find the shared PCIe limit", paths=(
                ("Camera A to host", ("720 MB/s", "Gen3 x1", "Switch"), "Each stream fits its own link on paper."),
                ("Camera B to host", ("720 MB/s", "Gen3 x1", "Switch"), "Both streams travel in the same direction."),
                ("Switch to host", ("1440 MB/s", "Gen3 x1", "985 MB/s"), "The uplink cannot carry both streams."),
            ),
        )),
        (TI_VISION_COMPARISON_FIGURE, render_ti_vision_comparison),
        (IMX8MP_COMPARISON_FIGURE, render_imx8mp_comparison),
        (BOOT_CHAIN_FIGURE, render_boot_chain),
        (BOOT_TRUST_FIGURE, render_boot_trust),
        (WATCHDOG_FIGURE, render_watchdog_timing),
        (CAN_FD_FIGURE, render_can_fd_bus),
        (SOC_IO_FIGURE, render_soc_io_budget),
        (GATEWAY_MIGRATION_FIGURE, render_gateway_migration),
        (HMI_SELECTION_FIGURE, render_hmi_selection),
        ("knowledge/processors/broadcom/bcm2712/official-package-photo.webp", prepare_bcm2712_photo),
        ("knowledge/processors/rockchip/rk3572/official-block-diagram.webp", partial(
            prepare_pdf_excerpt, url="https://rockchip.fr/RK3572%20datasheet%20V1.1.pdf",
            page_number=18, marker="Fig. 1-1 Block Diagram", crop=(53, 248, 542, 677),
        )),
        ("knowledge/processors/amlogic/a311y3/a311y3-chip-block-diagram.webp", partial(
            prepare_pdf_excerpt, url="https://www.boardcon.com/download/CM311Y3_Hardware_Manual_V2.pdf",
            page_number=6, marker="1.3.1 A311Y3 Block Diagram", crop=(87, 298, 509, 584),
        )),
        ("knowledge/processors/amd/ryzen-ai-embedded-x100/official-apu-architecture.webp", partial(
            prepare_pdf_excerpt,
            url=("https://www.amd.com/content/dam/amd/en/documents/products/embedded/ryzen/"
                 "ryzen-ai-embedded-x86-physical-ai-infographic.pdf"),
            page_number=1, marker="AMD Infinity Fabric", crop=(98, 1517, 512, 1703),
        )),
        *((f"knowledge/{key}.webp", partial(
            render_four_stage_figure, title_text=title, subtitle=subtitle, stages=stages, footer=footer,
        )) for key, title, subtitle, stages, footer in PRODUCTION_FIGURES),
    )
    for key, prepare in figures:
        if r2_has_webp(endpoint, key):
            print(f"Already available on R2: {key}", flush=True)
        else:
            prepare(staging_directory / key)


if __name__ == "__main__":
    main(Path(sys.argv[1]), sys.argv[2])
