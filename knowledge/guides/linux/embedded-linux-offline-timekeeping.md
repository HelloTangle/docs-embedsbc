---
content_updated: "2026-12-06"
---

# Keeping Time on Offline Embedded Linux Devices

~~~{eval-rst}
.. meta::
   :description: Use monotonic timing, boot IDs and clock-quality metadata to keep offline logs and telemetry interpretable after clock correction.
~~~

An offline device can measure elapsed time even when its wall clock is wrong. Record event order and duration independently from absolute time. Mark how the wall clock was obtained and whether it is trusted before using it for cross-device comparisons.

~~~{figure} https://cdn.embedsbc.com/docs/knowledge/guides/linux/embedded-linux-offline-timekeeping/offline-clock-domains.webp
:alt: Device events retain a boot ID, sequence and local timing alongside a separately qualified wall-clock timestamp.
:class: engineering-diagram

Store the clock source and its quality with each wall-clock value so later analysis can account for synchronization.
~~~

## Choose a clock for each job

| Need | Clock or identifier | Boundary to record |
| --- | --- | --- |
| Time an operation within one boot | `CLOCK_MONOTONIC` | Linux excludes time spent suspended. Do not compare raw values between boots. |
| Include suspend in elapsed time | `CLOCK_BOOTTIME` | Verify that suspend time belongs in the metric. This clock is also relative to a boot. |
| Give an event an absolute timestamp | `CLOCK_REALTIME` plus a source and quality flag | The wall clock can be corrected; an available time value can still be inaccurate. |
| Preserve event order across retries | Stable event ID and a sequence allocated by the queue | Use boot IDs for per-boot context. Across boots, retain a persistent sequence if total ordering is required. |

At startup, record whether a real-time clock seeded the wall clock and whether that clock was known to be valid. Upon synchronization, record the transition, the estimated correction if observed and the new time source. A connection by itself says nothing about whether the time service is synchronized. [Linux clock interfaces](https://man7.org/linux/man-pages/man3/clock_gettime.3.html) · [Linux real-time clock documentation](https://docs.kernel.org/admin-guide/rtc.html)

## Verify a reconnect that changes the clock

On a lab unit, start offline with an untrusted wall clock. Generate events before and after the unit reconnects and synchronizes. Verify stable event IDs and per-boot order, nonnegative local elapsed times for ordered operations, and a visible change in time quality. Leave earlier wall-clock stamps qualified by their original quality. If you derive corrected times, store them separately with the mapping and its uncertainty.

See {doc}`persistent-logs-embedded-linux` for boot-based correlation and {doc}`embedded-linux-offline-telemetry-queue` for replay without relying on wall-clock order. For time alignment between interfaces, see {doc}`linux-ptp-hardware-timestamping`.
