---
content_updated: "2026-12-20"
soc_updated: "2026-12-02"
soc_summary: Cortex-A53 and Cortex-M7 processing, dual imaging pipelines and NPU acceleration for Linux vision devices.
---

# NXP i.MX 8M Plus SoC and Dual-Camera SoM Selection

~~~{eval-rst}
.. meta::
   :description: Check i.MX 8M Plus SoM camera routing, dual ISP support and NPU operation. Use the block diagram and a two-sensor test to qualify the carrier.
~~~

NXP's i.MX 8M Plus combines Cortex-A53 application processors, a Cortex-M7, imaging and video blocks, and an NPU on applicable parts. NXP positions the family for smart-home, building, city and industrial designs. Confirm variant, package and speed grade before using family-level figures in a design. [NXP i.MX 8M Plus](https://www.nxp.com/products/i.MX8MPLUS)

~~~{figure} https://cdn.embedsbc.com/docs/knowledge/processors/nxp/imx8m-plus/official-block-diagram.webp
:alt: NXP i.MX 8M Plus official diagram showing Cortex-A53, Cortex-M7, vision, NPU, memory and connectivity blocks.
:class: soc-architecture
:target: https://cdn.embedsbc.com/docs/knowledge/processors/nxp/imx8m-plus/official-block-diagram.webp

NXP official family block diagram showing a quad-core configuration. The diagram labels the accelerator at 2.25 TOPS, while NXP's product page states up to 2.3 TOPS. Verify available blocks against the exact derivative. [Original PDF, page 2](https://www.nxp.com/assets/block-diagram/en/i.MX8MPLUS.pdf#page=2)
~~~

## Public family specifications

| Subsystem | NXP's published capability |
| --- | --- |
| Application and real-time compute | Two or four Cortex-A53 cores up to 1.8 GHz as listed at family level, and Cortex-M7 up to 800 MHz |
| Neural processing | Up to 2.3 TOPS on applicable derivatives, as stated on the product page |
| Camera and ISP | Two MIPI CSI inputs. NXP lists dual ISP support, resolution up to 12 MP and input rate up to 375 Mpixel/s. Check the ISP mode and concurrent limits for the selected configuration |
| Video and display | Up to 1080p60 video encode and decode in specified formats. Display interfaces include MIPI DSI, HDMI and LVDS |
| External memory | 32-bit DDR4 or LPDDR4 at up to 4.0 GT/s as listed at family level |
| Networking and expansion | Two Gigabit Ethernet interfaces with one supporting TSN, plus PCIe Gen 3, USB and CAN FD options |

Check the part-specific data sheet and BSP for the intended speed grade, enabled blocks, interface combinations and concurrent use. [NXP consumer data sheet introduction](https://docs.nxp.com/bundle/IMX8MPCEC/page/topics/imx_8m_plus_introduction.html)

## Moving from i.MX 8M Mini

Identify the {doc}`Mini or Mini Lite variant <imx8mmini>` and the current decoder before setting a performance baseline. Record whether the camera already supplies processed pixels or an external processor handles raw conversion. Moving that work to the Plus ISP changes the tuning and validation required.

Replay the same scenes through both paths and compare color, exposure settling and model accuracy. If the original application used Cortex-M4 firmware, review its peripheral ownership and rebuild for the target M7 environment before measuring control timing.

## Qualify the vision path on the shipping image

Start with the exact sensor module, lens and raw mode. First confirm raw capture on the selected device. Then confirm the ISP output format, tuning data and frame rate on the Linux image. If an NPU model consumes the frames, compare its input layout with the ISP output and record any conversion or copy. With both cameras enabled, measure per-camera drops and the elapsed time from frame capture to result. Repeat with encoding or display active if the product uses those paths.

For a versioned starting point, NXP's *i.MX 8M Plus Camera and Display Guide* (UG10168, revision `LF6.18.37_2.1.0`, 24 September 2026) describes the V4L2-to-ISP software path. Match the documentation to the deployed BSP and record the sensor driver, ISP tuning revision and inference runtime. Published subsystem ceilings are design inputs for these tests. [NXP UG10168, V4L2 and ISP communication](https://docs.nxp.com/bundle/UG10168/page/topics/v4l2_third-party_user_application_and_isp_stack_co.html) · [NXP i.MX BSP releases and guide versions](https://www.nxp.com/design/design-center/software/embedded-software/i-mx-software/embedded-linux-for-i-mx-applications-processors:IMXLINUX)

See {doc}`/guides/linux/mipi-csi-2-basics` for lane-rate sizing and {doc}`/guides/edge-ai/benchmark-an-npu` for timing the complete workload.

## Capture evidence from sensor input to model result

| Boundary | Record during an acceptance run |
| --- | --- |
| Sensor and ISP | Sensor format and rate, selected tuning and raw and processed frame IDs. |
| ISP output to model input | Pixel format, memory layout, resizing, color conversion and any copy. |
| Inference runtime | Converted artifact, placement, accuracy and capture-to-result p95 under the intended load. |
| Concurrent UI | Repeat with production display and application activity. Compare loss, queue growth and power with the baseline. |

Use the {doc}`buffer handoff checklist </guides/linux/v4l2-dmabuf-zero-copy>` to locate conversion and copy evidence.

## What should an i.MX 8M Plus SoM expose for vision?

Before selecting a system on module, trace the sensor data lanes, clock, control bus and reset signal to the carrier. Repeat for the display and mark any shared pins. A module that exports the data lanes but keeps the sensor control bus on an inaccessible connector still needs a design change.

| Stage | Evidence for one candidate assembly |
| --- | --- |
| Module selection | Full processor code, module revision, exposed camera and display signals, fitted DRAM and supported image. |
| Carrier review | Connector map, sensor power sequence and the origin of the sensor reference clock. |
| Prototype | Both the intended camera mode and display mode active during inference. Record frame loss and latency together. |

**Can the carrier address both cameras independently?** Two identical sensors with the same fixed I²C address need separate buses or a means of isolating the devices, such as a bus multiplexer. Draw the control paths alongside the two CSI connections. With automatic exposure disabled, change exposure on sensor A only, then reverse the test. Verify the change on the expected stream using frame metadata or a fixed scene. Repeat after a cold start to catch a reset or channel selection problem.

If both streams change together, trace the {doc}`I²C adapter and mux channel </guides/linux/i2c-device-not-detected>` for each sensor. Once the controls are independent, check {doc}`simultaneous capture and memory bandwidth </guides/linux/dual-camera-bandwidth>`.

Use the {doc}`SoM and SBC cost comparison </compare/som-vs-sbc>` after excluding assemblies that cannot route the required signals.
