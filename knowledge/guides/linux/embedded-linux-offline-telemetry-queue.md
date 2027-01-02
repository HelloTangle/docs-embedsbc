---
content_updated: "2027-01-02"
---

# Designing an Offline Telemetry Queue & Outage Buffer Calculator

~~~{eval-rst}
.. meta::
   :description: Size an embedded Linux offline telemetry queue or 5G edge video buffer with our interactive calculator, and verify retries, overflow and replay recovery.
~~~

**Short answer:** An **offline telemetry or edge-recording queue** buffers locally committed data on flash during cellular/WAN outages and drains the backlog once the receiver acknowledges delivery. Size the partition for **peak ingest × maximum outage** plus filesystem overhead, and verify that sustained reconnect uplink exceeds live ingest so the backlog can actually drain.

[Outage Buffer Calculator](#offline-buffer-budget) · [Sizing Inputs](#size-the-queue-and-the-recovery-window) · [Commit, Retry & Retire](#commit-retry-and-retire-an-event) · {doc}`Storage Endurance Calculator </guides/storage/emmc-health-on-linux>`

~~~{figure} https://cdn.embedsbc.com/docs/knowledge/guides/linux/embedded-linux-offline-telemetry-queue/offline-queue-recovery.webp
:alt: A locally committed event stays queued during an outage and is retired after the required receiver acknowledgement.
:class: engineering-diagram

Retain an event through retries until the receiver meets the application's acceptance rule.
~~~

(offline-buffer-budget)=
## Offline queue & 5G outage buffer calculator

Estimate local storage required during a WAN or cellular outage and how long backlog replay takes after reconnect (while new streams or telemetry keep arriving). Uses decimal units (1 MB = 10⁶ bytes, 1 GB = 10⁹ bytes); reserve extra space for filesystem journals, wear-leveling headroom and TLS/protocol overhead.

~~~{raw} html
<form id="offline-buffer" class="engineering-budget" hidden>
  <div class="db-head">
    <strong>Offline Buffer &amp; Uplink Drain</strong>
    <div>
      <button type="button" data-example="cam5g">3× 1080p + 5G (4 h)</button>
      <button type="button" data-example="iot24h">IoT Telemetry (24 h)</button>
    </div>
  </div>
  <fieldset>
    <legend>Local ingest profile</legend>
    <div class="db-grid">
      <label>Concurrent streams<input name="streams" type="number" min="0" max="64" step="any" required value="3"></label>
      <label>Bitrate per stream (Mbit/s)<input name="bitrateMbps" type="number" min="0" max="500" step="any" required value="8"></label>
      <label>Metadata / AI events (kB/s)<input name="metaKBs" type="number" min="0" max="100000" step="any" required value="50"></label>
    </div>
  </fieldset>
  <fieldset>
    <legend>Outage &amp; recovery window</legend>
    <div class="db-grid">
      <label>Outage duration (hours)<input name="outageHours" type="number" min="0.01" max="720" step="any" required value="4"></label>
      <label>Sustained uplink (Mbit/s)<input name="uplinkMbps" type="number" min="0.01" max="10000" step="any" required value="40"></label>
      <label>Local buffer quota (GB)<input name="storageGB" type="number" min="0.01" max="100000" step="any" required value="64"></label>
    </div>
  </fieldset>
  <div class="db-results" aria-live="polite" aria-atomic="true">
    <dl class="db-grid">
      <div><dt>Total local ingest</dt><dd data-value="ingest"></dd></div>
      <div><dt>Outage backlog</dt><dd data-value="backlog"></dd></div>
      <div><dt>Storage headroom</dt><dd data-value="headroom"></dd></div>
      <div><dt>Backlog drain time</dt><dd data-value="drain"></dd></div>
    </dl>
    <p class="db-status"></p>
  </div>
</form>
~~~

On the target Linux device, verify actual partition headroom and sustained write rates with `df -h /var/lib/queue` and `iostat -xm 5` during a simulated disconnect before locking flash capacity.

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
