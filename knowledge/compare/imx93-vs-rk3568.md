---
content_updated: "2026-12-29"
---

# NXP i.MX 93 vs. Rockchip RK3568

```{eval-rst}
.. meta::
   :description: NXP i.MX 93 vs. Rockchip RK3568 comparison: Cortex-M33, Ethos-U65 NPU, inline ECC & TSN vs. 4x A55, PCIe 3.0, SATA 3.0, 4K60 decode & multi-display.
```

**Short answer:** Choose **NXP i.MX 93 (`MIMX9352` / `MIMX9332`)** when your industrial gateway or edge controller needs **16-bit LPDDR4/4X with inline ECC**, an on-chip **250 MHz Cortex-M33** for deterministic real-time tasks, **Gigabit Ethernet with TSN**, **EdgeLock Secure Enclave**, and NXP's industrial SoM/Yocto lifecycle. Choose **Rockchip RK3568** when you need **four Cortex-A55 cores**, **PCIe Gen 3 (×2 or 2×1)** for NVMe, **SATA 3.0 and USB 3.0**, **4K60 H.264/H.265 decode + 1080p60 encode**, up to **three simultaneous displays**, or a broad low-cost SBC ecosystem.

**Scope and silicon-vs-board boundary.** This comparison uses NXP's public {doc}`i.MX 93 </processors/nxp/imx93>` family documentation and the {doc}`Rockchip RK3568 </processors/rockchip/rk3568>` revision 2.4 data sheet (third-party PDF mirror). On i.MX 93, check the exact ordering code (`MIMX9352` includes the Ethos-U65 NPU; `MIMX9332` omits it). On RK3568, physical USB 3.0, SATA and PCIe 2.1 ports depend on how a specific carrier board maps its three shared Multi-PHYs. No third-party benchmark scores are included.

```{figure} https://cdn.embedsbc.com/docs/knowledge/compare/imx93-vs-rk3568/architecture-paths.webp
:alt: Architecture comparison between NXP i.MX 93 (2x Cortex-A55 + Cortex-M33, Ethos-U65 NPU, LPDDR4X inline ECC, TSN, EdgeLock) and Rockchip RK3568 (4x Cortex-A55, Mali-G52, 1 TOPS NPU, PCIe 3.0, SATA/USB3 Multi-PHYs, 4K60 video).
:class: engineering-diagram
:target: https://cdn.embedsbc.com/docs/knowledge/compare/imx93-vs-rk3568/architecture-paths.webp

NXP i.MX 93 vs. Rockchip RK3568 architectural trade-offs. Confirm i.MX 93 derivative NPU enablement and RK3568 Multi-PHY board assignments before finalizing carrier schematics.
```

## Specifications at a glance

