---
content_updated: "2026-12-21"
---

# RK3588 vs. i.MX 95

```{eval-rst}
.. meta::
   :description: Compare Rockchip RK3588 vs. NXP i.MX 95 for CPU architecture, real-time cores, inline ECC memory, PCIe, TSN networking, video codecs and Linux BSPs.
```

Shortlist the **Rockchip RK3588** when the product depends on high-throughput multimedia, a 64-bit LPDDR bus, multi-lane PCIe 3.0 storage or 8K video codecs. Shortlist the **NXP i.MX 95** when the system requires dedicated Cortex-M7 and Cortex-M33 real-time domains, inline ECC memory, Time-Sensitive Networking (TSN), optional 10 GbE or an EdgeLock Secure Enclave under an industrial Yocto BSP.

Both SoCs target edge vision and compute, yet they optimize for different bottlenecks. Screen on hard architectural constraints—real-time partitioning, ECC memory, PCIe lane count and codec profiles—before running model benchmarks.

```{figure} https://cdn.embedsbc.com/docs/knowledge/compare/rk3588-vs-imx95/architecture-tradeoffs.webp
:alt: RK3588 combines four Cortex-A76 and four Cortex-A55 cores with 64-bit LPDDR and PCIe 3.0 x4 for media and NVMe throughput, while i.MX 95 pairs Cortex-A55 with Cortex-M7/M33 real-time cores, 32-bit inline ECC and TSN/10 GbE for industrial partitioning.
:class: engineering-diagram
:target: https://cdn.embedsbc.com/docs/knowledge/compare/rk3588-vs-imx95/architecture-tradeoffs.webp

Primary architectural divergence: RK3588 optimizes for memory width, PCIe 3.0 lanes and 8K media, whereas i.MX 95 prioritizes real-time MCU domains, inline ECC and industrial TSN/10 GbE networking.
```

## Screen on the hard requirements first

| Design question | RK3588 | i.MX 95 | What decides the shortlist |
| --- | --- | --- | --- |
| Need deterministic MCU cores beside Linux? | Three Cortex-M0 controllers in the system diagram | Dedicated Cortex-M7 (up to 800 MHz) and Cortex-M33 (up to 333 MHz) | Choose i.MX 95 when safety-adjacent or tight real-time control loops must run independently of Linux scheduling. |
| Need inline ECC on DRAM? | 64-bit LPDDR4/4X/5 (four 16-bit channels) | 32-bit LPDDR5 or LPDDR4X with inline ECC | Choose RK3588 for wider raw memory bandwidth; choose i.MX 95 when industrial or medical specs mandate ECC. |
| Need PCIe 3.0 ×4 NVMe or multiple SSDs? | Four PCIe 3.0 lanes (×4, 2 × ×2 or 4 × ×1) plus three PCIe 2.0 / SATA 3.0 combo ports | Two PCIe Gen3 ×1 (19 × 19 mm) or one PCIe Gen3 ×1 (15 × 15 mm) | Choose RK3588 for high-bandwidth NVMe arrays or multi-lane PCIe accelerators. |
| Need industrial TSN or 10 GbE? | Two RGMII interfaces | Two GbE controllers with TSN; 10 GbE on 19 × 19 mm enabled SKUs; CAN FD | Choose i.MX 95 when synchronized Ethernet or native CAN FD is required without bridge chips. |
| Need 8K video codecs or HDMI input? | 8K60 H.265/VP9 decode, 8K30 encode, 4K60 AV1 decode, HDMI 2.0 input | Video processing block without documented 8K codec targets or native HDMI input; camera-centric MIPI CSI-2 + ISP | Choose RK3588 for multi-stream NVR, 8K signage or HDMI capture workloads. |

## SoC specifications

The specifications below are drawn from the published vendor data sheets. Confirm the exact orderable SKU, package size and carrier board routing before locking a design.

```{list-table}
:header-rows: 1
:class: spec-table

* - Subsystem
  - Rockchip RK3588
  - NXP i.MX 95
* - Application CPU
  - 4 × Cortex-A76 + 4 × Cortex-A55 (3 MB shared L3)
  - Up to 6 × Cortex-A55 (up to 1.8 GHz in overdrive mode)
* - Real-time & security
  - 3 × Cortex-M0; Arm TrustZone, secure boot, secure JTAG
  - Cortex-M7 (up to 800 MHz), Cortex-M33 (up to 333 MHz), EdgeLock Secure Enclave (Advanced Profile)
* - NPU & inference stack
  - 6 TOPS INT8 peak (RKNN-Toolkit2; upstream Rocket / Mesa Teflon in progress)
  - Integrated eIQ Neutron NPU on applicable SKUs (8-bit quantization, Neutron converter)
* - Memory interface
  - 64-bit LPDDR4 / LPDDR4X / LPDDR5
  - 32-bit LPDDR5 (up to 6400 MT/s on 19 × 19 mm; 4266 MT/s on 15 × 15 mm) or LPDDR4X with inline ECC
* - PCIe & storage
  - 4 × PCIe 3.0 lanes, 3 × PCIe 2.0 / SATA 3.0 combo, eMMC 5.1 (HS400), SDIO 3.0
  - 2 × PCIe Gen3 ×1 (19 × 19 mm) or 1 × PCIe Gen3 ×1 (15 × 15 mm), 3 × SD/SDIO/eMMC, Octal SPI
* - Camera & display
  - Multi-lane MIPI CSI-2, DVP, HDMI 2.0 in (4K60); HDMI 2.1 / eDP, MIPI DSI, DP over USB-C
  - Two 4-lane MIPI CSI-2 (one shared with DSI), ISP, LVDS display (SKU-dependent)
* - Graphics & video
  - Mali-G610 MC4, 2D engine; 8K60 H.265/VP9 decode, 8K30 H.264/H.265 encode, 4K60 AV1 decode
  - Integrated graphics and video processing blocks (confirm exact codec profiles in NXP SKU docs; no native HDMI input)
* - Networking & fieldbus
  - 2 × RGMII
  - 2 × GbE with TSN, optional 10 GbE (19 × 19 mm), CAN FD
* - Package
  - FCBGA1088L, 23 × 23 mm (0.65 mm pitch)
  - 19 × 19 mm or 15 × 15 mm (package dictates DRAM rate, PCIe count and 10 GbE)
```

