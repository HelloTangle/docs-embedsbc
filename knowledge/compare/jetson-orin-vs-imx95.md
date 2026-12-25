---
content_updated: "2026-12-25"
---

# NVIDIA Jetson Orin vs. NXP i.MX 95

```{eval-rst}
.. meta::
   :description: NVIDIA Jetson Orin vs. NXP i.MX 95 comparison: 34–275 TOPS CUDA/TensorRT modules vs. 6x A55 + M7/M33 real-time isolation, LPDDR5 ECC & 10 GbE TSN.
```

**Short answer:** Choose **NVIDIA Jetson Orin (Nano / NX / AGX)** when your application requires **high-throughput GPU inference (34–275 TOPS)**, **CUDA / TensorRT / Isaac / Metropolis** software compatibility, FP16/INT8 transformer or multi-stream vision models, and up to **64 GB LPDDR5** on production modules. Choose **NXP i.MX 95** when your industrial, medical, or transportation product requires **on-chip hard real-time isolation (Cortex-M7 + Cortex-M33)**, **LPDDR5 inline ECC**, **native 10 GbE + Dual GbE TSN**, **EdgeLock Secure Enclave**, lower power envelopes, and **Yocto Linux** on a single compact SoC/SoM.

**Scope.** This comparison uses public specifications for {doc}`NVIDIA Jetson Orin </processors/nvidia/jetson-orin>` production modules (Orin Nano, Orin NX, AGX Orin) and {doc}`NXP i.MX 95 </processors/nxp/imx95>` industrial documentation (19 × 19 mm and 15 × 15 mm packages). No third-party benchmark scores are included.

```{figure} https://cdn.embedsbc.com/docs/knowledge/compare/jetson-orin-vs-imx95/architecture-paths.webp
:alt: Architecture comparison between NVIDIA Jetson Orin (Cortex-A78AE + Ampere GPU, 34 to 275 TOPS, CUDA/TensorRT, 4 to 64 GB LPDDR5) and NXP i.MX 95 (6x Cortex-A55 + M7/M33, LPDDR5 inline ECC, 10 GbE/TSN, EdgeLock, eIQ Neutron NPU).
:class: engineering-diagram
:target: https://cdn.embedsbc.com/docs/knowledge/compare/jetson-orin-vs-imx95/architecture-paths.webp

NVIDIA Jetson Orin vs. NXP i.MX 95 architectural trade-offs. Verify module power mode and carrier BSP on Jetson Orin, and package size (19 × 19 mm vs. 15 × 15 mm) on i.MX 95.
```

## Specifications at a glance

