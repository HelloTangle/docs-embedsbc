---
content_updated: "2026-12-23"
---

# RK3588 vs. Jetson Orin

```{eval-rst}
.. meta::
   :description: Compare Rockchip RK3588 vs. NVIDIA Jetson Orin (Nano, NX, AGX) for AI inference, TensorRT vs. RKNN, hardware video encoding, PCIe 3.0 storage and power budgets.
```

Shortlist **Rockchip RK3588** when the product needs multi-stream hardware video encoding/decoding (up to 8K60 decode and 8K30 encode), native HDMI 2.0 input, PCIe 3.0 ×4 NVMe storage and a lower-cost single-SoC BOM with a 6 TOPS INT8 NPU. Shortlist **NVIDIA Jetson Orin** (Orin Nano, Orin NX or AGX Orin) when the workload depends on CUDA, TensorRT, higher AI throughput (34–275 TOPS across published module tiers) or NVIDIA's Isaac and Metropolis software ecosystems.

Do not assume an entry Jetson module matches RK3588 on video pipelines: original **Jetson Orin Nano** modules rely on CPU software H.264 encoding, whereas RK3588, Orin NX and AGX Orin provide dedicated hardware video encoders.

```{figure} https://cdn.embedsbc.com/docs/knowledge/compare/rk3588-vs-jetson-orin/architecture-paths.webp
:alt: RK3588 pairs four Cortex-A76 and four Cortex-A55 cores with 8K hardware codecs, PCIe 3.0 x4 and a 6 TOPS NPU, while Jetson Orin pairs Cortex-A78AE and an Ampere GPU with 34 to 275 TOPS and the CUDA/TensorRT JetPack stack.
:class: engineering-diagram
:target: https://cdn.embedsbc.com/docs/knowledge/compare/rk3588-vs-jetson-orin/architecture-paths.webp

Architectural split: RK3588 emphasizes integrated 8K codecs, flexible PCIe 3.0 lanes and single-SoC economics, while Jetson Orin scales AI compute through Ampere GPU + TensorRT modules.
```

## Screen on the hard requirements first

| Design question | Rockchip RK3588 | NVIDIA Jetson Orin (Nano / NX / AGX) | What decides the shortlist |
| --- | --- | --- | --- |
| Need CUDA, TensorRT or existing PyTorch/ONNX GPU ops? | Arm Mali-G610 + 6 TOPS INT8 NPU (RKNN-Toolkit2; upstream Rocket / Mesa Teflon) | Ampere GPU with CUDA, TensorRT and optional DLA on NX/AGX | Choose Jetson Orin when model architectures or team workflows depend on CUDA/TensorRT operator coverage. |
| Need multi-stream hardware video encoding at low cost? | 8K30 H.264/H.265 encode, 8K60 H.265/VP9 decode, 4K60 AV1 decode, HDMI 2.0 in | Original Orin Nano uses CPU software H.264 encode; NX and AGX provide hardware encoders | Choose RK3588 for cost-sensitive multi-camera NVR or HDMI capture; step up to Orin NX/AGX if you need both CUDA and hardware encode. |
| Need native PCIe 3.0 ×4 NVMe + SATA expansion? | 4 × PCIe 3.0 lanes (×4, 2 × ×2 or 4 × ×1) + 3 × PCIe 2.0 / SATA 3.0 combo | PCIe lanes exposed via module connector and carrier board design | Choose RK3588 for flexible multi-drive SBC/SoM layouts; verify carrier PCIe routing on Orin. |
| Need higher AI throughput or >16 GB unified memory? | 6 TOPS INT8 peak; 64-bit LPDDR4/4X/5 (board-dependent capacity) | Up to 67 TOPS (Nano 8 GB), 157 TOPS (NX 16 GB), 275 TOPS (AGX 64 GB) — published peaks including higher-power modes | Choose Orin NX or AGX Orin when large models or concurrent neural networks exceed RK3588 NPU throughput. |
| Need mainline Linux kernel path? | Active upstream Linux progress (Panthor GPU, Rocket NPU, stateless video) | NVIDIA JetPack 7.2.2 / Jetson Linux 39.2.2 (AGX Orin Industrial on 6.2.3) | Choose RK3588 if upstream kernel alignment is a strategic goal; choose Orin for turnkey JetPack AI libraries. |

## Published platform specifications

Specifications below reflect the published Rockchip RK3588 brief datasheet (v1.0) and NVIDIA's representative Orin production module lineup (including published higher-power modes). Confirm the exact board or carrier schematic before committing to an I/O budget.

