---
content_updated: "2026-12-05"
soc_updated: "2026-12-02"
soc_summary: Cortex-A55 Linux compute, Cortex-M33 and Ethos-U65 inference for industrial and IoT designs.
---

# NXP i.MX 93 SoC — Linux, Real-Time Control, and Edge AI

~~~{eval-rst}
.. meta::
   :description: NXP i.MX 93 specifications, official block diagram, Cortex-M33 and Ethos-U65 roles, and Linux BSP validation.
~~~

The i.MX 93 combines one or two Cortex-A55 application cores, a Cortex-M33 and, on supported configurations, an Arm Ethos-U65 microNPU. NXP positions it for industrial, IoT and automotive products and lists the family as active. Check the derivative and ordering grade for the available features. [NXP i.MX 93 family page](https://www.nxp.com/products/i.MX93)

~~~{figure} https://cdn.embedsbc.com/docs/knowledge/processors/nxp/imx93/official-block-diagram.webp
:alt: NXP i.MX 935x and 933x 11 by 11 mm block diagram showing Cortex-A55, Cortex-M33, an NPU, EdgeLock, memory and peripheral blocks.
:class: soc-architecture
:target: https://cdn.embedsbc.com/docs/knowledge/processors/nxp/imx93/official-block-diagram.webp

Official NXP block diagram for i.MX 935x and i.MX 933x in the 11 × 11 mm package. Check which blocks are present on your derivative. [NXP block diagram, page 2](https://www.nxp.com/assets/block-diagram/en/i.MX93.pdf#page=2)
~~~

## Published family capabilities

| Subsystem | Family specification and qualification |
| --- | --- |
| Application CPU | One or two Cortex-A55 cores, up to 1.7 GHz under documented conditions |
| Real-time processing | Cortex-M33, up to 250 MHz as listed by NXP |
| Inference | Arm Ethos-U65 microNPU. Verify availability and the supported software path for your derivative |
| External memory | 16-bit LPDDR4 or LPDDR4X with inline ECC, up to 3.7 GT/s as listed by NXP |
| Ethernet and USB | Two Gigabit Ethernet controllers at family level, one with TSN. Two USB 2.0 interfaces |
| Camera and display | Two-lane MIPI CSI and four-lane MIPI DSI, plus LVDS and parallel interface options. Check package and board routing |
| Storage and security | SD/SDIO/eMMC and Octal SPI options. NXP lists an EdgeLock Secure Enclave |

These are family limits. Match the clock mode and the peripheral set to the exact ordering code. [NXP family features and ordering options](https://www.nxp.com/products/i.MX93#features)

## Evaluate an Ethos-U65 workload end to end

If inference shares the system with fieldbus control, use the {doc}`i.MX 91 vs. i.MX 93 gateway timing test </compare/imx91-vs-imx93>` to measure the response during a model reload.

NXP documents a machine-learning path involving the Cortex-A, Cortex-M and Ethos-U. Application processing on Linux, operations delegated to the accelerator and any real-time tasks need explicit ownership. Confirm which Cortex-M resources the chosen NPU software uses before assigning them to another workload. [NXP i.MX Machine Learning User's Guide](https://www.nxp.com/docs/en/user-guide/UG10166.pdf#page=38)

1. Start with a representative model and input set. Record quantization and conversion tools, the converted artifact and unsupported operators.
2. On the intended image, confirm which parts of the model run on the NPU. Record any CPU fallback, accuracy against the reference and the delegate and firmware versions.
3. Measure capture or input preparation, inference and postprocessing separately, then measure end-to-end latency and sustained throughput under realistic conditions. Keep the model revision and BSP alongside the results.

NXP supplies i.MX Linux BSPs. Confirm the specific board entry and package contents for the release you intend to deploy. For network switching and additional real-time domains, see {doc}`imx94`. [NXP embedded Linux releases](https://www.nxp.com/design/design-center/software/embedded-software/i-mx-software/embedded-linux-for-i-mx-applications-processors:IMXLINUX)

## Screen the exact derivative for inference

NXP's ordering matrix lists a dual application-core configuration with an NPU (9352) and a dual-core configuration without it (9332). Verify the complete ordering code, package and grade using the current data sheet. If the project requires acceleration, confirm the selected part first, then retain the operator placement report and a reference accuracy check. If CPU inference is acceptable, apply the same end-to-end deadline and power limits.

For the {doc}`camera and control comparison </compare/imx93-vs-imx95>` and {doc}`external image-processing options </compare/imx8m-plus-vs-imx93>`, start with the interface constraints before migrating a model. [NXP ordering and features matrix](https://www.nxp.com/docs/en/fact-sheet/iMX93FAMFS.pdf#page=4)
