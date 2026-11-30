---
soc_updated: "2026-11-30"
soc_summary: Cortex-A78 and Cortex-A55, a single ISP, and a 9-TOPS NPU for embedded IoT.
---

# MediaTek Genio 520 (MT8371)

```{eval-rst}
.. meta::
   :description: MediaTek Genio 520 MT8371 specifications, official block diagram, CPU bins, camera limits and comparison with Genio 720.
```

The Genio 520 (MT8371) is a 6 nm embedded IoT SoC with eight Arm CPU cores, a Mali GPU and an eighth-generation MediaTek NPU. MediaTek specifies **9 TOPS for the NPU** and **up to 10 TOPS for the platform**. The single ISP is the main constraint for camera designs weighing the 520 against the pin-compatible 720.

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

For the three-way comparison including camera bandwidth, memory and runtime status, see {doc}`Genio Pro 5100 <genio-pro-5100>`.

| Selection criterion | Genio 720 (MT8391) | Genio 520 (MT8371) |
| --- | --- | --- |
| Cortex-A78 maximum clock | 2.6 GHz consumer, 2.4 GHz industrial | 2.2 GHz consumer, 2.0 GHz industrial |
| ISP path | Two ISPs, up to one 32 MP or two 16 MP cameras at 30 fps | One ISP, up to one 16 MP camera at 30 fps |
| NPU and platform ratings | 9 TOPS NPU, up to 10 TOPS platform | 9 TOPS NPU, up to 10 TOPS platform |
| Pin compatibility | Pin-compatible with Genio 520 | Pin-compatible with Genio 720 |

Confirm which streams require the ISP before committing to a multi-camera design. Both variants expose two CSI interfaces, while the 520's published ISP mode supports one 16 MP camera at 30 fps. If the design also needs both SuperSpeed USB and DisplayPort, check how the shared interface can be allocated.

[MediaTek Genio 720 (MT8391) specifications](https://genio.mediatek.com/genio-720) · {doc}`Genio 720 processor profile <genio-720>`

## Manufacturer-stated target applications

MediaTek lists industrial automation and inspection, smart retail, home devices, enterprise display and smart-city systems. For an HMI or vision design, verify concurrent display output, camera capture, encode throughput and model latency at the intended temperature grade. [MediaTek Genio 520 applications](https://genio.mediatek.com/genio-520#applications)

## Software support

MediaTek lists Genio 520 in its Android 16 release notes and documents Yocto support. Canonical opened early access to Ubuntu 24.04 LTS for Genio 520 and 720 in April 2026. Check the image's release status, accelerator support and peripheral coverage for the intended software stack. [MediaTek Android 16 release notes](https://genio.mediatek.com/doc/android/sw/android/release-notes/iot-android-v16-release-note.html) · [Canonical early-access announcement](https://canonical.com/blog/canonical-expands-ubuntu-support-to-next-generation-mediatek-genio-520-and-720-platforms) · [Canonical image downloads](https://ubuntu.com/download/mediatek-genio) · [MediaTek IoT AI Hub](https://genio.mediatek.com/doc/iot-aihub/ai_hub/overview.html)
