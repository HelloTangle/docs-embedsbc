---
soc_updated: "2026-11-28"
soc_summary: Cortex-A55 Linux compute, real-time Cortex-M cores, and an eIQ Neutron NPU for industrial vision and control.
---

# NXP i.MX 95 SoC

```{eval-rst}
.. meta::
   :description: NXP i.MX 95 specifications, package and memory differences, eIQ Neutron inference, industrial networking, and FRDM-IMX95 Linux BSP notes.
```

The i.MX 95 applications processor family combines a Cortex-A55 cluster, separate Cortex-M7 and Cortex-M33 processors, an eIQ Neutron NPU, and an EdgeLock Secure Enclave. It fits designs that put Linux user-space applications, a camera or inference pipeline, and real-time functions on the same platform. The orderable part number and package determine which blocks and operating limits apply.

**Scope.** The primary reference is NXP's industrial data sheet. Software and board examples are identified separately. Specifications are vendor-published. Source review: 28 November 2026.

## Specifications

| Subsystem | Published specification and scope |
| --- | --- |
| Application CPU | Up to six Cortex-A55 cores, up to 1.8 GHz in the documented overdrive mode |
| Real-time processors | Cortex-M7 up to 800 MHz and Cortex-M33 up to 333 MHz under the documented conditions |
| Inference | Integrated eIQ Neutron NPU on applicable SKUs |
| Memory | 32-bit LPDDR5 or LPDDR4X with inline ECC. Package and drive mode set the speed limits |
| Imaging and display | MIPI CSI-2, integrated imaging resources and display interfaces. Check SKU enablement and board routing |
| Storage and expansion | SD/eMMC controllers, FlexSPI, and PCIe on the SoC |
| Security | EdgeLock Secure Enclave. Check device grade and the safety documentation for regulated designs |

[NXP industrial data sheet](https://docs.nxp.com/bundle/IMX95IEC/page/topics/introduction.html) · [Maximum clock and memory rates by drive mode](https://docs.nxp.com/bundle/IMX95IEC/page/topics/maximum_frequency_of_modules-ds.html) · [Part-number and feature matrix](https://docs.nxp.com/bundle/IMX95IEC/page/topics/ordering_information.html)

## Architecture and official block diagram

```{figure} https://cdn.embedsbc.com/docs/knowledge/processors/nxp/imx95/official-block-diagram.webp
:alt: NXP i.MX 95 applications processor block diagram
:class: soc-architecture
:target: https://cdn.embedsbc.com/docs/knowledge/processors/nxp/imx95/official-block-diagram.webp

i.MX 95 applications processor block diagram. Source: [NXP i.MX 95 product documentation](https://www.nxp.com/products/i.MX95). [Standalone copy supplied by Avnet](https://my.avnet.com/wcm/connect/775fcc54-4a9e-41e0-9b7c-ade36dc70b10/nxp-imx-95-block-diagram.jpg?MOD=AJPERES).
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

The FRDM-IMX95 is a useful development example. Its block diagram identifies a 15 × 15 mm processor and shows PCIe 3.0 ×1 on the M.2 M-key connector, two Gigabit Ethernet interfaces and board-level CAN transceivers. Use its schematic for pin routing and evaluate the larger EVK separately if the production design needs other interfaces. [FRDM-IMX95 hardware block diagram](https://www.nxp.com/assets/block-diagram/en/FRDM-IMX95.pdf)

## Linux, real-time partitioning, and AI

NXP's FRDM quick-start documents the i.MX Yocto BSP and gives Linux 6.12.49-based BSP `LF6.12.49_2.2.0` as one reproducible example. Track the board machine configuration, BSP revision, and firmware alongside the application. Decide which MCU owns timing-sensitive work, how Linux exchanges data with it, and how the system recovers after either side restarts.

NXP's documented NPU path quantizes supported operators to signed or unsigned 8-bit and uses the Neutron converter for deployment. Check operator coverage and image availability before committing to an existing model. Record accuracy and end-to-end latency with the camera and post-processing active. [NXP FRDM software and Neutron quick-start](https://www.nxp.com/document/guide/getting-started-with-frdm-imx95%3AGS-FRDM-IMX95)

## Selection checks

- Confirm the exact ordering code, feature enables, safety scope, and required memory operating point before selecting a carrier or module.
- Validate camera capture, inference, display output, and Ethernet simultaneously. Use the connector capabilities of the chosen board when designing the test.
- Treat an EVK's software image as a reproducible starting point and document what changes when moving to the production carrier.

For a different trade-off emphasizing expansion and multimedia, see {doc}`Rockchip RK3588 </processors/rockchip/rk3588>`. For interpretation of accelerator ratings, see {doc}`Understanding TOPS </guides/edge-ai/understanding-tops>`.
