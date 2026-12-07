---
content_updated: "2026-12-06"
---

# Designing an Offline Telemetry Queue

~~~{eval-rst}
.. meta::
   :description: Size a persistent telemetry queue for network outages and test retries, overflow, replay and recovery after a reboot.
~~~

An offline telemetry queue keeps events on the device until the receiving side reaches the acknowledgement boundary the application requires. Design the queue for a specific outage, a maximum storage budget and an explicit policy for overflow.

~~~{figure} https://cdn.embedsbc.com/docs/knowledge/guides/linux/embedded-linux-offline-telemetry-queue/offline-queue-recovery.webp
:alt: A locally committed event stays queued during an outage and is retired after the required receiver acknowledgement.
:class: engineering-diagram

Retain an event through retries until the receiver meets the application's acceptance rule.
~~~

## Size the queue and the recovery window

| Input | What to measure or decide |
| --- | --- |
| Arrival rate | Record the normal rate and the longest expected burst. Use an arrival profile if the rate is uneven. |
| Stored size per event | Measure encoded records plus framing, metadata and storage overhead under the actual write pattern. |
| Outage duration | Choose the longest outage the retention policy must cover. Include reboot and reconnect delays. |
| Drain rate | Measure events acknowledged per second while new events are still arriving. |

For a steady illustrative case, **2 events/s for 6 hours gives 43,200 events**. At an assumed 320 bytes of occupied queue storage per event, the queue would use about **13.8 MB** before additional reserve or filesystem headroom. Once connected, if the receiver durably accepts 10 events/s and 2 events/s still arrive, the net drain rate is 8 events/s and the backlog takes about **90 minutes** to clear. If the acceptance rate does not exceed the arrival rate, the backlog cannot shrink under those conditions.

## Commit, retry and retire an event

Assign an ID that remains stable across retries and reboots. Commit the event locally before telling its producer that it is safely queued, if the design makes that guarantee. Retire the event after the receiver reaches the agreed acceptance boundary. If the receiver records it but the reply is lost, retry the same ID and let the receiver deduplicate. Keep the receiver's deduplication window long enough for the planned replay interval.

Set a hard queue cap. Decide whether to reject new data, evict older data, or reserve capacity for critical events, and count what is discarded. Test overflow, reboot during an outage, and power loss around append and acknowledgement. Compare the receiver's final event IDs and local removal log with an independent record. Use the {doc}`transport acknowledgement comparison </compare/mqtt-vs-http-device-telemetry>` and {doc}`storage durability test </guides/storage/emmc-power-loss-recovery>` for the separate protocol and disk checks. [Linux write-back cache control](https://docs.kernel.org/block/writeback_cache_control.html)

Use the [network outage recovery test](network-outage-recovery-test.md) to check durable delivery and backlog drain after the link and session recover.
