---
content_updated: "2026-12-07"
---

# Integrated vs. External Managed Ethernet Switch for Industrial Gateways

~~~{eval-rst}
.. meta::
   :description: Compare on-chip and external Ethernet switches by port routing, host-link bandwidth, TSN egress scheduling, PTP timestamps, and recovery.
~~~

Choose an integrated switch when the SoC exposes the required ports and the production software supports the needed forwarding, scheduling and management. An external managed switch is a candidate when the port mix, scheduling features, or fault boundaries require a separate device. Draw the user-port forwarding path, the host traffic path and the management path before selecting either topology.

~~~{figure} https://cdn.embedsbc.com/docs/knowledge/compare/integrated-vs-external-ethernet-switch/gateway-switch-topologies.webp
:alt: Two gateway topologies show field ports connected to an on-chip switch fabric with an internal host path or to an external switch using a dedicated host link.
:class: engineering-diagram

Both diagrams show the path toward host services. In either topology, eligible traffic between user ports can stay in the switch fabric.
~~~

## Compare the paths and ownership

| Decision | Integrated Ethernet switch | External managed switch | Evidence to collect |
| --- | --- | --- | --- |
| Port routing | Map each connector to its PHY and on-chip switch port, and check package and pin-mux limits. | Map the switch's user ports, PHYs and host-facing port, and verify how the host controls the switch. | Schematic and enabled port map showing which connectors operate together. |
| Forwarding and host bandwidth | Identify the internal host path and any traffic punted to software. | Size the CPU link for host-bound, host-originated and software-forwarded traffic. Hardware-switched user-port traffic can stay in the fabric. | User-port and host-port counter deltas for switched, host-terminated, and software-forwarded flows. |
| TSN scheduling | Confirm that the selected on-chip egress port can apply the required gate schedule. | Confirm scheduling on the switch egress port. A schedule on the host MAC covers traffic it transmits. | Egress port, traffic class, queue, gate cycle and measured delay under competing traffic. |
| PTP and timestamps | Identify which device and PTP hardware clock (PHC) timestamp the required traffic. | Confirm switch-port timestamp support and determine which clock the host can read or discipline. | Timestamp point, clock identity, synchronization error and measurement window. |
| Failure and management | Determine which host resets also reset the fabric or interrupt its configuration. | Confirm power, reset and configuration dependencies. A separate chip still needs its own validated recovery behavior. | Reachability and forwarding during host reboot, port loss and any supported switch restart. |

Linux Distributed Switch Architecture distinguishes user ports from the CPU path. Hardware timestamping and egress scheduling depend on the device and driver that handle the relevant traffic. For a separately managed switch, confirm the vendor-independent requirements against the actual management interface and the deployed configuration. [Linux DSA architecture](https://docs.kernel.org/networking/dsa/dsa.html) · [Linux timestamping](https://docs.kernel.org/networking/timestamping.html) · [TAPRIO documentation](https://man7.org/linux/man-pages/man8/tc-taprio.8.html)

## Size a gateway with two field ports and a service port

Consider two 1 GbE field ports and a separate service connector. In both candidates, route service access to an independent host MAC if the design must retain access through a switch reset while the host stays up. A host reboot stops local management services, so continued access during that event requires an independently running management endpoint. Check whether the board's power and reset dependencies meet the chosen requirement.

Suppose two field flows each deliver **600 Mb/s of payload** toward host services at the same time. A single **1 Gb/s** host link in that direction is insufficient even before Ethernet overhead. Separately test a flow forwarded from one field port to the other. When that flow is offloaded and has no CPU copy, its payload can remain in the fabric. Budget normal host traffic and diagnostic mirroring separately.

## Qualify forwarding, timing and recovery

1. **Verify the forwarding path.** Send a known flow between the field ports, then one to the host. Compare counter deltas and check whether any expected hardware offload actually applies on the shipping image.
2. **Verify the scheduled egress.** Run the scheduled class alongside representative background traffic. Record the egress port and timestamp clock, then report delay and missed deadlines over the stated run. Use the {doc}`TSN guide </guides/linux/tsn-embedded-linux>` and {doc}`PTP timestamping guide </guides/linux/linux-ptp-hardware-timestamping>`.
3. **Verify recovery on the bench.** Test port loss, host reboot and a switch restart where supported. Track field forwarding, the management session and successful delivery independently. Use the {doc}`network outage recovery test </guides/linux/network-outage-recovery-test>` for the operation and backlog timeline.

Select the topology that clears the port, timing and recovery gates. Save the firmware and image versions, topology, test traffic, and observed results with the selection record.
