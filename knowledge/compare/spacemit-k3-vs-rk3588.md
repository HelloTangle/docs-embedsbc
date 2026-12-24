---
content_updated: "2026-12-24"
---

# SpacemiT Key Stone K3 vs. Rockchip RK3588

```{eval-rst}
.. meta::
   :description: Compare SpacemiT Key Stone K3 (RISC-V RVA23, 60 TOPS A100, 8 PCIe 3.0 lanes) vs. Rockchip RK3588 (Arm64, 6 TOPS NPU, 8K codecs, HDMI in) for edge Linux designs.
```

Shortlist **SpacemiT Key Stone K3** when your roadmap explicitly targets **64-bit RVA23 RISC-V**, requires high vector/matrix AI throughput (eight A100 cores rated up to **60 TOPS** with 1024-bit RVV 1.0), **eight aggregate PCIe Gen 3 lanes**, **four Ethernet MACs**, or RISC-V hardware virtualization (`AIA` + `IOMMU`) with up to 32 GB of LPDDR5. Shortlist **Rockchip RK3588** when you need a mature **Arm64** software and carrier ecosystem, dedicated **8K60 H.265/VP9 decode and 8K30 encode**, native **HDMI 2.0 input**, or rapid deployment via existing industrial SoMs and SBCs.

Do not select between K3 and RK3588 on headline TOPS alone. K3's 60 TOPS figure reflects its 8-core A100 RVV 1.0 AI cluster on an emerging RISC-V software stack, whereas RK3588's 6 TOPS INT8 NPU runs on a widely deployed Arm64 ecosystem (RKNN-Toolkit2 plus evolving upstream Linux Rocket / Mesa Teflon).

```{figure} https://cdn.embedsbc.com/docs/knowledge/compare/spacemit-k3-vs-rk3588/architecture-paths.webp
:alt: SpacemiT Key Stone K3 pairs eight RVA23 X100 cores, eight A100 AI cores rated up to 60 TOPS and eight aggregate PCIe Gen 3 lanes with 64-bit LPDDR5 up to 32 GB, while Rockchip RK3588 pairs four Cortex-A76 and four Cortex-A55 Arm64 cores with a 6 TOPS NPU, 8K codecs, HDMI input and PCIe 3.0 x4.
:class: engineering-diagram
:target: https://cdn.embedsbc.com/docs/knowledge/compare/spacemit-k3-vs-rk3588/architecture-paths.webp

Cross-ISA trade-off: SpacemiT K3 pushes RVA23 RISC-V vector AI and PCIe/Ethernet I/O count, while RK3588 delivers mature Arm64 Linux support, 8K hardware codecs and native HDMI 2.0 capture.
```

## Screen on the hard requirements first

| Design question | SpacemiT Key Stone K3 (RISC-V) | Rockchip RK3588 (Arm64) | What decides the shortlist |
| --- | --- | --- | --- |
| Need a mature Arm64 Linux / Android ecosystem &amp; prebuilt packages? | RVA23 RISC-V (Bianbu Linux images; public Android 17 AOSP port announced Nov 2026) | Mature Arm64 Linux BSPs, Android 12+ and active mainline Linux progress | Choose RK3588 when third-party binary SDKs or minimal distro porting risk are mandatory. |
| Need high vector AI compute or 1024-bit RVV 1.0? | 8 × A100 AI cores, up to 60 TOPS, 1024-bit RVV 1.0 | 6 TOPS INT8 NPU (INT4/8/16, FP16, BF16, TF32 listed) | Prototype the target model on K3's RISC-V runtime vs. RK3588 RKNN-Toolkit2 for operator coverage and accuracy. |
| Need 8K hardware video codecs or native HDMI 2.0 input? | Up to two 4K60 display paths (DPU0 DSI/DP/eDP, DPU1 DP/eDP); verify codec stack per image | 8K60 H.265/VP9 decode, 4K60 AV1 decode, 8K30 encode, HDMI 2.0 in (4K60) | Choose RK3588 for multi-stream 8K NVR, signage or direct HDMI capture pipelines. |
| Need >4 PCIe Gen 3 lanes or 4 Ethernet MACs? | 8 PCIe Gen 3 lanes in aggregate, 4 × USB 3.0, 4 × Ethernet MACs | 4 × PCIe 3.0 lanes + 3 × PCIe 2.0/SATA 3.0 combo, 2 × RGMII | Choose K3 when high-I/O networking or multi-endpoint PCIe 3.0 routing is central (confirm PHY mapping). |
| Need hardware virtualization or isolated real-time cores? | RISC-V hypervisor extension, AIA, IOMMU + 2 × 64-bit RT24 real-time cores | 3 × Cortex-M0 controllers, Arm TrustZone | Choose K3 when 64-bit real-time cores or RISC-V IOMMU isolation are explicit architectural requirements. |

## Published SoC specifications

Specifications are drawn from the SpacemiT K3 product brief / User Manual v1.15 and the Rockchip RK3588 brief datasheet v1.0. Verify actual board routing, memory speed and OS driver status before freezing hardware.

