---
content_updated: "2026-12-12"
---

# How to Measure Energy per Inference on Embedded Linux

~~~{eval-rst}
.. meta::
   :description: Measure joules per accepted inference with aligned power samples, a defined workload boundary and a reproducible CPU or accelerator comparison.
~~~

Measure energy per accepted inference at a documented power boundary and under the intended request load. Record which results qualify, such as valid outputs that meet a deadline. Compare backends at the same task quality and workload requirements, and report latency and rejected requests with energy.

~~~{figure} https://cdn.embedsbc.com/docs/knowledge/guides/edge-ai/measure-energy-per-inference/inference-energy-window.webp
:alt: A timeline separates idle, warm-up and workload intervals and pairs the measured energy window with accepted and missed result counts.
:class: engineering-diagram
~~~

## Use a power window that matches the request cohort

| Measurement choice | Record | Why it matters |
| --- | --- | --- |
| Power boundary | Wall input, board DC input or a named rail. List included peripherals and conversion losses. | Energy measured at different boundaries describes different systems. |
| Idle baseline | The same board, cooling policy and background services, with inference idle. | Idle-subtracted energy is an optional estimate of incremental cost. Retain the gross measurement too. |
| Workload window | Start and end markers, meter cadence, offered load and the policy for draining queued requests. | Energy and completions must describe the same interval and workload. |
| Accepted output | Model and quality check, deadline, accepted count, late count, drops and timeouts. | A result that misses the deadline can consume energy without counting toward the requirement. |

Sample power with a meter appropriate to the boundary. Align meter time and request timestamps using a shared marker or documented clock mapping. Integrate watts over seconds to get joules. With point readings at known intervals, use a stated integration rule such as the trapezoid rule. Use an instrument's accumulated energy reading when available. Check that sampling captures the workload or report that short transients are unresolved. See {doc}`the embedded power measurement procedure </guides/linux/measure-embedded-device-power>` for setup and {doc}`benchmark-an-npu` for request IDs and deadlines. [MLCommons inference power measurement rules](https://github.com/mlcommons/inference_policies/blob/master/power_measurement.adoc)

## Count the energy and completed results together

1. Pin the input set, accuracy floor, batch policy, scheduled rate, cooling and other production load. Record backend, runtime and artifact versions. Log cold-start behavior separately if the application needs it.
2. Start from an empty request queue after warm-up. Admit requests only during the defined run, then drain the cohort through its deadlines. Include drain energy in the workload window and record start and finish. For a sustained comparison, use a run long enough that startup and drain do not dominate.
3. Divide measured window energy by accepted results. If there are zero accepted results, the ratio is undefined. Report the failure and energy. For an incremental estimate, subtract the power of the comparable idle baseline multiplied by the same elapsed time before dividing. Report that estimate separately.
4. Repeat runs and report result variation together with p95 latency, completion rate and any deadline misses. A backend that fails a required gate remains a failed candidate even if its energy ratio looks favorable.

**Illustrative comparison:** During a 10 s window at the same board-input boundary, path A consumes 80 J and accepts 36 of 40 requests. Path B consumes 72 J and accepts 30 of 40. Gross energy is **2.22 J per accepted result** for A and **2.40 J** for B. At an idle baseline of 3 W, A's estimated incremental value is **1.39 J per accepted result**. These illustrative windows include all required observation time. Compare reports using the same energy definition and include the differing success rates.

Use the {doc}`CPU, GPU and NPU comparison </compare/cpu-vs-gpu-vs-npu-embedded-inference>` to choose candidates. If the accelerated path spends significant time on the host, use {doc}`diagnose-cpu-fallback-edge-inference` to check assignment and boundary costs.
