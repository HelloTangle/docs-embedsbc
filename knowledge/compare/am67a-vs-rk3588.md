---
content_updated: "2026-12-26"
---

# TI AM67A vs. Rockchip RK3588

```{eval-rst}
.. meta::
   :description: TI AM67A vs. Rockchip RK3588 comparison: 4x CSI-2, RGB-IR/DMPAC, R5F domains & inline ECC vs. 64-bit LPDDR, PCIe 3.0 x4, 8K video & 6 TOPS NPU.
```

**Short answer:** Choose **TI AM67A (AM67A94 / AM67A74)** when your industrial vision or robotics system needs **four direct four-lane MIPI CSI-2 receivers**, **LPDDR4 with inline ECC**, **Cortex-R5F domain partitioning** (MCU, device-management and run-time management cores), **four CAN FD controllers**, or **RGB-IR / DMPAC stereo-depth hardware**. Choose **Rockchip RK3588** when you need higher **Linux CPU throughput (4×A76 + 4×A55)**, a **64-bit LPDDR bus**, **PCIe 3.0 ×4** expansion, **8K video codecs**, **native 4K60 HDMI input**, or a broad low-cost SBC and mainline Linux ecosystem.

**Scope.** This comparison uses vendor-published specifications for the {doc}`TI AM67A </processors/ti/am67a>` (SPRSPA3B) and {doc}`Rockchip RK3588 </processors/rockchip/rk3588>` (Brief Datasheet v1.0). Confirm the exact AM67A ordering code (AM67A94 includes the 3D GPU; AM67A74 omits it) and board-level lane routing before design-in.

```{figure} https://cdn.embedsbc.com/docs/knowledge/compare/am67a-vs-rk3588/architecture-paths.webp
:alt: Architecture comparison between TI AM67A (4x Cortex-A53 + 3x R5F, 4x CSI-2, 4 TOPS C7x/MMA, inline ECC, RGB-IR/DMPAC) and Rockchip RK3588 (4x A76 + 4x A55, 64-bit LPDDR, 6 TOPS NPU, 8K codecs, PCIe 3.0 x4).
:class: engineering-diagram
:target: https://cdn.embedsbc.com/docs/knowledge/compare/am67a-vs-rk3588/architecture-paths.webp

TI AM67A vs. Rockchip RK3588 architectural trade-offs. Verify SerDes muxing on AM67A and PCIe/SATA combo lane allocation on RK3588 before finalizing a carrier.
```

## Specifications at a glance

| Subsystem | TI AM67A (AM67A94 / AM67A74) | Rockchip RK3588 | Engineering implication |
| --- | --- | --- | --- |
| Application CPU | 4 × Cortex-A53 (1.25 GHz grade J; 1.4 GHz grade K) | 4 × Cortex-A76 + 4 × Cortex-A55, shared 3 MB L3 | RK3588 delivers substantially higher general-purpose Linux compute for host-side vision, UI, and containers. |
| Real-time MCU | **3 × Cortex-R5F** up to 800 MHz assigned to MCU, device-management (DM) and run-time management domains | 3 × Cortex-M0 controllers | On AM67A, check TI SDK firmware ownership per R5F domain before allocating user control loops (DM handles system/resource management). |
| Inference | **4 TOPS** INT8 total (2 × C7x + MMA, 2 TOPS each; TI-provided code) | **6 TOPS** INT8 peak (INT4/INT8/INT16/FP16/BF16/TF32) | Compare compiled operator coverage and p95 latency on TI TIDL/TVM vs. RKNN-Toolkit2 or upstream Rocket/Teflon. |
| Memory bus and ECC | 32-bit LPDDR4 with **inline ECC**, up to 8 GB | **64-bit** LPDDR4, LPDDR4X, or LPDDR5 (four 16-bit channels) | Choose AM67A if inline ECC is mandatory; choose RK3588 for wider memory bandwidth and capacities above 8 GB. |
| Camera and imaging | **4 × 4-lane MIPI CSI-2** (2.5 Gb/s/lane); VPAC3L ISP with **RGB-IR** + **DMPAC** depth/motion engine | Multiple MIPI CSI-2 configs + DVP + **4K60 HDMI 2.0 input**; 48 MP ISP (HDR + 3DNR) | AM67A natively handles four direct sensors plus stereo depth/optical flow; RK3588 adds native HDMI capture and higher-megapixel HDR ISP. |
| Video codecs | H.264 and H.265 up to **4K60** encode or decode (combined load) | Decode **8K60** (H.265/VP9/AVS2), 8K30 H.264, 4K60 AV1; Encode **8K30** | RK3588 offers much higher multi-stream video encode/decode headroom and AV1 decode. |
| GPU and display | 3D GPU on **AM67A94** only (absent on AM67A74); DPI, LVDS, MIPI DSI (shared PHY with CSI-2 TX) | Mali-G610 MC4 + 2D engine; dual HDMI 2.1 / eDP combo, MIPI DSI, DP via USB-C | Verify AM67A94 vs. AM67A74 before assuming GPU acceleration; RK3588 supports multi-4K/8K desktop displays. |
| PCIe and high-speed I/O | PCIe Gen 3 ×1, USB 3.0, SGMII **sharing two SerDes ports** | **Four PCIe 3.0 lanes** (×4, 2×2, or 4×1) + three PCIe 2.0 / SATA 3.0 combo ports | RK3588 exposes separate PCIe 3.0 and combo lanes at the silicon level (verify board routing and sustained concurrent throughput on target hardware); AM67A requires SerDes mux planning. |
| Industrial I/O and Ethernet | **4 × CAN FD**, 2 × external GbE | 2 × RGMII Gigabit Ethernet | AM67A integrates four CAN FD controllers alongside its MCU/RT R5F domains for factory and mobile machinery. |
| Package | 594-ball FCBGA, 18 × 18 mm | FCBGA1088L, 23 × 23 mm | AM67A occupies a smaller silicon footprint with lower thermal overhead. |

