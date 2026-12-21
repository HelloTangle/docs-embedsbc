---
content_updated: "2026-12-21"
---

# Jetson Orin vs. Jetson Thor

```{eval-rst}
.. meta::
   :description: Compare NVIDIA Jetson Orin (Nano, NX, AGX) vs. Jetson Thor (T4000, T5000) across CPU, Blackwell vs. Ampere GPU, LPDDR5X bandwidth, power modes and JetPack.
```

Shortlist **NVIDIA Jetson Orin** (Orin Nano, Orin NX or AGX Orin) when the system must fit a lower thermal and power envelope, rely on established Orin carrier boards, or run conventional vision and multi-stream TensorRT workloads. Shortlist **NVIDIA Jetson Thor** (T4000 or T5000) when the application centers on physical AI, humanoid robotics, or large on-device vision-language models that require 64–128 GB of 256-bit LPDDR5X memory (273 GB/s), Arm Neoverse-V3AE CPU throughput and Blackwell FP4 tensor compute within a 40–130 W module budget.

Do not compare published headline AI numbers directly across the two generations. Orin ratings are quoted in INT8 TOPS (with sparsity on applicable SKUs), whereas Thor T4000 and T5000 headline figures are quoted in sparse and dense FP4 TFLOPS.

```{figure} https://cdn.embedsbc.com/docs/knowledge/compare/jetson-orin-vs-thor/architecture-paths.webp
:alt: Jetson Orin pairs Cortex-A78AE and an Ampere GPU with 4 to 64 GB LPDDR5 and 34 to 275 INT8 TOPS, while Jetson Thor pairs Arm Neoverse-V3AE and a Blackwell GPU with 64 to 128 GB 256-bit LPDDR5X and 600 to 2070 FP4 TFLOPS.
:class: engineering-diagram
:target: https://cdn.embedsbc.com/docs/knowledge/compare/jetson-orin-vs-thor/architecture-paths.webp

Generational architecture shift: Jetson Orin spans compact edge modules through AGX, while Jetson Thor targets high-memory generative and physical AI at 40–130 W.
```

## Screen on the hard requirements first

| Design question | Jetson Orin (Nano / NX / AGX) | Jetson Thor (T4000 / T5000) | What decides the shortlist |
| --- | --- | --- | --- |
| Need a compact, sub-40 W module envelope? | Orin Nano and Orin NX span entry to mid-power edge envelopes | Published module power range is 40–70 W (T4000) and 40–130 W (T5000) | Choose Jetson Orin when enclosure cooling or battery budget cannot sustain 40 W+ module dissipation. |
| Running large on-device LLMs or VLMs? | 4 GB to 64 GB LPDDR5 depending on module | 64 GB (T4000) or 128 GB (T5000) LPDDR5X over a 256-bit bus (273 GB/s) | Choose Jetson Thor when weights and KV cache exceed Orin NX/AGX memory capacity or bandwidth. |
| Comparing AI compute across generations? | Up to 34–275 TOPS (published peaks across Nano, NX and AGX) | 600 / 1035 TFLOPS dense FP4; 1200 / 2070 TFLOPS sparse FP4 | Benchmark the same model and target precision (FP16, INT8 or FP4) on both platforms rather than dividing headline ratings. |
| Need hardware video encoding on the entry SKU? | Original Orin Nano uses software H.264 encode; NX and AGX include hardware encoders | Dedicated multimedia accelerators alongside third-generation PVA | Confirm exact codec profiles and concurrent stream counts on the target module and JetPack release. |
| Need industrial long-term 6.x BSP continuity? | AGX Orin Industrial is listed separately on JetPack 6.2.3 / Jetson Linux 36.5.2 | T4000 and T5000 run JetPack 7.2.2 / Jetson Linux 39.2.2 GA | Pin the JetPack branch, carrier BSP and kernel version before committing to a fleet migration. |

## Published module specifications

The table compares representative production modules documented by NVIDIA—specifically Orin Nano/NX/AGX and the documented Thor T4000/T5000 configurations (excluding newer Thor T2000/T3000 SKUs). Confirm the exact orderable SKU, carrier revision and power profile before locking thermal or mechanical designs.

```{list-table}
:header-rows: 1
:class: spec-table

* - Subsystem
  - Jetson Orin (Nano 8 GB / NX 16 GB / AGX 64 GB)
  - Jetson Thor (T4000 / T5000)
* - Application CPU
  - Arm Cortex-A78AE cluster (core count varies by module)
  - 12-core (T4000) or 14-core (T5000) Arm Neoverse-V3AE
* - GPU architecture
  - NVIDIA Ampere GPU (with DLA on applicable NX/AGX SKUs)
  - NVIDIA Blackwell GPU: 1536 CUDA / 64 Tensor cores (T4000) or 2560 CUDA / 96 Tensor cores (T5000)
* - Published AI peak
  - Up to 67 TOPS (Nano 8 GB), 157 TOPS (NX 16 GB), 275 TOPS (AGX 64 GB) — published peaks including supported higher-power modes
  - 600 dense / 1200 sparse FP4 TFLOPS (T4000); 1035 dense / 2070 sparse FP4 TFLOPS (T5000)
* - Memory capacity & bus
  - 4 GB to 64 GB LPDDR5 (module-dependent)
  - 64 GB (T4000) or 128 GB (T5000) LPDDR5X, 256-bit, 273 GB/s
* - Module power envelope
  - Scales across Nano, NX and AGX power modes
  - 40–70 W (T4000) or 40–130 W (T5000)
* - Vision & video notes
  - Original Orin Nano relies on CPU software H.264 encode; NX/AGX provide hardware encoders
  - Third-generation PVA; zero-copy AF_XDP and expanded GMSL support in JetPack 7.2.2
* - Software baseline
  - JetPack 7.2.2 / Jetson Linux 39.2.2 (AGX Orin Industrial on 6.2.3 / 36.5.2)
  - JetPack 7.2.2 / Jetson Linux 39.2.2 (kernel 6.8, Ubuntu 24.04 LTS); T5000 MIG listed as tech preview
```

