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

## Apply the acceptance gate before comparing energy

In this illustrative run, define an accepted result as valid and returned by its deadline. Require at least **90% of admitted requests** to meet that gate. Both paths admit the same 40 requests in the first 9 s of a 10 s board-input measurement window. The remaining second covers all outstanding deadlines.

| Result | Path A | Path B |
| --- | --- | --- |
| Gross energy | 80 J | 72 J |
| Accepted requests | 36 of 40 (90%) | 30 of 40 (75%) |
| Late / dropped / timed out | 2 / 1 / 1 | 4 / 3 / 3 |
| Gross energy per accepted result | 2.22 J | 2.40 J |
| Completion gate | Pass | Fail |

At an idle baseline of 3 W, A's estimated incremental energy is **1.39 J per accepted result**. Report it separately from gross energy, and keep the completed-result p95 and miss counts with the gate result. This example demonstrates the completion decision. Other required accuracy, latency and power limits still apply.

Download the {download}`energy run CSV <templates/inference-energy-run.csv>` and the {download}`matching illustrative request log <templates/inference-energy-request-example.csv>`. Join them by `run_id` to reproduce the table. Count `on_time` rows as accepted, verify that their `result_ready_us` is at or before `deadline_us`, and check that `late` rows finish after their deadlines. Dropped and timed-out rows have no result timestamp. Divide each run's gross energy by its accepted count to reproduce the reported joules per accepted result.

For a new test, use the {download}`blank NPU request log <templates/npu-request-log.csv>`. The energy sheet has one row per run. Replace the illustrative rows with your measurements, copy the same `run_id` to each corresponding request row, and use the request log's clock origin for the three window timestamps. Save the meter trace, clock-mapping evidence and request log under that run ID. Reconcile the counts from the request log before comparing backends.

Use the {doc}`CPU, GPU and NPU comparison </compare/cpu-vs-gpu-vs-npu-embedded-inference>` to choose candidates. If the accelerated path spends significant time on the host, use {doc}`diagnose-cpu-fallback-edge-inference` to check assignment and boundary costs.
