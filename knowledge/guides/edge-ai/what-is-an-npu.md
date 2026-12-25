---
content_updated: "2026-12-25"
---

# What Is an NPU? How Neural Processing Units Work in Embedded AI

~~~{eval-rst}
.. meta::
   :description: What is an NPU in embedded Linux? Compare CPU, GPU & NPU roles, trace graph partitioning & CPU fallback, and see why 18 ms NPU time can miss 30 fps.
~~~

**Short answer:** An **NPU (neural processing unit)** is a dedicated matrix-and-tensor accelerator built to run trained neural networks (**inference**) at lower power than a general-purpose CPU or GPU. In an embedded pipeline, the NPU accelerates supported tensor subgraphs, while the CPU still handles camera capture, preprocessing, postprocessing and any unsupported operators — which is why a fast NPU time alone does not guarantee real-time frame rate.

[CPU vs. GPU vs. NPU](#cpu-gpu-and-npu-roles) · [Execution Flow](#how-an-npu-runs-a-model) · [30 fps Bottleneck Example](#can-an-18-ms-npu-workload-keep-up-with-a-30-fps-camera) · [Deployment Checklist](#what-should-you-check-before-deploying-an-npu-model) · {ref}`Edge AI RAM Calculator <edge-ai-ram-budget>`

For example, the CPU can prepare an image, the NPU can compute object scores and box coordinates, and the CPU can discard duplicate detections. A GPU might draw the boxes on a display. The exact division depends on the model and the software. An application must use a runtime that can send work to the NPU. [ONNX Runtime architecture](https://onnxruntime.ai/docs/reference/high-level-design.html)

## CPU, GPU and NPU roles

| Compute engine | Typical role in an embedded workload | Test before choosing |
| --- | --- | --- |
| CPU | Application control, preprocessing, postprocessing and operators without accelerator coverage | End-to-end latency with production thread settings and concurrent work |
| GPU | Graphics and parallel compute, including inference through a supported backend | Kernel support, memory use and contention when graphics and inference run together |
| NPU | Supported tensor subgraphs using a dedicated inference backend | Compiled graph coverage, boundary overhead, accuracy and power at the required throughput |

The same model can use more than one engine. A single unsupported operator can split two larger accelerator partitions. Use a runtime profile to check the time and copies attributable to that split. An operator count alone says little about which partition dominates latency. [ONNX Runtime troubleshooting](https://onnxruntime.ai/docs/performance/tune-performance/troubleshooting.html)

**Do you need an NPU?** Run the same inputs on the CPU first. If it meets the accuracy, response time and power targets while the rest of the application runs, you have a baseline to keep. If it misses a target, time the slow stage. Accelerating inference helps little when most of the delay comes from waiting for a camera buffer. See {doc}`CPU vs. GPU vs. NPU </compare/cpu-vs-gpu-vs-npu-embedded-inference>` for a comparison procedure.

## How an NPU runs a model

~~~{figure} https://cdn.embedsbc.com/docs/knowledge/guides/edge-ai/npu-inference-flow.webp
:alt: A model and fixed input conditions enter the compiler, which assigns supported subgraphs to the NPU and routes other operations to a configured fallback provider. Both contribute to the output.
:class: engineering-diagram

A simplified build and run sequence for an accelerator with graph partitioning. Runtime and compiler details vary by backend.
~~~

1. **Export and prepare the model.** Choose the input shape, operator set and precision. For static quantization, use calibration data that represents what the application will see.
2. **Compile and assign work.** The backend checks operators, tensor types, layouts and shape constraints. In ONNX Runtime, execution providers advertise what they can run, and the runtime partitions the graph.
3. **Run and inspect the whole pipeline.** Supported subgraphs run on the accelerator. If fallback is enabled, unsupported operations can run on the configured fallback provider, often the CPU. Tensor copies, synchronization and layout conversions at boundaries can contribute to latency.

[ONNX Runtime architecture](https://onnxruntime.ai/docs/reference/high-level-design.html) · [ONNX Runtime quantization](https://onnxruntime.ai/docs/performance/quantization.html) · [ONNX Runtime performance troubleshooting](https://onnxruntime.ai/docs/performance/tune-performance/troubleshooting.html)

## What to measure on a real workload

| Question | Measurement to record |
| --- | --- |
| Did quantization preserve accuracy? | Compare the original and compiled model with the same held-out inputs and the required task metric |
| Is acceleration actually active? | Record the runtime, provider and compiled model versions, graph assignments and fallback time |
| Will it meet the application deadline? | Report median and p95 inference latency and capture-to-output latency separately, with the same batch, input shape and concurrency |
| Will it hold up in production? | Record sustained throughput, temperature, memory use and power at the intended operating point |

### Can an 18 ms NPU workload keep up with a 30 fps camera?

Assume one frame is processed at a time, with no overlapping stages. A 30 fps source supplies a frame every **33.33 ms**. The following times illustrate one frame and are hypothetical.

| Stage in execution order | Time | Elapsed |
| --- | ---: | ---: |
| Capture, resize and prepare input | 9 ms | 9 ms |
| First NPU partition | 12 ms | 21 ms |
| Synchronize and convert the intermediate tensor for the CPU | 2 ms | 23 ms |
| Execute an unsupported operator on the CPU | 4 ms | 27 ms |
| Prepare the tensor for the second NPU partition | 1 ms | 28 ms |
| Second NPU partition | 6 ms | 34 ms |
| Decode detections and deliver the result | 3 ms | 37 ms |

The NPU runs for **18 ms**, but this serial path can deliver only **1,000 / 37 ≈ 27 results/s**. With every frame queued, the backlog grows by about three frames per second. The CPU fallback and its two boundaries account for 7 ms. Ordinary CPU preprocessing and detection decoding are separate costs.

Check the runtime trace for the operator and its input type. If a supported implementation replaces the 7 ms segment in 2 ms with all other timings unchanged, the total falls to 32 ms. Recheck accuracy and measure the new tail latency. With overlapping stages, count completed results and dropped frames over time and measure each frame's capture-to-result delay independently.

## How to read the NPU number in a data sheet

TOPS is an arithmetic rate under stated counting, precision and sparsity conditions. For a language model, measure prompt processing and generated tokens per second separately. For a camera model, measure the capture-to-result path with the actual input format and postprocessing. See {doc}`understanding-tops` for rate comparisons, {doc}`int8-quantization-for-npus` for accuracy and operator placement, and {doc}`benchmark-an-npu` for a repeatable application test.

## What should you check before deploying an NPU model?

Inspect the boundaries between accelerator and CPU execution. A single unsupported operation between two accelerated sections can force an intermediate tensor through system memory twice. For example, a 640 × 360 × 64 tensor occupies 14.75 MB at INT8 and 58.98 MB at FP32. Check the actual layout, conversion and buffer ownership in the runtime trace. Use the {doc}`CPU fallback procedure <diagnose-cpu-fallback-edge-inference>` to locate the first transfer.

| Order | What to verify | Evidence to keep |
| --- | --- | --- |
| 1. Export | The exported model produces equivalent outputs with the production input shape and preprocessing. | Model revision and reference outputs. |
| 2. Convert | The target artifact meets the task accuracy threshold after conversion or quantization. | Held-out evaluation results and conversion settings. |
| 3. Inspect placement | The intended operations run on the accelerator. Any CPU fallback and transfer are visible in the runtime profile. | Placement report and timings for device boundaries. |
| 4. Qualify deployment | End-to-end latency, sustained throughput and power meet the requirements with the intended cooling and load. | Sample counts, latency percentiles, errors or drops, and software versions. |
