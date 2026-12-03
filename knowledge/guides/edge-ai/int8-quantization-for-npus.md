# INT8 Quantization for Embedded NPUs

~~~{eval-rst}
.. meta::
   :description: Calibrate representative inputs, measure accuracy, inspect CPU fallback and validate an INT8 model on the target NPU.
~~~

INT8 quantization represents tensors with lower-precision integers and scale information. Static post-training quantization typically uses representative inputs to estimate activation ranges. A model that converts successfully still needs an accuracy check and a target execution report. The format, operators, layouts and precisions a compiler can delegate vary by backend. [ONNX Runtime quantization documentation](https://onnxruntime.ai/docs/performance/model-optimizations/quantization.html)

~~~{figure} https://cdn.embedsbc.com/docs/knowledge/guides/edge-ai/int8-quantization-for-npus/int8-validation-flow.webp
:alt: The INT8 validation path starts with a floating-point reference, then calibrates, compiles for the device and validates the resulting workload.
:class: engineering-diagram
:target: https://cdn.embedsbc.com/docs/knowledge/guides/edge-ai/int8-quantization-for-npus/int8-validation-flow.webp

Keep accuracy and placement evidence for each artifact. Re-run end-to-end timing on the release you plan to deploy.
~~~

## Separate the failure modes

| Check | Compare | What a failure suggests |
| --- | --- | --- |
| Floating-point baseline | Reference model on a fixed evaluation set | Fix export or preprocessing before assessing quantization |
| Quantized accuracy | Same task metric and evaluation items, kept separate from calibration | Check calibration coverage, preprocessing consistency and quantization-sensitive operators |
| Operator placement | Compiler or runtime delegation report for the target | Identify unsupported operations, layouts or precision combinations |
| End-to-end timing | Same input rate, queue policy and timing boundaries | Transfers, fallback, or preparation and postprocessing may dominate |

## Calibrate for the actual inputs

Use the same resize, color order, normalization and input shape that the deployed model sees. For a camera detector, include examples from the range of lighting, exposure and scenes the product handles. Keep a separate evaluation set and report the task metric by condition. For illustration, similar aggregate accuracy can hide a regression on dim scenes if those scenes are rare. Check the per-condition result before changing the model or the calibration set.

If accuracy holds but latency barely improves, compare the compiler's delegated operations and CPU fallback with the measured application timeline. If the backend supports selective higher precision, test it on the offending layers and remeasure delegation, accuracy and latency. Record the model revision, calibration set, compiler, runtime and firmware. See {doc}`benchmark-an-npu` for measuring the complete workload.
