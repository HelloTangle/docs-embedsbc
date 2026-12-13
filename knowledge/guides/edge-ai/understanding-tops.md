---
content_updated: "2026-12-12"
---

# Understanding TOPS in Edge AI

```{eval-rst}
.. meta::
   :description: Learn what TOPS measures, how precision and sparsity change NPU ratings, and how to compare accelerator specs with measured workloads.
```

TOPS means trillion operations per second. In an NPU specification it usually describes a peak arithmetic rate under a stated precision and set of operating conditions. One TOPS is 10¹² operations per second.

To compare two TOPS figures, match their arithmetic precision, sparsity conditions and operation-counting conventions first. Then measure the model at the same accuracy and request boundaries on each target.

~~~{figure} https://cdn.embedsbc.com/docs/knowledge/guides/edge-ai/understanding-tops/tops-comparison-checks.webp
:alt: Compare TOPS ratings by precision, sparsity and operation count before measuring end-to-end latency and throughput.
:class: engineering-diagram

Three checks make peak ratings easier to interpret. Measurements on the target establish application performance.
~~~

## Compare ratings on the same basis

| Check | What to compare | What to record if the conditions differ |
| --- | --- | --- |
| Arithmetic precision | Use ratings with the same input and weight precision. INT8 and INT4 describe different arithmetic formats. | Record the precision used by the compiled model and compare accuracy on the same input set. |
| Sparsity | Compare dense ratings with dense ratings. A sparse rating can express equivalent dense work for an eligible zero pattern. | Record the required pattern and whether the compiler and target actually use it. If only a sparse rating is published, leave the dense figure unspecified. |
| Operation count | Check whether a multiply-accumulate (MAC) is counted as one operation or as a multiply plus an add. | Convert the counting convention only when the source documents it. |

For planning, turn the peak rating into a short list of candidates, then define an application deadline, required completion rate and power budget. Compare the same task under the intended load using {doc}`the CPU, GPU and NPU selection guide </compare/cpu-vs-gpu-vs-npu-embedded-inference>`.

For illustration, **3 trillion MAC/s equals 6 TOPS when each MAC counts as two operations**. A separate figure of 6 TOPS that assumes sparse operands still carries that condition. The arithmetic conversion says nothing about dense performance, latency or frames per second.

## Measure the workload you will deploy

For a camera model, repeat the inference test with display and recording enabled. Compare device execution time, queue delay and memory traffic. A stable device time with growing queue delay points to work elsewhere in the pipeline. Use the {doc}`DDR bandwidth calculation </guides/linux/ddr-bandwidth-embedded-vision>` to estimate the competing transfers and the {doc}`peak RAM guide <estimate-ram-edge-ai>` to check allocation pressure.

Consider a model with 2 billion operations and 100 MB of external memory traffic per inference. At a sustained 10 GB/s available to that model, memory alone limits throughput to 100 inferences/s, equivalent to 0.2 TOPS of useful work. This illustrative upper bound assumes decimal units and consistent operation counting. Quantizing the weights can reduce traffic, but intermediate activations may still dominate. Measure bytes transferred and accuracy after conversion.

Memory traffic, operator support, fallback to the CPU, model precision, and sustained clocks can all change application performance.

1. Fix the model version, input shape, batch size, and accuracy target. Record the quantization method and runtime version.
2. Warm up the device. Record throughput and median and p95 latency over a sustained run.
3. Measure inference-only and end-to-end latency separately. Include frame acquisition, preprocessing, copies, and postprocessing in the end-to-end measurement.
4. Repeat the test with the intended power mode and cooling. Log temperature and power when they affect the design.

See {doc}`int8-quantization-for-npus` to validate accuracy and placement after conversion, and {doc}`benchmark-an-npu` for a test record that separates inference and end-to-end timing. [MLCommons inference measurement policies](https://github.com/mlcommons/inference_policies)