| Subsystem | NXP i.MX 93 (MIMX9352 / MIMX9332) | Rockchip RK3568 (rev 2.4) | Engineering implication |
| --- | --- | --- | --- |
| Application CPU | 1–2 × Cortex-A55 (up to 1.7 GHz) | **4 × Cortex-A55** | RK3568 doubles Linux CPU core count for multi-service gateways, containers and UI composition. |
| Real-time MCU | **Cortex-M33** (up to 250 MHz) | No dedicated Cortex-M33 industrial domain listed | Choose i.MX 93 when hard real-time control loops must run isolated from Linux scheduling and reboots. |
| AI acceleration | **Arm Ethos-U65** microNPU (`MIMX9352` only; omitted on `MIMX9332`) | Integrated NPU rated up to **1 TOPS** (rev 2.4) | Verify SKU (`9352` vs. `9332`) on i.MX 93 and check actual operator placement on Ethos-U vs. RKNN-Toolkit2. |
| Memory and ECC | 16-bit LPDDR4 or LPDDR4X (up to 3.7 GT/s) with **inline ECC** | DDR3/3L/4, LPDDR3/4/4X (no inline ECC listed in rev 2.4 summary) | Choose i.MX 93 if inline ECC is a hard reliability requirement; RK3568 offers wider DRAM compatibility and lower BOM flexibility. |
| PCIe, SATA & USB | **2 × USB 2.0** (no PCIe, no SATA, no USB 3.0) | **PCIe Gen 3 (1×2 or 2×1)** + 3 Multi-PHYs sharing **USB 3.0, SATA 3.0, PCIe 2.1 and QSGMII/SGMII** | Choose RK3568 whenever NVMe SSDs, SATA drives, or USB 3.0 peripherals are required. |
| Ethernet | 2 × Gigabit Ethernet (**one with TSN**) | 2 × 10/100/1000 Ethernet controllers (RGMII or serial PHY via Multi-PHY) | Both support dual wired GbE; i.MX 93 adds IEEE 802.1 TSN hardware support. |
| GPU, video & display | 4-lane MIPI DSI, LVDS, parallel display; 2-lane MIPI CSI | **Mali-G52 GPU**; H.264/H.265 **4K60 decode / 1080p60 encode**; up to **3 simultaneous displays** | Choose RK3568 for 3D-accelerated HMIs, 4K video playback, or multi-screen kiosks (note RK3568 datasheet cautions against dual-channel LVDS for one wide panel). |
| Security | **EdgeLock Secure Enclave** | Standard SoC security options (confirm provisioning with vendor) | i.MX 93 provides a dedicated hardware security enclave for industrial/IoT fleet certification. |
| Linux & BSP | NXP i.MX Yocto Linux BSP (`IMXLINUX`) | Rockchip vendor Linux/Android BSP + active upstream `rk3568.dtsi` mainline support | i.MX 93 aligns with enterprise Yocto maintenance; RK3568 offers both vendor BSPs and broad Armbian/Debian/mainline community support. |

