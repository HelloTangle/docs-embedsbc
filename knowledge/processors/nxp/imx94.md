---
content_updated: "2026-12-20"
soc_updated: "2026-12-01"
soc_summary: Preproduction NXP processor family with an integrated three-port TSN switch and Cortex-M real-time domains.
---

# NXP i.MX 94 SoM Selection, TSN Switch and EtherCAT

```{eval-rst}
.. meta::
   :description: NXP i.MX 94 SoM selection for industrial gateways. Map TSN, host Ethernet and EtherCAT ports to module pins and verify real-time ownership.
```

The NXP i.MX 94 is an applications processor family for industrial networking, real-time control and automotive connectivity. It combines Cortex-A55 application cores, Cortex-M7 and Cortex-M33 processors and a three-port Ethernet switch with time-sensitive networking (TSN) support. **NXP lists the family as preproduction.** The figures below describe the public family configuration. Verify the orderable part, package, silicon revision and software before using them in a production design. [NXP i.MX 94 product page](https://www.nxp.com/products/i.MX94)

```{figure} https://cdn.embedsbc.com/docs/knowledge/processors/nxp/imx94/official-block-diagram.webp
:alt: Official i.MX 94 family block diagram showing the Cortex-A55 cluster, Cortex-M real-time and safety domains, EdgeLock, media blocks and the three-port TSN switch.
:class: soc-architecture
:target: https://cdn.embedsbc.com/docs/knowledge/processors/nxp/imx94/official-block-diagram.webp

i.MX 94 family block diagram. Source: [NXP product documentation](https://www.nxp.com/products/i.MX94#block-diagram) · [Original PDF, page 2](https://www.nxp.com/assets/block-diagram/en/i.MX94.pdf#page=2).
```

## Public family specifications

| Subsystem | NXP’s published family configuration |
| --- | --- |
| Application CPU | Up to four Arm Cortex-A55 cores |
| Real-time processing | Two Cortex-M7 and two Cortex-M33 cores across real-time and safety domains in the family diagram |
| Ethernet switch | Three-port TSN switch, with up to 2.5 GbE on two ports |
| Ethernet endpoints and EtherCAT | Three 1 GbE TSN MACs listed at block level. The two-port EtherCAT subdevice controller is multiplexed with the switch. NXP lists up to five multiplexed external Ethernet ports |
| Memory and storage | 32-bit LPDDR4 or LPDDR5 with inline ECC, up to 4.2 GT/s as listed by NXP. Three SD/SDIO/eMMC interfaces and two Octal SPI interfaces |
| Display and inference | Hardware compositor, one four-lane LVDS output up to 1080p60, and eIQ Neutron NPU |
| Packaging | 19 × 19 mm and 15 × 15 mm FCBGA options |

[NXP family features](https://www.nxp.com/products/i.MX94#features) · [NXP family fact sheet](https://www.nxp.com/docs/en/fact-sheet/iMX94FAMFS.pdf)

## Map the Ethernet ports before choosing a carrier

For an i.MX 94 system on module (SoM), ask for the pinout in the **intended operating mode**. Suppose two field cables must forward traffic and a third cable carries maintenance requests. Trace the field pair to two switch ports. For maintenance, establish whether the connector uses a separate host MAC or reaches the CPU through the switch. Those designs need different isolation tests.

Use the {download}`SoM port worksheet </compare/templates/imx-som-port-review.csv>` to mark each path. If both field cables only carry messages to or from the application, compare {doc}`i.MX 93 and i.MX 94 </compare/imx93-vs-imx94>` before reserving switch pins.

Now add an EtherCAT subdevice connection. Its pins can overlap the TSN switch resources. Request the multiplexing matrix for the selected package and check both field routes again with EtherCAT enabled.

### Can an i.MX 94 SoM expose every required Ethernet port?

Count independent routes on the module and carrier. Use the following rows as requests to verify against the [family interface description](https://www.nxp.com/products/i.MX94) and the selected package. The combination is hypothetical.

| Requested role | Module evidence | Carrier and software evidence |
| --- | --- | --- |
| Two switched links | Two distinct switch port IDs, mux assignments and PHY locations | Two connector routes. Traffic entering one port increments the expected egress counters on the other. |
| Host management | A separate host MAC route or a documented management path through the switch | Identify the Linux interface and verify management traffic reaches the intended host endpoint. |
| EtherCAT subdevice | List which switch signals the selected mode reuses. | Trace each required PHY and check that all mandatory network paths remain available in that mode. |

If selecting EtherCAT removes one of the two required switch routes, reject that pin assignment before laying out the carrier. Repeat the check when the preproduction pinout or firmware changes.

NXP describes industrial control and automotive edge connectivity as target applications. For a scheduled traffic design, qualify the specific TSN functions required by the network, such as time synchronization or scheduled transmission, on the selected release and topology. Measure synchronization error and worst observed forwarding latency under competing traffic. Record the traffic mix, timestamping method and test duration with the result. [NXP launch announcement](https://www.nxp.com/company/about-nxp/newsroom/NW-NXP-NEW-IMX94-APPLICATIONS-PROCESSORS)

For each exposed connector, record the fabric port, VLAN membership and actual forwarding or host termination path. Run separate allowed and denied flows between field and management ports, and map the timestamp point and PHC for the tested traffic. Use the {doc}`gateway VLAN test </guides/linux/validate-vlan-segmentation-embedded-linux-gateway>` and {doc}`PTP loss and recovery test </guides/linux/test-ptp-clock-loss-and-recovery>` on the intended carrier and BSP.

## Qualify the Linux and real-time domains

NXP lists Linux, Zephyr and FreeRTOS among its OS options. Confirm the software release and supported features for the exact board and silicon. Record which core owns each timing-sensitive task, how it exchanges data with Linux, and what happens to the controlled outputs when either domain restarts. Confirm which safety materials apply to the selected part and intended use. [NXP software and documentation](https://www.nxp.com/products/i.MX94#documentation)

For a related i.MX device aimed at vision and larger application workloads, see {doc}`imx95`. For a board-level software validation checklist, see {doc}`/guides/linux/what-is-a-board-support-package`.

For a gateway port budget, see {doc}`/compare/imx94-vs-imx95`. For timing and queue validation, see {doc}`/guides/linux/tsn-embedded-linux`.

## Allocate port and peripheral ownership explicitly

| Domain decision | Evidence on the selected image |
| --- | --- |
| Linux management endpoint | Named connector, controller and PHY route, with link and counters under concurrent load. |
| Real-time I/O | Owner for pins, interrupts and peripheral clocks, plus firmware revision and timing under Linux load. |
| Scheduled Ethernet forwarding | Fabric ingress and scheduled egress port, traffic class and queue, time base, gate configuration, frame sizes and offered load. |
| Pins shared with EtherCAT | Active mux mode, PHY routing and per-port counters with the full required connector set enabled. |

This allocation is a design worksheet. Confirm which roles can run together on the selected pins and firmware. Record the BSP, clock uncertainty, test duration and packet loss with the measured delay. Use the {doc}`TSN acceptance checks </guides/linux/tsn-embedded-linux>` for the scheduled stream. If carrier drops, use the {doc}`Ethernet evidence checklist </guides/linux/troubleshoot-ethernet-link-flaps>` to compare the local connector with the peer port. If carrier stays up, measure the fabric path separately from a flow terminating at the host MAC.
