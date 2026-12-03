# Understanding TOPS in Edge AI

```{eval-rst}
.. meta::
   :description: Learn what TOPS measures, how precision and sparsity change NPU ratings, and how to compare accelerator specs with measured workloads.
```

TOPS means trillion operations per second. In an NPU specification it usually describes a peak arithmetic rate under a stated precision and set of operating conditions. One TOPS is 10¹² operations per second.

For operator placement, CPU fallback and workload validation, see {doc}`what-is-an-npu`.

## Compare ratings on the same basis

Check the precision, sparsity condition, and operation-counting convention. INT8 and INT4 ratings describe different arithmetic formats. If the source counts a multiply-accumulate as two operations, a figure reported in MAC/s needs a factor of two before comparing it with that source's OPS figure.

A dense rating counts work for a dense workload. A sparse rating may describe the equivalent dense work performed when compatible hardware and software can skip operations on zeros. The pattern and permitted operand vary by accelerator. Check the vendor's conditions and whether your converted model meets them.

Rockchip illustrates the importance of reading the footnotes. Its RK3576 brief datasheet qualifies the 6 TOPS INT8 figure with sparsity. The RK3588 brief datasheet gives a 6 TOPS INT8 figure without that footnote. Neither entry gives a measured result for your model. See {doc}`/compare/rk3588-vs-rk3576`.

## Measure the workload you will deploy

Memory traffic, operator support, fallback to the CPU, model precision, and sustained clocks can all change application performance.

1. Fix the model version, input shape, batch size, and accuracy target. Record the quantization method and runtime version.
2. Warm up the device. Record throughput and median and p95 latency over a sustained run.
3. Measure inference-only and end-to-end latency separately. Include frame acquisition, preprocessing, copies, and postprocessing in the end-to-end measurement.
4. Repeat the test with the intended power mode and cooling. Log temperature and power when they affect the design.

## Sources

- [NVIDIA structured sparsity and INT8 workflow](https://developer.nvidia.com/blog/sparsity-in-int8-training-workflow-and-best-practices-for-tensorrt-acceleration)
- [NVIDIA TensorRT performance benchmarking](https://docs.nvidia.com/deeplearning/tensorrt/latest/performance/benchmarking.html)
