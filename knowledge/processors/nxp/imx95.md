---
content_updated: "2026-12-20"
soc_updated: "2026-11-30"
soc_summary: Cortex-A55 Linux compute, real-time Cortex-M cores, and an eIQ Neutron NPU for industrial vision and control.
---

# NXP i.MX 95 SoC Specifications and SoM Camera Routing

```{eval-rst}
.. meta::
   :description: NXP i.MX 95 specifications and SoM selection for camera workloads. Check package limits, memory speed, PCIe, Ethernet and Linux BSP support.
```

The i.MX 95 applications processor family combines a Cortex-A55 cluster, separate Cortex-M7 and Cortex-M33 processors, an eIQ Neutron NPU, and an EdgeLock Secure Enclave. It fits designs that put Linux user-space applications, a camera or inference pipeline, and real-time functions on the same platform. The orderable part number and package determine which blocks and operating limits apply.

**Scope.** The primary reference is NXP's industrial data sheet. The orderable derivative, package and drive mode determine the applicable limits.

## Specifications

| Subsystem | Published specification and scope |
| --- | --- |
| Application CPU | Up to six Cortex-A55 cores, up to 1.8 GHz in the documented overdrive mode |
| Real-time processors | Cortex-M7 up to 800 MHz and Cortex-M33 up to 333 MHz under the documented conditions |
| Inference | Integrated eIQ Neutron NPU on applicable SKUs |
| Memory | 32-bit LPDDR5 or LPDDR4X with inline ECC. Package and drive mode set the speed limits |
| Imaging and display | Two four-lane MIPI CSI-2 interfaces, one shared with DSI, plus an ISP and LVDS display output. Check SKU enablement and pin routing |
| Storage and expansion | Three SD/SDIO/eMMC controllers and serial flash. PCIe Gen 3 provides two x1 links on 19 × 19 mm or one x1 link on 15 × 15 mm |
| Networking and USB | Two Gigabit Ethernet controllers with TSN, with 10 GbE available only on the 19 × 19 mm package where enabled. One USB 3.0 and one USB 2.0 interface |
| Security | EdgeLock Secure Enclave (Advanced Profile). NXP documents hybrid ML-DSA/ECDSA verification for NXP-signed enclave firmware |

