---
content_updated: "2026-12-25"
---

# MediaTek Genio 720 vs. Rockchip RK3588

```{eval-rst}
.. meta::
   :description: MediaTek Genio 720 vs. Rockchip RK3588 comparison: 6 nm 9 TOPS NPU, dual 16 MP ISP, UFS 3.1 & 2035 longevity vs. 64-bit LPDDR, PCIe 3.0 ×4 & 8K video.
```

**Short answer:** Choose **MediaTek Genio 720 (MT8391)** when your product requires a published **2035 industrial longevity commitment**, **6 nm** power efficiency, **dual 16 MP30 ISPs**, **UFS 3.1**, **GbE with TSN**, and vendor-backed **IoT Yocto / Ubuntu 24.04 LTS** images. Choose **Rockchip RK3588** when you need a **64-bit LPDDR bus**, **PCIe 3.0 ×4** for NVMe or accelerators, **8K video codecs**, **native 4K60 HDMI input**, dual Gigabit Ethernet, or a broad low-cost SBC and mainline Linux ecosystem.

**Scope.** This comparison uses vendor-published specifications for the base {doc}`MediaTek Genio 720 </processors/mediatek/genio-720>` and {doc}`Rockchip RK3588 </processors/rockchip/rk3588>`. No third-party benchmark scores are included; validate sustained throughput on your target carrier and OS image.

```{figure} https://cdn.embedsbc.com/docs/knowledge/compare/genio-720-vs-rk3588/architecture-paths.webp
:alt: Architecture comparison between MediaTek Genio 720 (6 nm, 9 TOPS NPU, UFS 3.1, dual 16 MP ISP, 2035 longevity) and Rockchip RK3588 (64-bit LPDDR, PCIe 3.0 x4, 6 TOPS NPU, 8K video).
:class: engineering-diagram
:target: https://cdn.embedsbc.com/docs/knowledge/compare/genio-720-vs-rk3588/architecture-paths.webp

MediaTek Genio 720 vs. Rockchip RK3588 architectural trade-offs. Confirm board-level lane routing and software stack coverage before finalizing a carrier.
```

## Specifications at a glance

| Subsystem | MediaTek Genio 720 (MT8391) | Rockchip RK3588 | Engineering implication |
| --- | --- | --- | --- |
| Process and CPU | 6 nm; 2 × Cortex-A78 (2.6 / 2.4 GHz) + 6 × Cortex-A55 (2.0 GHz) | 4 × Cortex-A76 + 4 × Cortex-A55, shared 3 MB L3 cache | Genio 720 uses newer A78 cores on 6 nm; RK3588 brings twice as many big cores for multi-threaded Linux workloads. |
| GPU | Arm Mali-G57 MC2 (1.1 GHz; OpenGL ES 3.2, Vulkan 1.1, OpenCL 2.2) | Arm Mali-G610 MC4 + dedicated 2D engine | RK3588 has a wider GPU and upstream Panthor support; verify userspace graphics drivers on both stacks. |
| NPU | 9 TOPS (MDLA5.3; up to 10 TOPS platform) | 6 TOPS INT8 peak (INT4/INT8/INT16/FP16/BF16/TF32) | Compare compiled operator coverage and p95 latency on ONNX Runtime / MediaTek AI Hub vs. RKNN-Toolkit2 or Rocket/Teflon. |
| Memory bus | 32-bit LPDDR4X-4266 (up to 8 GB) or LPDDR5(X)-6400 (up to 16 GB) | 64-bit LPDDR4, LPDDR4X, or LPDDR5 (four 16-bit channels) | RK3588's 64-bit bus gives higher aggregate bandwidth headroom for multi-stream 4K/8K video and simultaneous inference. |
| Primary storage | eMMC 5.1, two-lane **UFS 3.1**, SD 3.0, SPI NOR | eMMC 5.1 (HS400), SDIO 3.0, NVMe via PCIe 3.0, SATA 3.0 | Genio 720 delivers high-speed flash via onboard UFS 3.1 without spending PCIe lanes; RK3588 excels at M.2 NVMe and SATA arrays. |
| PCIe expansion | PCIe 2.0 ×1 | **Four PCIe 3.0 lanes** (×4, 2×2, or 4×1) + three PCIe 2.0 / SATA 3.0 combo ports | RK3588 handles multi-gigabit NVMe or discrete PCIe accelerators; Genio 720's single Gen2 lane caps external PCIe at 500 MB/s per direction. |
| Camera and ISP | Two 4-lane MIPI CSI-2 (up to six 1080p30 VCs); **dual 16 MP30 ISPs** (or 1 × 32 MP30; no ISP HDR listed) | Multiple MIPI CSI-2 configs + DVP + **4K60 HDMI 2.0 input**; 48 MP ISP with HDR and 3DNR | Genio 720 explicitly separates two 16 MP30 ISP pipes; RK3588 adds hardware ISP HDR and native HDMI capture. |
| Video codecs | Decode 4K60 (H.264/H.265/VP9); Encode 4K30 (H.264/H.265) | Decode **8K60** (H.265/VP9/AVS2), 8K30 H.264, 4K60 AV1; Encode **8K30** (H.264/H.265) | Choose RK3588 for multi-stream 4K60 recording, 8K signage, or AV1 hardware decode. |
| Display outputs | Up to 5K60 ultrawide or dual 2.5K60 (MIPI DSI/LVDS, eDP, DP/eDP shared with USB 3.2) | Dual HDMI 2.1 / eDP combo, MIPI DSI, DP over USB-C | RK3588 supports higher multi-display resolutions; check shared USB-C/DP pinmux on both platforms. |
| Networking | 1 × GbE MAC with **TSN**; documented Wi-Fi 6/6E + BT 5.3 companion RF | 2 × RGMII Gigabit Ethernet | Choose Genio 720 for TSN timing or turnkey companion wireless; choose RK3588 for dual wired Ethernet gateways. |
| Temperature and lifecycle | Industrial grade **−40°C to +105°C**; published longevity through **2035** | Commercial/industrial grades depend on ordering code and vendor datasheet | Genio 720 publishes a clear public 10-year longevity commitment and explicit industrial temperature spec. |

