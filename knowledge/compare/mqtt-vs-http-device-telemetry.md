---
content_updated: "2026-12-06"
---

# MQTT vs. HTTP for Device Telemetry

~~~{eval-rst}
.. meta::
   :description: Choose MQTT or HTTP for reconnecting devices by comparing acknowledgements, retry semantics, duplicates and offline queues.
~~~

A device that reconnects after an outage must decide which events to retry and when to remove them from local storage. MQTT and HTTP can both carry telemetry. Define the acceptance boundary first: receiving bytes, accepting a message at an intermediary, and durably recording an event are different operations.

~~~{figure} https://cdn.embedsbc.com/docs/knowledge/compare/mqtt-vs-http-device-telemetry/telemetry-ack-boundaries.webp
:alt: An event moves from a device queue through a transport acknowledgement to application acceptance before local deletion.
:class: engineering-diagram

Delete a queued event at the acknowledgement boundary that satisfies the application's durability promise.
~~~

## Compare delivery and recovery behavior

| Decision | MQTT 5.0 | HTTP |
| --- | --- | --- |
| Connection and routing | A client publishes to a broker. Topics and subscriptions handle routing. | A device sends requests to a known endpoint. Batching and downstream routing are application choices. |
| Delivery acknowledgement | With QoS 1, PUBACK covers the sender–receiver hop. Delivery can repeat. | The HTTP response has protocol semantics, and the application contract must specify what its success status confirms. |
| Reconnect and retries | Define session expiry and the client's own persistent outbound queue. Test what happens when session state is absent. | Retry after ambiguous failure only with semantics that make retry safe, such as a stable event ID with server-side deduplication. |
| Backlog and loss | Budget local retention and any broker or subscription limits separately. | Budget local retention, batch size and the API's backpressure or rate limits. |

QoS 2 has a specific protocol exchange. Independently define how your application avoids duplicate side effects across restarts. A broker acknowledgement can be sufficient for one deployment. If the requirement is a durable downstream record, require evidence at that boundary. [MQTT 5.0](https://docs.oasis-open.org/mqtt/mqtt/v5.0/mqtt-v5.0.html) · [RFC 9110 HTTP semantics](https://www.rfc-editor.org/rfc/rfc9110.html)

## Test an ambiguous acknowledgement

Use an isolated test endpoint and monotonic event IDs. Interrupt connectivity after the receiving side records an event but before the device receives its acknowledgement. Reconnect, retransmit according to policy and compare the external record with the device's queue. Check that the event is retained until the specified acknowledgement, that it appears once in the application record, and that subsequent events drain at the required rate. Repeat with a device reboot while offline. For local evidence during this test, see {doc}`/guides/linux/persistent-logs-embedded-linux`.

Once the acknowledgement boundary is defined, use the {doc}`offline queue design guide </guides/linux/embedded-linux-offline-telemetry-queue>` to calculate stored backlog and measure how quickly it drains while new events arrive.

Use the same [network outage recovery test](../guides/linux/network-outage-recovery-test.md) for either protocol, with stable record IDs and a receiver-side definition of durable acceptance.
