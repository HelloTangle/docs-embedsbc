---
content_updated: "2026-12-20"
---

# NXP i.MX 94 vs. i.MX 95 for Industrial Gateways

~~~{eval-rst}
.. meta::
   :description: Compare the i.MX 94 integrated TSN switch and EtherCAT routing with i.MX 95 host interfaces for industrial gateways.
~~~

Start with what the gateway must do to each frame. A line or ring topology may require forwarding through an integrated switch. An edge computer may need a high-speed host uplink plus separate switching. The i.MX 94 has an integrated three-port TSN switch. The i.MX 95 family offers up to 10 GbE on an enabled 19 × 19 mm derivative. NXP lists the i.MX 94 family as preproduction and i.MX 95 as active. Verify the exact parts and supporting software. [NXP i.MX 94](https://www.nxp.com/products/i.MX94) · [NXP i.MX 95](https://www.nxp.com/products/i.MX95)

~~~{figure} https://cdn.embedsbc.com/docs/knowledge/compare/imx94-vs-imx95/gateway-forwarding-paths.webp
:alt: Two generic forwarding paths, one through external PHYs and an integrated switch, and one using an external switch and PHYs with a host uplink.
:class: engineering-diagram
:target: https://cdn.embedsbc.com/docs/knowledge/compare/imx94-vs-imx95/gateway-forwarding-paths.webp

Illustrative system topologies. Package options, PHYs, external switching and software determine what a specific board can expose.
~~~

## Compare the functions behind the connector

| Decision | i.MX 94 | i.MX 95 |
| --- | --- | --- |
| Switched Ethernet path | Integrated three-port TSN switch, with up to 2.5 GbE on two ports | Size switching separately when the design requires a forwarding fabric |
| Host Ethernet | Family page lists 1 GbE endpoint MACs. Confirm simultaneous external options | Two Gigabit Ethernet interfaces, plus 10 GbE on applicable 19 × 19 mm configurations |
| EtherCAT | Two-port subdevice controller multiplexed with the switch | Evaluate the device role, implementation and any additional hardware separately |
| Application and real-time compute | Up to four Cortex-A55 cores, plus Cortex-M7 and Cortex-M33 domains | Up to six Cortex-A55 cores, plus Cortex-M7 and Cortex-M33 domains |
| Software decision | Verify the switch and fieldbus feature set for the selected preproduction release | Verify the exact BSP, silicon revision, endpoint settings and any external switch driver |

Use the ordering and package tables for specific pin assignments. [NXP i.MX 95 industrial connectivity summary](https://docs.nxp.com/bundle/IMX95IEC/page/topics/introduction.html)

For a topology decision independent of the processor family, see the {doc}`integrated versus external Ethernet switch comparison <integrated-vs-external-ethernet-switch>`.

## Work through a gateway port budget

Fill in the {download}`SoM port worksheet <templates/imx-som-port-review.csv>` once for each candidate. Label the host connection and every external cable separately so an internal uplink cannot be counted again as a field connector. For two Gigabit endpoints with no high-speed uplink requirement, also check {doc}`i.MX 93 vs. i.MX 94 <imx93-vs-imx94>`.

For two switched uplinks, a management port and a two-port EtherCAT subdevice, label each connector by role. Map it to the controller, PHY, pin group and software feature. On i.MX 94, review the shared switch and EtherCAT resources before counting them as concurrently usable. On i.MX 95, an external switch may satisfy the two switched links. Qualify how its host link is wired and how management traffic and scheduled traffic are handled.

During validation, record forwarding latency with background traffic, clock synchronization error where relevant, and link recovery. If fieldbus and host traffic must operate together, run both concurrently and check that management remains reachable. These are engineering checks for the target system. See {doc}`/guides/linux/tsn-embedded-linux` for the measurement approach, and the {doc}`/processors/nxp/imx94` and {doc}`/processors/nxp/imx95` profiles for device-specific details.

## Validate which component forwards a frame

Keep an independent management path during the test, where the design provides one. For each host and switched flow, record physical ingress and egress, the VLAN treatment and the exact device that timestamps it. Repeat the {doc}`VLAN acceptance matrix </guides/linux/validate-vlan-segmentation-embedded-linux-gateway>` and {doc}`clock-source recovery test </guides/linux/test-ptp-clock-loss-and-recovery>` on both candidate designs.

Inject a known flow on one physical port and receive it at another while the host produces background traffic. Record ingress and egress counters, forwarding latency and packet loss. Use the switch and host counters to distinguish forwarding in the fabric from delivery to Linux and software forwarding.

| Test | What to record |
| --- | --- |
| Link and routing | Map each connector to its PHY and to a fabric port or host MAC. Save the active pin mode and verify simultaneous use with the required EtherCAT configuration. |
| Time-aware forwarding | The switch or endpoint applying the schedule, its actual egress port and queue, gate configuration, traffic class and timestamp clock. |
| Link loss and recovery | Which path stops forwarding, the recovery time and whether management stays available. |

These are acceptance tests for the actual carrier and software. Use the {doc}`PTP time-base checks </guides/linux/linux-ptp-hardware-timestamping>` before interpreting one-way delay. Run a fabric-to-fabric flow and a host-terminated flow separately. Use the {doc}`packet measurement guide </guides/linux/measure-packet-loss-and-latency>` to record each flow's sample window, timeout and counter deltas.
