---
content_updated: "2026-12-24"
soc_updated: "2026-11-30"
soc_summary: Cortex-A78 and Cortex-A55, a single ISP, and a 9-TOPS NPU for embedded IoT.
---

# MediaTek Genio 520 (MT8371) Specifications, Block Diagram and SDK

```{eval-rst}
.. meta::
   :description: MediaTek Genio 520 (MT8371) specs & diagram: 6 nm 2×A78+6×A55, 9 TOPS NPU, single 16 MP ISP, 16 GB LPDDR5X, 2035 longevity, MT8370/MT8371LV & Linux SDK.
```

The MediaTek **Genio 520 (MT8371)** is a 6 nm embedded IoT SoC with **2 × Cortex-A78 + 6 × Cortex-A55**, a **9 TOPS NPU** (up to 10 TOPS platform), **up to 16 GB LPDDR5X**, UFS 3.1 and longevity through **2035**. Its single 16 MP30 ISP is the main constraint when weighing the 520 against the pin-compatible {doc}`Genio 720 <genio-720>`.

[Official Genio 520 Specs](https://genio.mediatek.com/genio-520) · [IoT Yocto v26.0 Notes](https://genio.mediatek.com/doc/iot-yocto/latest/sw/yocto/release-notes/iot-yocto-v26.0-release-note.html) · [Ubuntu 24.04 Images](https://ubuntu.com/download/mediatek-genio) · {doc}`Genio 520 vs. 720 </compare/genio-520-vs-720>` · {doc}`Genio 510 vs. 520 </compare/genio-510-vs-520>`

## Which Genio chip is MT8371?

The [Genio 520 product page](https://genio.mediatek.com/genio-520) identifies the processor as **MT8371**. The suffix matters when approving a substitute.

| Marking or document entry | What to check |
| --- | --- |
| MT8370 | This is {doc}`Genio 510 <genio-510>`. Its footprint differs from the 520. Review the {doc}`510 to 520 migration checklist </compare/genio-510-vs-520>` before changing the board. |
| MT8371LV | This is {doc}`Genio 420 <genio-420>`. It shares the 520 pinout and lists a 6.2 TOPS NPU. |
| MT8371 in a Linux support table | [IoT Yocto v26.0](https://genio.mediatek.com/doc/iot-yocto/latest/sw/yocto/release-notes/iot-yocto-v26.0-release-note.html) groups 420 and 520 under MT8371. Match the physical ordering code to the assembly record before reporting a benchmark. |

## Specifications

| Subsystem | MediaTek published specification |
| --- | --- |
| CPU | 2 Cortex-A78 + 6 Cortex-A55. Consumer clocks 2.2 / 2.0 GHz and industrial clocks 2.0 / 1.8 GHz, respectively |
| GPU | Arm Mali-G57 MC2 at 880 MHz, with OpenGL ES 3.2, Vulkan 1.1 and OpenCL 2.2 |
| NPU | 9 TOPS from the eighth-generation MediaTek NPU (MDLA5.3). Total platform accelerator rating up to 10 TOPS |
| DRAM | 32-bit LPDDR4X-4266 up to 8 GB or LPDDR5(X)-6400 up to 16 GB |
| Storage | eMMC 5.1, two-lane UFS 3.1, SD 3.0 and SPI NOR |
| Camera interfaces | Two four-lane MIPI CSI interfaces. MediaTek lists up to six 1080p30 streams through virtual channels |
| ISP | One ISP. The published mode is one 16 MP camera at 30 fps. MediaTek lists no ISP HDR support |
| Video | H.264, H.265 and VP9 decode up to 4K60. H.264 and H.265 encode up to 4K30 |
| Display | Up to 5K60 ultrawide on one display or two 2.5K60 outputs. MIPI DSI/LVDS, eDP and a DP/eDP interface sharing resources with USB 3.2 |
| Expansion and networking | PCIe 2.0 x1, three USB 2.0 host ports, two USB 3.2 Gen 1 interfaces and one GbE MAC with TSN |
| Audio and serial | I²S, PDM and PCM audio; four UARTs, nine I²C interfaces, six SPI masters and three PWM outputs |
| Wireless | Wi-Fi 6 1×1 or Wi-Fi 6E 2×2 and Bluetooth 5.3 through the documented companion RF options. Check OS enablement |
| Security | TrustZone, secure boot, hardware cryptography and random-number generation. Check the algorithm support in the selected OS release |
| Package and junction temperature | VFBGA 13.8 × 11.8 × 0.9 mm, 0.4 mm pitch. Consumer −20°C to +95°C; industrial −40°C to +105°C |
| Lifecycle | MediaTek's published longevity schedule lists availability through 2035 |

[MediaTek Genio 520 specifications and FAQ](https://genio.mediatek.com/genio-520) · [MediaTek IoT longevity program](https://www.mediatek.com/iot-longevity)

## Architecture and official block diagram

```{figure} https://cdn.embedsbc.com/docs/knowledge/processors/mediatek/genio-520/official-block-diagram.webp
:alt: MediaTek MT8371 Genio 520 block diagram and companion connectivity interfaces
:class: soc-architecture
:target: https://cdn.embedsbc.com/docs/knowledge/processors/mediatek/genio-520/official-block-diagram.webp

Genio 520 functional blocks and interfaces. Source: [MediaTek Genio 520 product page](https://genio.mediatek.com/genio-520). The diagram also shows companion connectivity components.
```

## Genio 720 vs. Genio 520

For a single 16 MP30 camera, include the {doc}`Genio 420 <genio-420>` in the first test. Keep sensor mode, model precision and display timing fixed. If both builds meet the deadline, compare assembled cost and power at that operating point. Recheck memory training and device identification for the MT8371LV variant. See the {doc}`three-way carrier comparison </compare/genio-420-vs-520-vs-720>`.

The single ISP sets the scope of the published processed-camera path. If the design also needs an independent raw stream, confirm that the receiver, device tree and capture stack expose it in the chosen image. Log negotiated formats, per-stream frame counts and processed output when both requests run together.

Use the {doc}`dual-camera selection and validation guide </compare/genio-520-vs-720>` for the combined comparison.

## Manufacturer-stated target applications

MediaTek lists industrial automation and inspection, smart retail, home devices, enterprise display and smart-city systems. For an HMI or vision design, verify concurrent display output, camera capture, encode throughput and model latency at the intended temperature grade. [MediaTek Genio 520 applications](https://genio.mediatek.com/genio-520#applications)

## Software support

MediaTek lists Genio 520 in its Android 16 release notes and documents Yocto support. Canonical opened early access to Ubuntu 24.04 LTS for Genio 520 and 720 in April 2026. Check the image's release status, accelerator support and peripheral coverage for the intended software stack. [MediaTek Android 16 release notes](https://genio.mediatek.com/doc/android/sw/android/release-notes/iot-android-v16-release-note.html) · [Canonical early-access announcement](https://canonical.com/blog/canonical-expands-ubuntu-support-to-next-generation-mediatek-genio-520-and-720-platforms) · [Canonical image downloads](https://ubuntu.com/download/mediatek-genio) · [MediaTek IoT AI Hub](https://genio.mediatek.com/doc/iot-aihub/ai_hub/overview.html)
