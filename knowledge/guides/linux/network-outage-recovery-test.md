---
content_updated: "2026-12-20"
---

# Building a Network Outage Recovery Test

~~~{eval-rst}
.. meta::
   :description: Measure link return, first valid service operation and backlog drain during a controlled network outage and reconnect test.
~~~

A useful outage test measures service recovery as well as link recovery. Use an isolated bench and define the representative operation, reconnect policy and acceptable loss or delay before introducing a fault. Download the {download}`network recovery CSV <templates/network-outage-recovery.csv>`.

~~~{figure} https://cdn.embedsbc.com/docs/knowledge/guides/linux/network-outage-recovery-test/network-recovery-timeline.webp
:alt: Record fault injection, physical link recovery, first accepted operation and the return to normal queue depth.
:class: engineering-diagram
~~~

| Test case | Evidence to collect | What to verify |
| --- | --- | --- |
| Brief physical disconnect | Fault trigger and carrier down/up on each endpoint | The device reaches its normal link mode and completes the first valid operation |
| Upstream path unavailable with carrier up | First failed request, endpoint logs and retry attempts | The recovery policy handles the outage without relying on a carrier event |
| Reconnect while new traffic continues | Unique accepted IDs, local backlog and timestamps | Backlog drains at the required net rate without unreported loss or duplicate side effects |
| Restart during outage | Previous and current boot IDs, retained queue and recovered events | Data survives according to the agreed local retention policy |

## Capture four distinct milestones

For a caching gateway, use a field counter that advances during the outage. Record the first response after reconnect and the first response containing a value sampled after recovery. If only the first timestamp is recorded, an old reading can look like a successful recovery. The {doc}`Modbus gateway example </compare/modbus-rtu-vs-tcp>` shows how a serial timeout affects other addresses.

Use a common external clock for the trigger, observed link recovery and service probe where possible. Record the first durable acceptance or successful operation at the boundary the workload requires. Finally, record when the backlog returns to the agreed depth under ongoing traffic. For a carrier-preserving outage, leave the carrier recovery field blank and record the reason.

Run a clean control and repeat the scenarios at representative load. Keep the fault duration, probe interval, observation window and event range with each result. A failure to confirm completion is an open outcome in the test record. Use {doc}`embedded-linux-offline-telemetry-queue` to choose the queue and replay policy and the {doc}`transport comparison </compare/mqtt-vs-http-device-telemetry>` to define what acknowledgement means.
