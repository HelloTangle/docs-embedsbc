---
content_updated: "2026-12-13"
soc_updated: "2026-12-13"
soc_summary: "Six CPU cores and a 5.1 TOPS NPU for displays and camera workloads with release-specific ISP support."
soc_diagram_source: https://genio.mediatek.com/getContentAsset/9e877866-1964-411f-ae81-91b60bb4ba9a/bb3b3afb-22bd-4001-bd3c-74091b9fe131/Genio-360(MT8366)-Genio-360P(MT8367)-Block-Diagram_260102-(for-web).png?language=en
---

# MediaTek Genio 360 (MT8366)

~~~{eval-rst}
.. meta::
   :description: Genio 360 MT8366 CPU, memory, camera and display specifications, with a Linux checklist for YUV capture, RAW output and ISP support in IoT Yocto v26.0.
~~~

Genio 360 pairs six Arm CPU cores with a 5.1 TOPS NPU. For an embedded Linux camera, the first selection question is where the image becomes usable YUV. A camera delivering YUV can fit the documented IoT Yocto v26.0 path. A Bayer sensor that needs on-chip processing requires evidence of an enabled ISP pipeline on the chosen release.

~~~{figure} https://cdn.embedsbc.com/docs/knowledge/processors/mediatek/genio-360/official-block-diagram.webp
:alt: Shared MT8366 and MT8367 block diagram showing the CPU variants, image processing, memory and display interfaces.
:class: soc-architecture
:target: https://cdn.embedsbc.com/docs/knowledge/processors/mediatek/genio-360/official-block-diagram.webp

Read the MT8366 configuration for Genio 360. MediaTek publishes one diagram for both variants. [MediaTek block diagram](https://genio.mediatek.com/genio-360).
~~~

## Genio 360 specifications

| Subsystem | MT8366 capability |
| --- | --- |
| CPU | 1 × Cortex-A76 and 5 × Cortex-A55. Consumer cores up to 2.0 GHz, industrial A76 at 1.9 GHz and A55 at 1.7 GHz |
| Graphics and inference | Mali-G57 MC2 and an eighth-generation NPU rated at 5.1 TOPS |
| RAM | Up to 8 GB LPDDR4X at 3733 MT/s in the published Android hardware overview |
| Camera | Single 16 MP30 ISP mode. The family overview also lists up to six FHD30 inputs via virtual channels |
| Display and decode | One 4K60 display or two FHD60 displays. H.264, H.265 and VP9 decode up to 4K30 |
| Expansion | PCIe Gen2, USB 3.2 Gen1 and Gigabit Ethernet MAC with TSN |

[MediaTek hardware and grade table](https://genio.mediatek.com/doc/android/hw/mt8366-soc.html) · [Genio 360 platform specifications](https://genio.mediatek.com/genio-360)

## Which camera paths work on Linux?

MediaTek documents a specific limit in **IoT Yocto v26.0**. Its Genio 360 camera interface accepts YUV data, while RAW capture is limited to a data dump. The ISP processing path is disabled in this release. Recheck the relevant feature table if the software version changes. [IoT Yocto v26.0 camera notes](https://genio.mediatek.com/doc/iot-yocto/latest/sw/yocto/release-notes/iot-yocto-v26.0-release-note.html)

| Incoming data | First check | Evidence before committing |
| --- | --- | --- |
| YUV from a camera with onboard processing | Check bus format, stride and byte order | Save a color chart and verify colors, cropping and frame cadence. |
| Bayer RAW for diagnostics | Match bit packing and Bayer order | Recover a frame with the expected line length and black level. |
| Bayer RAW for live preview | Locate a supported demosaic and color pipeline | Require sustained color output with working exposure control on the intended release. |

A RAW dump confirms transport. To qualify live preview, trace the {doc}`Linux media graph </guides/linux/v4l2-media-graph>` to the node used by the application and measure the age of the displayed frames.

## Budget display buffers separately

A 3840 × 2160 surface at four bytes per pixel uses 31.64 MiB before alignment. Three such buffers require about **94.9 MiB**. Add decoder reference frames, camera buffers and model allocations separately. A 4K30 decoder feeding a 60 Hz display can repeat frames, so count unique timestamps when testing motion.

If capture is stable but preprocessing queues grow, compare the {doc}`Genio 360P <genio-360p>` on the same input sequence. For larger memory configurations, review the {doc}`Genio 420 <genio-420>`.
