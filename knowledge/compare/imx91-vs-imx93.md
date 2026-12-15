---
content_updated: "2026-12-15"
---

# NXP i.MX 91 vs. i.MX 93 for Industrial Gateways

~~~{eval-rst}
.. meta::
   :description: Compare i.MX 91 and i.MX 93 Ethernet, real-time control, NPU and memory options. Check shared PCB constraints and test gateway response under load.
~~~

Start with **i.MX 91** for a Linux gateway that forwards traffic, logs data and meets its response deadline on one Cortex-A55. Choose an **i.MX 93** configuration for evaluation when the design needs a Cortex-M33 control task, a second application core, supported neural acceleration or a serial camera interface.

~~~{figure} https://cdn.embedsbc.com/docs/knowledge/compare/imx91-vs-imx93/gateway-checks.webp
:alt: Three gateway requirements lead to different checks for Linux forwarding, dedicated control and Ethos-U65 inference.
:class: engineering-diagram
:target: https://cdn.embedsbc.com/docs/knowledge/compare/imx91-vs-imx93/gateway-checks.webp

The recommended starting point depends on which task must keep running during a Linux load spike.
~~~

## Compare the hardware that affects a gateway

| Requirement | i.MX 91 | i.MX 93 |
| --- | --- | --- |
| Linux application CPU | One Cortex-A55 | One or two Cortex-A55 cores, depending on derivative |
| Independent control firmware | Plan Linux scheduling or an external controller | Cortex-M33 available for a separate firmware domain |
| Local inference | Budget CPU execution or external acceleration | Ethos-U65 on supported variants |
| Ethernet | Two Gigabit controllers, one with TSN | Two Gigabit controllers, one with TSN at family level |
| External memory | 16-bit LPDDR4 | 16-bit LPDDR4 or LPDDR4X |
| Camera and display | Parallel camera and RGB display | MIPI CSI, DSI and LVDS options subject to package and routing |

Check the ordering code and accessible pins for the intended build. Both families can support two Ethernet connections. Only one controller on each provides the listed TSN capability. Trace the scheduled egress port from the Linux interface to the physical connector. [NXP i.MX 91](https://www.nxp.com/products/i.MX91) · [NXP i.MX 93](https://www.nxp.com/products/i.MX93)

## Can both chips use one PCB?

NXP's compatibility guide covers matching 9 × 9 mm and 11 × 11 mm packages. A cost-reduced variant needs a review of the memory supply, fitted DRAM, unused pins and boot configuration. [NXP AN14012 design compatibility guide](https://www.nxp.com/docs/en/application-note/AN14012.pdf)

| Shared-board decision | What to verify before layout release |
| --- | --- |
| Memory technology | A common memory population must use LPDDR4. An existing LPDDR4X-only design needs a power and memory review for i.MX 91. |
| Memory speed | AN14012 lists 2400 MT/s for both i.MX 91 packages. For i.MX 93 it lists 3200 MT/s at 9 × 9 mm and 3733 MT/s at 11 × 11 mm. Validate initialization on each build. |
| Display and camera | A panel wired exclusively to DSI or a sensor wired exclusively to MIPI CSI has no matching controller on i.MX 91. Plan a parallel path or omit that function. |
| Peripheral ownership | For i.MX 93, assign the control peripheral, interrupt, clock and recovery procedure to the intended core before enabling both software stacks. |

A shared LPDDR4 layout can still require different initialization data. Record the trained rate after cold boot and resume, then run memory stress alongside forwarding on each assembly.

## Is a separate control core worth it?

Consider an illustrative requirement to respond to a fieldbus event within 2 ms while the gateway forwards traffic. Timestamp the input and the actual output transition on a common timebase. A userspace wake-up timestamp covers only part of the interval.

1. Establish an idle baseline and run the same event sequence under small-packet traffic, log rotation and storage flushes. Record maximum delay, deadline misses and packet loss.
2. On i.MX 91, check whether a scheduling or interrupt change removes the misses. Repeat with the production logging policy.
3. On i.MX 93, test a design where the M33 owns the time-critical input and output. If every event still waits for Linux to answer, include that round trip in the measured deadline.

For inference, confirm how the accelerator runtime uses the M33 and shared memory before allocating control firmware. Run control and inference together and repeat the timing test during a model reload. [NXP machine learning software guide](https://www.nxp.com/docs/en/user-guide/UG10166.pdf#page=38)

Use the {doc}`i.MX 91 packet-rate example </processors/nxp/imx91>`, {doc}`i.MX 93 workload checks </processors/nxp/imx93>` and {doc}`Linux scheduling latency guide </guides/linux/measure-embedded-linux-scheduling-latency>` to prepare a repeatable comparison.

## Can two modules share the same gateway carrier?

Check the module connector separately from the processor package. For example, suppose a carrier uses one pin to enable a serial transceiver. If the second module reserves that pin for boot configuration, a matching connector footprint cannot establish compatibility.

| Compare on both module revisions | Evidence before reuse |
| --- | --- |
| Reset and early boot | Pin direction, pull state, supply domain and transceiver state before Linux starts. |
| Normal operation | Controller ownership and a complete request and response under forwarding load. |
| Resume | First valid transaction and the enable signal after wake-up. |

For a port that works only after cold boot, compare the {doc}`active pin states </guides/linux/debug-linux-pinmux-pinctrl>`. Include any new carrier revision in the {doc}`SoM cost estimate <som-vs-sbc>`.
