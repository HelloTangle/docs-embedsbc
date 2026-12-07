---
content_updated: "2026-12-07"
---

# Troubleshooting Ethernet Link Flaps on Embedded Linux

~~~{eval-rst}
.. meta::
   :description: Distinguish physical carrier changes from IP and service failures using two-ended logs, negotiated link modes and counter deltas.
~~~

An Ethernet link flap is a repeated carrier down and up event. Start by confirming that the Ethernet carrier actually changes. An IP lease failure or an application timeout can occur while the link stays up.

~~~{figure} https://cdn.embedsbc.com/docs/knowledge/guides/linux/troubleshoot-ethernet-link-flaps/ethernet-link-evidence.webp
:alt: Compare carrier, negotiated modes and counters on both sides before changing the link configuration.
:class: engineering-diagram
~~~

## Collect both ends of the same event

| Evidence | What to keep | What it can show |
| --- | --- | --- |
| Carrier timeline | Kernel or switch-port log, interface identity and event timestamps | Whether both ends saw the link transition |
| Negotiated mode | Speed, duplex, auto-negotiation state and link partner information where exposed | Whether the link returns with a different mode |
| Counter deltas | Interface and driver statistics before and after the event | Changes in receive errors, drops or resets |
| External conditions | Cable route, power state, peer port and device workload | Whether a controlled replacement or load change reproduces the symptom |

On a Linux lab unit, run the following against the physical interface under test. Replace the interface name if needed.

~~~sh
ip monitor link
ip -s -s link show dev eth0
ethtool eth0
ethtool -S eth0
~~~

Driver-specific statistics and counter resets vary. Record the boot ID and interface identity with each snapshot; compare deltas only across a continuous observation window. Read logs on the peer as well because a local report alone may omit which end initiated the event. [Linux interface statistics](https://docs.kernel.org/networking/statistics.html)

## Change one variable at a time

If carrier drops at both ends, test with a known-good cable and peer port separately, then check the supply and PHY reset records. If carrier stays up and errors rise, check signal conditions and the actual negotiated mode. If carrier and counters stay stable but the service fails, trace IP connectivity and the application exchange. Record whether each change affects the fault over the same workload and observation window.

Continue with {doc}`measure-packet-loss-and-latency` to localize loss and {doc}`network-outage-recovery-test` to measure service recovery after the link returns.
