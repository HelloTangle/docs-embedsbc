---
content_updated: "2027-01-02"
---

# Qualcomm Dragonwing IQ9 vs. NVIDIA Jetson Orin

```{eval-rst}
.. meta::
   :description: Qualcomm Dragonwing IQ9 (IQ-9075) vs. NVIDIA Jetson Orin: 50/100 dense TOPS, TSN, CAN FD & Qualcomm Linux vs. 34–275 TOPS CUDA/TensorRT & JetPack.
```

**Short answer:** Choose **Qualcomm Dragonwing IQ9 (`IQ-9075`)** when your industrial vision, AMR, or factory-edge system needs **50 or 100 dense TOPS** Hexagon NPU acceleration, integrated **industrial Ethernet with TSN and CAN FD**, **UFS storage + PCIe Gen 4**, and **Yocto-based Qualcomm Linux / Ubuntu** on a single industrial SoC platform. Choose **NVIDIA Jetson Orin (Nano / NX / AGX)** when your team prioritizes **CUDA / TensorRT / Isaac / Metropolis** software velocity, broad operator coverage for transformers and custom GPU kernels, and pre-qualified **4–64 GB LPDDR5** production modules.

**Scope and silicon-vs-module boundary.** Qualcomm specifications below refer specifically to the {doc}`Dragonwing IQ-9075 </processors/qualcomm/dragonwing-iq9>` (AC 50 dense TOPS with two PMICs; AA 100 dense TOPS with four PMICs), while NVIDIA figures cover {doc}`Jetson Orin </processors/nvidia/jetson-orin>` production modules (Orin Nano, Orin NX, AGX Orin). On both platforms, actual camera connectors, RAM capacity, ECC enablement, and PCIe slot counts depend on the carrier board or module SKU. No third-party benchmark scores are included.

```{figure} https://cdn.embedsbc.com/docs/knowledge/compare/dragonwing-iq9-vs-jetson-orin/architecture-paths.webp
:alt: Architecture comparison between Qualcomm Dragonwing IQ-9075 (8-core Kryo + Adreno 663, 50/100 dense TOPS Hexagon, TSN and CAN FD, Qualcomm Linux) and NVIDIA Jetson Orin (Arm Cortex-A78AE + Ampere GPU, 34 to 275 TOPS, CUDA/TensorRT, JetPack).
:class: engineering-diagram
:target: https://cdn.embedsbc.com/docs/knowledge/compare/dragonwing-iq9-vs-jetson-orin/architecture-paths.webp

Qualcomm Dragonwing IQ-9075 vs. NVIDIA Jetson Orin architectural trade-offs. Treat IQ-9075 AC (50 TOPS / 2 PMICs) and AA (100 TOPS / 4 PMICs) as distinct hardware designs alongside Orin Nano/NX/AGX tiers.
```

## Specifications at a glance

