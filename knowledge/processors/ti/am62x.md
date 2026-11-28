---
soc_updated: "2026-11-28"
soc_summary: Sitara AM62x for HMI and industrial control, with Cortex-A53, Cortex-M4F, PRU, and part-dependent graphics.
---

# Texas Instruments AM62x Sitara Processors

```{eval-rst}
.. meta::
   :description: TI AM62x selection guide covering AM625 and AM623 variants, Cortex-A53 and Cortex-M4F, PRU, DDR, display and camera interfaces, and Processor SDK Linux.
```

The TI AM62x Sitara family combines Cortex-A53 application processing with a Cortex-M4F MCU and programmable real-time I/O. Its fit depends on the exact SKU: AM625 devices in TI's common datasheet include 3D graphics, while AM623 and AM620-Q1 devices in the same comparison do not include that graphics engine.

**Scope.** This profile covers the AM625, AM625-Q1, AM623 and AM620-Q1 devices named in TI's AM62x datasheet. AM62A and AM62L are outside this profile. Source review: 28 November 2026.

```{figure} https://cdn.embedsbc.com/docs/knowledge/processors/ti/am62x/am62x_soc_architecture.webp
:alt: AM62x family overview with Cortex-A53, Cortex-M4F, programmable real-time units, DDR4 and LPDDR4, and AM625 graphics
:class: soc-architecture

EmbedSBC functional overview. Use TI's device comparison table when selecting an individual SKU.
```

## Specifications and variant boundaries

| Subsystem | Published specification and scope |
| --- | --- |
| Application CPU | Cortex-A53 configurations of one, two, or four cores. TI documents up to 1.4 GHz and SKU-specific limits |
| Control and timing | Cortex-M4F MCU and programmable real-time units. Verify peripheral and pin access for the intended partition |
| Graphics | AM625 and AM625-Q1 variants in the comparison table include 3D graphics. AM623 and AM620-Q1 entries do not |
| Memory | 16-bit DDR4 or LPDDR4 with inline ECC. TI documents up to 8 GB DDR4 or 4 GB LPDDR4 |
| Media and display | MIPI CSI-2 receiver and model-dependent display interfaces. TI documents dual 1080p60 operating points for applicable display configurations |
| Industrial I/O | CAN FD, Gigabit Ethernet with TSN capability, USB 2.0, eMMC/SD, and serial flash options. Availability depends on pin multiplexing |

[TI AM62x datasheet, SPRSP58C](https://www.ti.com/lit/ds/symlink/am625.pdf) · [AM625 product page](https://www.ti.com/product/AM625) · [AM623 product page](https://www.ti.com/product/AM623)

## Choosing an AM62x device and board

For a graphical HMI, begin with the exact AM625 ordering code and confirm display outputs, GPU userspace support, panel timing, and connector conversion. For a headless gateway, map the required functions against the AM623 part's feature table and pin multiplexing. A diagram of the family cannot show which signals can be enabled together on the chosen package.

TI's **SK-AM62B-P1** is an evaluation example built around the quad-core AM6254. Its carrier illustrates a board-specific choice of DDR4, Ethernet and display outputs. The SDK's supported-platform list identifies the board versions supported by each software release. [TI SK-AM62B-P1 board documentation](https://www.ti.com/tool/SK-AM62B-P1) · [TI Processor SDK Linux supported platforms](https://software-dl.ti.com/processor-sdk-linux/esd/AM62X/latest/exports/docs/devices/AM62X/linux/Release_Specific_Supported_Platforms_and_Versions.html)

## Software and engineering checks

- Match the supported board and revision to the Processor SDK, boot firmware, and Linux configuration. Record the exact SDK and device-tree sources for reproducibility.
- Define which Linux, M4F, or PRU component owns each timing-sensitive device. Measure latency under concurrent network and UI activity and verify reset and recovery behavior.
- Confirm whether the intended vision workload can meet its CPU processing limits. CSI-2 reception establishes camera data input capability. It does not establish the presence of a dedicated ISP or NPU for the workload.

For an industrial design that specifically requires an integrated inference accelerator, compare the documented capabilities of {doc}`NXP i.MX 95 </processors/nxp/imx95>`.
