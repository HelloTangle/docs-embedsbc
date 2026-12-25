---
content_updated: "2026-12-24"
soc_updated: "2026-11-30"
soc_summary: Cortex-A78 and Cortex-A55, dual ISPs, and a 9-TOPS NPU for embedded IoT.
---

# MediaTek Genio 720 (MT8391) Specifications, Block Diagram and SDK

```{eval-rst}
.. meta::
   :description: MediaTek Genio 720 (MT8391) specs & block diagram: 6 nm 2×A78 + 6×A55, 9 TOPS NPU, dual 16 MP ISPs, 16 GB LPDDR5X, UFS 3.1, 2035 longevity and Yocto/Ubuntu SDK.
```

The MediaTek **Genio 720 (MT8391)** is a 6 nm embedded IoT SoC pairing **2 × Cortex-A78 + 6 × Cortex-A55**, a **9 TOPS NPU** (up to 10 TOPS platform), **up to 16 GB LPDDR5X**, UFS 3.1 and longevity through **2035**. Two ISPs (up to 2 × 16 MP30 or 1 × 32 MP30) distinguish the 720 from the pin-compatible {doc}`Genio 520 <genio-520>` when both camera streams need image processing.

[Official Genio 720 Specs](https://genio.mediatek.com/genio-720) · [IoT Yocto v26.0 Notes](https://genio.mediatek.com/doc/iot-yocto/latest/sw/yocto/release-notes/iot-yocto-v26.0-release-note.html) · [Ubuntu 24.04 Images](https://ubuntu.com/download/mediatek-genio) · {doc}`Genio 720 vs. RK3588 </compare/genio-720-vs-rk3588>` · {doc}`Genio 520 vs. 720 </compare/genio-520-vs-720>` · {doc}`Genio 420 vs. 520 vs. 720 </compare/genio-420-vs-520-vs-720>`

**Can it record both cameras at full ISP resolution?** MediaTek lists dual 16 MP30 imaging and 4K30 H.264/H.265 encoding separately. Confirm the encoder session count and the resolution of each recorded stream before choosing the camera mode. [MT8391 imaging and video specifications](https://genio.mediatek.com/genio-720)

## Specifications

| Subsystem | MediaTek published specification |
| --- | --- |
| CPU | 2 Cortex-A78 + 6 Cortex-A55. Consumer clocks 2.6 / 2.0 GHz and industrial clocks 2.4 / 2.0 GHz, respectively |
| GPU | Arm Mali-G57 MC2 at 1.1 GHz, with OpenGL ES 3.2, Vulkan 1.1 and OpenCL 2.2 |
| NPU | 9 TOPS from the eighth-generation MediaTek NPU (MDLA5.3). Total platform accelerator rating up to 10 TOPS |
| DRAM | 32-bit LPDDR4X-4266 up to 8 GB or LPDDR5(X)-6400 up to 16 GB |
| Storage | eMMC 5.1, two-lane UFS 3.1, SD 3.0 and SPI NOR |
| Camera interfaces | Two four-lane MIPI CSI interfaces. MediaTek lists up to six 1080p30 streams through virtual channels |
| ISP | Two ISPs. Published modes are one 32 MP camera or two 16 MP cameras, at 30 fps each. MediaTek lists no ISP HDR support |
| Video | H.264, H.265 and VP9 decode up to 4K60. H.264 and H.265 encode up to 4K30 |
| Display | Up to 5K60 ultrawide on one display or two 2.5K60 outputs. MIPI DSI/LVDS, eDP and a DP/eDP interface sharing resources with USB 3.2 |
| Expansion and networking | PCIe 2.0 x1, three USB 2.0 host ports, two USB 3.2 Gen 1 interfaces and one GbE MAC with TSN |
| Audio and serial | I²S, PDM and PCM audio; four UARTs, nine I²C interfaces, six SPI masters and three PWM outputs |
| Wireless | Wi-Fi 6 1×1 or Wi-Fi 6E 2×2 and Bluetooth 5.3 through the documented companion RF options. Check OS enablement |
| Security | TrustZone, secure boot, hardware cryptography and random-number generation. Check the algorithm support in the selected OS release |
| Package and junction temperature | VFBGA 13.8 × 11.8 × 0.9 mm, 0.4 mm pitch. Consumer −20°C to +95°C; industrial −40°C to +105°C |
| Lifecycle | MediaTek's published longevity schedule lists availability through 2035 |

[MediaTek Genio 720 specifications and FAQ](https://genio.mediatek.com/genio-720) · [MediaTek IoT longevity program](https://www.mediatek.com/iot-longevity)

## Architecture and official block diagram

```{figure} https://cdn.embedsbc.com/docs/knowledge/processors/mediatek/genio-720/official-block-diagram.webp
:alt: MediaTek MT8391 Genio 720 block diagram and companion connectivity interfaces
:class: soc-architecture
:target: https://cdn.embedsbc.com/docs/knowledge/processors/mediatek/genio-720/official-block-diagram.webp

Genio 720 functional blocks and interfaces. Source: [MediaTek Genio 720 product page](https://genio.mediatek.com/genio-720). The diagram also shows companion connectivity components.
```

## Can Genio 720 replace Genio 700 on the same board?

**Genio 700 (MT8390) and 720 (MT8391) require different chip footprints.** The [Genio 700 FAQ](https://genio.mediatek.com/genio-700) explicitly rules out a pin-for-pin substitution. A module-based design needs a separate connector review.

Both parts list two ISPs and a dual 16 MP30 mode. The larger differences for a camera terminal may appear elsewhere. The {doc}`700 <genio-700>` lists 4K60 plus 4K30 for dual display, while the [720 specifications](https://genio.mediatek.com/genio-720) list two 2.5K60 outputs. Check both installed screens before carrying a dual-4K requirement into the redesign.

For an inference comparison, the [v26.0 Yocto release notes](https://genio.mediatek.com/doc/iot-yocto/latest/sw/yocto/release-notes/iot-yocto-v26.0-release-note.html) list ONNX Runtime NPU acceleration on the 720 and CPU execution on the 700. Save the actual execution provider and operator assignments with each result. A runtime change alone can alter the benchmark.

## Genio 720 vs. Genio 520

When specifying a common carrier for the {doc}`420, 520 and 720 </compare/genio-420-vs-520-vs-720>`, reserve independent sensor control, reset and clock routes for the dual-camera assembly. Verify that either sensor can restart while the other continues to stream. All three chips list two four-lane CSI inputs, but the 720 has the dual 16 MP30 ISP mode.

For two processed outputs, use the {doc}`520 vs. 720 camera routing guide </compare/genio-520-vs-720>` to check each sensor path.

## Manufacturer-stated target applications

MediaTek lists industrial automation and inspection, smart retail, home devices, enterprise display and smart-city systems. For an HMI or vision design, verify concurrent display output, camera capture, encode throughput and model latency at the intended temperature grade. [MediaTek Genio 720 applications](https://genio.mediatek.com/genio-720#applications)

## Qualify capture and recording on the Linux image

| Decision | Published or documented evidence | Verify on the selected carrier |
| --- | --- | --- |
| Receive two physical links or virtual channels | MediaTek lists two four-lane CSI inputs and up to six 1080p30 virtual-channel streams. | Map receiver, virtual channel and capture node for every enabled source. Save the negotiated format and per-stream frame count. |
| Produce two ISP outputs | Published ISP modes include one 32 MP30 camera or two 16 MP30 cameras. IoT Yocto v26.0 documents a separate P1 bypass path for 4K30 or 4K60 YUV422 capture on the EVK. | Exercise both processed outputs with the intended sensors and tuning. A bypass run exercises sensor transport without the ISP processing path. |
| Record while processing | The product page lists up to 4K30 H.264 or H.265 encode. | Check codec, simultaneous session count and retained frames with both cameras, ISP processing and required inference active. Record the BSP version and test duration. |

[MediaTek product specifications](https://genio.mediatek.com/genio-720) · [IoT Yocto v26.0 release notes](https://genio.mediatek.com/doc/iot-yocto/latest/sw/yocto/release-notes/iot-yocto-v26.0-release-note.html)

Use the {doc}`camera interface comparison </compare/mipi-csi-2-vs-usb-vs-gige-cameras>` if the carrier will also use USB or Ethernet acquisition, and the {doc}`vision acceptance checklist </guides/linux/embedded-vision-acceptance-checklist>` for concurrent runs.

### Worked example for two 1080p30 recordings

Suppose both ISPs deliver 1920 × 1080 NV12 at 30 fps after scaling. Two streams carry 124.42 million active pixels per second. One capture write and one encoder read per frame require about **373.25 MB/s** before padding, preview and inference. This estimate covers the scaled surfaces only.

For a ten-minute run at exactly 30 fps, expect 18,000 distinct frames per camera. Decode each saved file and compare the frame IDs with the corresponding input log. A total of 36,000 frames across two files can still hide duplicate frames or a stream mix-up. Run the {doc}`concurrent workload test </guides/linux/validate-concurrent-camera-capture-encoding-inference>` with both encoders active and record the actual {doc}`memory traffic </guides/linux/ddr-bandwidth-embedded-vision>`.

## Check recovery on both camera paths

Record the physical input and media route for each camera before disconnect testing. Test whether one source can be brought back without stopping the other ISP output or reopening its recorder. Check the first retained frame and decode the affected segment. If the driver resets shared resources, measure the interruption on both streams. These are board-image checks. See the {doc}`restart boundary comparison </compare/camera-reconnect-stream-vs-pipeline>`.

## Software support

MediaTek lists Genio 720 in its Android 16 release notes and documents Yocto support. Canonical opened early access to Ubuntu 24.04 LTS for Genio 520 and 720 in April 2026. Check the image's release status, accelerator support and peripheral coverage for the intended software stack. [MediaTek Android 16 release notes](https://genio.mediatek.com/doc/android/sw/android/release-notes/iot-android-v16-release-note.html) · [Canonical early-access announcement](https://canonical.com/blog/canonical-expands-ubuntu-support-to-next-generation-mediatek-genio-520-and-720-platforms) · [Canonical image downloads](https://ubuntu.com/download/mediatek-genio) · [MediaTek IoT AI Hub](https://genio.mediatek.com/doc/iot-aihub/ai_hub/overview.html)
