---
soc_updated: "2026-11-29"
soc_summary: Sitara AM62x for HMI and industrial control, with Cortex-A53, Cortex-M4F, PRU, and part-dependent graphics.
---

# Texas Instruments AM62x Sitara Processors

```{eval-rst}
.. meta::
   :description: TI AM62x selection guide covering AM625 and AM623 variants, Cortex-A53 and Cortex-M4F, PRU, DDR, display and camera interfaces, and Processor SDK Linux.
```

The TI AM62x Sitara family combines Cortex-A53 application processing with a Cortex-M4F MCU and programmable real-time I/O. Its fit depends on the exact SKU: AM625 devices in TI's common datasheet include 3D graphics, while AM623 and AM620-Q1 devices in the same comparison do not include that graphics engine.

**Scope.** This profile covers the AM625, AM625-Q1, AM623 and AM620-Q1 devices named in TI's AM62x datasheet. Source review 29 November 2026.

## Specifications and variant boundaries

| Subsystem | Published specification and scope |
| --- | --- |
| Application CPU | Cortex-A53 configurations of one, two, or four cores. TI documents up to 1.4 GHz and SKU-specific limits |
| Control and timing | Cortex-M4F MCU. The PRU subsystem is available on ordering codes with feature code C |
| Graphics | AM625 and AM625-Q1 variants in the comparison table include 3D graphics. AM623 and AM620-Q1 entries do not |
| Memory | 16-bit DDR4 or LPDDR4 with inline ECC. TI documents up to 8 GB DDR4 or 4 GB LPDDR4 |
| Media and display | MIPI CSI-2 receiver and model-dependent display interfaces. TI documents dual 1080p60 operating points for applicable display configurations |
| Industrial I/O | CAN FD, Gigabit Ethernet with TSN capability, USB 2.0, eMMC/SD, and serial flash options. Availability depends on pin multiplexing |

