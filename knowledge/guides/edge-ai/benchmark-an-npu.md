---
content_updated: "2026-12-12"
---

# How to Benchmark an NPU on Embedded Linux

~~~{eval-rst}
.. meta::
   :description: Measure embedded NPU inference latency, throughput, accuracy and fallback with repeatable single-stream and sustained tests.
~~~

A useful NPU benchmark starts with the production model, input shape and software stack. Record the model and converted artifact, delegate or execution provider, firmware, precision, input source and CPU fallback. Peak TOPS describes a device capability. Application latency depends on the operators that actually execute, memory traffic, copies and the work outside inference. See {doc}`what-is-an-npu` and {doc}`understanding-tops`.

~~~{figure} https://cdn.embedsbc.com/docs/knowledge/guides/edge-ai/benchmark-an-npu/npu-benchmark-boundaries.webp
:alt: A benchmark separates preprocessing, NPU and CPU execution, and complete request timing before reporting accuracy and sustained latency.
:class: engineering-diagram
:target: https://cdn.embedsbc.com/docs/knowledge/guides/edge-ai/benchmark-an-npu/npu-benchmark-boundaries.webp

Measure accelerator execution and the whole application request at clearly defined boundaries.
~~~

## Record the workload before reporting a number

| Check | What to fix or record | What to report |
| --- | --- | --- |
| Accuracy | Same representative inputs and evaluation method for the reference and deployment artifact | Task metric and any change after conversion or quantization |
| Accelerator execution | Profiling method, operator placement and synchronization boundary | Delegated operators, fallback and timed backend region |
| Request latency | Input source, batch size, queue depth and exact start and end points | Median and high percentiles, sample count and timeout or drop count |
| Sustained throughput | Duration, workload mix, temperature and power mode | Accepted outputs per second and early versus steady-state behavior |

## Establish a comparable CPU baseline

Run the CPU-only path and the requested accelerator path on the same inputs, offered load and latency boundary. Record CPU thread settings, runtime and model artifacts. If the accelerator requires a converted model, verify task accuracy on both artifacts and record the difference.

Retain effective placement from the run. Mark input and output handling separately from CPU operators inside the graph. For every run, report input-ready to usable-result latency directly, including queueing and completion where they fall inside that boundary. Use {doc}`diagnose-cpu-fallback-edge-inference` to record unexpected partitions or expensive transitions.

## Measure one request and sustained load separately

1. Check numerical accuracy against the reference before benchmarking. Save the input set ID and the acceptable difference for your task.
2. Record cold-start behavior separately. Define warm-up and report the steady-run sample count. Use a monotonic timer and wait for async output before stopping a request timer.
3. With one outstanding request, measure from input ready to result ready. If preprocessing, device transfers and postprocessing are measured separately, also time the whole path directly.
4. Run at the production input rate and queue policy. Count drops and timeouts, using request IDs to distinguish arrivals in the measurement window from earlier work. For a separate, illustrative run, finish warm-up and drain the queue before the 10-second window starts. If 300 inputs arrive and 294 of those complete before the window ends, report **29.4 completed outputs/s** and **98% completed within the window**. Classify the six remaining requests at cutoff as dropped, timed out or in flight. If a request later completes, record that separately. The within-window completion fraction does not establish the per-request deadline success rate.

Treat this as a product-level protocol. Published MLPerf scores follow scenario-specific rules and should be compared only with matching run conditions. [MLCommons inference policies](https://github.com/mlcommons/inference_policies) · {doc}`/guides/linux/sbc-thermal-throttling`

## Compare energy for the same accepted workload

Keep the input set, accuracy floor, arrival schedule and deadlines fixed across backends. Measure at the same power boundary and match the energy window to the request cohort, including the stated handling of queued requests at the end. Report joules per accepted result alongside p95 input-to-result latency, late results, drops and timeouts. Use the {doc}`energy per inference procedure <measure-energy-per-inference>` to align sampling and report gross energy and any idle-subtracted estimate separately.

## Capture one row per request

Download the {download}`request log CSV template <templates/npu-request-log.csv>`. Keep the model ID, firmware, runtime, precision, accuracy target, deadline and queue policy in a companion run record. Write one row per arrival, including requests dropped before execution. Use a single monotonic time base for the input-ready, deadline and result-ready timestamps.

| Report field | Calculation or evidence |
| --- | --- |
| p95 end-to-end latency | Calculate result-ready minus input-ready for completed requests. State the percentile method and sample count. Report which requests did not complete separately. |
| On-time completion rate | Count valid results delivered by their individual deadlines, divided by all arrivals in the cohort. Stop admitting new requests at cutoff and observe existing ones through their deadlines. |
| Fallback and copies | Record operator placement from the execution report. For observable input or output transfers, record bytes and copy time. Use an empty field where instrumentation gives no measurement. |
| Single-request versus sustained run | Report latency, completion and drops for each phase on the same chart or side-by-side. Keep hardware configuration and model fixed. |

For example, if 100 requests arrive, 92 finish by their own deadlines, five finish late, two drop and one times out, the on-time completion rate is **92%**. The late results still count toward completion if they are valid. These are illustrative counts. For changes in accuracy or operator placement after conversion, see {doc}`int8-quantization-for-npus`.

For a camera-fed workload, include the [vision queue and buffer budget](../linux/size-embedded-vision-buffers.md) and report capture, inference completion and delivery as separate rates.
