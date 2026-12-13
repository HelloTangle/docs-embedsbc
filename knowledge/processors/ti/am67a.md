---
content_updated: "2026-12-09"
soc_updated: "2026-11-30"
soc_summary: Industrial vision SoC with dual TI inference accelerators, four CSI-2 receivers and shared high-speed I/O.
---

# TI AM67A SoC

~~~{eval-rst}
.. meta::
   :description: TI AM67A specifications, AM67A94 versus AM67A74, 4 TOPS, camera interfaces, shared SerDes, and the official AM67x block diagram.
~~~

TI's AM67A combines a quad-core Cortex-A53 application domain, Cortex-R5F real-time cores, dedicated imaging and depth-processing hardware, and two deep-learning accelerators. The AM67A94 and AM67A74 share the vision and inference blocks. Select the AM67A94 if the application also requires the on-chip 3D GPU.

## Specifications

For four directly wired sensors, compare {doc}`receiver counts and aggregation options </compare/am67a-vs-am68a-vs-am69a>` before choosing a higher accelerator rating.

| Subsystem | Published AM67A capability |
| --- | --- |
| Application CPU | Four 64-bit Cortex-A53 cores. Speed grade J reaches 1.25 GHz and grade K reaches 1.4 GHz |
| Real-time processing | Three Cortex-R5F cores serving the MCU, device-management and run-time management domains. Each is specified up to 800 MHz |
| Inference | Two C7x + matrix-multiply accelerators, each rated up to 2 TOPS at 8-bit precision, for up to 4 TOPS total |
| Memory | 32-bit LPDDR4 with inline ECC and up to 8 GB. Maximum data rate depends on the speed grade, memory and routing |
| Camera capture | Four CSI-2 receivers, each with up to four D-PHY data lanes at 2.5 Gb/s per lane. The CSI-2 transmitter shares its PHY with MIPI DSI |
| Imaging and depth | VPAC3L vision processor with ISP and RGB-IR support, plus a DMPAC depth and motion engine |
| Display and video | DPI, LVDS and MIPI DSI. The codec supports H.264 and H.265 with up to 4K60 encode or decode throughput as specified by TI |
| Expansion | PCIe Gen 3 x1, USB 2.0, SuperSpeed USB and two external Gigabit Ethernet ports. PCIe, SuperSpeed USB and SGMII share two SerDes ports |
| Storage and control | One 8-bit eMMC interface, two 4-bit SD/SDIO interfaces, one OSPI/QSPI flash interface and four CAN FD controllers |
| Package and security | 594-ball FCBGA, 18 × 18 mm. Secure boot and customer-programmable keys depend on the ordering variant |