[Rockchip RK3588 brief datasheet v1.0](https://www.rock-chips.com/uploads/pdf/2022.8.26/191/Rockchip%20RK3588%20Brief%20Datasheet%20V1.0_20250828.pdf) · [NXP i.MX 95 industrial data sheet](https://docs.nxp.com/bundle/IMX95IEC/page/topics/introduction.html) · [NXP i.MX 95 ordering and feature matrix](https://docs.nxp.com/bundle/IMX95IEC/page/topics/ordering_information.html)

## Compute, memory bandwidth, and real-time partitioning

RK3588's four Cortex-A76 cores and 64-bit LPDDR bus give it clear headroom for CPU-heavy Linux applications, multi-stream video decoding and concurrent capture-to-NVMe pipelines. If your workload copies uncompressed 4K frames or runs multiple high-bitrate encoders alongside local inference, the 64-bit memory bus reduces contention. Size those concurrent transfers with the {doc}`DDR bandwidth guide </guides/linux/ddr-bandwidth-embedded-vision>` and {doc}`PCIe bandwidth calculator </guides/linux/pcie-bandwidth-embedded-ai>`.

i.MX 95 trades out-of-order Cortex-A76 performance and bus width for **deterministic partitioning and memory integrity**. Running real-time I/O or control loops on Cortex-M7/M33 isolates them from Linux kernel jitter and software updates, while inline ECC protects industrial and medical systems against single-bit memory errors. Note that package selection directly changes the memory ceiling: 19 × 19 mm supports up to 6400 MT/s LPDDR5, whereas 15 × 15 mm caps LPDDR5 at 4266 MT/s.

## Inference and software lifecycle

Do not pick between RK3588 and i.MX 95 solely on vendor TOPS ratings. Both toolchains have distinct operator coverage and quantization behavior:

- **RK3588**: Convert the target model with [RKNN-Toolkit2](https://github.com/airockchip/rknn-toolkit2) (or verify upstream Linux [Rocket](https://docs.kernel.org/accel/rocket/index.html) and [Mesa Teflon](https://docs.mesa3d.org/teflon.html) support if your product requires a mainline kernel) and check for host CPU fallback. See {doc}`the RK3588 mainline Linux matrix </guides/linux/rk3588-mainline-linux-support>`.
- **i.MX 95**: Quantize supported operators to 8-bit through NXP's eIQ Neutron converter and pin the [NXP i.MX Linux BSP](https://www.nxp.com/design/design-center/software/embedded-software/i-mx-software/embedded-linux-for-i-mx-applications-processors:IMXLINUX) (such as `LF6.18.37_2.1.0`) to the exact silicon mask revision—Rev C (B0) vs. Rev D (B1).

On both platforms, size peak memory across model startup and steady streaming using the {ref}`Edge AI RAM budget calculator <edge-ai-ram-budget>`, and verify operator placement with the {doc}`CPU fallback diagnosis guide </guides/edge-ai/diagnose-cpu-fallback-edge-inference>`.

## Workload acceptance checks

| Target product | First candidate | Verification gate before design-in |
| --- | --- | --- |
| Multi-camera 4K NVR or edge AI box with NVMe | RK3588 | Confirm negotiated PCIe `LnkSta` via `lspci -vv`, simultaneous capture/encode frame retention and sustained thermal clocks. |
| Industrial vision gateway with TSN / CAN FD and ECC | i.MX 95 (19 × 19 mm) | Confirm SKU feature matrix, verify CSI/DSI pin sharing on the SoM connector, and test TSN/PTP timestamping (`ethtool -T`, `ptp4l`) under load. |
| Compact HMI with dual cameras and real-time control | i.MX 95 | Trace both CSI lane groups and display signals on the carrier schematic, inspect V4L2 routing with `media-ctl -p`, and validate Cortex-M to Linux IPC recovery. |
| High-resolution multi-display media player | RK3588 | Qualify exact codec profile, bit depth and frame rate with the {doc}`hardware video decoding guide </guides/linux/verify-hardware-video-decoding>`. |

## Next steps

- Review full subsystem limits in the {doc}`RK3588 profile </processors/rockchip/rk3588>` and {doc}`i.MX 95 profile </processors/nxp/imx95>`.
- For intra-family trade-offs, see {doc}`RK3588 vs. RK3576 <rk3588-vs-rk3576>`, {doc}`i.MX 94 vs. i.MX 95 <imx94-vs-imx95>` and {doc}`i.MX 95 vs. i.MX 952 <imx95-vs-imx952>`.
- Align software maintenance expectations with {doc}`mainline Linux vs. vendor BSP <mainline-linux-vs-vendor-bsp>` and {doc}`TSN on embedded Linux </guides/linux/tsn-embedded-linux>`.