[TI AM67x datasheet SPRSPA3B](https://www.ti.com/lit/ds/symlink/am67a.pdf) · [TI AM67A Edge AI SDK 11.00.00 release notes](https://software-dl.ti.com/jacinto7/esd/processor-sdk-linux-am67a/11_00_00/exports/edgeai-docs/devices/AM67A/linux/release_notes.html) · [Rockchip RK3588 brief datasheet v1.0](https://www.rock-chips.com/uploads/pdf/2022.8.26/191/Rockchip%20RK3588%20Brief%20Datasheet%20V1.0_20250828.pdf)

## Key architectural trade-offs

### 1. Direct 4-camera industrial vision vs. 64-bit multimedia & NVMe

TI AM67A is built around multi-sensor edge vision: **four independent four-lane CSI-2 receivers** feed the VPAC3L ISP (including RGB-IR support) and **DMPAC** (stereo disparity and dense optical flow) without needing an external CSI aggregator. Inline ECC on LPDDR4 and dedicated Cortex-R5F domains (one MCU-domain core, one device-management core, and one run-time management core, up to 800 MHz each) fit industrial inspection and robotics where deterministic fieldbus I/O (**4 × CAN FD**) runs beside Linux—confirm which R5F cores are free for application firmware under your TI SDK configuration.

Rockchip RK3588 is built around aggregate silicon headroom: its **64-bit LPDDR** interface, **four Cortex-A76 cores**, **8K30 encode / 8K60 decode**, and **PCIe 3.0 ×4** controller suit multi-channel NVRs, broadcast/medical capture with **4K60 HDMI input**, and M.2 NVMe recording—validate actual sustained multi-stream and storage concurrency on the chosen board and cooling setup.

### 2. SerDes sharing vs. PCIe lane headroom

On AM67A, PCIe Gen 3 ×1, SuperSpeed USB, and SGMII share **two SerDes lanes** — confirm the valid mux table in SPRSPA3B if your carrier needs NVMe, USB 3.0, and dual Ethernet together. On RK3588, the four PCIe 3.0 lanes are separate from the three PCIe 2.0 / SATA 3.0 combo ports at the SoC level, though actual concurrent throughput depends on carrier lane wiring, negotiated link width, and DDR/thermal contention under load. Model your exact storage/network traffic with the {ref}`PCIe bandwidth calculator <pcie-budget>`.

### 3. SDK and Linux software path

TI ships a unified **Processor SDK Linux for Edge AI** with GStreamer plugins for VPAC3L, DMPAC, Wave5 codecs, and TIDL/TVM model execution (note that TI reserves C7x + MMA for TI-provided libraries). Rockchip provides vendor BSPs with **RKNN-Toolkit2**, plus an active **mainline Linux** path (Linux 6.10 Panthor GPU, Linux 7.0 stateless H.264/HEVC decode and CSI-2 capture, Rocket NPU + Mesa Teflon) documented in the {doc}`RK3588 mainline Linux support matrix </guides/linux/rk3588-mainline-linux-support>`.

## Worked example: four 1080p30 cameras with recording and inference

Consider a warehouse inspection rig running four 1080p30 NV12 cameras with H.265 recording and INT8 detection:

1. **Sensor wiring:** On **TI AM67A**, all four sensors wire directly into the four CSI-2 receivers with zero external deserializer/aggregator cost. On **RK3588**, confirm how many physical CSI-2 connectors your board actually routes (many SBCs expose only two or three connectors without a custom carrier or virtual-channel aggregator).
2. **Memory and codec budget:** Four 1080p30 NV12 streams equal `4 × 1920 × 1080 × 1.5 × 30 ≈ 373.25 MB/s` per pass (~746.5 MB/s for one ISP write plus one encoder read before preview and NPU tensor reads). In active pixel rate, 4 × 1080p30 matches one 4K30 stream—within both platforms' published single-stream H.265 ceilings—but real multi-session concurrency must be verified on the target image for contiguous memory (CMA), bitrate control, and dropped frames. On paper, **RK3588's 64-bit LPDDR** provides wider bus-width headroom when scaling to heavier postprocessing or 4K60 streams; confirm sustained throughput under thermal load. Check full pipeline memory peaks with the {ref}`edge AI RAM calculator <edge-ai-ram-budget>`.
3. **Real-time actuator control:** If the rig must also drive a deterministic CAN FD conveyor or motor loop without Linux scheduling jitter, **AM67A's MCU-domain Cortex-R5F + 4 × CAN FD** provides an on-chip target (keeping the DM R5F reserved for system management); an RK3588 design typically offloads hard real-time control to an external MCU.

## Verify both platforms on the target Linux image

Run these checks on your AM67A EVM/carrier and RK3588 board to confirm camera topology, negotiated PCIe lanes, CAN FD controllers, and accelerator nodes:

```sh
uname -r
v4l2-ctl --list-devices
media-ctl -d /dev/media0 -p 2>/dev/null | head -n 45
sudo lspci -vv 2>/dev/null | grep -E '^[0-9a-f]|LnkCap:|LnkSta:'
ip -details link show type can 2>/dev/null
```

- **TI AM67A:** Verify all four CSI-2 media links, confirm Wave5 codec session limits under contiguous memory, and log TIDL operator placement and R5F remoteproc status (`/sys/class/remoteproc/`).
- **RK3588:** Confirm PCIe 3.0 link width (`LnkSta`), check whether inference runs on RKNN or `/dev/accel/accel0` without CPU fallback, and verify hardware encoder throughput under sustained thermal load.

## When to pick which

- **Choose TI AM67A** for **four direct MIPI CSI-2 cameras**, **inline ECC LPDDR4**, **RGB-IR / DMPAC stereo depth**, **Cortex-R5F domain partitioning (MCU, DM and run-time management)**, and **4 × CAN FD** in an 18 × 18 mm industrial package.
- **Choose Rockchip RK3588** for **4 × Cortex-A76 Linux compute**, **64-bit LPDDR (>8 GB)**, **PCIe 3.0 ×4** NVMe/accelerator bandwidth, **8K video codecs**, **native 4K60 HDMI input**, or lower-cost off-the-shelf SBC availability.

## Related comparisons and guides

- {doc}`TI AM67A profile </processors/ti/am67a>` · {doc}`Rockchip RK3588 profile </processors/rockchip/rk3588>`
- {doc}`NXP i.MX 95 vs. TI AM67A </compare/imx95-vs-am67a>` · {doc}`RK3588 vs. i.MX 95 </compare/rk3588-vs-imx95>` · {doc}`AM67A vs. AM68A vs. AM69A </compare/am67a-vs-am68a-vs-am69a>`
- {doc}`MIPI CSI-2 lane bandwidth calculator </guides/linux/mipi-csi-2-basics>` · {doc}`DDR bandwidth for embedded vision </guides/linux/ddr-bandwidth-embedded-vision>`
