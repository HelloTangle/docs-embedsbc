---
content_updated: "2026-12-25"
soc_updated: "2026-12-02"
soc_summary: Cortex-A55 Linux compute, Cortex-M33 and Ethos-U65 inference for industrial and IoT designs.
---

# NXP i.MX 93 SoM Selection and SoC Specifications

~~~{eval-rst}
.. meta::
   :description: NXP i.MX 93 SoM selection, specs & block diagram: 2×A55 + M33, Ethos-U65 NPU (9352 vs. 9332), LPDDR4X inline ECC, Dual GbE TSN and Linux verification.
~~~

The **NXP i.MX 93** pairs **1–2 × Cortex-A55** (up to 1.7 GHz), a **250 MHz Cortex-M33**, **16-bit LPDDR4/4X with inline ECC**, **Dual GbE (one with TSN)** and an **EdgeLock Secure Enclave** — with an **Arm Ethos-U65 microNPU** on supported derivatives. For an **i.MX 93 system on module (SoM)**, check the fitted silicon code first: **MIMX9352** includes the NPU, while **MIMX9332** omits it.

[Official NXP i.MX 93 Page](https://www.nxp.com/products/i.MX93) · [Ordering Matrix PDF](https://www.nxp.com/docs/en/fact-sheet/iMX93FAMFS.pdf#page=4) · [i.MX Linux BSP](https://www.nxp.com/design/design-center/software/embedded-software/i-mx-software/embedded-linux-for-i-mx-applications-processors:IMXLINUX) · {doc}`i.MX 93 vs. TI AM62x </compare/imx93-vs-am62x>` · {doc}`i.MX 93 vs. i.MX 95 </compare/imx93-vs-imx95>`

The family block diagram below covers both 935x and 933x derivatives. Use the [ordering matrix](https://www.nxp.com/docs/en/fact-sheet/iMX93FAMFS.pdf#page=4) to verify which blocks exist on your module.

~~~{figure} https://cdn.embedsbc.com/docs/knowledge/processors/nxp/imx93/official-block-diagram.webp
:alt: NXP i.MX 935x and 933x 11 by 11 mm block diagram showing Cortex-A55, Cortex-M33, an NPU, EdgeLock, memory and peripheral blocks.
:class: soc-architecture
:target: https://cdn.embedsbc.com/docs/knowledge/processors/nxp/imx93/official-block-diagram.webp

Official NXP block diagram for i.MX 935x and i.MX 933x in the 11 × 11 mm package. Check which blocks are present on your derivative. [NXP block diagram, page 2](https://www.nxp.com/assets/block-diagram/en/i.MX93.pdf#page=2)
~~~

(screen-the-exact-derivative-for-inference)=
## Does every i.MX 93 SoM include an NPU?

No. Ask for the full ordering code, including package and grade. For a controller that runs a vision model and samples an input on the M33, check three things before approving the module.

| Requirement | Check on the module | Verify with the carrier and shipping image |
| --- | --- | --- |
| NPU inference required | Confirm an NPU-equipped derivative and the supported runtime. Exclude 9332 for this requirement. | Run a representative model and inspect operator placement, accuracy and capture-to-result latency. |
| Camera input | Trace the required data lanes and clock from the package to the module connector. | Check sensor power, reset and capture format. Identify where raw data becomes the model input. |
| Control loop on Cortex-M33 | Identify the peripheral, pins and firmware assigned to the M33. | Verify pin routing and measure loop timing while Linux captures frames and runs inference. |

If CPU-only inference is acceptable, keep the same input, deadline and power budget when testing a 9332 configuration. A successful model load alone cannot establish that the workload fits.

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

Verify the Ethos-U device node, Cortex-M33 remoteproc state and Ethernet hardware timestamping on the target image:

```sh
ls -l /dev/ethosu* 2>/dev/null
cat /sys/class/remoteproc/remoteproc*/state 2>/dev/null
ethtool -T eth0  # check eth1 as well if EQOS (TSN) enumerates second
```

NXP supplies i.MX Linux BSPs. Confirm the specific board entry and package contents for the release you intend to deploy. If traffic must pass directly between two field ports, compare {doc}`i.MX 93 endpoints and i.MX 94 switching </compare/imx93-vs-imx94>`. [NXP embedded Linux releases](https://www.nxp.com/design/design-center/software/embedded-software/i-mx-software/embedded-linux-for-i-mx-applications-processors:IMXLINUX)

For the {doc}`camera and control comparison </compare/imx93-vs-imx95>`, {doc}`cross-vendor industrial comparison against TI AM62x </compare/imx93-vs-am62x>` and {doc}`external image-processing options </compare/imx8m-plus-vs-imx93>`, start with the interface constraints before migrating a model. [NXP ordering and features matrix](https://www.nxp.com/docs/en/fact-sheet/iMX93FAMFS.pdf#page=4)
