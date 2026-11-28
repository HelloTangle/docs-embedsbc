---
soc_updated: "2026-11-28"
soc_summary: Orin Nano, NX, and AGX module choices for CUDA and TensorRT, with distinct memory, power modes, and media capabilities.
---

# NVIDIA Jetson Orin Platform

```{eval-rst}
.. meta::
   :description: Jetson Orin Nano, Orin NX, and AGX Orin module selection covering published AI performance, LPDDR5, JetPack, carrier-board compatibility, and video encoding.
```

NVIDIA Jetson Orin is an embedded computing platform built around Orin system-on-chip technology. This profile compares selected **production modules** in the original Orin Nano, Orin NX and AGX Orin families. Modules integrate memory and expose interfaces through carriers. Developer kits bundle a module and carrier, with kit specifications documented separately.

**Scope.** The table below covers representative modules, including configurations enabled by NVIDIA's documented higher-power modes. Figures are published peaks. Source review: 28 November 2026.

```{figure} https://cdn.embedsbc.com/docs/knowledge/processors/nvidia/jetson-orin/jetson_orin_soc_architecture.webp
:alt: Jetson Orin module families showing representative Nano, NX, and AGX capacities and the JetPack software stack
:class: soc-architecture

EmbedSBC overview of the Orin platform. Published accelerator figures vary by module and mode.
```

## Representative Orin modules

| Production module | LPDDR5 | NVIDIA-published AI peak | Selection consideration |
| --- | --- | --- | --- |
| Orin Nano 4 GB | 4 GB | Up to 34 TOPS | Smaller model and working set |
| Orin Nano 8 GB | 8 GB | Up to 67 TOPS | Entry vision and inference when software encoding fits |
| Orin NX 8 GB | 8 GB | Up to 117 TOPS | Check GPU/DLA placement and camera plus storage load |
| Orin NX 16 GB | 16 GB | Up to 157 TOPS | Larger models and concurrent pipelines |
| AGX Orin 64 GB | 64 GB | Up to 275 TOPS | More memory and expansion for demanding pipelines |

NVIDIA publishes a separate table for AGX Orin Industrial and other capacities. Record the exact module, supported power mode and thermal limits when quoting an AI peak. Use {doc}`Understanding TOPS </guides/edge-ai/understanding-tops>` before comparing these numbers with dense or sparsity-qualified ratings from other platforms. [NVIDIA Orin module specifications](https://www.nvidia.com/en-us/autonomous-machines/embedded-systems/jetson-orin/)

## Compute, cameras, and codecs

Orin combines an Arm Cortex-A78AE CPU with an NVIDIA Ampere GPU. The core counts and the availability of dedicated accelerators vary by module family. For inference, confirm whether the deployment executes on the GPU or a DLA where available, and quantify fallback's effect with the actual TensorRT engine and inputs.

Original Orin Nano modules use software for video encoding. NVIDIA documents an H.264 software-encode path for camera applications. For designs that must capture, infer, and encode several streams together, include encode CPU cost in Nano tests or evaluate the hardware encoder limits of NX or AGX. [NVIDIA Orin Nano software encoding guide](https://docs.nvidia.com/jetson/archives/r36.5/DeveloperGuide/SD/Multimedia/SoftwareEncodeInOrinNano.html)

## JetPack and carrier support

JetPack packages the Jetson Linux BSP, NVIDIA drivers, and accelerated libraries. For example, JetPack 6.2 documents Jetson Linux 36.4.3, a Linux 5.15 kernel, an Ubuntu 22.04-based root file system, CUDA 12.6 and TensorRT 10.3. It introduces higher-power modes for supported Orin NX and Nano configurations. Use the NVIDIA release documentation and your carrier vendor's BSP for the version you qualify. [NVIDIA JetPack 6.2 release documentation](https://developer.nvidia.com/embedded/jetpack-sdk-62)

### What should be validated first?

- Match the production module and carrier revisions. Verify power delivery, supported BSP, CSI routing, PCIe lane allocation, and boot media.
- Record the power configuration and cooling setup with inference accuracy, p95 latency, throughput, and memory use. Test at steady state to capture throttling.
- Test the complete pipeline with capture and storage active if they are part of the product. A benchmark of model execution alone cannot measure those costs.

For an alternative with an integrated NPU and a different software toolchain, see {doc}`Rockchip RK3588 </processors/rockchip/rk3588>`.
