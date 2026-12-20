---
content_updated: "2026-12-20"
---

# NXP i.MX 93 vs. i.MX 95 for Camera and Control Systems

~~~{eval-rst}
.. meta::
   :description: Compare NXP i.MX 93 and i.MX 95 for Linux control, real-time domains, camera routing, networking and inference software.
~~~

The i.MX 93 and i.MX 95 both run Linux on Cortex-A55 cores and include Cortex-M processing. They expose different real-time, camera and acceleration paths. Start with the combination of interfaces your application needs simultaneously, then check whether the existing BSP and inference artifact can support that combination. [NXP i.MX 93 product page](https://www.nxp.com/products/i.MX93) · [NXP i.MX 95 product page](https://www.nxp.com/products/i.MX95)

~~~{figure} https://cdn.embedsbc.com/docs/knowledge/compare/imx93-vs-imx95/imx-edge-device-paths.webp
:alt: An i.MX 93 control-node path and an i.MX 95 multi-input edge workload path, each followed by a qualification check.
:class: engineering-diagram
:target: https://cdn.embedsbc.com/docs/knowledge/compare/imx93-vs-imx95/imx-edge-device-paths.webp

Example workloads for sizing the two families. Confirm enabled features and routing for the exact orderable device.
~~~

If forwarding traffic between field ports drives the choice, start with {doc}`i.MX 93 vs. i.MX 94 <imx93-vs-imx94>`. For a design that needs a high-speed host uplink, check the {doc}`i.MX 94 vs. i.MX 95 gateway port budget <imx94-vs-imx95>`.

## Compare by workload

| Requirement | i.MX 93 | i.MX 95 |
| --- | --- | --- |
| Linux application compute | Up to two Cortex-A55 cores | Up to six Cortex-A55 cores |
| Real-time role | Cortex-M33 | Cortex-M7 and Cortex-M33 domains |
| NPU path | Arm Ethos-U65 on applicable configurations | NXP eIQ Neutron on applicable configurations |
| Camera routing | A two-lane MIPI CSI interface listed at family level | Two four-lane MIPI CSI interfaces, with one multiplexed with DSI in the documented configuration |
| Ethernet | Two Gigabit Ethernet controllers at family level, one with TSN | Two Gigabit Ethernet interfaces, plus 10 GbE on selected 19 × 19 mm configurations |

Check package routing and feature enables before committing to a part. [NXP i.MX 95 industrial data sheet](https://docs.nxp.com/bundle/IMX95IEC/page/topics/introduction.html)

## Worked selection: two cameras and a DSI panel

Suppose the product requires **two direct four-lane CSI-2 camera connections and one MIPI DSI panel**, all active at the same time. There is no camera aggregator in the design. Apply the interface requirements before choosing a processor or estimating inference performance.

| Candidate | Decision under these constraints |
| --- | --- |
| i.MX 93 family configuration | Its documented CSI input has two lanes. It does not meet the two direct four-lane camera requirements |
| i.MX 95 with the documented CSI/DSI multiplexing | The device has two CSI interfaces, but one shares the DSI resource. Assigning that resource to DSI leaves only one of the two direct CSI paths |
| i.MX 95 with a different display interface | If LVDS can satisfy the panel requirement, recheck both CSI assignments, the chosen derivative and board routing. Confirm the BSP exposes both camera routes and the selected display together |

If the DSI panel and both direct links are mandatory, evaluate a different platform. If the camera topology can change, an aggregator is another design to assess. Recalculate aggregate lane bandwidth and verify that the receiver, ISP and BSP can sustain the proposed streams. [NXP i.MX 93 interface list](https://www.nxp.com/products/i.MX93#features) · [NXP i.MX 95 official block diagram, page 2](https://www.nxp.com/assets/block-diagram/en/i.MX95.pdf#page=2)

## Test the reason for changing platform

For a compact controller, test the M33 task with Linux communication, input capture and any inference load active. Record who owns each peripheral and what happens when one domain restarts. For an edge gateway with concurrent video, accelerator work and networking, list each needed camera, display and Ethernet interface. Check shared pins and package constraints, then run all paths together.

Treat an accelerator change as a model deployment change. Rebuild the artifact for the target runtime, inspect operators that fall back to the CPU, and repeat accuracy and end-to-end timing on both systems. Keep the application inputs and reported metric consistent so the comparison captures the platform change. See {doc}`/guides/edge-ai/benchmark-an-npu`, {doc}`/processors/nxp/imx93` and {doc}`/processors/nxp/imx95`.

## Document simultaneous routes for the worked design

| Required function | Hardware record | Evidence from the deployment image |
| --- | --- | --- |
| First direct camera | Ordered package, CSI receiver, data lane assignment and connector. | Live device tree endpoint and a distinct test image at the intended rate. |
| Second direct camera | Independent receiver or documented shared path, with conflicting PHY modes marked. | Both camera streams active, separately identified and free of cross-routing. |
| Panel | Active panel link and PHY mode, with every port in use marked on the same schematic. | Panel mode stays active while both sensors stream. |
| Image and firmware | Silicon revision, BSP release, DTB filename and device tree revision. | Boot log and live route configuration correspond to the same hardware record. |

If a required PHY mode conflicts with an active camera interface, resolve the routing decision before attempting a throughput test. See the {doc}`shared-lane planning guide </guides/linux/embedded-soc-io-planning>`.