| Subsystem | NVIDIA Jetson Orin (Nano / NX / AGX) | NXP i.MX 95 (19 × 19 mm / 15 × 15 mm) | Engineering implication |
| --- | --- | --- | --- |
| Application CPU | Arm Cortex-A78AE (core count varies by module) | Up to 6 × Cortex-A55 (up to 1.8 GHz in overdrive mode) | Orin delivers stronger out-of-order CPU compute; i.MX 95 optimizes for predictable industrial power and thermal budgets. |
| Real-time processors | No separate industrial Cortex-M7 + M33 safety/RT pair on-module | **Cortex-M7** (up to 800 MHz) + **Cortex-M33** (up to 333 MHz) | i.MX 95 runs deterministic fieldbus/safety loops independently of Linux reboots; Orin systems typically pair an external MCU. |
| AI acceleration | Ampere GPU (+ DLA on NX/AGX): **34–67 TOPS** (Nano), **117–157 TOPS** (NX), **275 TOPS** (AGX 64 GB) (including higher-power modes) | Integrated **eIQ Neutron NPU** (8-bit quantized operators on applicable SKUs) | Orin dominates heavy CNN/transformer/VLM inference and CUDA operator coverage; i.MX 95 targets compact INT8 edge vision and anomaly detection. |
| Memory and ECC | **4–64 GB LPDDR5** soldered on module (ECC on AGX Orin Industrial) | 32-bit LPDDR5 (up to 6400 MT/s on 19 × 19 mm) or LPDDR4X with **inline ECC** | i.MX 95 offers inline ECC across industrial SKUs; Jetson Orin scales to 64 GB for large models. |
| Video encode / decode | **Orin Nano uses software encode**; Orin NX & AGX include hardware encoders and decoders | Integrated video processing and ISP (verify codec profile and SKU enablement) | On Jetson Orin Nano, budget CPU headroom for software H.264 encode or step up to Orin NX. |
| Camera interfaces | Multiple MIPI CSI-2 lanes exposed via carrier connector (count varies by module/carrier) | Two 4-lane MIPI CSI-2 interfaces (one shared with DSI) + integrated ISP | Check exact carrier CSI routing on Jetson; on i.MX 95 verify whether DSI shares the second CSI port. |
| Networking | Gigabit / 10 GbE depends on module (AGX) and carrier PHY/NIC | **2 × GbE with TSN** + **10 GbE** (on 19 × 19 mm package where enabled) | i.MX 95 brings deterministic TSN Ethernet and optional 10 GbE natively into a single industrial SoC. |
| PCIe and storage | Multi-lane PCIe Gen 3 (Orin Nano) or Gen 4 (Orin NX / AGX) on module connector (NVMe via carrier) | PCIe Gen 3: **2 ×1** (19 × 19 mm) or **1 ×1** (15 × 15 mm); 3 × SD/eMMC, Octal SPI | Orin NX and AGX offer higher PCIe Gen 4 bandwidth for NVMe and high-speed capture cards. |
| Security | Secure boot and hardware root of trust via Jetson platform firmware | **EdgeLock Secure Enclave (Advanced Profile)** with hybrid ML-DSA/ECDSA firmware verification | i.MX 95 integrates dedicated industrial/automotive enclave hardware with post-quantum hybrid signing support. |
| Software stack | **JetPack 7.2.2** (Jetson Linux 39.2.2, kernel 6.8, Ubuntu 24.04) / JetPack 6.2.3 for AGX Industrial; CUDA, TensorRT, DeepStream, Isaac | **NXP i.MX Yocto Linux BSP** (e.g., LF6.18.37_2.1.0), eIQ Neutron converter, MCUXpresso for M7/M33 | Orin accelerates AI software prototyping with Ubuntu/CUDA; i.MX 95 fits Yocto-based, tightly controlled industrial firmware builds. |

