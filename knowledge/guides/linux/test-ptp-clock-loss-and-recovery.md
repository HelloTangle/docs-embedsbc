---
content_updated: "2026-12-09"
---

# How to Test PTP Clock Loss and Recovery on Embedded Linux

~~~{eval-rst}
.. meta::
   :description: Measure PTP grandmaster loss, degraded timestamp handling and the return to a qualified clock on embedded Linux.
~~~

A PTP port reporting a healthy state is one input to application trust. Define the maximum clock error, how long the application may operate in a degraded state, and when normal timestamps can resume. Compare the clock actually consumed by the application against an independent reference when validating an absolute error bound.

~~~{figure} https://cdn.embedsbc.com/docs/knowledge/guides/linux/test-ptp-clock-loss-and-recovery/ptp-loss-recovery-timeline.webp
:alt: A four-stage timeline shows baseline, clock-source loss, relock and application trust after verification.
:class: engineering-diagram
~~~

## Establish a baseline and remove the timing source

Keep the data path active while the timing source is interrupted on an isolated bench. This separates clock failure from packet delivery failure. Record the PTP domain, parent identity, interface and PTP hardware clock (PHC), the clock used by the application, and any PHC-to-system-clock synchronization. Log milestones on a monotonic clock so a correction to wall time does not distort the measured recovery duration.

| Event | Record | Acceptance check |
| --- | --- | --- |
| Stable baseline | Parent identity, port state, offsets and independent reference error. | The application clock meets its stated error bound. |
| Timing source lost | Last trusted observation and first degraded output. | Data is marked, held or rejected according to requirements by the deadline. |
| Source returns or parent changes | New source identity, state changes and error samples after return. | The chosen parent and domain are permitted. |
| Trust resumes | First continuous interval within the error threshold and first trusted application output. | Recovery meets the limit and no early timestamp is marked trusted. |

## Observe the clock the application uses

With LinuxPTP, record `ptp4l` state and use `pmc` to inspect the parent and port data sets. When `phc2sys` disciplines the system clock, collect its observations too if that clock feeds the application. An offset estimate from the daemon is useful for diagnosing the servo. Use a separate reference to measure the error during source loss, when no live upstream offset may be available. [LinuxPTP clock configuration](https://www.linuxptp.org/documentation/ptp4l/) · [Management client](https://www.linuxptp.org/documentation/pmc/) · [PHC-to-system synchronization](https://www.linuxptp.org/documentation/phc2sys/)

For an illustrative pass criterion, resume trust after the application clock is within 50 µs of the reference for a continuous 10 s, with observations at a defined interval. Report the first degraded output, maximum observed error, any clock step, and first trusted output. Repeat with any approved alternate parent and with the production workload. Use {doc}`linux-ptp-hardware-timestamping` to identify the clock and {doc}`embedded-linux-offline-timekeeping` to define behavior when time quality is uncertain.
