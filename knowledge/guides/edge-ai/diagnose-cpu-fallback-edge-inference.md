---
content_updated: "2026-12-12"
---

# How to Diagnose CPU Fallback in Edge AI Inference

~~~{eval-rst}
.. meta::
   :description: Identify CPU fallback in a heterogeneous model graph and measure operator placement, transitions and conversions against a CPU-only baseline.
~~~

CPU fallback occurs when part of a model requested for an accelerator actually executes on the CPU. First confirm the selected backend and the final graph assignment for the deployed model, input shape and precision. CPU activity from input preparation or result handling is expected in many pipelines. It does not establish that a model operator fell back.

~~~{figure} https://cdn.embedsbc.com/docs/knowledge/guides/edge-ai/diagnose-cpu-fallback-edge-inference/cpu-fallback-graph.webp
:alt: A supported accelerator segment feeds a CPU fallback segment, then returns to an accelerator segment. A second path shows the CPU-only baseline.
:class: engineering-diagram
~~~

## Collect evidence for where execution changed

| Observation | What to check | Evidence to retain |
| --- | --- | --- |
| Accelerator never executes | Backend initialization, driver and runtime compatibility, and any error that permitted a CPU-only run. | Runtime versions, requested backend and initialization logs. |
| CPU work appears inside the graph | Effective operator assignment, unsupported shapes or data types, and the actual partition boundaries. | Placement report or trace linked to the exact model and input profile. |
| Supported operators run quickly, but the request is slow | Data movement, format conversions, synchronization and waits at backend boundaries. | Per-request spans, boundary tensors and transfer or conversion events. |
| CPU activity sits outside the graph | Input decode, resize, postprocessing or application scheduling. | Separate spans before inference submission and after output becomes usable. |

Some runtimes expose partition assignment at compile or session creation time and profiling at execution time. Operator counts are useful for coverage. The slowest partition or transition can dominate elapsed time even when many operators are delegated. [Execution-provider assignment](https://onnxruntime.ai/docs/execution-providers/) · [Runtime profiling tools](https://onnxruntime.ai/docs/performance/tune-performance/profiling-tools.html)

## Compare the CPU baseline and accelerated path

1. Pin the model identity, input shape, precision, batch size, warm-up policy and runtime. Save the task's accuracy result whenever an artifact or precision changes.
2. Run CPU-only and accelerated configurations on the same workload with clearly defined inputs and outputs. If the runtime can require acceleration or reject CPU fallback, use that mode on the bench to expose unsupported graph regions. Record whether strict mode failed at initialization or during execution.
3. Record each request boundary and the completed output time. For asynchronous devices, include completion or synchronize at the chosen boundary. Keep graph, CPU, transfers and conversions visible. Avoid adding overlapping spans as if they were sequential and avoid summing per-stage p95 values.
4. Change one cause at a time. Use a supported input profile or remove an unnecessary conversion only when it preserves the required task result. Repeat placement, accuracy and latency checks on the shipping configuration.

**Illustrative serialized trace:** CPU-only execution of the model takes 18 ms. The accelerated run spends 7 ms in accelerator work, 5 ms in a CPU partition and 8 ms at conversions and boundaries. Its inference interval is 20 ms. The next test should isolate the transitions and the CPU partition. Separately measure the application's input-to-result latency.

Download the {download}`fallback investigation CSV <templates/edge-inference-fallback.csv>`. Use one row per check or profiling span, retain request IDs for timed spans, and keep the trace with the results. For the full performance test, use {doc}`benchmark-an-npu`.