[MediaTek Genio 720 specifications](https://genio.mediatek.com/genio-720) · [MediaTek IoT longevity program](https://www.mediatek.com/iot-longevity) · [Rockchip RK3588 brief datasheet v1.0](https://www.rock-chips.com/uploads/pdf/2022.8.26/191/Rockchip%20RK3588%20Brief%20Datasheet%20V1.0_20250828.pdf)

## Where each platform wins

### 1. Memory bandwidth vs. storage and PCIe topology

Genio 720 uses a **32-bit LPDDR5(X)-6400** bus (theoretical peak ~25.6 GB/s) and pairs it with **two-lane UFS 3.1** so high-speed flash storage does not consume its single **PCIe 2.0 ×1** lane. That keeps board routing compact and BOM cost predictable for smart-retail terminals, industrial HMIs and dual-camera kiosks.

RK3588's **64-bit LPDDR4X/LPDDR5** interface doubles bus width, and its **four PCIe 3.0 lanes** plus **three PCIe 2.0 / SATA 3.0 combo ports** support simultaneous M.2 NVMe recording, multi-port NICs, or discrete AI/capture cards. Use the {doc}`PCIe bandwidth calculator </guides/linux/pcie-bandwidth-embedded-ai>` and {doc}`DDR bandwidth guide </guides/linux/ddr-bandwidth-embedded-vision>` when combining multiple 4K streams with local storage.

### 2. Dual-camera ISP vs. 8K video and HDMI capture

On Genio 720, MediaTek explicitly documents **two ISPs** supporting two 16 MP30 streams simultaneously, alongside a 4K30 H.264/H.265 encoder and no ISP HDR listed on the product page. On RK3588, the 48 MP ISP lists HDR and 3DNR, video encoding scales to **8K30**, AV1 decode runs up to **4K60**, and a dedicated **HDMI 2.0 receiver** accepts up to 4K60 external video directly without a USB capture bridge.

### 3. NPU runtime and Linux lifecycle

Genio 720 targets enterprise and industrial rollouts with **IoT Yocto (v26.0)**, **Android 16**, **Canonical Ubuntu 24.04 LTS** early-access images, and **ONNX Runtime NPU acceleration** via MediaTek's IoT AI Hub, backed by a published **2035** longevity schedule.

RK3588 offers two distinct Linux paths: Rockchip's vendor BSP (full RKNN-Toolkit2, multi-camera ISP tuning, and 8K codecs) or an increasingly capable **mainline Linux** stack (Linux 6.10 Panthor GPU, Linux 7.0 stateless H.264/HEVC decode and CSI-2 capture, plus upstream Rocket NPU + Mesa Teflon). See the {doc}`RK3588 mainline Linux support matrix </guides/linux/rk3588-mainline-linux-support>` before committing to an upstream kernel.

## Worked example: dual 1080p30 vision recorder with local inference

Consider an industrial inspection terminal running two 1080p30 NV12 cameras, H.265 recording, and INT8 object detection:

1. **Raw memory traffic:** Two 1080p30 NV12 streams carry `1920 × 1080 × 1.5 × 30 × 2 ≈ 186.6 MB/s` per pass. One ISP write plus one encoder read requires **~373 MB/s** before display preview and NPU tensor reads — comfortably within both Genio 720's 32-bit LPDDR5X and RK3588's 64-bit LPDDR.
2. **Storage write path:** Recording both compressed streams at 12 Mbps each writes ~3 MB/s sustained, or ~259 GB/day. On Genio 720, onboard **UFS 3.1** absorbs this without touching the PCIe 2.0 ×1 lane; check wear with the {doc}`UFS health guide </guides/storage/ufs-health-on-linux>` and {ref}`storage endurance calculator <storage-endurance-budget>`. On RK3588, a PCIe 3.0 ×4 M.2 NVMe SSD provides ample margin even if you expand to four 4K streams.
3. **Thermal & RAM headroom:** Estimate peak model-load plus capture buffers with the {ref}`edge AI RAM calculator <edge-ai-ram-budget>`, and verify sustained clocks in your enclosure using the {doc}`thermal throttling guide </guides/linux/sbc-thermal-throttling>`.

## Verify both platforms on the target Linux image

Run the same acceptance commands on your Genio 720 EVK/SoM and RK3588 board to record negotiated storage, PCIe, display, and accelerator states:

```sh
uname -r
lsblk -o NAME,TRAN,MODEL,SIZE
sudo lspci -vv 2>/dev/null | grep -E '^[0-9a-f]|LnkCap:|LnkSta:'
v4l2-ctl --list-devices
ethtool -T eth0 2>/dev/null
```

- **Genio 720:** Confirm both ISP pipelines under active recording (not only P1 bypass), verify ONNX Runtime execution provider placement, and check TSN hardware timestamping via `ethtool -T`.
- **RK3588:** Confirm the negotiated PCIe 3.0 link width (`LnkSta`), check whether inference runs on RKNN or upstream `/dev/accel/accel0` (Rocket/Teflon) without CPU fallback, and verify hardware video encode/decode load.

## When to pick which

- **Choose MediaTek Genio 720** if you need a published **2035** supply horizon, **−40°C to +105°C** industrial rating, **UFS 3.1**, **TSN**, **dual 16 MP30 ISPs**, or vendor-supported Yocto and Ubuntu 24.04 LTS images in a 6 nm power envelope.
- **Choose Rockchip RK3588** if you need **PCIe 3.0 ×4** NVMe/accelerator expansion, **64-bit memory bandwidth**, **8K codecs / 4K60 AV1 decode**, **native HDMI 2.0 input**, dual wired GbE, or broad third-party SBC availability.

## Related comparisons and guides

- {doc}`MediaTek Genio 720 profile </processors/mediatek/genio-720>` · {doc}`Rockchip RK3588 profile </processors/rockchip/rk3588>`
- {doc}`Genio 520 vs. Genio 720 </compare/genio-520-vs-720>` · {doc}`RK3588 vs. i.MX 95 </compare/rk3588-vs-imx95>` · {doc}`RK3588 vs. RK3576 </compare/rk3588-vs-rk3576>`
- {doc}`Embedded Linux Engineering Calculators </guides/calculators>` · {doc}`Diagnose CPU fallback in edge inference </guides/edge-ai/diagnose-cpu-fallback-edge-inference>`
