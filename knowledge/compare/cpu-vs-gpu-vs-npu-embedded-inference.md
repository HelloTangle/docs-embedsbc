---
content_updated: "2026-12-12"
---

# CPU vs. GPU vs. NPU for Embedded Inference

~~~{eval-rst}
.. meta::
   :description: Choose an embedded inference backend using task accuracy, end-to-end latency, data movement, energy per result and deployment evidence.
~~~

Start with an optimized CPU baseline. Evaluate the GPU or NPU when the baseline misses an application constraint, or when moving work off the CPU would leave needed capacity for other tasks. Make the choice on the deployed model and its full input-to-result path. Peak accelerator throughput describes only part of that path.

~~~{figure} https://cdn.embedsbc.com/docs/knowledge/compare/cpu-vs-gpu-vs-npu-embedded-inference/inference-backend-paths.webp
:alt: Three example paths show CPU execution, GPU dispatch, and a supported model subgraph running on an NPU.
:class: engineering-diagram
~~~

## Compare the execution paths

| Decision | CPU | GPU | NPU |
| --- | --- | --- | --- |
| Likely fit | Small or infrequent jobs, custom operators, or strict software portability. | Parallel workloads with supported GPU kernels and sufficient work per dispatch. | Models with a supported operator, shape and precision combination. |
| Data and scheduling cost | Preprocessing, memory access, thread scheduling and contention with other host tasks. | Dispatch, synchronization, layout conversions and any CPU–GPU transfers. | Compilation or initialization, accelerator boundaries and any CPU fallback or conversions. |
| Deployment checks | Instruction support, kernels, thread settings and CPU time left for the application. | Driver, runtime APIs, buffer sharing and coexistence with display or video. | Firmware, runtime, model artifact, graph assignment and accuracy after conversion. |
| Pass evidence | End-to-end percentiles and deadline misses under realistic host load. | The same results plus batch size, dispatch and device-to-host completion cost where applicable. | The same results plus actual graph assignment and time in any host partitions. |

Execution runtimes can divide a model into subgraphs based on backend capabilities. A request for acceleration can therefore leave work on the CPU. Verify which work ran where. [Execution-provider partitioning documentation](https://onnxruntime.ai/docs/execution-providers/)

## Compare the same task under two operating conditions

**Single stream, low duty cycle.** A detector runs a few times per second. Compare the CPU baseline with each accelerated path at batch size one, including the first result after idle. If the CPU meets the deadline, energy and host-load budgets, it can be the simplest choice for this workload.

**Multiple streams, sustained inference.** Use the intended offered rate, queue policy, recording and display outputs. Compare per-stream result rate and deadline misses after thermal stabilization. If batching is allowed, count time waiting for the batch in end-to-end latency. Verify retained video frames alongside inference results.

Keep inputs, task quality targets and measurement boundaries common. Record different model artifacts or precision when a backend needs them. Compare both cold initialization and warmed-up p50 and p95 latency, completed results under load, missed deadlines, peak memory and energy per accepted result. For energy, state the measurement boundary and divide measured joules over the same window by accepted results. Keep power mode and thermal conditions with the results.

When comparing energy, set the accuracy floor, deadlines and input rate first. Log joules per accepted result alongside the completion fraction and latency. A configuration that delivers fewer acceptable results can consume less power while spending more energy per useful result. Use the {doc}`energy per inference guide </guides/edge-ai/measure-energy-per-inference>` to measure both variants at the same boundary.

Use the {doc}`NPU benchmarking procedure </guides/edge-ai/benchmark-an-npu>` for the run record and {doc}`the CPU fallback guide </guides/edge-ai/diagnose-cpu-fallback-edge-inference>` if the accelerated run is unexpectedly slow.
