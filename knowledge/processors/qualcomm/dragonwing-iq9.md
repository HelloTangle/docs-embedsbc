---
content_updated: "2026-12-05"
soc_updated: "2026-11-28"
soc_summary: IQ-9075 configurations for industrial edge AI, with 50 or 100 dense TOPS and board-specific camera and expansion support.
---

# Qualcomm Dragonwing IQ9 Series

```{eval-rst}
.. meta::
   :description: Qualcomm Dragonwing IQ9 and IQ-9075 specifications, 50 and 100 dense TOPS variants, PMIC requirements, camera interfaces, PCIe, and Linux software.
```

Qualcomm Dragonwing IQ9 is a family of heterogeneous processors for industrial edge devices. The IQ-9075 combines an eight-core Kryo CPU, Adreno graphics, a Hexagon accelerator, camera and media blocks, and a subsystem for real-time workloads. Qualcomm documents 50 and 100 dense TOPS IQ-9075 configurations with different power hardware requirements.

**Scope.** Detailed specifications on this page refer to **IQ-9075**. Use separate IQ-9100 chipset and module documentation if that part is required. Source review: 28 November 2026.

## IQ-9075 specifications

| Subsystem | Published specification and scope |
| --- | --- |
| CPU and GPU | Eight-core Kryo CPU and Adreno 663 GPU. Check CPU and GPU clocks for the ordering SKU |
| AI compute | Qualcomm publishes 50 dense TOPS for the AC configuration and 100 dense TOPS for the AA configuration |
| Power design | The IQ-9075 product page describes two PMICs for 50 TOPS and four for 100 TOPS |
| Memory | LPDDR5. Check capacity and ECC configuration on the actual module |
| Camera and video | Multiple CSI-2 paths. The platform brief lists up to 16 camera streams under documented configurations and specifies decode and encode limits separately |
| Expansion | PCIe Gen 4 controllers, USB and UFS support. Port and lane allocation depend on the board |
| Networking and control | Ethernet and TSN support with additional real-time I/O, including CAN FD in the platform brief |

[Qualcomm IQ9 series](https://www.qualcomm.com/internet-of-things/products/iq9-series) · [IQ-9075 product details](https://www.qualcomm.com/internet-of-things/products/iq9-series/iq-9075) · [IQ9 platform and SKU brief](https://docs.qualcomm.com/doc/87-83840-1/87-83840-1_REV_E_Qualcomm_Dragonwing_IQ9_Series_Platform_Product_Brief.pdf)

## Official architecture diagram

```{figure} https://cdn.embedsbc.com/docs/knowledge/processors/qualcomm/dragonwing-iq9/official-block-diagram.webp
:alt: Qualcomm Dragonwing IQ-9075 official product block diagram
:class: soc-architecture
:target: https://cdn.embedsbc.com/docs/knowledge/processors/qualcomm/dragonwing-iq9/official-block-diagram.webp

IQ-9075 and its companion parts. Source: [Qualcomm IQ-9075 product documentation, Block Diagram](https://www.qualcomm.com/internet-of-things/products/iq9-series/iq-9075).
```

Qualcomm publishes this diagram for the IQ-9075. The QCS9075 data sheet supplies the silicon-level details.

[Qualcomm IQ-9075 product block diagram](https://www.qualcomm.com/content/dam/qcomm-martech/dm-assets/images/products/internet-of-things/industrial/iq9/IQ9075-Diagram-V3.svg)

## Manufacturer-stated target applications

These examples are for IQ-9075 within the IQ9 family.

| Segment | Manufacturer examples |
| --- | --- |
| Factory and edge | Industrial vision, HMI, gateways and on-device AI |
| Robotics | Robots, autonomous mobile robots and drones |
| Commercial and healthcare | In-store retail and medical devices |

[Official application source](https://www.qualcomm.com/internet-of-things/products/iq9-series/iq-9075)

## From SoC to system design

Treat the two performance variants as separate hardware choices. Before committing to a model, identify the exact SoC or module SKU, PMIC topology, fitted RAM, and cooling design. Confirm camera connector counts, physical CSI lanes, supported pixel formats, and concurrency on the carrier. A published camera stream count gives no information about the number of physical connectors on an evaluation kit.

For processing several streams, test aggregate input bandwidth, ISP routing, encode format, and latency with the actual sensors enabled. Keep AI throughput, codec throughput, and total system input power as separate measures.

## Linux and model delivery

Qualcomm documents Yocto-based Qualcomm Linux and Ubuntu options for its evaluation hardware. As one versioned reference, Qualcomm Linux 1.7 lists IQ-9075 as GA and uses Linux 6.6.116 with Yocto Scarthgap 5.0.14. Verify the feature matrix of the image you intend to ship, including media support, accelerator runtime, model export, and model operator coverage. [Qualcomm Linux 1.7 release notes](https://docs.qualcomm.com/doc/80-70023-300/) · [Ubuntu on Qualcomm IoT platforms](https://www.qualcomm.com/developer/software/ubuntu-on-qualcomm-iot-platforms)

### Which IQ platform is the better fit?

Compare the full camera-to-output pipeline and its memory and cooling requirements. See {doc}`Dragonwing IQ8 </processors/qualcomm/dragonwing-iq8>` for a related configuration with different NPU and PMIC options. See {doc}`Understanding TOPS </guides/edge-ai/understanding-tops>` for the conditions needed to compare published peaks.

## Verify the handoff from model export to runtime

Record the export format and input shape before conversion. Keep the converter version, target artifact checksum, runtime packages and operator-placement report from the shipping image. Confirm model accuracy on the same held-out inputs, then measure end-to-end performance while the regular media workload runs.

For the documented Linux 1.7 baseline, keep the kernel and Yocto versions with that record. For separately documented interface and memory configurations, see the {doc}`higher-capacity platform archive <dragonwing-iq10>`. Use the {doc}`benchmark protocol </guides/edge-ai/benchmark-an-npu>` for comparing deployment results.