| Subsystem | Qualcomm Dragonwing IQ-9075 (AC / AA) | NVIDIA Jetson Orin (Nano / NX / AGX) | Engineering implication |
| --- | --- | --- | --- |
| CPU & GPU | 8-core Kryo CPU + Adreno 663 GPU + real-time workload subsystem | Arm Cortex-A78AE + NVIDIA Ampere GPU | Verify exact clock grades by ordering SKU on IQ-9075 and by module power mode on Jetson Orin. |
| AI acceleration | Hexagon accelerator: **50 dense TOPS** (AC, 2 PMICs) or **100 dense TOPS** (AA, 4 PMICs) | Ampere GPU (+ DLA on NX/AGX): **34–67 TOPS** (Nano), **117–157 TOPS** (NX), **275 TOPS** (AGX 64 GB, incl. higher-power modes) | Compare **dense** INT8 NPU ratings on IQ-9075 carefully against NVIDIA's sparsity-included GPU peaks; always benchmark your exact compiled model. |
| Memory | LPDDR5 (fitted capacity and ECC depend on the module/board) | **4–64 GB LPDDR5** soldered on module (ECC on AGX Orin Industrial) | Confirm fitted RAM and ECC support on the exact IQ-9075 module SKU before sizing large models. |
| Camera & video | Multiple MIPI CSI-2 paths (brief lists up to 16 camera streams under documented configs; decode/encode limits listed separately) | Multiple MIPI CSI-2 lanes via carrier; **Orin Nano uses software encode** (NX/AGX include hardware encode/decode) | Count physical CSI-2 connectors on your target EVK/carrier rather than relying solely on silicon virtual-channel stream limits. |
| Storage & PCIe | **PCIe Gen 4** controllers, USB and **UFS** support (board routing determines active ports) | Multi-lane **PCIe Gen 3** (Orin Nano) or **Gen 4** (Orin NX / AGX) on module connector (NVMe via carrier) | IQ-9075 adds native UFS alongside PCIe Gen 4; Orin Nano is limited to PCIe Gen 3. |
| Industrial networking & I/O | **Ethernet with TSN** and **CAN FD** in the platform brief | Gigabit / 10 GbE and industrial I/O depend on module (AGX) and carrier PHY/MCU | Choose IQ-9075 when native TSN Ethernet and CAN FD reduce carrier-board BOM complexity. |
| Power design | Hardware-differentiated: **2 PMICs** (50 TOPS AC) vs. **4 PMICs** (100 TOPS AA) | Module-integrated power regulation with configurable `nvpmodel` profiles | On IQ-9075, stepping from 50 to 100 TOPS changes PMIC topology and carrier PCB design; on Jetson, Orin Nano and Orin NX share a carrier footprint. |
| Linux & AI SDK | **Qualcomm Linux 1.7** (Linux 6.6.116, Yocto Scarthgap 5.0.14, IQ-9075 GA) + Ubuntu options | **JetPack 7.2.2** (Jetson Linux 39.2.2, Ubuntu 24.04) or **JetPack 6.2.3** (AGX Industrial); CUDA, TensorRT, DeepStream, Isaac | Orin leads in off-the-shelf CUDA/TensorRT robotics tooling; Qualcomm Linux fits Yocto Scarthgap industrial BSP workflows. |