[NVIDIA Jetson Orin modules](https://www.nvidia.com/en-us/autonomous-machines/embedded-systems/jetson-orin/) · [NVIDIA JetPack archive](https://developer.nvidia.com/embedded/jetpack-archive) · [NXP i.MX 95 industrial datasheet](https://docs.nxp.com/bundle/IMX95IEC/page/topics/introduction.html) · [NXP i.MX Linux releases](https://www.nxp.com/design/design-center/software/embedded-software/i-mx-software/embedded-linux-for-i-mx-applications-processors:IMXLINUX)

## Key architectural trade-offs

### 1. CUDA / TensorRT compute ceiling vs. industrial real-time partitioning

Jetson Orin is an AI compute module first: if your model uses modern transformer blocks, custom CUDA kernels, FP16 precision, or multi-camera DeepStream/Isaac pipelines, **TensorRT** and **34–275 TOPS** of Ampere GPU compute avoid the operator-coverage limits common to fixed-function INT8 NPUs.

NXP i.MX 95 is an industrial system controller with integrated AI: its **Cortex-M7 (800 MHz)** and **Cortex-M33 (333 MHz)** run independently of the six Cortex-A55 Linux cores, letting you isolate deterministic motion control, CAN FD, or safety monitoring from Linux updates and restarts. Its **eIQ Neutron NPU** targets quantized 8-bit models that run alongside real-time I/O rather than replacing a high-wattage GPU.

### 2. Thermal envelope, carrier complexity and package limits

Jetson Orin deployments span wide power modes (from compact Orin Nano modes up to high-wattage Orin NX and AGX Orin profiles) and require matching the carrier board, thermal solution, and JetPack branch (for example, AGX Orin Industrial tracks JetPack 6.2.3 / Jetson Linux 36.5.2 separately from JetPack 7.2.2).

On i.MX 95, **package selection fixes hard hardware limits**: only the **19 × 19 mm** package exposes **LPDDR5-6400**, **10 GbE**, and **two PCIe Gen 3 ×1 links**, whereas the **15 × 15 mm** package caps LPDDR5 at 4266 MT/s, omits 10 GbE, and exposes a single PCIe Gen 3 ×1 link. Model your enclosure heat budget on both platforms with the {ref}`power & thermal budget calculator <power-thermal-budget>`.

### 3. Industrial networking and security

When an edge device must participate directly in a time-synchronized factory network (**IEEE 802.1 TSN**) or pass strict medical/industrial security audits, **i.MX 95** integrates **Dual GbE TSN**, optional **10 GbE**, and the **EdgeLock Secure Enclave** directly on the SoC. On Jetson Orin, TSN or specialized industrial fieldbuses typically require external carrier NICs or companion MCUs.

## Worked example: factory vision cell (AI inspection + real-time PLC link)

Consider an automated optical inspection station inspecting parts on a high-speed conveyor:

1. **Model complexity decides the accelerator:** If inspection runs a quantized INT8 defect classifier or compact detector on 1–2 CSI-2 cameras, test whether **i.MX 95's eIQ Neutron NPU** meets your accuracy and p95 latency target — if it does, you gain **inline ECC**, **M7/M33** deterministic trigger/ejector timing, and **TSN** in one SoC. If inspection requires a large vision transformer, multi-model segmentation, or 3D point-cloud processing, **Jetson Orin NX / AGX** with TensorRT provides the necessary compute and memory headroom (16–64 GB).
2. **Memory sizing:** Estimate peak model-load and concurrent capture buffers with the {ref}`edge AI RAM calculator <edge-ai-ram-budget>` before locking in an 8 GB vs. 16 GB module.
3. **Deterministic I/O check:** On Jetson Orin, verify how actuator triggers are synchronized (usually via an external MCU or deterministic EtherCAT/PLC bridge). On i.MX 95, assign the trigger/ejector loop to Cortex-M7 and verify timing stability while Linux reloads a model.

## Verify both platforms on the target Linux image

Run these checks on your Jetson Orin carrier and i.MX 95 EVK/SoM to record OS baseline, accelerator status, networking timestamping, and real-time cores:

```sh
uname -r
# Jetson Orin: inspect JetPack/L4T release, active power mode and GPU/thermal state
cat /etc/nv_tegra_release 2>/dev/null
sudo nvpmodel -q 2>/dev/null
# NXP i.MX 95: inspect Cortex-M remoteproc domains and TSN hardware timestamping
cat /sys/class/remoteproc/remoteproc*/state 2>/dev/null
ethtool -T eth0 2>/dev/null
# Both platforms: verify negotiated PCIe link widths
sudo lspci -vv 2>/dev/null | grep -E '^[0-9a-f]|LnkCap:|LnkSta:'
```

Keep the exact JetPack or NXP LF BSP release, silicon/module revision, ambient temperature, and wall power alongside end-to-end capture-to-result latency.

## When to pick which

- **Choose NVIDIA Jetson Orin** for **34–275 TOPS** AI compute, **CUDA / TensorRT / Isaac** ecosystems, large models needing **16–64 GB LPDDR5**, and fast Ubuntu-based AI development.
- **Choose NXP i.MX 95** for **Cortex-M7 + M33** on-chip real-time isolation, **LPDDR5 inline ECC**, native **10 GbE + Dual GbE TSN**, **EdgeLock Secure Enclave**, lower thermal budgets, and Yocto industrial longevity.

## Related comparisons and guides

- {doc}`NVIDIA Jetson Orin profile </processors/nvidia/jetson-orin>` · {doc}`NXP i.MX 95 profile </processors/nxp/imx95>`
- {doc}`RK3588 vs. Jetson Orin </compare/rk3588-vs-jetson-orin>` · {doc}`RK3588 vs. i.MX 95 </compare/rk3588-vs-imx95>` · {doc}`NXP i.MX 95 vs. TI AM67A </compare/imx95-vs-am67a>` · {doc}`Jetson Orin vs. Jetson Thor </compare/jetson-orin-vs-thor>`
- {doc}`Edge AI RAM budget calculator </guides/edge-ai/estimate-ram-edge-ai>` · {doc}`Power & thermal budget calculator </guides/linux/measure-embedded-device-power>`
