---
content_updated: "2026-12-19"
soc_updated: "2026-12-17"
soc_summary: Industrial Linux and real-time processing with Cortex-A53, Cortex-R5F and programmable industrial communication subsystems.
---

# TI AM64x Sitara Processors

~~~{eval-rst}
.. meta::
   :description: Compare AM6442 through AM6411, PRU-ICSSG feature codes, real-time cores and the shared PCIe and USB PHY for an industrial Linux gateway.
~~~

The **TI AM64x** family combines Linux-capable application cores with real-time processors and programmable I/O. For an industrial gateway, select the supported communication function first. Two devices with the same number of Cortex-A53 cores can have different real-time resources and protocol options.

## AM64x device comparison

| Device | Cortex-A53 | Cortex-R5F | PRU-ICSSG industrial communication |
| --- | ---: | ---: | --- |
| AM6442 | 2 | 4 | Check feature code |
| AM6441 | 1 | 4 | Check feature code |
| AM6422 | 2 | 2 | Check feature code |
| AM6421 | 1 | 2 | Check feature code |
| AM6412 | 2 | 1 | No |
| AM6411 | 1 | 1 | No |

TI lists two PRU-ICSSG subsystems, but [Table 4-1 and notes 5–7](https://www.ti.com/lit/ds/symlink/am6442.pdf#page=9) restrict industrial communication support to feature codes **D, E or F**. Code C allows other PRU uses. Match the complete part number and package to the matrix, then verify the protocol firmware for the intended role. A device with Ethernet connectivity can still fail that requirement.

## Architecture and official block diagram

~~~{figure} https://cdn.embedsbc.com/docs/knowledge/processors/ti/am64x/official-block-diagram.webp
:alt: AM64x application and real-time cores, M4F, two PRU-ICSSG subsystems, Ethernet switch and shared high-speed PHY.
:class: soc-architecture
:target: https://cdn.embedsbc.com/docs/knowledge/processors/ti/am64x/official-block-diagram.webp

TI AM64x Sitara Processors. [Manufacturer data sheet, page 6](https://www.ti.com/lit/ds/symlink/am6442.pdf#page=6). Select the diagram to enlarge it.
~~~

## Assign each function to a hardware domain

| Requirement | Candidate resource | Evidence to collect |
| --- | --- | --- |
| Linux application and management | Up to two 1 GHz Cortex-A53 cores and CPSW Ethernet | Confirm the connector-to-MAC path and application throughput. |
| Periodic control | Up to four 800 MHz R5F cores | Document interrupt ownership, local memory and worst observed response. |
| Auxiliary supervision | Cortex-M4F up to 400 MHz | Identify assigned peripherals and the output state during a restart. |
| Industrial network | PRU-ICSSG with a supported ordering code | Confirm firmware, PHY routing, protocol role and timing under competing traffic. |
| Data buffering | 2 MB main on-chip SRAM and up to 2 GB external DDR4 or LPDDR4 | Account for reserved regions and queues across processor domains. |

The PCIe port and SuperSpeed USB share the SerDes PHY. A gateway using PCIe storage must budget attached USB devices at non-SuperSpeed rates on that path. If both high-speed links are mandatory, resolve the hardware topology before software integration.

## Test a missed control deadline

Consider an illustrative 1 ms event period with a 300 µs response requirement. A Linux logger can report one message per millisecond while the physical output arrives late. Capture input and output transitions on a common timebase. Separately log when Linux receives the event record.

1. Establish an idle baseline and retain sequence numbers for every input and output.
2. Repeat during Ethernet bursts and storage writes. Report missed outputs, maximum delay and sample count.
3. Pause the logger while the real-time task continues. Check queue overflow and verify whether the physical response still meets the requirement.

If the pin timing stays within limits while records arrive late, inspect the interprocessor queue and Linux reader first. If both deteriorate, investigate shared interrupts, memory and peripheral ownership.

## Linux and real-time software

Check the [AM64x Processor SDK](https://www.ti.com/tool/PROCESSOR-SDK-AM64X) and its software build sheet for the exact release. Record boot firmware, remote-core images and protocol stack versions together. Use the {doc}`Linux scheduling test </guides/linux/measure-embedded-linux-scheduling-latency>` for host behavior and the {doc}`TSN guide </guides/linux/tsn-embedded-linux>` for scheduled traffic. For a display-led design, compare the {doc}`AM62P <am62p>`.

Use the {doc}`AM62x vs. AM64x timing budget </compare/am62x-vs-am64x>` to split an input-to-output deadline across hardware and firmware.