[Qualcomm Dragonwing IQ-9075 details](https://www.qualcomm.com/internet-of-things/products/iq9-series/iq-9075) · [Qualcomm Linux 1.7 release notes](https://docs.qualcomm.com/doc/80-70023-300/) · [NVIDIA Jetson Orin modules](https://www.nvidia.com/en-us/autonomous-machines/embedded-systems/jetson-orin/) · [NVIDIA JetPack archive](https://developer.nvidia.com/embedded/jetpack-archive)

## Key architectural trade-offs

### 1. Dense Hexagon NPU + industrial I/O vs. CUDA / TensorRT flexibility

Qualcomm publishes **50 dense TOPS (AC)** and **100 dense TOPS (AA)** on IQ-9075 alongside **TSN Ethernet**, **CAN FD**, **UFS**, and a dedicated real-time subsystem. For industrial vision controllers and AMRs built around **Yocto Linux (Qualcomm Linux 1.7)** where quantized INT8 vision models run beside time-synchronized factory networks, IQ-9075 consolidates industrial I/O and high-density NPU inference onto one silicon family.

NVIDIA Jetson Orin's primary advantage is software programmability: **CUDA**, **TensorRT**, **DeepStream**, and **Isaac ROS** let teams deploy new transformer architectures, custom pre/post-processing kernels, and FP16/INT8 pipelines with minimal compiler friction across a consistent module lineup (Orin Nano → Orin NX → AGX Orin).

### 2. Carrier-board scaling: 2 vs. 4 PMICs vs. pin-compatible Jetson modules

Treat **IQ-9075 AC (50 TOPS, 2 PMICs)** and **IQ-9075 AA (100 TOPS, 4 PMICs)** as separate hardware power designs when planning a custom carrier or module family. By contrast, Jetson Orin Nano and Orin NX share a compact module form factor, allowing product tiers to scale from 34 TOPS up to 157 TOPS on a common carrier board (subject to thermal and power-delivery sizing).

### 3. Codec & operator-placement verification

On **IQ-9075**, qualify model conversion, quantized accuracy, and Hexagon operator placement on your exact Qualcomm Linux 1.7 or Ubuntu image—keep converter versions and runtime packages pinned alongside p95 latency. On **Jetson Orin**, remember that **Orin Nano relies on CPU software video encoding**, so multi-camera recording workloads generally require **Orin NX or AGX**.

## Worked example: 6-camera autonomous mobile robot (AMR)

Consider an indoor warehouse AMR running six 1080p30 cameras (obstacle detection + VSLAM), CAN FD motor/battery telemetry, and local recording:

1. **Industrial I/O integration:** On **IQ-9075**, native **CAN FD** and **TSN Ethernet** simplify carrier-board integration for motor controllers and synchronized sensors, while **UFS** or **PCIe Gen 4 NVMe** handles local logging. On **Jetson Orin**, verify whether the carrier provides CAN transceivers and enough CSI-2 aggregator ports for six streams.
2. **Model & memory sizing:** Estimate peak model-load plus capture-queue RAM on both candidates using the {ref}`Edge AI RAM calculator <edge-ai-ram-budget>`, and check whether all six 1080p30 streams fit within your camera link and DDR budgets ({ref}`CSI-2 calculator <camera-budget>` · {ref}`DDR calculator <ddr-budget>`).
3. **Battery & thermal runtime:** Compare sustained wall/battery draw under concurrent capture + inference + navigation rather than TDP headlines using the {ref}`power & thermal budget calculator <power-thermal-budget>`.

## Verify both platforms on the target Linux image

Run these checks on your IQ-9075 EVK/module and Jetson Orin carrier to record OS baseline, PCIe links, camera topology, and fieldbus/TSN interfaces:

```sh
uname -r
cat /etc/os-release
v4l2-ctl --list-devices
sudo lspci -vv 2>/dev/null | grep -E '^[0-9a-f]|LnkCap:|LnkSta:'
# Industrial I/O check (TSN hardware timestamping & CAN FD)
ethtool -T eth0 2>/dev/null
ip -details link show type can 2>/dev/null
# Jetson Orin: record JetPack/L4T release and active power mode
cat /etc/nv_tegra_release 2>/dev/null
sudo nvpmodel -q 2>/dev/null
```

Record the exact Qualcomm Linux 1.7 or JetPack release, PMIC/module SKU, ambient temperature, and operator-placement report alongside sustained p95 capture-to-result latency.

## When to pick which

- **Choose Qualcomm Dragonwing IQ9 (`IQ-9075`)** for **50 / 100 dense TOPS** Hexagon inference, native **TSN Ethernet + CAN FD + UFS**, and **Yocto Scarthgap (Qualcomm Linux 1.7)** industrial integration.
- **Choose NVIDIA Jetson Orin** for **CUDA / TensorRT / Isaac / DeepStream** ecosystem velocity, broad transformer/FP16 operator coverage, pin-compatible Nano/NX scaling, or **up to 275 TOPS / 64 GB** on AGX Orin.

## Related comparisons and guides

- {doc}`Qualcomm Dragonwing IQ9 profile </processors/qualcomm/dragonwing-iq9>` · {doc}`NVIDIA Jetson Orin profile </processors/nvidia/jetson-orin>`
- {doc}`TI AM69A vs. NVIDIA Jetson Orin </compare/am69a-vs-jetson-orin>` · {doc}`NVIDIA Jetson Orin vs. NXP i.MX 95 </compare/jetson-orin-vs-imx95>` · {doc}`AMD Ryzen AI Embedded X100 vs. NVIDIA Jetson Orin </compare/ryzen-ai-x100-vs-jetson-orin>`
- {doc}`Understanding TOPS in Edge AI </guides/edge-ai/understanding-tops>` · {doc}`CAN FD bus load calculator </guides/linux/can-fd-socketcan>`
