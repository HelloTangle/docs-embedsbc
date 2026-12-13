---
content_updated: "2026-12-13"
soc_updated: "2026-12-13"
soc_summary: "Single Cortex-A55 Linux processor with dual Gigabit Ethernet, one TSN port and two CAN FD interfaces."
---

# NXP i.MX 91 for Embedded Linux Gateways

~~~{eval-rst}
.. meta::
   :description: NXP i.MX 91 processor specifications, block diagram and gateway design checks for dual Ethernet, TSN, CAN FD, LPDDR4 and Linux scheduling.
~~~

The i.MX 91 is a single Cortex-A55 applications processor for Linux control and connectivity. Its family specification includes two Gigabit Ethernet controllers, one with TSN support, and two CAN FD interfaces. For a gateway, identify which port must transmit scheduled traffic before assigning the board connectors. [NXP i.MX 91 family overview](https://www.nxp.com/products/i.MX91)

~~~{figure} https://cdn.embedsbc.com/docs/knowledge/processors/nxp/imx91/official-block-diagram.webp
:alt: NXP i.MX 91 family diagram showing the Cortex-A55, LPDDR4 controller, Ethernet interfaces, CAN FD and peripheral blocks.
:class: soc-architecture
:target: https://cdn.embedsbc.com/docs/knowledge/processors/nxp/imx91/official-block-diagram.webp

Family-level capabilities. Verify the selected ordering code and pin multiplexing against the board schematic. [NXP functional diagram](https://www.nxp.com/assets/images/en/block-diagrams/i.MX91-BD.svg).
~~~

## i.MX 91 specifications

| Function | Family capability | Design check |
| --- | --- | --- |
| Processing | One Arm Cortex-A55 running Linux | Measure scheduling delay while forwarding traffic and writing logs. |
| Ethernet | Two Gigabit controllers with IEEE 1588 support, one with TSN | Map the time-sensitive path to its physical connector and verify driver support. |
| Fieldbus | Two CAN FD interfaces | Check pin sharing, transceiver availability and termination. |
| Memory | 16-bit LPDDR4 up to 2.4 GT/s with inline ECC support | The raw bus ceiling is 4.8 GB/s. Include CPU, display and DMA traffic. |
| Storage | SD, SDIO, eMMC 5.1 and Octal SPI options | Confirm boot source, recovery access and available pins after routing. |
| Display and camera | Parallel 24-bit RGB display and 8-bit YUV/RGB camera interfaces | Match electrical interface and timing before selecting a panel or sensor. |

[NXP feature list](https://www.nxp.com/products/i.MX91) · [i.MX 91 family fact sheet](https://www.nxp.com/docs/en/fact-sheet/IMX91FAMFS.pdf)

## Can one CPU handle two network ports?

Packet rate is often the first constraint on a software gateway. Consider 100 Mbit/s of wire traffic on one ingress. With 64-byte Ethernet frames including the frame check sequence, eight bytes of preamble and start delimiter plus twelve byte-times of interframe gap, the rate is about **148,810 frames/s**. At 1518 bytes per frame the same wire rate gives about **8,127 frames/s**.

The small-frame case leaves about 6.72 microseconds between arrivals on average. This interval gives a sense of the load. Interrupt moderation and batching can deliver many packets together. Test the actual forwarding rules, logging rate and fieldbus workload with both frame sizes.

| Run | Evidence to collect |
| --- | --- |
| Baseline forwarding | Record packets per second, per-port drops, CPU time in network processing and application wake-up latency. |
| Add scheduled egress | Identify the hardware clock and supported queue disciplines. Check timestamp offset and missed transmit windows. |
| Add CAN FD and log rotation | Measure the longest fieldbus response delay and repeat during a storage flush. |
| Recover a disconnected port | Verify clock reacquisition and the first valid scheduled transmission after relock. |

## When to compare i.MX 93

Before reusing a PCB, review the {doc}`i.MX 91 vs. i.MX 93 memory and interface checks </compare/imx91-vs-imx93>` for the chosen package.

If the application needs a separate real-time core or dedicated neural inference, review the {doc}`i.MX 93 <imx93>` configuration early. For a connectivity gateway, decide using the measured worst-case response under combined load. Keep the BSP version, device tree and network settings with the result.

Use the {doc}`Linux PTP hardware timestamp guide </guides/linux/linux-ptp-hardware-timestamping>`, {doc}`TSN checks </guides/linux/tsn-embedded-linux>` and {doc}`SocketCAN procedure </guides/linux/can-fd-socketcan>` to verify the routed interfaces.
