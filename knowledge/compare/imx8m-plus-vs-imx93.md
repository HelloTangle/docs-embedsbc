---
content_updated: "2026-12-05"
---

# NXP i.MX 8M Plus vs. i.MX 93 for Embedded Linux

~~~{eval-rst}
.. meta::
   :description: Compare i.MX 8M Plus and i.MX 93 for dual-camera vision, real-time control, NPU toolchains and board migration.
~~~

The i.MX 8M Plus and i.MX 93 both support embedded Linux and Cortex-M processing. They are designed around different camera and accelerator capabilities. Start with the direct camera links, processing output and real-time task your product needs, then check the exact derivative and compute module or board. [NXP i.MX 8M Plus](https://www.nxp.com/products/i.MX8MPLUS) · [NXP i.MX 93](https://www.nxp.com/products/i.MX93)

~~~{figure} https://cdn.embedsbc.com/docs/knowledge/compare/imx8m-plus-vs-imx93/imx-vision-control-paths.webp
:alt: i.MX 8M Plus is shown with a camera, ISP and inference pipeline, while i.MX 93 is shown with a local input, Cortex-M33 and Linux application path.
:class: engineering-diagram
:target: https://cdn.embedsbc.com/docs/knowledge/compare/imx8m-plus-vs-imx93/imx-vision-control-paths.webp

Two candidate workloads. Verify processor derivatives, interfaces and BSP capabilities for your product.
~~~

## Compare by system requirement

| Requirement | i.MX 8M Plus | i.MX 93 |
| --- | --- | --- |
| Application CPU | Two or four Cortex-A53 cores at family level | One or two Cortex-A55 cores at family level |
| Real-time processor | Cortex-M7 | Cortex-M33 |
| Camera and ISP | Two MIPI CSI interfaces and dual ISP capability on applicable configurations | A two-lane MIPI CSI interface listed on the family page. Confirm the required image processing path |
| Accelerator | NXP lists up to 2.3 TOPS on applicable derivatives | Arm Ethos-U65 on applicable configurations |
| Migration check | ISP stack, sensor tuning and model artifact for the selected runtime | Model conversion, operator placement and real-time resource ownership |

## Choose a candidate using hard interface constraints

For a design that needs two separately wired four-lane CSI-2 cameras and processed output, the i.MX 8M Plus is a candidate based on the published interface and ISP blocks. The i.MX 93 family page lists one two-lane CSI input, so it cannot meet that direct-link requirement as written. If a single camera and a local control loop meet the product requirements, evaluate the i.MX 93 using the intended sensor mode and application load. A family-level capability leaves board routing and software support to verify. [NXP i.MX 8M Plus block diagram](https://www.nxp.com/assets/block-diagram/en/i.MX8MPLUS.pdf#page=2) · [NXP i.MX 93 features](https://www.nxp.com/products/i.MX93#features)

For a migration, rebuild the model artifact for the target runtime and compare accuracy and CPU fallback with the same input set. Then test camera capture and real-time behavior while inference is active. Measure end-to-end delay, drops and any real-time deadline misses on the intended board; published TOPS does not capture those workload outcomes. See {doc}`/processors/nxp/imx8m-plus`, {doc}`/processors/nxp/imx93` and {doc}`/guides/edge-ai/benchmark-an-npu`.

## Decide which changes are acceptable

| If the requirement is fixed | Screen the candidates on | Record the migration cost |
| --- | --- | --- |
| A board-integrated ISP must process the selected raw sensor | Verify the actual sensor, tuning support and concurrent capture modes on the intended image. | Sensor integration, ISP tuning and validation time. |
| The carrier can accommodate an external processing path | Check power, output format, interface bandwidth and Linux driver availability. | Board changes, component sourcing and added end-to-end delay. |
| The existing inference artifact or model behavior must be retained | Compile the source model for the candidate runtime and compare accuracy and delegated operators. | Toolchain work, recovery of unsupported operations and regression testing. |

Use the same application acceptance limits when comparing paths. For measuring model migration, see the {doc}`end-to-end benchmark protocol </guides/edge-ai/benchmark-an-npu>`.
