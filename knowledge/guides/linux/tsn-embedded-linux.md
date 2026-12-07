---
content_updated: "2026-12-05"
---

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

Validate the timing on the release and hardware that will ship.

To trace synchronization from the network into the application, see {doc}`linux-ptp-hardware-timestamping`.

## Set timing and load limits before testing

The values below define an illustrative one-hop acceptance test. Set limits from the real control loop and path before measuring.

| Gate | Example condition | Evidence |
| --- | --- | --- |
| Clock quality | Measured alignment uncertainty stays within 2 µs across the timestamping endpoints. | Record the offset and its uncertainty throughout both test phases. Mark runs exceeding the timing budget. |
| Gate schedule | A 1 ms cycle with a 100 µs scheduled class window on the relevant egress. | Confirm base time, cycle, queue mapping and gate intervals. Account for serialization and guard time at the active link rate. |
| Traffic | One cyclic frame per period and known competing traffic on the same egress. | Record frame sizes and offered load. Run once with cyclic traffic alone and once with the planned competing load. |
| Delay and variation | Every observed one-way delay is at most 250 µs, with a peak-to-peak delay spread of at most 50 µs in the test window. | Record maximum, minimum, p99, count of missed deadlines and packet loss. Use maximum minus minimum for this stated definition of jitter. |

Account for timestamp uncertainty when declaring a borderline pass. Also report the sample count and run duration. Tests with representative contention provide evidence for that scenario, and broader guarantees need coverage of the planned operating envelope.

Use the [packet loss and latency guide](measure-packet-loss-and-latency.md) to qualify the scheduled stream under competing traffic. Record the egress port, traffic class and clock state for each run.