[NVIDIA Jetson Orin specifications](https://www.nvidia.com/en-us/autonomous-machines/embedded-systems/jetson-orin/) · [NVIDIA Jetson Thor specifications](https://www.nvidia.com/en-us/autonomous-machines/embedded-systems/jetson-thor/) · [NVIDIA Jetson Linux module support matrix](https://developer.nvidia.com/embedded/jetson-linux-archive)

## Memory capacity, precision, and thermal boundaries

For generative AI and vision-language models, **memory capacity and bandwidth** usually cap deployment before theoretical compute peaks do. Jetson Thor's 256-bit LPDDR5X interface (273 GB/s) and 64–128 GB options allow multi-billion-parameter models, long context windows and multi-sensor perception pipelines to stay resident simultaneously. Before upgrading from Orin to Thor, size resident weights, KV cache, loader scratch and camera pools in the {ref}`Edge AI RAM budget calculator <edge-ai-ram-budget>`.

Precision support also shifts between Ampere and Blackwell. Thor's headline numbers reflect FP4 tensor execution. If your certified model requires FP16 or INT8 to maintain output accuracy, verify the actual TensorRT engine latency and accuracy on Thor rather than extrapolating from sparse FP4 TFLOPS. See {doc}`Understanding TOPS </guides/edge-ai/understanding-tops>` and {doc}`INT8 quantization for NPUs </guides/edge-ai/int8-quantization-for-npus>` for accuracy-first evaluation rules.

## JetPack 7.2.2 convergence and migration checks

NVIDIA's November 2026 **JetPack 7.2.2** (Jetson Linux 39.2.2, Linux kernel 6.8, Ubuntu 24.04 LTS) supports both standard Jetson Orin modules (AGX Orin, Orin NX, Orin Nano) and Jetson Thor (T5000 and T4000). Shared software baselines simplify application porting, but three platform gates still require explicit sign-off:

1. **Industrial SKU branch**: AGX Orin Industrial remains listed on JetPack 6.2.3 / Jetson Linux 36.5.2; verify carrier BSP alignment if your fleet mixes commercial and industrial SKUs.
2. **Feature maturity**: T5000 Multi-Instance GPU (MIG) is listed as a technology preview in JetPack 7.2.2. Do not build hard multi-tenant isolation guarantees on preview features without validation.
3. **Thermal and power profiles**: Pin the exact power mode, enclosure airflow and steady-state clocks. A 130 W Thor profile demands a fundamentally different thermal architecture than a 15–25 W Orin NX design.

## Workload acceptance checks

| Target product | First candidate | Verification gate before committing |
| --- | --- | --- |
| Compact vision camera or AMR under 25 W | Jetson Orin NX 16 GB | Confirm active power mode (`nvpmodel -q`), TensorRT latency (`trtexec`), hardware video encode concurrency and steady-state clocks via `tegrastats`. |
| Cost-sensitive entry vision (no heavy H.264 encode) | Jetson Orin Nano 8 GB | Measure CPU utilization with `tegrastats` when software H.264 encoding runs alongside inference. |
| Humanoid robotics or multi-sensor physical AI with VLMs | Jetson Thor T4000 / T5000 | Validate FP4/INT8 accuracy in TensorRT, confirm 40–130 W thermal dissipation under `tegrastats`, and verify GMSL / AF_XDP sensor timing. |
| Existing AGX Orin Industrial deployment | AGX Orin Industrial | Pin `/etc/nv_tegra_release` and confirm JetPack 6.2.3 carrier BSP support before planning any 7.x or Thor transition. |

## Next steps

- Inspect full module details in the {doc}`Jetson Orin profile </processors/nvidia/jetson-orin>` and {doc}`Jetson Thor profile </processors/nvidia/jetson-thor>`.
- Size concurrent memory peaks with the {ref}`Edge AI RAM budget calculator <edge-ai-ram-budget>` and check sustained heat behavior with {doc}`SBC thermal throttling </guides/linux/sbc-thermal-throttling>`.
- Evaluate non-CUDA alternatives in {doc}`RK3588 vs. i.MX 95 <rk3588-vs-imx95>` and {doc}`CPU vs. GPU vs. NPU for embedded inference <cpu-vs-gpu-vs-npu-embedded-inference>`.
