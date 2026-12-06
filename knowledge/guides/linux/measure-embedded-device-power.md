---
content_updated: "2026-12-06"
---

# How to Measure Power on an Embedded Linux Device

~~~{eval-rst}
.. meta::
   :description: Measure input power, peak load and energy per completed task with defined boundaries, sampling windows and workload records.
~~~

Input power depends on the measurement boundary. A meter at the board input includes the board's conversion losses. A meter upstream of the supply can include the supply as well. Choose the boundary that matches the engineering decision and state whether displays, drives, radios and fans are included.

~~~{figure} https://cdn.embedsbc.com/docs/knowledge/guides/linux/measure-embedded-device-power/power-measurement-boundaries.webp
:alt: Input voltage and current are sampled at a defined boundary and aligned with workload markers and completed tasks.
:class: engineering-diagram

State which components are inside the measured boundary before quoting a power or energy figure.
~~~

## Capture voltage, current and workload together

| Window | What to record | Why it matters |
| --- | --- | --- |
| Cold startup | Peak current, peak input power, sample rate and time to readiness | Short transients can disappear from a slow average |
| Idle after readiness | Average input power, active interfaces and idle window | Background services and peripheral states affect the baseline |
| Sustained workload | Average and peak power, completed items, throughput and temperature | Throughput changes can make the same power figure misleading |
| Task or burst | Energy over a complete, explicitly marked interval and finished items | The interval must include the work needed to produce the result |

Use a meter and connection rated for the supply and expected peak. Record the sampling interval and any averaging or bandwidth limits. Capture voltage and current together where possible, and multiply samples before averaging if they vary during the run. Align the power trace with workload markers. Record ambient temperature, cooling, input voltage, image ID and payload. [NIST sampling wattmeter note](https://www.nist.gov/system/files/documents/calibrations/tn1221.pdf#page=9)

## Report energy over a clear interval

For regularly spaced paired samples, approximate energy by summing power × sample interval. Divide energy by valid completions in the corresponding window. In an illustrative steady run, 8 W for 20 s is 160 J. If 40 tasks complete, that is 4 J per completed task. Keep incomplete tasks and queue carry-over visible. Specify whether the number includes idle energy and report the baseline if using a baseline-subtracted result.

Repeat the run until temperature and throughput stabilize, or label it as a cold or transient result. See {doc}`sbc-thermal-throttling` for the cooling comparison and {doc}`/guides/edge-ai/benchmark-an-npu` for consistent throughput and latency windows.
