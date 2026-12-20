---
content_updated: "2026-12-20"
---

# i.MX 93 vs. i.MX 94 for Industrial Control and TSN

~~~{eval-rst}
.. meta::
   :description: Choose an i.MX 93 or i.MX 94 SoM for a Linux controller. Compare Ethernet endpoints, switched forwarding and EtherCAT routing with a port worksheet.
~~~

Start with **i.MX 93** if Linux consumes or generates the traffic on one or two Gigabit Ethernet ports. Evaluate **i.MX 94** if packets must pass between field ports through an integrated switch, or if the design needs the integrated EtherCAT subdevice function. Decide which frames must reach the CPU before counting connectors.

~~~{raw} html
<figure class="selection-map">
  <div><span>Sensor uplink</span><strong>i.MX 93 MAC</strong><span>Linux consumes the data</span></div>
  <div><span>Field port A</span><strong>i.MX 94 switch</strong><span>Frame leaves field port B</span></div>
  <div><span>EtherCAT line</span><strong>i.MX 94 subdevice</strong><span>Recheck shared switch signals</span></div>
  <figcaption>Three possible traffic paths. The two i.MX 94 rows represent separate routing checks.</figcaption>
</figure>
~~~

## What changes between these processors?

| Design requirement | {doc}`i.MX 93 </processors/nxp/imx93>` | {doc}`i.MX 94 </processors/nxp/imx94>` |
| --- | --- | --- |
| Application and control | Up to two Cortex-A55 cores and a Cortex-M33 | Up to four Cortex-A55 cores plus two Cortex-M7 and two Cortex-M33 cores across different domains |
| Ethernet endpoints | Two Gigabit Ethernet interfaces at family level, one with TSN support | Three 1 GbE TSN MACs listed at block level. Confirm the exposed combination. |
| Forwarding between cables | Plan an external switch or qualify a software bridge if forwarding is required. | Integrated three-port TSN switch with up to 2.5 GbE on two ports |
| EtherCAT | Identify the required role and any external controller. | Two-port EtherCAT subdevice controller multiplexed with the switch. Check the actual pin configuration. |
| Module selection | Check the fitted derivative. Two A55 cores do not guarantee an NPU. | Check part status, package, PHY connections and software support for the selected mode. |

The [i.MX 93 family specifications](https://www.nxp.com/products/i.MX93) describe the endpoint capabilities. The [i.MX 94 family page](https://www.nxp.com/products/i.MX94) identifies the switch and shared EtherCAT functions and currently labels the family preproduction. Check availability for the exact ordering code before freezing a production design.

## Does a two-port controller need a switch?

Consider two external cables. Cable A receives sensor data and cable B carries results to a supervisor. If the application reads each sample and generates a new message, both links can terminate at the host. Map two independent MAC paths and test whether the application meets its deadline. An i.MX 93 configuration exposing both routes is a candidate.

Now require unrelated traffic to enter A and leave B while Linux is busy. The same two connectors have acquired a forwarding requirement. Compare an i.MX 94 switch path with an external switch on the i.MX 93 design. Include a software bridge in the same test if the design allows host-dependent forwarding. A requirement to continue forwarding during a host restart needs a separate restart test because reset, clocks and switch initialization can be shared.

## Worked check for a 250 µs forwarding deadline

Assume an egress port with no frame preemption. At 1 Gb/s, a 1,518-byte Ethernet frame already on the wire occupies **12.144 µs** for the frame bytes alone. At 100 Mb/s those bytes occupy **121.44 µs**. If an urgent frame arrives just after transmission starts, the slower link can consume nearly half the deadline before the urgent frame starts transmitting.

| Evidence | What to record |
| --- | --- |
| Link | Negotiated speed on both ports, maximum interfering frame size and whether preemption is active |
| Schedule | Egress queue, gate opening, clock source and largest observed wait |
| Delivery | Ingress and egress timestamps on a common time base, missed deadlines and lost sequence numbers |

The arithmetic excludes preamble, inter-frame gap, processing, queueing and the urgent frame itself. Measure the complete path under load. Use the {doc}`TSN guide </guides/linux/tsn-embedded-linux>` to separate clock synchronization from egress scheduling.

## How to compare two SoM pinouts

Download the {download}`SoM port and ownership worksheet <templates/imx-som-port-review.csv>`. Use a separate copy for each module and carrier revision. The roles are examples. Mark unused rows explicitly.

1. Copy the full processor code from the assembly list. Record firmware and device tree revisions before comparing results.
2. Trace the two field connectors and any management connector to a PHY, module pins and controller. Mark signals shared with EtherCAT. Stop if two mandatory functions require the same pins in different modes.
3. Send a numbered field-to-field flow and a distinct host-bound flow. Compare physical counters with host counters. Repeat with the approved display and real-time workloads running.
4. Save the largest delay and the behavior during link loss. Keep untested combinations open even if the package diagram shows every required block.

For a high-speed host uplink, use {doc}`i.MX 94 vs. i.MX 95 <imx94-vs-imx95>`. For a camera and local display, continue with {doc}`i.MX 93 vs. i.MX 95 <imx93-vs-imx95>`. Before changing the module, review {doc}`carrier compatibility </guides/linux/som-carrier-board-compatibility>`.
