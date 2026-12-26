---
content_updated: "2026-12-26"
---

# NXP i.MX 95 vs. TI AM67A

```{eval-rst}
.. meta::
   :description: Compare NXP i.MX 95 vs. TI AM67A (A94/A74) for industrial vision: 4× CSI-2 + DMPAC vs. LPDDR5 ECC, 10 GbE TSN, Cortex-M7/M33 vs. R5F and eIQ vs. TIDL SDKs.
```

Shortlist **NXP i.MX 95** when an industrial or medical platform needs higher memory bandwidth (**32-bit LPDDR5 up to 6400 MT/s** with inline ECC on 19 × 19 mm), **10 GbE + TSN** networking, **EdgeLock Secure Enclave** (Advanced Profile), two PCIe Gen 3 ×1 links and dedicated Cortex-M7/M33 real-time domains. Shortlist **TI AM67A** (`AM67A94` or `AM67A74`) when the design centers on **four directly wired 4-lane MIPI CSI-2 cameras**, an **RGB-IR ISP + DMPAC depth/motion engine**, **4K60 H.264/H.265** video encoding/decoding, four CAN FD ports and dual C7x+MMA accelerators (up to **4 TOPS** at 8-bit).

Both processors protect external DRAM with **inline ECC** and separate real-time control from Linux, yet they scale differently on camera count, memory generation and SKU gating: on i.MX 95, package size (`19 × 19 mm` vs. `15 × 15 mm`) governs LPDDR5 speed, PCIe count and 10 GbE; on AM67A, `AM67A94` includes a 3D GPU while `AM67A74` omits it (and neither carries AEC-Q100 in TI Table 4-1).

```{figure} https://cdn.embedsbc.com/docs/knowledge/compare/imx95-vs-am67a/architecture-paths.webp
:alt: NXP i.MX 95 pairs up to six Cortex-A55 cores and Cortex-M7/M33 with 32-bit LPDDR5 inline ECC, eIQ Neutron NPU and TSN/10 GbE, while TI AM67A pairs four Cortex-A53 cores and three Cortex-R5F cores with four 4-lane CSI-2 receivers, VPAC3L/DMPAC vision blocks and 4 TOPS C7x+MMA accelerators.
:class: engineering-diagram
:target: https://cdn.embedsbc.com/docs/knowledge/compare/imx95-vs-am67a/architecture-paths.webp

Industrial vision split: i.MX 95 prioritizes LPDDR5 bandwidth, 10 GbE/TSN and EdgeLock security, while TI AM67A prioritizes four direct CSI-2 receivers, RGB-IR/DMPAC vision processing and 4K60 codecs.
```

## Screen on the hard requirements first

| Design question | NXP i.MX 95 | TI AM67A (AM67A94 / AM67A74) | What decides the shortlist |
| --- | --- | --- | --- |
| Need four directly wired MIPI CSI-2 cameras without an external aggregator? | Two 4-lane MIPI CSI-2 receivers (one shared with MIPI DSI) | Four 4-lane MIPI CSI-2 receivers (up to 2.5 Gb/s per lane) | Choose TI AM67A for 3–4 direct camera sensors; i.MX 95 needs virtual-channel aggregation beyond two links. |
| Need RGB-IR imaging or hardware depth/motion acceleration? | Integrated ISP + eIQ Neutron NPU | VPAC3L ISP with RGB-IR support + DMPAC depth/motion engine | Choose TI AM67A when stereo depth, dense optical flow or RGB-IR sensors are core pipeline stages. |
| Need 10 GbE, faster LPDDR5 or two PCIe Gen 3 links? | 32-bit LPDDR5 (up to 6400 MT/s), optional 10 GbE + 2 × PCIe Gen 3 ×1 on 19 × 19 mm | 32-bit LPDDR4 (up to 8 GB), 2 × GbE, PCIe Gen 3 ×1 sharing 2 SerDes lanes with USB 3 / SGMII | Choose i.MX 95 (19 × 19 mm) for high-bandwidth uplinks and non-competing PCIe + USB 3 + Ethernet routing. |
| Need four native CAN FD ports or R5F real-time domains? | CAN FD + Cortex-M7 (800 MHz) & Cortex-M33 (333 MHz) | Four CAN FD controllers + three Cortex-R5F cores (up to 800 MHz, serving MCU, device-management and run-time management domains) | Match your firmware toolchain (Cortex-M vs. Cortex-R5F), verify which R5F domains are free for user tasks, and check required CAN FD buses. |
| Need an on-chip 3D GPU alongside NPU? | Integrated graphics + eIQ Neutron NPU (SKU-dependent) | Available on `AM67A94`; omitted on `AM67A74` (`AM6754` omits C7x/VPAC/DMPAC) | Verify exact SKU matrix before approving an HMI + vision carrier board. |

