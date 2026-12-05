---
content_updated: "2026-12-05"
soc_updated: "2026-11-29"
soc_summary: Oryon application compute, Hexagon inference, and a real-time subsystem for robotics.
---

# Qualcomm Dragonwing IQ10 (IQ-10800)

```{eval-rst}
.. meta::
   :description: Dragonwing IQ10 and IQ-10800 specifications, 700 INT8 sparse TOPS, memory SKUs, camera interfaces and official block diagram.
```

The Dragonwing IQ10 Series uses the IQ-10800 for robotics perception, planning and control. It combines Oryon application CPUs, a dedicated Hexagon NPU, dual Adreno GPUs, a Spectra ISP and a separate real-time subsystem. Qualcomm lists two orderable memory configurations that share the same compute architecture.

## Specifications

| Subsystem | Qualcomm product brief Rev. B |
| --- | --- |
| Application CPU | Up to 18 Oryon cores at up to 3.014 GHz |
| NPU | Dedicated multi-core Hexagon NPU, up to 700 TOPS using sparse INT8 |
| GPU | Two Adreno GPUs, up to 1.0 GHz and 1.1 GHz respectively |
| Memory controller | 16 × 16-bit LPDDR5X interfaces with ECC; up to 128 GB controller capability and over 270 GB/s stated bandwidth |
| Published configurations | IQ-10800MD-AA with 64 GB; IQ-10800MD-AD with 32 GB |
| Camera | Spectra ISP, five four-lane CSI-2 interfaces with C-PHY/D-PHY support, up to 20 concurrent cameras, up to 3.9 Gpixel/s ISP throughput and 16 MP maximum resolution as listed by Qualcomm |
| Display and media | Adreno DPU with DisplayPort transmit and receive. Qualcomm lists video decode up to 4K480 and encode up to 4K240 |
| Network and expansion | Two 10 GbE interfaces with TSN over USXGMII, PCIe Gen 5, one USB 2.0 and two USB 3.2 Gen 2 interfaces |
| Storage | Qualcomm's functional diagram shows two-lane UFS 4.0 (Gear 5) |
| Real-time subsystem | Six 32-bit cores, lockstep mode, safety SRAM, self-test and SafeRTOS. Peripheral summary includes 2.5 GbE, eight CAN FD interfaces and serial I/O |
| Security | Dedicated security controller for execution integrity, encryption and authentication |
| Package and temperature | FCBGA, 58 × 58 × 2.76 mm. Published operating range is −40°C to +85°C ambient |
| Operating systems and lifecycle | Linux and Ubuntu listed. Qualcomm states 10+ years under its IoT longevity program, subject to the program listing |

[Qualcomm IQ10 product brief, 87-A2811-1 Rev. B](https://docs.qualcomm.com/doc/87-A2811-1/87-A2811-1_REV_B_Qualcomm_Dragonwing_IQ10_Series_Platform_Product_Brief.pdf) · [Qualcomm IQ-10800 product page](https://www.qualcomm.com/internet-of-things/products/iq10-series/iq-10800)

## Architecture and official block diagram

```{figure} https://cdn.embedsbc.com/docs/knowledge/processors/qualcomm/dragonwing-iq10/official-block-diagram.webp
:alt: Qualcomm Dragonwing IQ-10800 functional block diagram
:class: soc-architecture
:target: https://cdn.embedsbc.com/docs/knowledge/processors/qualcomm/dragonwing-iq10/official-block-diagram.webp

IQ-10800 functional block diagram. Source: [Qualcomm IQ-10800 product page](https://www.qualcomm.com/internet-of-things/products/iq10-series/iq-10800#block-diagram).
```

## Design limits to check

| Design decision | What to verify |
| --- | --- |
| Model and memory fit | Run the intended model set on the 32 GB or 64 GB configuration. Account for weights, runtime buffers, camera queues and CPU/GPU memory use |
| Multi-camera design | Check CSI port and virtual-channel assignments, per-stream format and timing, and aggregate ISP utilization during concurrent capture |
| NPU throughput | Record the model, sparsity pattern, operator placement, precision and end-to-end latency. Compare peak TOPS only where precision and sparsity match |
| Control and functional safety | Confirm the supported SafeRTOS configuration, fault boundaries, latency and safety documentation. Qualcomm lists compliance up to SIL 3 as planned |

## Manufacturer-stated target applications

Qualcomm lists autonomous mobile manipulation robots, humanoids, industrial robots and general-purpose robots. For a production design, confirm camera and real-time I/O support in the selected software release and size the two compute domains for concurrent operation. [Qualcomm IQ-10800 applications and software](https://www.qualcomm.com/internet-of-things/products/iq10-series/iq-10800) · [Qualcomm Linux documentation](https://www.qualcomm.com/developer/software/qualcomm-linux)

See {doc}`Dragonwing IQ9 <dragonwing-iq9>` and {doc}`Understanding TOPS </guides/edge-ai/understanding-tops>`.

## Check the memory configuration and release together

| Published configuration | Carry into qualification |
| --- | --- |
| IQ-10800MD-AA, 64 GB | Record the exact board image and measure available memory during simultaneous capture, processing and inference. |
| IQ-10800MD-AD, 32 GB | Apply the same model and queue budget. Retest memory headroom and the required physical interface paths. |

The product brief lists Linux and Ubuntu. Obtain the board-specific release and feature list for the ordering configuration, then verify camera routes, external PHYs and accelerator packages. The 1.7 release notes used elsewhere in the family are a separate software baseline. [IQ10 Product Brief Rev. B](https://docs.qualcomm.com/doc/87-A2811-1/87-A2811-1_REV_B_Qualcomm_Dragonwing_IQ10_Series_Platform_Product_Brief.pdf)
