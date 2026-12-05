---
content_updated: "2026-12-05"
---

# How to Test Thermal Throttling on an SBC

~~~{eval-rst}
.. meta::
   :description: Measure temperature, CPU frequency and workload throughput from cold start to steady state on a single-board computer.
~~~

To test an SBC for thermal throttling, record temperature, frequency and workload throughput together while running a repeatable workload. A frequency drop can reflect thermal control, a power limit or a changing workload. Compare those signals over time and repeat the run with one controlled change before attributing the slowdown to heat. [Linux CPU performance scaling](https://docs.kernel.org/admin-guide/pm/cpufreq.html) · [Linux thermal sysfs](https://docs.kernel.org/driver-api/thermal/sysfs-api.html)

~~~{figure} https://cdn.embedsbc.com/docs/knowledge/guides/linux/sbc-thermal-throttling/thermal-traces.webp
:alt: Three illustrative time-series traces. Temperature rises toward a plateau while CPU frequency and throughput drop, with the three panels sharing a time axis.
:class: engineering-diagram
:target: https://cdn.embedsbc.com/docs/knowledge/guides/linux/sbc-thermal-throttling/thermal-traces.webp

Illustration only. The traces show one possible pattern and contain no measurements from a board.
~~~

## Set up a repeatable run

Use the shipping enclosure or document the open-bench configuration. Record the ambient temperature, cooler and fan settings, power supply, board revision, kernel, firmware, governor and CPU affinity if controlled. Start with a defined idle interval and sample all signals against the same elapsed clock. Use an application workload with a stable unit of output, such as inference frames per second, or a repeatable CPU workload for a narrower CPU test.

| Record | Where to look | What it can tell you |
| --- | --- | --- |
| Temperature and zone name | Read `type` and `temp` in the relevant `/sys/class/thermal/thermal_zone*` | Which sensor increased and when |
| CPU policy, governor and frequency | Inspect `/sys/devices/system/cpu/cpufreq/policy*` | Whether the policy or reported frequency changed |
| Cooling device state if exposed | Inspect `type` and `cur_state` in the relevant `cooling_device*` | Whether the kernel reports a cooling intervention |
| Workload output and utilization | Record completed work and CPU or accelerator utilization in fixed windows | Whether the performance drop corresponds to a change in work or load |
| Power and firmware status | Use board-supported input-voltage or platform status reporting | Whether power limits or supply faults are plausible |

The CPU frequency interface may report a requested frequency rather than a hardware measurement, depending on the driver. Document which interface you used. On boards that expose accelerator frequencies and temperatures, sample the domain running the workload as well. [Linux CPUFreq attributes](https://docs.kernel.org/admin-guide/pm/cpufreq.html#policy-interface-in-sysfs)

## Compare cold and sustained performance

Choose the steady-state criterion in advance. For example, compare consecutive five-minute windows and report their temperature and throughput deltas, or mark the run as not stabilized if it reaches your time cap first. Keep unchanged load and supply, then repeat with a cooling improvement. An earlier rise in temperature followed by lower clocks and throughput, combined with a delayed or smaller slowdown under better cooling, supports a thermal explanation. Cooler, performance limits and thermal protections should stay within the board's rated conditions.

Report benchmark version, test duration, ambient conditions, cold-window throughput, steady-window throughput and the time when the decline began. A short peak score alone leaves out the sustained behavior that matters for product sizing.

## Align environmental and performance measurements

Use a monotonic elapsed time and the same sampling window for temperature, active frequency domain, input power and completed work. If the power meter has an independent clock, align the beginning of the run and record timestamp uncertainty. The numbers below are illustrative.

| Window | Mean device temperature | Reported mean CPU frequency | Mean input power | Completed work per second |
| --- | ---: | ---: | ---: | ---: |
| Cold, 0–10 s | 39 °C | 1,800 MHz | 8.4 W | 60 items/s |
| Steady, 900–910 s | 76 °C | 1,300 MHz | 7.3 W | 46 items/s |

Retain the time series, run conditions and cooling state. Report dips, timeouts and missing measurements separately. A same-time drop in frequency and throughput is a clue. Repeat with one cooling change and the same load to test the thermal hypothesis.