## Published SoC specifications

Specifications are drawn from NXP's i.MX 95 industrial data sheet (`IMX95IEC`) and TI's AM67x production data sheet (`SPRSPA3B`, June 2026). Confirm SKU feature enablement, SerDes/pin muxing and carrier routing on the target board.

```{list-table}
:header-rows: 1
:class: spec-table

* - Subsystem
  - NXP i.MX 95
  - TI AM67A (AM67A94 / AM67A74)
* - Application CPU
  - Up to 6 × Cortex-A55 (up to 1.8 GHz in overdrive mode)
  - 4 × Cortex-A53 (1.25 GHz grade J; 1.4 GHz grade K)
* - Real-time & security
  - Cortex-M7 (800 MHz), Cortex-M33 (333 MHz); EdgeLock Secure Enclave (Advanced Profile)
  - 3 × Cortex-R5F (up to 800 MHz, split across MCU, device-management [DM] and run-time management domains); variant-dependent secure boot
* - AI inference
  - Integrated eIQ Neutron NPU (8-bit quantization, Neutron converter)
  - 2 × C7x + MMA accelerators, up to 4 TOPS total at 8-bit (TI-provided TIDL / TVM path)
* - Memory interface
  - 32-bit LPDDR5 (6400 MT/s on 19 × 19 mm; 4266 MT/s on 15 × 15 mm) or LPDDR4X, inline ECC
  - 32-bit LPDDR4 up to 8 GB with inline ECC (rate depends on speed grade and routing)
* - Camera & imaging
  - 2 × 4-lane MIPI CSI-2 (one shared with DSI), integrated ISP
  - 4 × 4-lane MIPI CSI-2 (2.5 Gb/s/lane), VPAC3L ISP (RGB-IR) + DMPAC depth/motion
* - Display & video
  - MIPI DSI (shared with CSI), LVDS, integrated graphics and video blocks
  - DPI, LVDS, MIPI DSI (shares PHY with CSI TX); 3D GPU on `AM67A94` only; 4K60 H.264/H.265 encode/decode
* - Networking & expansion
  - 2 × GbE with TSN, optional 10 GbE (19 × 19 mm), 2 × PCIe Gen 3 ×1 (19 × 19 mm), USB 3.0, CAN FD
  - 2 × GbE, 4 × CAN FD; PCIe Gen 3 ×1, SuperSpeed USB and SGMII share 2 SerDes ports
* - Package & Linux BSP
  - 19 × 19 mm or 15 × 15 mm; NXP Yocto BSP (e.g. `LF6.18.37_2.1.0`, match Rev C/D mask)
  - 18 × 18 mm 594-ball FCBGA; TI Processor SDK Linux Edge AI (e.g. 11.00.00)
```

