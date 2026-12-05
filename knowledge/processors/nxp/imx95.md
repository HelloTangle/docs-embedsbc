---
content_updated: "2026-12-05"
soc_updated: "2026-11-30"
soc_summary: Cortex-A55 Linux compute, real-time Cortex-M cores, and an eIQ Neutron NPU for industrial vision and control.
---

# NXP i.MX 95 SoC

```{eval-rst}
.. meta::
   :description: NXP i.MX 95 specifications, package-dependent PCIe and Ethernet, eIQ Neutron inference, and Linux BSP notes.
```

The i.MX 95 applications processor family combines a Cortex-A55 cluster, separate Cortex-M7 and Cortex-M33 processors, an eIQ Neutron NPU, and an EdgeLock Secure Enclave. It fits designs that put Linux user-space applications, a camera or inference pipeline, and real-time functions on the same platform. The orderable part number and package determine which blocks and operating limits apply.

**Scope.** The primary reference is NXP's industrial data sheet. The orderable derivative, package and drive mode determine the applicable limits. Source review: 30 November 2026.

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

## Selection checks

- Confirm the exact ordering code, feature enables, safety scope, and required memory operating point.
- Validate camera capture, inference, display output, and Ethernet simultaneously using the actual peripheral and memory configuration.

For camera and high-speed I/O trade-offs, see {doc}`/compare/imx95-vs-imx952`. For interpretation of accelerator ratings, see {doc}`Understanding TOPS </guides/edge-ai/understanding-tops>`.

## Select the package alongside the workload

| Requirement | First screening check | Evidence before release |
| --- | --- | --- |
| High-speed network or storage | Use the full ordering code to verify network and PCIe options, then mark every populated lane and port. | Carrier schematic, negotiated links and simultaneous traffic test. |
| Two camera inputs and display | Mark CSI receivers, the display path and all shared PHY assignments on the same package record. | Two identifiable streams and the required display mode active under load. |
| Real-time task or model acceleration | Assign peripheral ownership and pin the firmware and runtime for the selected part and image. | Timing and recovery evidence for the real-time task, plus model placement and accuracy. |

For another subsystem where display and deterministic I/O interact, see the {doc}`cockpit integration archive </processors/samsung/exynos-auto-v920>`. [Industrial data sheet](https://www.nxp.com/docs/en/data-sheet/IMX95IEC.pdf)
