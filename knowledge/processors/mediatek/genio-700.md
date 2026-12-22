---
content_updated: "2026-12-23"
soc_updated: "2026-12-23"
soc_summary: "Eight Arm cores, a 4 TOPS NPU and two display outputs. Compare memory width and scanout traffic before reusing a Genio 510 board."
soc_diagram_source: https://genio.mediatek.com/getContentAsset/a8955ae2-03e3-497e-a2d8-58b0bbb3da5b/bb3b3afb-22bd-4001-bd3c-74091b9fe131/Genio-700(MT8390)-Block-Diagram_251210-(for-web).png?language=en
---

# MediaTek Genio 700 (MT8390) SoC and Display Limits

~~~{eval-rst}
.. meta::
   :description: Check the MT8390 block diagram, Genio 700 dual 4K display limits, LPDDR4X bandwidth and Linux support before upgrading a Genio 510 design.
~~~

**Genio 700 (MT8390)** is an eight-core processor with dual ISPs and a 4 TOPS NPU. Its published dual-display limit is **4K60 plus 4K30**. If the second screen must also run at 4K60, obtain evidence for that exact mode before choosing the processor.

MediaTek specifies pin compatibility with the {doc}`Genio 510 <genio-510>`. The {doc}`Genio 720 <genio-720>` uses a different pinout. Check the assembly drawing before reusing a layout.

## MT8390 block diagram

~~~{figure} https://cdn.embedsbc.com/docs/knowledge/processors/mediatek/genio-700/official-block-diagram.webp
:alt: Genio 700 processor architecture with two Cortex-A78 cores, six Cortex-A55 cores, GPU, NPU, dual ISP, display outputs, memory and peripheral connections.
:class: soc-architecture
:target: https://cdn.embedsbc.com/docs/knowledge/processors/mediatek/genio-700/official-block-diagram.webp

[MediaTek Genio 700 architecture](https://genio.mediatek.com/genio-700). The display controller, video decoder and memory interface impose different limits on a dual-screen application.
~~~

## Genio 700 specifications

| Subsystem | Published MT8390 capability |
| --- | --- |
| CPU | 2 × Cortex-A78 at 2.2 GHz and 6 × Cortex-A55 at 2.0 GHz |
| Graphics and audio | Mali-G57 MC3 at 950 MHz and HiFi 5 audio DSP |
| Inference | Fifth-generation NPU rated at 4 TOPS |
| Memory | 32-bit or 64-bit LPDDR4X-3733, up to 8 GB |
| Storage | eMMC 5.1, SD 3.0 and SPI NOR |
| Camera and ISP | Two four-lane MIPI CSI-2 receivers and two ISPs. One 32 MP30 camera or two 16 MP30 cameras. |
| Video | H.264, H.265, VP9 and AV1 decode. The specification table lists up to 4K75, while the diagram shows 4K60. H.264 and H.265 encode up to 4K30. |
| Display interfaces | Two four-lane DSI links, two-lane eDP 1.2, four-lane DP 1.4 and HDMI 2.0 |
| Expansion | PCIe Gen2 ×1 root complex, one USB 3.2 Gen 1, two USB 2.0 and one Gigabit Ethernet MAC with TSN |
| Package and temperature | 15 × 15 mm VFBGA with 0.4 mm pitch. Consumer junction range −20 to 95 °C, industrial −40 to 105 °C. |

The [Genio 700 specification table and FAQ](https://genio.mediatek.com/genio-700) both identify the GPU as MC3. A short graphics highlight on the same page says MC2. The table above follows the detailed specification and the explicit 510/700 comparison. Confirm the fitted part and graphics driver when collecting performance data. See also the [MT8390 factsheet](https://genio.mediatek.com/download/e0930595-8391-4ae0-8b1f-c8a0f408eb3b#page=2).

### Does 4K75 decoding mean a 75 Hz display?

No. The [manufacturer factsheet](https://genio.mediatek.com/download/e0930595-8391-4ae0-8b1f-c8a0f408eb3b#page=2) labels the decoder **4K60** in the diagram and lists **4K75** in the video specifications. The published single-display maximum is **4K60**.

For a source above 60 fps, request the supported codec, profile, bit depth and bitrate for the selected software release. Test a clip with numbered frames, count frames leaving the decoder without a display sink, then count distinct frames presented with the display attached. A 60 Hz screen can show at most 60 distinct full frames per second even when the decoder delivers more.

## How much memory bandwidth do two 4K screens need?

Assume two independently composed 3840 × 2160 images stored in 32-bit buffers. One screen refreshes at 60 Hz and the other at 30 Hz. For linear, tightly packed surfaces, each complete read transfers 33,177,600 bytes.

| Operation | Full-frame passes per second | Estimated traffic |
| --- | ---: | ---: |
| Main screen reads | 60 | 1,990.656 MB/s |
| Second screen reads | 30 | 995.328 MB/s |
| Combined scanout | 90 | 2,985.984 MB/s |
| Optional full redraw of both output buffers at every refresh | 90 additional writes | 2,985.984 MB/s more |

With full redraws, the two reads and their corresponding output writes require about **5.97 GB/s** before the compositor reads any source textures. A static second screen can avoid many redraws while its controller continues to scan out the same buffer.

At 3,733 MT/s, a 32-bit memory interface has a theoretical peak of 14.932 GB/s. A 64-bit interface doubles that figure to 29.864 GB/s. The example consumes about 40% or 20% of those respective peaks. Actual available bandwidth depends on the running memory rate, traffic pattern and other clients. These are arithmetic estimates. Confirm the fitted width even when both boards advertise 8 GB of RAM.

Use the {ref}`display calculator <display-calculator>` for each panel and the {ref}`DDR traffic calculator <ddr-budget>` to include camera and decoder buffers. If the application drops frames, repeat with the second output enabled but its contents frozen. Then turn the output off. Those two changes help separate composition work from continuous scanout.

## What changes when upgrading from Genio 510?

The 700 adds two Cortex-A55 cores and raises the published A78 clock, GPU configuration and NPU rating. Both chips list the same dual 16 MP30 ISP mode and the same maximum dual-display combination. Choose a test that can identify the limiting stage.

| Observed problem | First comparison on the same workload |
| --- | --- |
| Input preprocessing queues grow | Compare CPU time per frame and queue depth with the same worker count, then retune concurrency. |
| UI stalls only while both screens redraw | Compare GPU frame time, memory rate and extra buffer copies before attributing the stall to core count. |
| Model throughput stays unchanged | Verify which execution provider ran each operator and time transfers separately. |
| A second camera fails to open | Compare the sensor, receiver and ISP routes in the actual BSP before changing chips. |

## Which Linux image should you qualify?

[IoT Yocto v26.0](https://genio.mediatek.com/doc/iot-yocto/latest/sw/yocto/release-notes/iot-yocto-v26.0-release-note.html) lists the 510 and 700 in the same platform family. Its public build excludes ISP support for RAW and YUV sensors on both parts, and ONNX Runtime uses the CPU on both. For a camera product, identify the available ISP build and accelerator backend before assigning a performance target.

Keep the firmware, DRAM configuration and image revision with the test log. Run a cold boot, a display reconnect and a sustained two-screen workload. Use the {doc}`video decode checks </guides/linux/verify-hardware-video-decoding>` to distinguish decoder performance from the refresh rate actually delivered to the displays.
