---
content_updated: "2026-12-06"
---

# How to Measure Embedded Linux Boot Time

~~~{eval-rst}
.. meta::
   :description: Measure boot time from power-on to product readiness and separate firmware, kernel, userspace and service delays.
~~~

Boot time is the elapsed time between a defined trigger and a defined readiness event. For a deployed unit, use an external clock to measure from power-on to a successful operation such as a valid sensor response. A login prompt is a useful intermediate marker.

~~~{figure} https://cdn.embedsbc.com/docs/knowledge/guides/linux/measure-embedded-linux-boot-time/boot-time-boundaries.webp
:alt: A timeline from power-on through Linux and userspace to the first successful external request.
:class: engineering-diagram

Use one external clock for the endpoints. Record phase markers only where the measurement can observe them.
~~~

## Choose markers before taking measurements

| Phase boundary | Evidence | Common measurement error |
| --- | --- | --- |
| Power-on or reset | Power-switch trigger or reset edge on an external recorder | Mixing warm reboots with cold starts |
| Linux starts | First recognizable kernel message on the serial trace | Counting serial buffering as kernel time |
| Userspace begins | First init marker that can be correlated with the trace | Subtracting timestamps from unrelated clocks |
| Product is ready | An external client completes a representative request | Treating a listening port as proof the service works |

On a systemd image, save `systemd-analyze time` and use `systemd-analyze critical-chain` to investigate the unit timeline. These reports have different boundaries from external power-to-ready timing. Parallel work, socket activation and asynchronously initialized devices can leave readiness outside the displayed chain. Save the image ID and a serial trace alongside the unit report. [systemd-analyze manual](https://www.freedesktop.org/software/systemd/man/latest/systemd-analyze.html)

## Test cold start, reboot and recovery separately

Use the {download}`boot and recovery timing CSV <templates/boot-and-recovery-timing.csv>` to record markers and probe cadence in one place. Store the recovery trigger separately from the reset edge. Leave an unobserved marker blank and record the reason. Use the same external operation as the {doc}`production acceptance checklist <embedded-linux-production-acceptance>` so cold boot and watchdog recovery have a comparable endpoint.

Use the same power supply, storage, sensor connections and readiness probe across runs. For a cold-start suite, define how long power stays off and how the external recorder detects the start. Time each request at a known cadence and record the probe resolution. Classify timeouts separately, and report the run count, median and slowest observed run. Report a percentile only with its method and sample count.

In an illustrative run, the kernel marker occurs 1.8 s after power-on, userspace begins at 3.2 s, and the first valid measurement arrives at 7.6 s. The last interval is 4.4 s. Investigate service dependencies and hardware readiness before changing the bootloader. For related diagnosis, see {doc}`embedded-linux-boot-chain` and for reset-to-ready timing see {doc}`linux-hardware-watchdog`.
