---
content_updated: "2026-12-24"
soc_updated: "2026-11-30"
soc_summary: Blackwell GPU and Arm Neoverse processing, with precision-specific AI figures and separate vision accelerators.
---

# NVIDIA Jetson Thor (T5000 & T4000) Specifications and Architecture

```{eval-rst}
.. meta::
   :description: NVIDIA Jetson Thor specs: T5000 (128 GB, 2070 sparse FP4 TFLOPS, 40–130 W) vs. T4000 (64 GB, 1200), Blackwell GPU, 273 GB/s LPDDR5X and JetPack 7.2.2.
```

NVIDIA Jetson Thor pairs a **12- to 14-core Arm Neoverse-V3AE CPU** with a **Blackwell GPU** (up to **2070 sparse / 1035 dense FP4 TFLOPS**), **64–128 GB 256-bit LPDDR5X (273 GB/s)** and third-generation PVA vision accelerators in a **40–130 W** module envelope. The table below keeps **T5000** and **T4000** separate so memory capacity, power limits and FP4 compute stay tied to their documented SKU.

[NVIDIA Thor Specs](https://www.nvidia.com/en-us/autonomous-machines/embedded-systems/jetson-thor/) · [JetPack 7.2.2 / 39.2.2 Power Guide](https://docs.nvidia.com/jetson/archives/r39.2.2/DeveloperGuide/SD/PlatformPowerAndPerformance/JetsonThor.html) · {doc}`Jetson Orin vs. Jetson Thor </compare/jetson-orin-vs-thor>` · {ref}`Edge AI RAM calculator <edge-ai-ram-budget>`

## Published Thor configurations

| Parameter | Jetson T5000 | Jetson T4000 |
| --- | --- | --- |
| Application CPU | 14 Arm Neoverse-V3AE cores | 12 Arm Neoverse-V3AE cores |
| GPU | 2560 Blackwell CUDA cores and 96 fifth-generation Tensor cores | 1536 Blackwell CUDA cores and 64 fifth-generation Tensor cores |
| Peak sparse FP4 | 2070 TFLOPS | 1200 TFLOPS |
| Peak dense FP4 | 1035 TFLOPS | 600 TFLOPS |
| Memory | 128 GB LPDDR5X, 256-bit, 273 GB/s | 64 GB LPDDR5X, 256-bit, 273 GB/s |
| Published module power range | 40–130 W | 40–70 W |
| Vision processing | Third-generation PVA | Third-generation PVA |

[NVIDIA Thor specifications](https://www.nvidia.com/en-us/autonomous-machines/embedded-systems/jetson-thor/) · [NVIDIA module comparison and JetPack 7.1](https://developer.nvidia.com/blog/accelerate-ai-inference-for-edge-and-robotics-with-nvidia-jetson-t4000-and-nvidia-jetpack-7-1/)

NVIDIA also identifies T3000 and T2000 in its newer Thor lineup. The two-SKU table above covers the documented T5000 and T4000 configurations. [NVIDIA Jetson platform lineup](https://www.nvidia.com/en-us/autonomous-machines/embedded-systems/)

## Architecture and official block diagram

```{figure} https://cdn.embedsbc.com/docs/knowledge/processors/nvidia/jetson-thor/official-block-diagram.webp
:alt: NVIDIA Thor architecture diagram showing Neoverse CPU, Blackwell GPU, memory fabric, sensor processing, and multimedia accelerators in the 128 GB configuration.
:class: soc-architecture
:target: https://cdn.embedsbc.com/docs/knowledge/processors/nvidia/jetson-thor/official-block-diagram.webp

NVIDIA's Thor diagram shows the 128 GB T5000 configuration and its associated module components. Refer to the SKU table for configuration differences.
```

[NVIDIA Technical Blog, Figure 2, Components of NVIDIA Jetson Thor modules](https://developer.nvidia.com/blog/introducing-nvidia-jetson-thor-the-ultimate-platform-for-physical-ai/)

## Using the specifications

| Workload | What to verify |
| --- | --- |
| Generative AI | Record precision, sparsity, runtime, model weights, context length and concurrent streams. Compare sustained latency and total memory use at the chosen power mode |
| Concurrent GPU workloads | Check Multi-Instance GPU availability and supported profiles. Verify throughput and latency under the complete concurrent load |
| Sensor fusion and video | Qualify each sensor and transport, the processing pipeline, codec profiles and the number of concurrent streams |
| Production software | Match the Jetson Linux, CUDA and TensorRT versions to the model and application. NVIDIA documents clock and power profiles by module SKU |

[NVIDIA Thor architecture overview](https://developer.nvidia.com/blog/introducing-nvidia-jetson-thor-the-ultimate-platform-for-physical-ai/) · [NVIDIA Thor power and performance guide](https://docs.nvidia.com/jetson/archives/r38.4/DeveloperGuide/SD/PlatformPowerAndPerformance/JetsonThor.html)

## JetPack software baseline

NVIDIA's November 2026 JetPack 7.2.2 production release supports T5000 and T4000 with Jetson Linux 39.2.2, kernel 6.8 and an Ubuntu 24.04 LTS base. The release adds zero-copy AF_XDP and additional GMSL sensor support. NVIDIA continues to list T5000 MIG as a technology preview in this release. [Jetson Linux module support matrix](https://developer.nvidia.com/embedded/jetson-linux-archive) · [NVIDIA JetPack 7.2.2 release announcement](https://forums.developer.nvidia.com/t/jetpack-7-2-2-zero-copy-express-data-path-available-with-jetson-linux-39-2-2/389638)

## Manufacturer-stated target applications

| Segment | Applications identified by NVIDIA |
| --- | --- |
| Robotics | Sensor fusion, humanoid robotics and low-latency physical AI |
| Edge inference | On-device language and vision-language models |
| Video and perception | Visual analytics and high-speed sensor processing |

[NVIDIA Jetson Thor application overview](https://www.nvidia.com/en-us/autonomous-machines/embedded-systems/jetson-thor/)

See {doc}`Jetson Orin vs. Jetson Thor </compare/jetson-orin-vs-thor>`, the {doc}`Jetson Orin profile <jetson-orin>` and {doc}`edge AI TOPS guide </guides/edge-ai/understanding-tops>` for context on comparing accelerator ratings across generations.

## Keep module and power-mode evidence in the same record

| Published module | Documented software baseline | Power-mode evidence to capture |
| --- | --- | --- |
| T5000 | Jetson Linux 39.2.2 GA | Record the module ID, configured power profile, enclosure airflow and sustained system power. |
| T4000 | Jetson Linux 39.2.2 GA | Use the T4000 power-profile tables and confirm on production hardware. Developer-kit emulation documents CPU, GPU and memory performance scope. |

The November 2026 software release and its per-module power guide apply to the stated release. Keep a separate record for the active carrier, firmware and supported sensor interfaces. [39.2.2 module support](https://docs.nvidia.com/jetson/archives/r39.2.2/DeveloperGuide/index.html) · [39.2.2 power and performance guide](https://docs.nvidia.com/jetson/archives/r39.2.2/DeveloperGuide/SD/PlatformPowerAndPerformance/JetsonThor.html)