[NXP industrial data sheet](https://docs.nxp.com/bundle/IMX95IEC/page/topics/introduction.html) · [Maximum clock and memory rates by drive mode](https://docs.nxp.com/bundle/IMX95IEC/page/topics/maximum_frequency_of_modules-ds.html) · [Part-number and feature matrix](https://docs.nxp.com/bundle/IMX95IEC/page/topics/ordering_information.html)

## Architecture and official block diagram

```{figure} https://cdn.embedsbc.com/docs/knowledge/processors/nxp/imx95/official-block-diagram-2026-11.webp
:alt: NXP i.MX 95 applications processor block diagram
:class: soc-architecture
:target: https://cdn.embedsbc.com/docs/knowledge/processors/nxp/imx95/official-block-diagram-2026-11.webp

i.MX 95 applications processor block diagram. Source: [NXP i.MX 95 product documentation](https://www.nxp.com/products/i.MX95#block-diagram).
```

| Functional block | What the manufacturer documents |
| --- | --- |
| Processing and trust | Cortex-A55 application cluster, Cortex-M7 and Cortex-M33 cores, plus EdgeLock Secure Enclave. |
| Imaging, graphics and inference | Camera input and ISP, display and graphics engines, video processing and eIQ Neutron NPU. |
| Memory and storage | On-chip SRAM, LPDDR controller, SD/eMMC and Octal SPI. |
| Networking and expansion | 10 Gigabit and Gigabit Ethernet blocks, PCIe, USB, CAN FD and serial peripherals. |

[NXP i.MX 95 Applications Processor Block Diagram, page 2](https://www.nxp.com/assets/block-diagram/en/i.MX95.pdf#page=2)

## Manufacturer-stated target applications

NXP identifies these application markets at the processor-family level. Use the appropriate commercial, industrial or automotive documentation for a specific part.

| Segment | Manufacturer examples |
| --- | --- |
| Industrial and networking | Industrial systems, network platforms and commercial IoT |
| Transportation | Aerospace and automotive edge systems |
| Healthcare | Medical platforms |

[Official application source](https://www.nxp.com/products/i.MX95)

## Package choice changes real design limits

The 19 × 19 mm package is documented up to 6400 MT/s for LPDDR5 and 4266 MT/s for LPDDR4X. The 15 × 15 mm package is documented up to 4266 and 4000 MT/s respectively. These are maximum controller operating points under the specified conditions. On a shipping board, use the memory fitted to the selected SKU and the BSP's actual operating point when estimating bandwidth.

## Linux, real-time partitioning, and AI

NXP's September 2026 Linux BSP LF6.18.37_2.1.0 covers i.MX 95. For a silicon revision change, match the BSP and firmware to the mask revision. NXP identifies this BSP for Rev D (B1) and provides separate configuration examples for Rev C (B0) and Rev D (B1). [NXP i.MX Linux release list](https://www.nxp.com/design/design-center/software/embedded-software/i-mx-software/embedded-linux-for-i-mx-applications-processors:IMXLINUX) · [NXP Rev C to Rev D migration guidance](https://community.nxp.com/t5/Multi-Source-Translation-Content/2377244-en-US/ta-p/2386026)

NXP documents the i.MX Yocto BSP and its release-specific support. Track BSP, device tree and firmware revisions alongside the application. Decide which MCU owns timing-sensitive work, how Linux exchanges data with it, and how each domain recovers after a restart. [NXP i.MX Linux Reference Manual](https://docs.nxp.com/bundle/RM00293/page/topics/references.html)

NXP's documented NPU path quantizes supported operators to signed or unsigned 8-bit and uses the Neutron converter for deployment. Check operator coverage and image availability before committing to an existing model. Record accuracy and end-to-end latency with the camera and post-processing active. [NXP i.MX 95 development documentation](https://www.nxp.com/products/i.MX95)

(selection-checks)=
(select-the-package-alongside-the-workload)=
## How to choose an i.MX 95 SoM for two cameras and a display

An i.MX 95 system on module (SoM) fixes the processor package, fitted memory and signals available at its connectors. Start with a concrete requirement, such as two independent camera streams, a local preview and a network uplink. Trace all three on the same hardware revision.

| Decision | Evidence to request | When to rule out the configuration |
| --- | --- | --- |
| Processor and memory | Full ordering code, DRAM type, bus width and operating rate from the running image | The bandwidth estimate depends on a memory rate unavailable on the fitted package or board. |
| Module connectors | Mark both CSI lane groups, clocks, display signals and Ethernet route on the pinout. Identify any on-module PHY. | A required lane group terminates on the module or two functions need conflicting pin assignments. |
| Carrier and software | Match connector pins to camera endpoints, panel and network PHY. Check the active device tree and supported ISP routes. | The cameras only work one at a time or the required display mode disables a capture path. |

For example, if the connector exposes just one CSI input, two independent direct connections fail the routing check. A shared link needs a separate {doc}`virtual-channel assessment </guides/linux/csi2-virtual-channels>`. Test with distinguishable camera inputs and record frame drops, display mode and network throughput together. If inference is required, log placement and latency during that same run.

**Example bandwidth check.** Two 1920 × 1080 RAW10 streams at 30 fps carry 2 × 1920 × 1080 × 10 × 30 = **1.24416 Gb/s** of active pixels. With one two-lane link per sensor, that averages **311.04 Mb/s per lane**. Combining both on one two-lane output doubles the average to **622.08 Mb/s per lane**. Add packet overhead and account for the available transmit time in the {doc}`dual-camera bandwidth calculation </guides/linux/dual-camera-bandwidth>`. These numbers assume tightly packed pixels and say nothing about the supported ISP modes.

For a gateway, identify which traffic terminates on the processor and which must cross between ports. Use the {doc}`i.MX 94 vs. i.MX 95 gateway comparison </compare/imx94-vs-imx95>` for that decision.

Compare {doc}`/compare/imx95-vs-imx952` for high-speed I/O options, {doc}`Jetson Orin vs. i.MX 95 </compare/jetson-orin-vs-imx95>`, {doc}`RK3588 vs. i.MX 95 </compare/rk3588-vs-imx95>` and {doc}`NXP i.MX 95 vs. TI AM67A </compare/imx95-vs-am67a>` for cross-vendor comparisons, and {doc}`Understanding TOPS </guides/edge-ai/understanding-tops>` for accelerator ratings.

For another subsystem where display and deterministic I/O interact, see the {doc}`cockpit integration archive </processors/samsung/exynos-auto-v920>`. [Industrial data sheet](https://www.nxp.com/docs/en/data-sheet/IMX95IEC.pdf)
