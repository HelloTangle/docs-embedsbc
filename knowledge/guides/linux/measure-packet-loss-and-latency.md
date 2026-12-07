---
content_updated: "2026-12-07"
---

# Measuring Packet Loss and Latency on Embedded Linux

~~~{eval-rst}
.. meta::
   :description: Use sequence IDs, matched measurement windows and clock evidence to separate missing packets, late packets and application timeouts.
~~~

Define the traffic and measurement boundary before computing packet loss or latency. A link can deliver a packet while the application discards it or handles it after its deadline. Record those outcomes separately.

~~~{figure} https://cdn.embedsbc.com/docs/knowledge/guides/linux/measure-packet-loss-and-latency/packet-measurement-boundaries.webp
:alt: A sequence identifier and timestamp are recorded at sender and receiver so packet delivery and application handling can be compared.
:class: engineering-diagram
~~~

| Metric | Measurement boundary | Required evidence |
| --- | --- | --- |
| Packet loss | A known sent cohort compared with unique received sequence IDs | Sent IDs, received IDs and a stated observation cutoff |
| Deadline misses | Packets that reach the chosen receive boundary too late or not at all | Per-packet deadline, arrivals and late count |
| Round-trip time | Request send to response receive on one endpoint clock | Matching IDs and clearly stated endpoint processing |
| One-way delay | A declared transmit point to a declared receive point | Timestamp points, a common clock or mapping, and uncertainty |

## Keep the offered load and cutoff explicit

Specify direction, payload size, offered rate, workload and sample count. Capture both endpoints at the closest available observation points and note any capture drops. Stop admissions at the end of the run and record late arrivals during a stated drain window. Keep duplicates separate so they cannot make a missing sequence look delivered. In an illustrative 1,000-packet run, 990 arrive before the deadline, seven arrive late within the observation window and three remain missing at cutoff. Report **1% deadline misses** and **0.3% missing at cutoff** with those boundaries.

Compare application logs with interface counters and any queue statistics collected over the same period. Rising hardware errors, queue drops and receiver-side rejections suggest different next checks. An isolated counter delta rarely identifies a specific missing packet. [Linux network statistics](https://docs.kernel.org/networking/statistics.html)

For common time and timestamp boundaries, see {doc}`linux-ptp-hardware-timestamping`. For controlled competing traffic, see {doc}`tsn-embedded-linux`. For carrier changes use {doc}`troubleshoot-ethernet-link-flaps`.