[TI AM62x datasheet, SPRSP58C](https://www.ti.com/lit/ds/symlink/am625.pdf) · [AM625 product page](https://www.ti.com/product/AM625) · [AM623 product page](https://www.ti.com/product/AM623)

## Architecture and official block diagram

```{figure} https://cdn.embedsbc.com/docs/knowledge/processors/ti/am62x/official-block-diagram.webp
:alt: TI AM62x Sitara functional block diagram
:class: soc-architecture
:target: https://cdn.embedsbc.com/docs/knowledge/processors/ti/am62x/official-block-diagram.webp

TI AM62x functional block diagram. Source: [TI SPRSP58C, Figure 3-1](https://www.ti.com/document-viewer/AM623/datasheet/GUID-6134E849-D3A2-49A9-8F79-69C6E48A14E5). Peripheral and graphics availability depends on the ordering code.
```

| Functional block | What the manufacturer documents |
| --- | --- |
| Application and MCU domains | Cortex-A53 application cores, Cortex-M4F and its local memory, plus device and power management. |
| System memory | On-chip SRAM, 16-bit DDR4/LPDDR4 with inline ECC, GPMC and MMC/SD controllers. |
| Media | CSI-2 receiver and display subsystem. Check the SKU for GPU and output options. |
| I/O and security | Gigabit Ethernet, CAN FD, USB 2.0, serial controllers, optional PRU and a security management subsystem. |

[TI AM62x datasheet SPRSP58C, Figure 3-1, page 5](https://www.ti.com/lit/ds/sprsp58c/sprsp58c.pdf#page=5)

## Manufacturer-stated target applications

TI describes different target uses for each AM62x part family in Sections 2 and 3 of SPRSP58C.

| Segment | Manufacturer examples |
| --- | --- |
| AM625 | Human-machine interfaces and full-HD dual-display systems |
| AM623 | IoT devices and gateways |
| AM625-Q1 | Automotive displays and digital instrument clusters |
| AM620-Q1 | Driver monitoring, automotive networking and V2X |

[Official application source](https://www.ti.com/lit/ds/sprsp58c/sprsp58c.pdf#page=4)

## Detailed SoC specifications

### Cores, memory, and packages

| Parameter | Published value | Reference in SPRSP58C |
| --- | --- | --- |
| Application CPU | 1, 2 or 4 Cortex-A53 cores, up to 1.4 GHz depending on speed grade and core voltage | Tables 4-1 and 6-1 |
| Cortex-A53 caches | 32 KB instruction and 32 KB data L1 per core, 512 KB shared L2 on the quad-core configuration | Section 1 |
| MCU | One Cortex-M4F up to 400 MHz, 256 KB local SRAM | Section 1 and Table 6-1 |
| Device management | One Cortex-R5F dedicated to device and power management | Table 4-1 and Section 7.2.2 |
| MAIN domain SRAM | 64 KB with SECDED ECC | Table 4-1 |
| DDR | 16-bit DDR4 or LPDDR4 with inline ECC, up to 1600 MT/s | Tables 4-1 and 6-1 |
| Package options | 425-ball FCCSP (ALW) or 441-ball FCBGA (AMC), depending on ordering code | Sections 5.1 and 11 |

### Media and peripheral interfaces

| Parameter | Published value | Design condition |
| --- | --- | --- |
| GPU | AM625 and AM625-Q1 list OpenGL ES 3.1 and Vulkan 1.2 | Check SDK userspace and board image |
| Display | Up to two 1920 × 1080 outputs at 60 fps in the documented configuration, up to 165 MHz pixel clock | Verify SKU, output routing, bridge and pixel timing |
| Camera | One MIPI CSI-2 receiver, 1–4 data lanes, up to 1.5 Gb/s per lane | Check how many lanes the board exposes |
| Industrial I/O | CPSW3G Gigabit Ethernet and three MCAN controllers | Verify transceivers, PHYs and simultaneous pin assignments |
| PRU | Two PRU cores on parts with ordering feature code C | Match the exact part and available pins |
| Storage | One 8-bit eMMC, two 4-bit SD/SDIO and one configurable OSPI/QSPI interface | Verify ROM boot support separately from runtime access |
| USB | Two USB 2.0 controllers with PHY | Confirm board routing and host/device mode |
| Control and audio | Six I²C, five SPI, nine UART and three McASP controllers | Pinmux can limit simultaneous use |
| Security | Hardware root of trust, secure boot and cryptographic acceleration | Verify the device lifecycle and provisioning process |

[TI AM62x datasheet SPRSP58C, Sections 1, 5 and 6 and Table 4-1](https://www.ti.com/lit/ds/sprsp58c/sprsp58c.pdf)

## Choosing an AM62x device and board

For a graphical HMI, begin with the exact AM625 ordering code and confirm display outputs, GPU userspace support, panel timing, and connector conversion. For a headless gateway, map the required functions against the AM623 part's feature table and pin multiplexing. A diagram of the family cannot show which signals can be enabled together on the chosen package.

| Check before ordering | Datasheet detail | Where to check in SPRSP58C |
| --- | --- | --- |
| Graphics and panel output | AM625 and AM625-Q1 list a 3D GPU. For a design that requires a panel, check parallel DPI and OLDI (LVDS) separately in the device comparison and pin tables. | Table 4-1 and Section 5 |
| Maximum A53 clock | Speed grades G, K and S list 300 MHz, 800 MHz and 1 GHz respectively. Grade T lists 1.25 GHz, with a 1.4 GHz operating point at nominal 0.85 V. Verify the full ordering code and the intended operating point. | Tables 6-1 and 6-2 |
| DDR capacity and rate | The family lists up to 8 GB with DDR4 or 4 GB with LPDDR4 on the 16-bit interface. Table 6-1 lists a maximum rate of 1600 MT/s for both. Check the DRAM part and board routing against the DDR layout guidance. | Tables 4-1 and 6-1 |
| Package, I/O banks and pinmux | Use the ball map for the selected package. Export a pin assignment for the entire design, including boot straps, the debug UART and the voltage domain of each external device. | Sections 5 and 6.5 |
| Power and reset | Verify rail voltages, ramp limits and the full power-up and power-down waveforms for the chosen operating mode. Capture rails and reset together on the prototype. | Sections 6.5 and 6.12.2 |

[TI AM62x datasheet, SPRSP58C](https://www.ti.com/lit/ds/sprsp58c/sprsp58c.pdf) · [TI schematic design and review checklist, SPRAD21J](https://www.ti.com/lit/ug/sprad21j/sprad21j.pdf) · [TI SysConfig](https://www.ti.com/tool/SYSCONFIG)

## Reference design and schematics

TI's **SK-AM62B-P1** pairs an AM6254 with 2 GB of DDR4. The paths below summarize the board implementation in Figure 2-8. Use the board revision printed on your PCB to find the matching schematic and connector details.

```{raw} html
<figure class="soc-block-diagram">
  <div class="soc-block-title"><strong>SK-AM62B-P1 board interconnects</strong></div>
  <ul class="soc-block-paths">
    <li><strong>TPS65219 PMIC</strong><span class="soc-block-arrow" aria-hidden="true">→</span><span>AM6254 supply rails</span></li>
    <li><strong>AM6254 DDRSS</strong><span class="soc-block-arrow" aria-hidden="true">↔</span><span>2 GB DDR4</span></li>
    <li><strong>AM6254 DPI</strong><span class="soc-block-arrow" aria-hidden="true">→</span><span>HDMI bridge and HDMI connector</span></li>
    <li><strong>AM6254 OLDI</strong><span class="soc-block-arrow" aria-hidden="true">→</span><span>LVDS connector</span></li>
    <li><strong>AM6254 RGMII</strong><span class="soc-block-arrow" aria-hidden="true">↔</span><span>Ethernet PHYs and RJ45 ports</span></li>
    <li><strong>AM6254 MMC1</strong><span class="soc-block-arrow" aria-hidden="true">↔</span><span>microSD slot</span></li>
  </ul>
  <figcaption>Selected paths from TI SK-AM62B-P1 Figure 2-8. See the schematic package for components and net names.</figcaption>
</figure>
```

Start with the PMIC and reset sheets for a custom board, then trace DDR, boot straps and the debug UART. For an HMI, follow the DPI-to-HDMI bridge or OLDI route through to the actual connector and verify the panel timing. For an Ethernet gateway, review PHY reset, straps and RGMII timing against the selected PHY and the device tree. [SK-AM62B-P1 block diagram, Figure 2-8](https://www.ti.com/lit/ug/spruj40f/spruj40f.pdf#page=13) · [SK-AM62B-P1 design package, SPRM860A, ZIP](https://www.ti.com/lit/zip/SPRM860)

## Software support

| Workload | Starting point | Acceptance check |
| --- | --- | --- |
| Linux HMI | TI Processor SDK Linux for the exact starter kit | Confirm the display connector and mode, GPU renderer, and responsiveness with the target UI and network traffic running together. |
| M4F or PRU control | TI MCU+ SDK or the Processor SDK's documented remote-processor workflow, as applicable | Assign ownership of pins, peripherals and interrupts. Record firmware and device tree revisions. Check output timing and recovery when Linux restarts. |
| Camera capture | Start with a supported sensor and the board's CSI-2 connection | Confirm the media pipeline, frame format and dropped-frame rate under the target workload. Budget processing separately from CSI-2 reception. |

[TI Processor SDK Linux supported platforms](https://software-dl.ti.com/processor-sdk-linux/esd/AM62X/latest/exports/docs/devices/AM62X/linux/Release_Specific_Supported_Platforms_and_Versions.html) · [TI MCU+ SDK](https://software-dl.ti.com/mcu-plus-sdk/esd/AM62X/latest/exports/docs/api_guide_am62x/index.html)

## Bring-up and validation

1. **Establish a boot baseline on the reference board.** Use an SDK image for the exact kit. Set the microSD boot switches and identify the Linux console using its hardware guide. Capture the serial log from power-on through U-Boot and the Linux login prompt. Record the kit revision, SDK release and boot medium.
2. **Check the custom board one subsystem at a time.** Compare supply and reset captures with the datasheet, then confirm that the target boot path loads firmware. In Linux, record `uname -r`, `cat /proc/device-tree/model`, `lsblk` and `ip -br link`. Match the reported model, boot storage and enabled Ethernet ports to the intended configuration.
3. **Test the shipping configuration.** For CAN FD, use a second node and verify error-free traffic at the selected nominal and data bit rates. For a timing-sensitive M4F or PRU load, measure timing on an external instrument while Linux runs the production workload. Record the test setup, limits and observed results.

## Errata and design review

Look up the silicon revision before applying a workaround. For example, TI erratum **i2307** covers ROM selection of OSPI clocking modes from the boot configuration. Check its conditions and workaround before signing off an OSPI boot design. Verify the proposed boot sequence on the actual flash part and silicon revision. [TI AM62x silicon errata, SPRZ487G](https://www.ti.com/lit/er/sprz487g/sprz487g.pdf)

For an industrial design that specifically requires an integrated inference accelerator, compare the documented capabilities of {doc}`NXP i.MX 95 </processors/nxp/imx95>`.
