---
content_updated: "2026-12-09"
---

# How to Validate Sustained Performance in an Embedded Vision Pipeline

~~~{eval-rst}
.. meta::
   :description: Measure hot-state frame rate, retained recording frames and inference tail latency under the full embedded vision workload.
~~~

Run the full production workload from cold start until the relevant temperatures and outputs stabilize, then continue for the required acceptance interval. Record what happens to each camera, recording and inference stream during the warm-up and hot-state windows. A short aggregate benchmark can miss a branch that starts failing only after the enclosure warms up.

~~~{figure} https://cdn.embedsbc.com/docs/knowledge/guides/linux/validate-sustained-embedded-vision-performance/vision-sustained-performance-trends.webp
:alt: Four aligned illustrative traces show reported temperature rising, processor clock stepping down, retained frame rate falling and inference p95 latency rising.
:class: engineering-diagram
~~~

~~~{note}
The aligned traces show an illustrative investigation. Temperature and frequency changes near a performance failure give a lead to test. They do not establish the cause by themselves.
~~~

## Choose the measurements and pass gates

| Signal | Sampling and evidence | Gate or interpretation |
| --- | --- | --- |
| Temperature and cooling | Thermal-zone name, ambient temperature, fan or cooling state and telemetry interval. | Define the stability band and minimum hold time in advance. Treat a run as incomplete if the required stable window is never reached. |
| Relevant clock or resource state | Timestamp the CPU policy, accelerator or memory frequency where observable. Record any reported limits. | Identify which domain changed. Label requested or configured values separately from measured or hardware-reported frequencies. |
| Capture and recording | Unique frames per stream and per window, queue age, retained frames and decodability across segment boundaries. | Meet each stream's rate and loss limits with the production storage workload. |
| Inference | Eligible frame IDs, completed results, capture-to-result p95 and count of late or missing results. | Meet both the latency limit and the completion requirement. State which completed results contributed to p95. |

Choose a production enclosure, cooling settings, ambient conditions, camera modes, codec settings, recording destination and model. Keep offered load and sampling policy fixed across the cold and hot windows. Log all observations against a common monotonic elapsed time. The Linux thermal interfaces identify thermal zones and cooling devices. CPUFreq measurements and requested settings vary by driver. [Linux thermal sysfs](https://docs.kernel.org/driver-api/thermal/sysfs-api.html) · [Linux CPUFreq policy attributes](https://docs.kernel.org/admin-guide/pm/cpufreq.html)

## Identify which branch crosses its limit first

1. Confirm the full workload first with the {doc}`concurrent camera validation guide <validate-concurrent-camera-capture-encoding-inference>`. Use the same input modes throughout the sustained run.
2. Select fixed windows for rates and percentiles. Save the first failing window, affected branch, first temperature or clock change, and whether queues grew before the failure. Inspect actual saved recording segments across the transition.
3. Repeat with one controlled change to isolate the limit. Test an approved cooling configuration, one altered output, or a separately qualified storage path while keeping the remaining inputs constant. Compare with the {doc}`thermal throttling procedure <sbc-thermal-throttling>`.
4. Report warm-up duration, hot-state duration and separate results for each required stream. If the run failed before thermal stability, report that failure and leave the hot-state result open until a valid test is available.

**Illustrative result:** A recording gate requires at least 29.5 retained frames/s per stream, and an inference gate requires completed-result p95 at or below 40 ms with a separate miss limit. If hot-state recording drops to 28.5 frames/s and completed-result p95 reaches 49 ms, both gates fail even if the cameras still capture 30 frames/s. The first failing window and the queue trace determine where to look next. Record the results in the {doc}`vision acceptance checklist <embedded-vision-acceptance-checklist>`.
