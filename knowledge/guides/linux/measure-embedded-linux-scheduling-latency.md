---
content_updated: "2026-12-06"
---

# Measuring Scheduling Latency on Embedded Linux

~~~{eval-rst}
.. meta::
   :description: Measure timer wake-up latency under representative load and distinguish interrupt delay, thread delay and application deadline misses.
~~~

Scheduling latency affects how soon a runnable thread can do work. For a periodic task, measure the delay between the expected timer expiry and the observed wake-up. Measure task completion separately when the requirement is a control-loop deadline.

~~~{figure} https://cdn.embedsbc.com/docs/knowledge/guides/linux/measure-embedded-linux-scheduling-latency/scheduling-latency-boundaries.webp
:alt: The expected timer expiry, observed interrupt, thread wake-up and application completion are separate timing markers.
:class: engineering-diagram

Measure timer activation and application completion separately and retain the evidence for each deadline miss.
~~~

## Separate timing boundaries

| Measurement | What it can establish | What to record |
| --- | --- | --- |
| Timer interrupt latency | How late the timer handler ran relative to its expected expiry | CPU, period and interrupt-context trace |
| Timer-thread latency | How late the measurement thread ran relative to the same expiry | Thread-context trace and matched activation ID |
| Application completion | Whether the real task finishes by its deadline | Expected release, actual completion, response validity and miss count |

Where available, use Linux timerlat to capture the interrupt and thread observations for the same activation. The thread figure is relative to the original expiry. In an illustrative pair with 12 µs interrupt latency and 70 µs thread latency, the two measurements differ by 58 µs. Investigate interference or blocking in that interval using the trace. That difference alone does not identify a cause. [Linux timerlat documentation](https://docs.kernel.org/trace/timerlat-tracer.html)

## Compare idle and production-like load

Keep the kernel configuration, timer period, priority, CPU assignment, power settings and measurement duration with the report. Measure an idle baseline and repeat with the intended interrupt, network, storage and application load. Use a recoverable bench image when enabling tracing. Record the sample count, percentile method, maximum observed delay and deadline-miss count. A maximum observed in one run applies to that run's operating conditions.

Repeat with the real control task and measure deadline misses independently from timer wake-up. For separating host timing from network delay, see {doc}`tsn-embedded-linux`. For peer-side bus evidence, see {doc}`can-fd-socketcan`.
