---
content_updated: "2026-12-08"
---

# MIPI CSI-2 vs. USB vs. GigE for Embedded Cameras

~~~{eval-rst}
.. meta::
   :description: Compare embedded camera interfaces by cabling, stream payload, exposure timing, host workload and Linux integration, with three example topologies.
~~~

Start with the sensor output, the installed cable route and the timing requirement. Direct MIPI CSI-2 is a candidate for a raw sensor close to a host with a supported capture path. USB is a candidate for a removable camera when the deployed host recognizes its streaming protocol and has enough bus capacity. GigE is a candidate for cameras connected through Ethernet infrastructure when the camera protocol, network and host can sustain the workload.

~~~{figure} https://cdn.embedsbc.com/docs/knowledge/compare/mipi-csi-2-vs-usb-vs-gige-cameras/camera-interface-topologies.webp
:alt: Three topologies show a raw sensor through CSI-2 to a capture path, a USB camera through a host controller to a capture application, and Ethernet cameras through a switch to a host NIC.
:class: engineering-diagram

Trace each stream to its first shared resource. For multiple cameras, qualify that resource with all required streams enabled.
~~~

## Compare the interfaces

| Design decision | Direct MIPI CSI-2 | USB camera | GigE camera |
| --- | --- | --- | --- |
| Cabling and power | Qualify the PHY, board routing, connectors and cable assembly at the intended lane rate. | Verify installed cable, negotiated speed, hub topology and port power. | Verify the cable and switch path, NIC link rate and power at each camera if using PoE. |
| Bandwidth | Budget the active payload and transport overhead on the routed lanes or trios. Check each virtual channel and the aggregate. | Budget the shared host controller or hub uplink. Use the actual stream format and transaction mode. | Budget each camera link and the shared switch uplink or NIC, including headers and concurrent bursts. |
| Exposure and timestamps | Confirm sensor trigger support, how the trigger is distributed and what the receiver timestamps. | Confirm camera trigger controls or hardware input and timestamp semantics for the chosen protocol. | Confirm camera trigger features and any required PTP support. Measure exposure skew even when clocks are synchronized. |
| Host work and Linux integration | Confirm sensor driver, media graph and ISP path. Budget raw processing and memory traffic where required. | UVC commonly uses the Linux V4L2 path. USB3 Vision needs a compatible acquisition stack. Budget host decode or conversion when used. | Verify client and camera protocol compatibility. Budget receive processing, frame assembly and any copies or decoding. |

GigE is a link type. Confirm whether the camera speaks GigE Vision or another protocol. For USB, check whether the camera exposes UVC or USB3 Vision before selecting the capture stack. [MIPI CSI-2 specification overview](https://www.mipi.org/specifications/csi-2) · [Linux UVC documentation](https://docs.kernel.org/usb/gadget_uvc.html) · [A3 USB3 Vision](https://www.automate.org/vision/vision-standards/usb3-vision) · [A3 GigE Vision](https://www.automate.org/vision/vision-standards-gige-vision)

## Apply three elimination tests

1. **Short link inside an enclosure.** A raw Bayer sensor sits near the host. Require a supported sensor mode and a complete route from the CSI receiver to the ISP or another image-processing path. Eliminate a direct CSI-2 design if the carrier lacks the routed interface or the installed assembly cannot pass the required link test. Follow the {doc}`CSI-2 lane-budget guide </guides/linux/mipi-csi-2-basics>`.
2. **Removable camera outside the enclosure.** Test the installed cable, connectors and power, including reconnect under load. A USB setup fails this gate if it cannot hold the required speed, furnish sufficient power or expose the needed controls on the shipping image. An Ethernet design must clear its own cable, power and receiver checks.
3. **Two cameras that share an uplink.** Two uncompressed 1920 × 1080 Mono8 streams at 30 fps need **995.3 Mb/s** of active pixel payload. That leaves only **4.7 Mb/s** on a nominal 1 Gb/s uplink. With conventional UDP-based streaming, packet headers and Ethernet framing exceed that margin, even with typical jumbo frames. Eliminate that shared uplink for the stated workload, or change the topology, link rate or stream format. Calculate each stream as width × height × frames per second × transmitted bits per pixel.

## Qualify the selected path on the shipping image

Start with one camera, then enable all cameras and production outputs. Log negotiated formats and link rates, per-stream loss, capture-to-result latency, peak host load and sustained recording. If exposure alignment is required, use a shared observable event and log the timestamp source, tolerance and unmatched frames. Restore one camera after a controlled interruption and record both the first correct frame and the first valid synchronized set.

Use the {doc}`camera SoC selection guide <camera-soc-vs-general-purpose-soc>` to check capture, image processing and output capabilities, the {doc}`camera timestamp measurement guide </guides/linux/camera-timestamp-skew>` for timing evidence, and the {doc}`vision acceptance checklist </guides/linux/embedded-vision-acceptance-checklist>` to record pass criteria.
