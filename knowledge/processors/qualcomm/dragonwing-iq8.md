---
content_updated: "2026-12-13"
soc_updated: "2026-11-28"
soc_summary: IQ-8275 industrial edge platform with 20 or 40 dense TOPS, Adreno 623, and Qualcomm Linux or Ubuntu evaluation options.
---

# Qualcomm Dragonwing IQ8 Series — IQ-8275 (QCS8275)

```{eval-rst}
.. meta::
   :description: Compare Dragonwing IQ-8275 (QCS8275) AC and AA variants by dense TOPS, PMIC count, camera and PCIe routing, and Linux support.
```

**IQ-8275 and QCS8275 identify the same Dragonwing IQ8 processor.** The suffix determines the published AI ceiling. Moving from the 20 to the 40 TOPS configuration also changes the power design.

| QCS8275 suffix | Peak dense AI rating | Required PMICs |
| --- | ---: | ---: |
| -AC | 20 TOPS | 2 |
| -AA | 40 TOPS | 4 |

The data sheet maps suffixes to compute ratings. The product page maps those ratings to power-management IC counts. Check the complete ordering code against the schematic and bill of materials before reusing a layout. [QCS8275 device description](https://docs.qualcomm.com/bundle/publicresource/topics/80-73475-1/) · [IQ-8275 power configurations](https://www.qualcomm.com/internet-of-things/products/iq8-series/iq-8275)

## IQ-8275 specifications

| Subsystem | Published specification and scope |
| --- | --- |
| CPU | Eight-core Qualcomm Kryo Gen 6 |
| GPU | Qualcomm Adreno 623 |
| Memory | The QCS8275 data sheet describes four independent LPDDR5 channels up to 3200 MHz |
| Media | Qualcomm's platform brief lists dedicated camera, video decode and encode blocks. Check the specific codec, format, and stream combination |
| Expansion | The platform brief includes CSI, USB, PCIe Gen 4, and Ethernet with TSN support. Check the carrier's port count and switching |

[QCS8275 data sheet](https://docs.qualcomm.com/bundle/publicresource/topics/80-73475-1/) · [Qualcomm IQ8 series](https://www.qualcomm.com/internet-of-things/products/iq8-series) · [IQ-8275 product details and PMIC configurations](https://www.qualcomm.com/internet-of-things/products/iq8-series/iq-8275)

## Official architecture diagram

```{figure} https://cdn.embedsbc.com/docs/knowledge/processors/qualcomm/dragonwing-iq8/official-block-diagram.webp
:alt: Qualcomm Dragonwing IQ-8275 official product block diagram
:class: soc-architecture
:target: https://cdn.embedsbc.com/docs/knowledge/processors/qualcomm/dragonwing-iq8/official-block-diagram.webp

IQ-8275 and its companion parts. Source: [Qualcomm IQ-8275 product documentation, Block Diagram](https://www.qualcomm.com/internet-of-things/products/iq8-series/iq-8275).
```

Qualcomm publishes this diagram for the IQ-8275. The QCS8275 data sheet supplies the silicon-level details.

[Qualcomm IQ-8275 product block diagram](https://www.qualcomm.com/content/dam/qcomm-martech/dm-assets/images/pdp/block_diagram/image/IQ8275-Diagram-V4.svg)

## Manufacturer-stated target applications

These examples are for IQ-8275 within the IQ8 family.

| Segment | Manufacturer examples |
| --- | --- |
| Factory and robotics | Industrial vision, HMI, autonomous mobile robots and drones |
| Commercial | In-store retail and fleet management |
| Healthcare | Medical devices |

[Official application source](https://www.qualcomm.com/internet-of-things/products/iq8-series/iq-8275)

## How should you choose the 20 or 40 TOPS variant?

For an illustrative 30 ms latency budget, suppose preprocessing and output handling consume 18 ms on a serial path. The accelerator has 12 ms left. Measure that stage on both variants at equal accuracy, then compare end-to-end p95 latency after thermal stabilization. If time is lost in CPU fallback or image copies, inspect those stages before committing to the four-PMIC design.

See {doc}`Dragonwing IQ9 </processors/qualcomm/dragonwing-iq9>` and {doc}`Understanding TOPS </guides/edge-ai/understanding-tops>`.

## Linux and validation

Qualcomm provides Linux and Ubuntu evaluation paths. Qualcomm Linux 1.7 listed IQ-8275 as beta for that release. Support level is release-specific. Use the current release notes and check the exact camera, graphics, multimedia, and inference components required by your application. On a custom carrier, confirm the board support files and test image recovery before moving to application benchmarks. [Qualcomm Linux 1.7 release notes](https://docs.qualcomm.com/doc/80-70023-300/) · [Ubuntu on Qualcomm IoT platforms](https://www.qualcomm.com/developer/software/ubuntu-on-qualcomm-iot-platforms)

## Confirm that the carrier exposes every required interface

| Design item | Carrier and software evidence |
| --- | --- |
| Camera and encoder | Schematics for the intended receiver routes, the sensor driver and ISP configuration, with simultaneous capture and encode logs. |
| Expansion and Ethernet | Routed connector lanes and external PHY, followed by negotiated links and sustained traffic. |
| Toolchain and inference | Software release ID, kernel, converter build and deployed runtime. The documented 1.7 baseline uses Linux 6.6.116 and Yocto Scarthgap 5.0.14 and identifies this SoC as beta. |

A release status applies to that release. Confirm the current feature list for the actual board and run the {doc}`inference qualification protocol </guides/edge-ai/benchmark-an-npu>`. [Versioned release notes](https://docs.qualcomm.com/doc/80-70023-300/)