[TI AM67x production data sheet, SPRSPA3B, June 2026](https://www.ti.com/lit/ds/symlink/am67a.pdf) · [TI AM67A product page](https://www.ti.com/product/AM67A)

## Architecture and official block diagram

~~~{figure} https://cdn.embedsbc.com/docs/knowledge/processors/ti/am67a/official-block-diagram.webp
:alt: Texas Instruments AM67x functional block diagram
:class: soc-architecture
:target: https://cdn.embedsbc.com/docs/knowledge/processors/ti/am67a/official-block-diagram.webp

AM67x family functional block diagram. Source: [Texas Instruments SPRSPA3B, Figure 3-1, page 6](https://www.ti.com/lit/ds/symlink/am67a.pdf#page=6).
~~~

[TI AM67x functional block diagram, Figure 3-1, page 6](https://www.ti.com/lit/ds/symlink/am67a.pdf#page=6)

TI's diagram covers the AM67x family. Use the device comparison table to determine which blocks are present on a particular ordering code. In particular, the J722S superset and individual production devices can expose different features.

## AM67A94 vs. AM67A74 vs. AM6754

| Block | AM67A94 | AM67A74 | AM6754 |
| --- | --- | --- | --- |
| C7x and MMA deep-learning accelerators | Two | Two | Unavailable |
| VPAC and DMPAC | Available | Available | Unavailable |
| Hardware video codec | Available | Available | Available |
| 3D GPU | Available | Unavailable | Available |
| 32-bit LPDDR4 with inline ECC | Up to 8 GB | Up to 8 GB | Up to 8 GB |

[TI device comparison, Table 4-1 and footnotes](https://www.ti.com/lit/ds/symlink/am67a.pdf#page=8)

## Camera, inference and I/O design checks

- Size each sensor link independently. For example, 3840 × 2160 at 60 fps in RAW12 carries about 5.97 Gb/s of active image data before packet overhead. Verify both the link budget and the combined ISP, memory and codec load for concurrent streams.
- TI reserves the C7x + MMA accelerators on AM67A for TI-provided code. Check the model compiler and operator support, and measure CPU fallback and complete capture-to-output latency on the intended Processor SDK release.
- Plan the two SerDes resources before assigning PCIe, SuperSpeed USB and SGMII. Review the valid mux combinations and consider the documented parallel Ethernet modes if the design requires simultaneous use.

[TI Linux Edge AI SDK release notes](https://software-dl.ti.com/jacinto7/esd/processor-sdk-linux-am67a/11_00_00/exports/edgeai-docs/devices/AM67A/linux/release_notes.html) · [TI TVM and TIDL guide](https://software-dl.ti.com/codegen/docs/tvm/tvm_tidl_users_guide/latex/TI_TVM_User_Guide.pdf)

## Manufacturer-stated applications

TI lists industrial and building automation, smart vision cameras, surveillance, industrial PCs and human-machine interfaces among the AM67x family applications. Table 4-1 lists AM67A94 and AM67A74 without AEC-Q100 qualification. Confirm the ordering code and qualification requirements for the intended operating environment. [TI applications and device comparison](https://www.ti.com/lit/ds/symlink/am67a.pdf#page=3)

For a TI family focused on HMI and gateways, see {doc}`TI AM62x <am62x>`.

## Qualify sustained recording by receiver and codec session

| Gate | Supplier evidence | Target-board verification |
| --- | --- | --- |
| Route sensor inputs | The datasheet lists four CSI-2 receivers with up to four lanes each. | Confirm which receivers the carrier exposes and verify the required modes, lane count and sensor drivers. |
| Produce ISP outputs | The datasheet identifies VPAC3L with ISP. TI's Linux Edge AI guide documents capture configuration that can feed an ISP path when required. | Record capture node, ISP tuning, processed format and frames delivered on each active route. |
| Schedule encode and decode | Linux SDK 11.00.00 documents a 4K60-equivalent codec load and a combined encode/decode instance ceiling constrained by contiguous memory availability. | Qualify the exact session mix and bitrate together with ISP, inference and recording. Measure retained frame rate through thermal stabilization. |

Use the {doc}`sustained vision performance guide </guides/linux/validate-sustained-embedded-vision-performance>` for the combined run and the {doc}`recording power-loss guide </guides/linux/validate-recording-integrity-after-power-loss>` for footage recovery. [TI AM67x datasheet](https://www.ti.com/lit/ds/symlink/am67a.pdf) · [TI Linux Edge AI camera configuration](https://software-dl.ti.com/jacinto7/esd/processor-sdk-linux-am67a/latest/exports/edgeai-docs/common/configuration_file.html) · [TI AM67A Linux SDK 11.00.00 codec documentation](https://software-dl.ti.com/jacinto7/esd/processor-sdk-linux-am67a/11_00_00/exports/docs/linux/Foundational_Components_Multimedia_wave5.html)

## Screen the ordering code against the workload

| Hard requirement | Evidence for the exact orderable device |
| --- | --- |
| Concurrent cameras | Map each CSI input to its raw capture node and, where required, its ISP output. Retain per-stream format, actual rate and drops in capture-only and all-paths-active runs. |
| Inference and media | Use the accelerator and memory limits from the ordered part. With all required cameras active, log inference deadlines and encoder output counts separately. |
| Physical I/O and deployment | Match package and pin mux to the carrier, and record the precise SDK release and device tree. |

Keep the published mode limits and the concurrent results in separate rows of the {doc}`vision acceptance worksheet </guides/linux/embedded-vision-acceptance-checklist>`. For alternatives organized around system priorities, see the {doc}`display-versus-vision comparison </compare/am625-vs-am67a>` and the {doc}`camera pipeline comparison </compare/am62a7-vs-am67a>`.