```{list-table}
:header-rows: 1
:class: spec-table

* - Subsystem
  - SpacemiT Key Stone K3
  - Rockchip RK3588 (base SoC)
* - ISA &amp; application CPU
  - 64-bit RISC-V (RVA23): 8 × X100 out-of-order cores up to 2.4 GHz (8 MB shared L2)
  - 64-bit Arm: 4 × Cortex-A76 + 4 × Cortex-A55 (3 MB shared L3)
* - AI &amp; vector compute
  - 8 × A100 AI cores, up to 60 TOPS, up to 1024-bit RVV 1.0
  - 6 TOPS INT8 NPU (RKNN-Toolkit2; upstream Linux Rocket / Mesa Teflon)
* - Real-time &amp; virtualization
  - 2 × 64-bit RT24 cores; RISC-V hypervisor extension, AIA and IOMMU
  - 3 × Cortex-M0 controllers; Arm TrustZone, secure boot, secure JTAG
* - Memory interface
  - 64-bit LPDDR5 (up to 6400 Mb/s, ~51.2 GB/s theoretical) or LPDDR4X, up to 32 GB
  - 64-bit LPDDR4 / LPDDR4X / LPDDR5 (four 16-bit channels; board-dependent capacity)
* - PCIe &amp; storage
  - 8 PCIe Gen 3 lanes in aggregate, UFS 2.2, eMMC 5.1, SDIO 3.0, NVMe over PCIe
  - 4 × PCIe 3.0 lanes, 3 × PCIe 2.0 / SATA 3.0 combo, eMMC 5.1 (HS400), SDIO 3.0
* - Camera &amp; display
  - 4 × CSI (12 lanes aggregate); up to 2 × 4K60 displays (MIPI DSI / DP / eDP)
  - MIPI CSI-2, DVP, 48 MP ISP, HDMI 2.0 in (4K60); HDMI 2.1 / eDP, DSI, DP over USB-C
* - Graphics &amp; video
  - Media and display engines up to 2 × 4K60 (verify GPU and codec driver maturity on the target Bianbu / AOSP release)
  - Mali-G610 MC4 GPU + 2D engine; 8K60 H.265/VP9 decode, 4K60 AV1 decode, 8K30 H.264/H.265 encode
* - Networking &amp; USB
  - 4 × Ethernet MACs, 4 × USB 3.0
  - 2 × RGMII, 2 × USB 3.1 Type-C/DP, 2 × USB 2.0 OTG, 2 × USB 2.0 host
* - Software baseline
  - Bianbu Linux images; Android 17 AOSP port announced Nov 2026 (verify driver maturity)
  - Vendor Linux 5.10 / Android 12+ SDKs, plus active mainline Linux (Panthor, Rocket)
```

[SpacemiT K3 product brief](https://cdn-resource.spacemit.com/file/chip/K3/K3_brief_en.pdf) · [SpacemiT K3 user manual v1.15](https://cdn-resource.spacemit.com/file/chip/K3/k3_um_en.pdf) · [Rockchip RK3588 brief datasheet v1.0](https://www.rock-chips.com/uploads/pdf/2022.8.26/191/Rockchip%20RK3588%20Brief%20Datasheet%20V1.0_20250828.pdf)

## RISC-V software readiness vs. Arm64 deployment speed

Moving to **SpacemiT Key Stone K3** requires auditing your entire userspace dependency tree before benchmarking silicon. Verify that every required compiler, runtime library and dynamic interpreter exists for RVA23 RISC-V on the shipping Bianbu image (`readelf -h`, `readelf -A`, `readelf -l ./app | grep interpreter`). While K3 offers substantial theoretical headroom—60 TOPS across eight A100 cores and 51.2 GB/s of 64-bit LPDDR5—operator coverage and hardware media acceleration must be qualified on the exact target release.

On **Rockchip RK3588**, Arm64 container images, vendor Linux BSPs and board-level carrier options are widely available today. If your product ships on a tight schedule with multi-stream 8K/4K video encoding or HDMI capture, RK3588 minimizes integration risk. Size concurrent memory traffic and peak RAM on either platform with the {ref}`DDR bandwidth calculator <ddr-budget>` and {ref}`Edge AI RAM budget calculator <edge-ai-ram-budget>`.

## Workload acceptance checks

| Target product | First candidate | Verification gate before design-in |
| --- | --- | --- |
| RISC-V AI edge computer or multi-NIC PCIe 3.0 platform | SpacemiT Key Stone K3 | Verify RVA23 binary compatibility (`readelf -A`), A100 operator placement (no CPU fallback) and PCIe `LnkSta` (`lspci -vv`) across all routed slots. |
| Multi-camera 8K/4K NVR or HDMI-in edge AI appliance | Rockchip RK3588 | Confirm V4L2/ISP routing (`media-ctl -p`), RKNN operator placement, sustained encode frame retention and PCIe 3.0 ×4 NVMe throughput. |
| Virtualized multi-domain industrial edge gateway | SpacemiT Key Stone K3 | Validate RISC-V hypervisor/IOMMU host-guest isolation and RT24 real-time messaging recovery under full Linux load. |
| Commercial Arm64 SBC/SoM product with short time-to-market | Rockchip RK3588 | Pin vendor BSP or mainline kernel versions ({doc}`RK3588 mainline matrix </guides/linux/rk3588-mainline-linux-support>`) and run closed-box thermal soak tests. |

## Next steps

- Review full subsystem details in the {doc}`SpacemiT K3 profile </processors/spacemit/k3>` and {doc}`Rockchip RK3588 profile </processors/rockchip/rk3588>`.
- Compare RK3588 against x86 and CUDA alternatives in {doc}`Intel N100 vs. RK3588 <intel-n100-vs-rk3588>`, {doc}`RK3588 vs. Jetson Orin <rk3588-vs-jetson-orin>` and {doc}`RK3588 vs. i.MX 95 <rk3588-vs-imx95>`.
- Plan memory, PCIe and enclosure cooling with the {doc}`Embedded Linux Engineering Calculators Hub </guides/calculators>`.