[NXP i.MX 95 industrial data sheet](https://docs.nxp.com/bundle/IMX95IEC/page/topics/introduction.html) · [NXP i.MX 95 ordering matrix](https://docs.nxp.com/bundle/IMX95IEC/page/topics/ordering_information.html) · [TI AM67x data sheet SPRSPA3B](https://www.ti.com/lit/ds/symlink/am67a.pdf) · [TI AM67A Edge AI SDK 11.00.00 release notes](https://software-dl.ti.com/jacinto7/esd/processor-sdk-linux-am67a/11_00_00/exports/edgeai-docs/devices/AM67A/linux/release_notes.html)

## Camera routing, SerDes muxing, and AI compiler limits

Both platforms require early pin- and PHY-level verification before schematics freeze:

- **NXP i.MX 95**: One of the two 4-lane MIPI CSI-2 ports shares its pins with MIPI DSI. If your product needs two direct cameras plus a local MIPI DSI panel, confirm whether LVDS can drive the panel or whether a CSI-2 virtual-channel aggregator is required. Match your Yocto BSP (`LF6.18.37_2.1.0`) to the exact silicon revision (`Rev C / B0` vs. `Rev D / B1`).
- **TI AM67A**: Four independent 4-lane CSI-2 receivers simplify multi-camera wiring, and TI documents a 4K60-equivalent codec budget (such as four 1080p60 streams) subject to contiguous memory. However, PCIe Gen 3 ×1, SuperSpeed USB and SGMII share **two SerDes ports**—verify valid mux combinations early. For real-time partitioning, note that AM67A's three R5F cores are assigned to distinct **MCU, device-management (DM) and run-time management** roles (the DM core runs system/resource firmware), so confirm which core owns your user control loop in the target SDK. Note also that TI reserves the C7x+MMA accelerators for TI-provided code via TIDL/TVM, so check operator support and CPU fallback on your exact model.

Budget per-camera lane rates and concurrent DRAM/RAM headroom on both platforms using the {ref}`CSI-2 lane calculator <camera-budget>`, {ref}`DDR bandwidth calculator <ddr-budget>` and {ref}`Edge AI RAM budget calculator <edge-ai-ram-budget>`.

## Workload acceptance checks

| Target product | First candidate | Verification gate before design-in |
| --- | --- | --- |
| 3–4 direct camera industrial inspection or stereo depth system | TI AM67A (`AM67A94` if 3D UI needed) | Verify all four CSI-2 nodes via `media-ctl -p`, confirm VPAC3L/DMPAC tuning, SerDes allocation and sustained 4K60-equivalent encode retention. |
| High-bandwidth industrial gateway / vision node with 10 GbE TSN | NXP i.MX 95 (19 × 19 mm) | Confirm 19 × 19 mm SKU matrix, test TSN/PTP hardware timestamping (`ethtool -T`, `ptp4l`) and verify LPDDR5 rate on the shipping BSP. |
| Dual-camera medical or safety-adjacent system with ECC + real-time MCU | Compare i.MX 95 vs. AM67A | Validate inline ECC configuration, Cortex-M7/M33 vs. Cortex-R5F IPC recovery and eIQ Neutron vs. TI TIDL model accuracy. |
| Multi-camera 4K60 recorder with USB 3 + PCIe NVMe + GbE | Check SerDes/PCIe mux first | Inspect `sudo lspci -vv` (`LnkSta`) and verify whether AM67A's two SerDes ports can serve every required high-speed interface concurrently. |

## Next steps

- Review full subsystem details in the {doc}`NXP i.MX 95 profile </processors/nxp/imx95>` and {doc}`TI AM67A profile </processors/ti/am67a>`.
- Explore adjacent comparisons in {doc}`RK3588 vs. i.MX 95 <rk3588-vs-imx95>`, {doc}`AM67A vs. AM68A vs. AM69A <am67a-vs-am68a-vs-am69a>` and {doc}`AM62A7 vs. AM67A <am62a7-vs-am67a>`.
- Size camera, memory and thermal margins in the {doc}`Embedded Linux Engineering Calculators Hub </guides/calculators>`.