```{list-table}
:header-rows: 1
:class: spec-table

* - Subsystem
  - Rockchip RK3588 (base SoC)
  - NVIDIA Jetson Orin (Nano 8 GB / NX 16 GB / AGX 64 GB)
* - Application CPU
  - 4 × Cortex-A76 + 4 × Cortex-A55 (3 MB shared L3)
  - Arm Cortex-A78AE cluster (core count varies by module)
* - Graphics & AI compute
  - Mali-G610 MC4 GPU + 6 TOPS INT8 NPU (INT4/8/16, FP16, BF16, TF32 listed)
  - Ampere GPU (+ DLA on applicable NX/AGX); up to 67 / 157 / 275 TOPS (including higher-power modes)
* - Memory
  - 64-bit LPDDR4 / LPDDR4X / LPDDR5 (capacity depends on board/SoM)
  - Integrated on module: 4–8 GB (Nano), 8–16 GB (NX), up to 64 GB (AGX) LPDDR5
* - Video decode & encode
  - 8K60 H.265/VP9 decode, 4K60 AV1 decode, 8K30 H.264/H.265 encode, HDMI 2.0 in
  - Hardware decode across family; original Orin Nano uses software H.264 encode (HW encode on NX/AGX)
* - PCIe & storage
  - 4 × PCIe 3.0 lanes + 3 × PCIe 2.0 / SATA 3.0 combo, eMMC 5.1 (HS400)
  - Carrier-routed PCIe (NVMe boot/storage depends on module + carrier BSP)
* - Software & AI stack
  - Rockchip Linux BSP + RKNN-Toolkit2, or evolving mainline Linux + Rocket/Teflon
  - JetPack 7.2.2 / Jetson Linux 39.2.2 (kernel 6.8, Ubuntu 24.04); AGX Orin Industrial on 6.2.3
* - Form factor
  - 23 × 23 mm FCBGA1088L SoC, third-party SoMs and SBCs
  - Standardized NVIDIA SoM modules + carrier boards (or Developer Kits)
```

[Rockchip RK3588 brief datasheet v1.0](https://www.rock-chips.com/uploads/pdf/2022.8.26/191/Rockchip%20RK3588%20Brief%20Datasheet%20V1.0_20250828.pdf) · [NVIDIA Jetson Orin specifications](https://www.nvidia.com/en-us/autonomous-machines/embedded-systems/jetson-orin/) · [NVIDIA Orin Nano software encoding guide](https://docs.nvidia.com/jetson/archives/r36.5/DeveloperGuide/SD/Multimedia/SoftwareEncodeInOrinNano.html) · [NVIDIA Jetson Linux module support matrix](https://developer.nvidia.com/embedded/jetson-linux-archive)

## AI toolchain, quantization, and memory sizing

The largest practical difference between RK3588 and Jetson Orin is **model portability**. On Jetson Orin, TensorRT compiles a broad range of FP16 and INT8 vision and transformer models with mature operator coverage, and higher-tier modules integrate 16–64 GB of LPDDR5 directly on the SoM. On RK3588, the 6 TOPS NPU requires conversion through [RKNN-Toolkit2](https://github.com/airockchip/rknn-toolkit2) (or validation against upstream [Linux Rocket](https://docs.kernel.org/accel/rocket/index.html) and [Mesa Teflon](https://docs.mesa3d.org/teflon.html)); unsupported operators can silently fall back to the CPU and spike p95 latency.

Before choosing a memory SKU on either platform, model concurrent OS, runtime, loader scratch and camera pools in the {ref}`Edge AI RAM budget calculator <edge-ai-ram-budget>`, and evaluate accuracy-versus-latency trade-offs with {doc}`Understanding TOPS </guides/edge-ai/understanding-tops>` and {doc}`CPU fallback diagnosis </guides/edge-ai/diagnose-cpu-fallback-edge-inference>`.

## Power, cooling, and video pipeline trade-offs

Higher AI peaks on Orin NX and AGX Orin—especially in NVIDIA's higher-power modes—require proportionally larger power supplies and thermal dissipation than a typical RK3588 SBC or SoM. Conversely, if an entry Orin Nano must run software H.264 encoding alongside camera inference, CPU contention can push total power and frame drops above what a hardware-encoded RK3588 pipeline draws for the same stream count. Size steady-state enclosure temperatures and supply margins with the {ref}`power and thermal budget calculator <power-thermal-budget>`, and verify sustained clocks under closed-box soak tests.

## Workload acceptance checks

| Target product | First candidate | Verification gate before committing |
| --- | --- | --- |
| Multi-camera 4K NVR / HDMI capture with light INT8 detection | Rockchip RK3588 | Confirm PCIe `LnkSta` (`lspci -vv`), V4L2 routing (`media-ctl -p`), RKNN operator placement and sustained encode frame retention. |
| Robotics or multi-model vision pipeline using TensorRT / CUDA | Jetson Orin NX 16 GB | Pin active power mode (`nvpmodel -q`), measure TensorRT latency (`trtexec`) and monitor steady-state clocks with `tegrastats`. |
| Cost-constrained entry vision appliance | Compare RK3588 vs. Orin Nano 8 GB | Measure Orin Nano CPU load under software H.264 encode (`tegrastats`) against RK3588 hardware encode + RKNN accuracy. |
| High-memory multi-sensor autonomy (>16 GB RAM) | AGX Orin 64 GB (or step up to Thor) | Verify carrier PCIe/CSI routing and compare against {doc}`Jetson Orin vs. Jetson Thor <jetson-orin-vs-thor>`. |

## Next steps

- Inspect detailed subsystem limits in the {doc}`RK3588 profile </processors/rockchip/rk3588>` and {doc}`Jetson Orin profile </processors/nvidia/jetson-orin>`.
- Compare industrial or generational alternatives in {doc}`RK3588 vs. i.MX 95 <rk3588-vs-imx95>`, {doc}`RK3588 vs. RK3576 <rk3588-vs-rk3576>` and {doc}`Jetson Orin vs. Jetson Thor <jetson-orin-vs-thor>`.
- Validate video decode, PCIe links and thermal headroom using {doc}`hardware video decoding verification </guides/linux/verify-hardware-video-decoding>` and the {ref}`PCIe bandwidth calculator <pcie-budget>`.
