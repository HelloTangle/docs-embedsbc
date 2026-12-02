# What Is TSN? A Guide for Embedded Linux

~~~{eval-rst}
.. meta::
   :description: Understand TSN clock synchronization and Ethernet queue scheduling, then test latency and jitter under competing traffic on embedded Linux.
~~~

Time-Sensitive Networking (TSN) is a set of IEEE 802.1 mechanisms for delivering Ethernet traffic with predictable timing. An embedded controller might need its cyclic updates to arrive on time while diagnostics and bulk transfers share the same link. A design must specify both how clocks agree and when each egress queue may transmit. [IEEE 802.1 TSN Working Group](https://1.ieee802.org/tsn/)

~~~{figure} https://cdn.embedsbc.com/docs/knowledge/guides/linux/tsn-embedded-linux/tsn-gate-timing.webp
:alt: Illustrative repeating TSN cycle with a reserved transmission window, time for other traffic, and a guard interval before the next cycle.
:class: engineering-diagram
:target: https://cdn.embedsbc.com/docs/knowledge/guides/linux/tsn-embedded-linux/tsn-gate-timing.webp

A simplified egress schedule. The cycle and queue assignments are illustrative. Configure the schedule for each port in the real path.
~~~

## Choose a mechanism for each requirement

| Requirement | Mechanism | Evidence to collect |
| --- | --- | --- |
| A common time base | IEEE 802.1AS time synchronization where the chosen profile requires it | Clock identity and offset during startup, steady state and clock changes |
| Scheduled egress | Time-aware queue gates, associated with IEEE 802.1Qbv | Schedule, queue mapping and gate execution mode at every relevant egress port |
| Limited interference | A guard interval or frame preemption where supported and configured | Maximum interfering frame size and whether preemption is operational at each link |
| End-to-end delivery | A traffic and topology plan covering every hop | Latency distribution, loss and deadline misses under the intended load |

A synchronized clock can provide the time base for a gate schedule. At each egress port, the gate state determines which traffic classes are eligible. On Linux, `taprio` can express gate schedules. The scheduling mode and whether the NIC performs full hardware offload depend on the driver and hardware. Inspect the active configuration before interpreting latency. [Linux TAPRIO manual](https://man7.org/linux/man-pages/man8/tc-taprio.8.html)

## Test under contention

1. Save the topology, link speeds, switch firmware, kernel, NIC driver and the traffic class mapping. Inspect timestamping capabilities with `ethtool -T eth0` and queue statistics with `tc -s qdisc show dev eth0`. Use the real interface name.
2. Run the cyclic traffic alone, then repeat with competing traffic on the same scheduled egress path. Keep the offered load, packet sizes, run duration and timing method with the results.
3. For one-way latency, use endpoints with a common time base and document the timestamping points. Report clock offset, median, high percentiles, maximum observed delay and count of missed deadlines. A round-trip test measures a different quantity.
4. Calculate guard space for the actual link and preemption configuration. For intuition, serializing 1,500 bytes at 1 Gb/s takes 12 µs, before Ethernet overhead and interframe spacing. A real blocking estimate uses the complete on-wire occupancy of the interfering frame.

These are a calculation and a test procedure. Validate the timing on the release and hardware that will ship. For an example of switch and endpoint integration on a processor, see {doc}`/processors/nxp/imx94`.

To trace synchronization from the network into the application, see {doc}`linux-ptp-hardware-timestamping`.
