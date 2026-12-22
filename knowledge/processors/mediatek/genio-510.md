---
content_updated: "2026-12-23"
soc_updated: "2026-12-23"
soc_summary: "Six Arm cores, dual ISPs and a 3.2 TOPS NPU. Check the Linux image before assigning two processed camera streams."
soc_diagram_source: https://genio.mediatek.com/getContentAsset/2be98e35-bd04-4900-9e94-345ff6e9c91f/bb3b3afb-22bd-4001-bd3c-74091b9fe131/Genio-510(MT8370)-Block-Diagram_251210-(for-web).png?language=en
---

# MediaTek Genio 510 (MT8370) SoC and Camera Interfaces

~~~{eval-rst}
.. meta::
   :description: Find the MT8370 block diagram and Genio 510 specifications. Check dual 16 MP camera paths, Linux ISP access and pin compatibility with Genio 700.
~~~

**Genio 510 is the MT8370.** It has six CPU cores, two image signal processors (ISPs) and a 3.2 TOPS neural processing unit (NPU). MediaTek lists two 16 MP sensors at 30 fps each. Before choosing it for a Linux camera terminal, confirm that the intended software image includes the ISP components for those sensors.

For an existing board, the pin-compatible alternative is {doc}`Genio 700 (MT8390) <genio-700>`. Moving to {doc}`Genio 520 (MT8371) </compare/genio-510-vs-520>` changes the chip footprint and the published camera modes.

## MT8370 block diagram

~~~{figure} https://cdn.embedsbc.com/docs/knowledge/processors/mediatek/genio-510/official-block-diagram.webp
:alt: Genio 510 block diagram showing the Cortex-A78 and Cortex-A55 clusters, dual camera inputs, image processing, memory, display and external connectivity.
:class: soc-architecture
:target: https://cdn.embedsbc.com/docs/knowledge/processors/mediatek/genio-510/official-block-diagram.webp

[MediaTek Genio 510 block diagram](https://genio.mediatek.com/genio-510). Trace the camera receivers and processing blocks separately. Companion connectivity components require their own board connections.
~~~

## Genio 510 specifications

| Subsystem | Published MT8370 capability | Check before committing to a board |
| --- | --- | --- |
| CPU and GPU | 2 × Cortex-A78 and 4 × Cortex-A55 at 2.0 GHz, Mali-G57 MC2 at 950 MHz | Measure CPU preprocessing and preview rendering together. |
| Inference and audio | Fifth-generation NPU rated at 3.2 TOPS, HiFi 5 audio DSP | Identify the runtime and firmware used by each workload. |
| Memory and storage | 32-bit or 64-bit LPDDR4X-3733 up to 8 GB, eMMC 5.1, SD 3.0 and SPI NOR | Check the fitted bus width and memory reserved by firmware. |
| Capture | Two four-lane MIPI CSI-2 inputs, up to eight 1080p30 streams through virtual channels | Map each source to a receiver, channel and capture node. |
| Image processing | Two ISPs, one 32 MP30 camera or two 16 MP30 cameras | Confirm simultaneous sensor modes, tuning and output formats. |
| Video | H.264, H.265, VP9 and AV1 decode up to 4K60. H.264 and H.265 encode up to 4K30. | Test the required number of recording sessions. |
| Display | Dual output up to 4K60 plus 4K30. Interfaces include DSI, eDP, DP and HDMI. | Verify the actual pair of outputs with camera preview active. |
| High-speed I/O | PCIe Gen2 ×1 root complex, one USB 3.2 Gen 1, two USB 2.0 and one Gigabit Ethernet MAC with TSN | Trace the PHY and connector for each required link. |
| Package | 15 × 15 mm VFBGA, 0.4 mm ball pitch | Match the ball map and junction temperature grade to the assembly. |

The [MT8370 product specifications and FAQ](https://genio.mediatek.com/genio-510) give the individual limits. The [manufacturer factsheet, page 2](https://genio.mediatek.com/download/c3dc0dd4-23f6-4253-83b6-1725e2961c6b#page=2) shows the architecture.

## Can eight camera streams use the two ISPs?

Eight virtual-channel streams describe a transport configuration. The published dual-camera ISP mode covers two processed inputs. A design that receives eight streams needs a plan for what happens to each one. Distinguish sensors sending Bayer data from sources that supply images already processed elsewhere.

Consider two Bayer cameras for inspection and a third source that sends YUV for diagnostics. Start by drawing the following routes. The third route is a requirement to investigate.

| Source | Required output | Evidence to collect |
| --- | --- | --- |
| A and B | Independent processed previews with exposure control | Apply different exposure settings to the two sensors. Verify the effect on the correct output and save frame IDs. |
| C | A YUV diagnostic stream saved without additional ISP work | Identify the shared receiver or bridge, virtual channel and DMA route. Verify capture while A and B continue. |

Two direct CSI connections already occupy both physical receivers. Adding C requires a compatible shared transport or another interface. Use the {doc}`CSI-2 virtual channel guide </guides/linux/csi2-virtual-channels>` to check routing and the {ref}`camera bandwidth calculator <camera-budget>` to check the shared link.

## Linux support for ISP and inference

For **IoT Yocto v26.0**, MediaTek excludes ISP support for RAW and YUV sensors on Genio 510 from the public build configuration. The same release lists CPU execution for ONNX Runtime on this processor. These constraints apply to that build and runtime. A different inference backend needs its own placement report. [IoT Yocto v26.0 release notes](https://genio.mediatek.com/doc/iot-yocto/latest/sw/yocto/release-notes/iot-yocto-v26.0-release-note.html)

1. Record the board support package (BSP), build configuration, sensor drivers and tuning files. Confirm access to the processing stack before scheduling camera tests.
2. Follow the {doc}`Linux media graph </guides/linux/v4l2-media-graph>` from each sensor to its output. Save the format and frame count with each route.
3. Add inference using the same inputs. Inspect {doc}`operator placement </guides/edge-ai/diagnose-cpu-fallback-edge-inference>` and measure capture-to-result latency for each camera. Repeat with recording active.

If the problem is CPU time spent preparing inputs, compare the two extra application cores on the {doc}`Genio 700 <genio-700>`. If the required ISP software is unavailable, check that dependency first. The same public-build exclusion applies to both chips.