[NXP i.MX 93 family page](https://www.nxp.com/products/i.MX93) · [NXP i.MX 93 ordering matrix PDF](https://www.nxp.com/docs/en/fact-sheet/iMX93FAMFS.pdf#page=4) · [Rockchip RK3568 data sheet rev 2.4 (PDF mirror)](https://rockchip.fr/RK3568%20datasheet%20V2.4.pdf)

## Key architectural trade-offs

### 1. Real-time isolation, ECC & TSN vs. PCIe 3.0, SATA & USB 3.0

NXP i.MX 93 is purpose-built for **deterministic industrial endpoints**: inline ECC on 16-bit LPDDR4X, a **250 MHz Cortex-M33**, **EdgeLock Secure Enclave**, and **TSN Gigabit Ethernet** fit factory controllers, smart meters, and medical gateways that boot from eMMC/Octal SPI and never need NVMe or USB 3.0.

Rockchip RK3568 is purpose-built for **high-I/O Linux gateways and multimedia HMIs**: its dedicated **PCIe Gen 3 PHY (×2 or 2×1)** plus three Multi-PHYs allow board designers to combine NVMe storage, a SATA drive, USB 3.0 peripherals, and dual RGMII Ethernet on one board—provided the carrier schematic avoids Multi-PHY conflicts (for example, Multi-PHY0 shares USB 3.0 OTG with SATA0; Multi-PHY1 shares USB 3.0 host with SATA1/SGMII; Multi-PHY2 shares PCIe 2.1 with SATA2/SGMII).

### 2. Ethos-U65 vs. Mali-G52 + 1 TOPS NPU + 4K60 video

On **i.MX 93 (`MIMX9352`)**, the Ethos-U65 microNPU targets compact quantized INT8 models (audio keywords, anomaly detection, lightweight vision) running closely with Cortex-M33/Linux—confirm which Cortex-M33 resources the Ethos-U stack uses before sharing that core with a control loop.

On **RK3568**, the **Mali-G52 GPU**, **4K60 hardware decoder**, **1080p60 encoder**, and **up to three simultaneous displays** deliver a far richer graphical and video experience for operator terminals and digital signage, alongside a 1 TOPS NPU for entry-level inference.

### 3. Storage longevity without NVMe

Because i.MX 93 relies on **eMMC / SD / Octal SPI** rather than NVMe/SATA, log-heavy gateways on i.MX 93 must carefully budget flash write wear (or use read-only rootfs plus industrial pSLC eMMC). Estimate expected flash lifetime on either platform with the {ref}`storage write endurance calculator <storage-endurance-budget>`.

## Worked example: dual-Ethernet industrial data logger

Consider a factory-floor gateway polling field devices over dual Gigabit Ethernet and logging telemetry locally for 5+ years:

1. **Storage & high-speed I/O:** If local retention requires >256 GB of high-write database/video storage or a USB 3.0 cellular/acquisition dongle, **RK3568** accommodates an M.2 NVMe SSD on PCIe Gen 3 ×2 alongside USB 3.0 host and dual RGMII Ethernet (verify the carrier's Multi-PHY map). If telemetry is compact structured data (<20 GB/day) stored on industrial eMMC, **i.MX 93** avoids NVMe BOM cost and power draw while adding **inline ECC**.
2. **Real-time & TSN requirement:** If the gateway must synchronize sampling over **IEEE 802.1 TSN** or run a sub-millisecond control loop immune to Linux latency spikes, **i.MX 93's Cortex-M33 + TSN MAC** handles it natively on-chip.
3. **HMI expansion:** If a later SKU adds a 1080p/4K video preview or 3D dashboard, **RK3568's Mali-G52 + 4K60 VPU** provides headroom that i.MX 93's display subsystem is not designed to match.

## Verify both platforms on the target Linux image

Run these verification commands on your i.MX 93 SoM carrier and RK3568 board to confirm hardware nodes, Ethernet timestamping, and negotiated high-speed links:

```sh
uname -r
ethtool eth0 && ethtool -T eth0
# NXP i.MX 93: check Ethos-U node and Cortex-M33 remoteproc state
ls -l /dev/ethosu* 2>/dev/null
cat /sys/class/remoteproc/remoteproc*/state 2>/dev/null
# Rockchip RK3568: check negotiated PCIe Gen 3 / 2.1 links and USB 3.0 topology
sudo lspci -vv 2>/dev/null | grep -E '^[0-9a-f]|LnkCap:|LnkSta:'
lsusb -t 2>/dev/null
```

Keep the exact BSP/kernel version, device tree, and concurrent storage-plus-network test logs together before signing off a carrier board.

## When to pick which

- **Choose NXP i.MX 93** for **inline ECC**, **Cortex-M33 real-time isolation**, **TSN Ethernet**, **EdgeLock Secure Enclave**, and `MIMX9352` Ethos-U65 inference in eMMC-based industrial gateways.
- **Choose Rockchip RK3568** for **4 × Cortex-A55**, **PCIe Gen 3 NVMe / SATA 3.0 / USB 3.0**, **Mali-G52 3D GPU + 4K60 decode**, multi-display HMIs, and cost-effective SBC/SoM options.

## Related comparisons and guides

- {doc}`NXP i.MX 93 profile </processors/nxp/imx93>` · {doc}`Rockchip RK3568 profile </processors/rockchip/rk3568>`
- {doc}`i.MX 93 vs. TI AM62x </compare/imx93-vs-am62x>` · {doc}`Allwinner T527 vs. RK3568 </compare/t527-vs-rk3568>` · {doc}`RK3568 vs. RK3576 </compare/rk3568-vs-rk3576>`
- {doc}`Storage write endurance calculator </guides/storage/emmc-health-on-linux>` · {doc}`Check PCIe link speed and width on Linux </guides/linux/check-pcie-link-speed-width-linux>` · {doc}`Check USB 3 speed on Linux </guides/linux/check-usb-3-speed-linux>`
