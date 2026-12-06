---
content_updated: "2026-12-06"
---

# Persistent Logs for Embedded Linux Devices

~~~{eval-rst}
.. meta::
   :description: Retain prior-boot logs within a storage and write budget and verify what survives resets and abrupt power cuts.
~~~

Persistent logs are useful when they distinguish the boot that failed from the boot after it. Use a boot identifier and application event IDs, cap local storage and keep an independent copy of the most important events if the design needs evidence across sudden power loss.

~~~{figure} https://cdn.embedsbc.com/docs/knowledge/guides/linux/persistent-logs-embedded-linux/log-retention-path.webp
:alt: A log flows from a tagged event into bounded local storage and an independent recorder before recovery analysis.
:class: engineering-diagram

Prior-boot retention and survival across abrupt power loss are separate qualification checks.
~~~

## Verify the previous boot is available

On a systemd image, inspect the effective journald configuration. If required, use a journald drop-in to select `Storage=persistent` and set limits such as `SystemMaxUse=` and `SystemKeepFree=` according to the writable filesystem and service workload. Confirm the filesystem is mounted and the journal has switched to persistent storage. These limits apply to journal behavior. Budget other writers separately. [journald configuration](https://www.freedesktop.org/software/systemd/man/latest/journald.conf.html)

~~~sh
journalctl --list-boots
journalctl -b -1 -u edge-service.service --no-pager
journalctl --disk-usage
~~~

Replace the unit name with the service under investigation. Capture the old boot ID if known, since `-1` refers to the previous boot in the journal being queried. Use monotonic timestamps for event order within a boot and a separate time reference when correlating across devices. [journalctl manual](https://www.freedesktop.org/software/systemd/man/latest/journalctl.html)

| Test | Pass evidence |
| --- | --- |
| Clean restart | The previous boot and a known event are retrievable. |
| Sustained log burst | Local usage stays within the planned budget and essential events remain available under the chosen rate limits. |
| Abrupt cut on a lab unit | The newest recovered event can be compared with an independent record; the evidence gap is measured. |
| Network interruption | Forwarded events resume under the intended buffering and retention policy. |

Run these tests with production verbosity and retention settings. Use {doc}`/guides/storage/emmc-power-loss-recovery` for the durability test method and {doc}`/compare/mqtt-vs-http-device-telemetry` for remote delivery semantics.

Keep the last event found in local storage and the last event accepted by the remote application as separate observations. For periods when the network is unavailable, see {doc}`embedded-linux-offline-telemetry-queue` for retention and {doc}`embedded-linux-offline-timekeeping` for interpreting timestamps after a correction.
