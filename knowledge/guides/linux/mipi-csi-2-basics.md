---
content_updated: "2026-12-05"
---

# MIPI CSI-2 Basics for Embedded Linux Cameras

```{eval-rst}
.. meta::
   :description: Learn how MIPI CSI-2 cameras connect to embedded Linux, calculate D-PHY lane bandwidth, and diagnose sensor, receiver, and ISP issues.
```

MIPI CSI-2 carries image data from a camera sensor or bridge to a receiver. CSI-2 defines how the data is transported and identified. D-PHY and C-PHY define different physical links. A typical embedded Linux camera also has a separate control path, often I²C. A sensor that answers over I²C can still fail to stream if its pixel format, lane wiring, link frequency, or receiver configuration is wrong. [MIPI Alliance CSI-2 overview](https://www.mipi.org/specifications/csi-2) · [Linux transmitter and receiver driver documentation](https://docs.kernel.org/driver-api/media/tx-rx.html)

```{figure} https://cdn.embedsbc.com/docs/knowledge/guides/linux/mipi-csi-2-basics/camera-to-capture.webp
:alt: Four checks along an embedded camera path. Configure a sensor mode, verify the CSI-2 link, inspect receiver and ISP routing, and confirm frame capture in Linux.
:class: engineering-diagram
:target: https://cdn.embedsbc.com/docs/knowledge/guides/linux/mipi-csi-2-basics/camera-to-capture.webp

The path from a sensor mode to a captured frame. Depending on the SoC and the selected output, raw capture can bypass the ISP.
```

## What to verify at each stage

| Stage | What to verify | Evidence to collect |
| --- | --- | --- |
| Sensor | Resolution, frame rate, transmitted bit depth, lane mode and link frequency | Exact sensor mode, driver configuration and module pinout |
| PHY and CSI-2 receiver | PHY type, lane count and mapping, link frequency and supported data types | Receiver limits, the carrier wiring and any available receiver error counters |
| Virtual channels and routing | Stream IDs, receiver mappings and the number of capture paths supported by hardware and drivers | Active routes and stream formats on each relevant pad |
| Capture and ISP | Supported raw or processed output, ISP throughput, and memory bandwidth | Captured frames, negotiated formats and rates under the intended load |

A virtual channel identifies a stream sharing a physical link. For example, an aggregator can send two cameras over one CSI-2 connection using different virtual channels. The streams share the lane bandwidth. Check whether the receiver and its driver can route both to the outputs you need.

## Budget the lane rate for the actual sensor mode

For an uncompressed stream, use **width × height × frames per second × transmitted bits per pixel** as the active image payload. A 3840 × 2160 RAW10 stream at 60 fps carries about **4.98 Gb/s** of active image data. Split evenly, that is about **2.49 Gb/s per lane on two D-PHY data lanes**, or **1.24 Gb/s per lane on four**. This calculation excludes packet overhead and ignores how the sensor schedules transmission within the frame.

At a 2.5 Gb/s receiver limit per lane, the two-lane case leaves only **11.68 Mb/s per lane** above the active-payload estimate. Use the sensor's documented mode and actual link frequency to evaluate whether it fits. On D-PHY, a 1.25 GHz link frequency corresponds to a 2.5 Gb/s data rate per lane because data transfers on both clock edges. Check the ISP's pixel rate and memory write traffic separately. Output packing in memory can differ from the transmitted bit depth. [Linux link frequency guidance](https://docs.kernel.org/driver-api/media/tx-rx.html)

## Trace a missing frame on Linux

On systems that expose a Media Controller graph, identify the capture device and inspect how the sensor, receiver and optional ISP are connected. Replace the node numbers with those shown on the target.

```sh
v4l2-ctl --list-devices
media-ctl -d /dev/media0 -p
v4l2-ctl -d /dev/video0 --list-formats-ext
```

1. **Sensor missing from the graph.** Check I²C binding, power, reset, reference clock and the device tree endpoint.
2. **Sensor present, no frames.** Confirm the active links and pad formats. Match the configured mode, PHY type and lane map at both ends, then check the kernel log and any receiver counters.
3. **Raw capture works, processed output is missing.** Check the ISP route, supported format and required tuning data. After basic capture works, measure the target frame rate with the other cameras and workloads active.

For device-tree diagnostics, see {doc}`device-tree-basics`.

For a worked topology example, see {doc}`v4l2-media-graph`.

For multiple cameras on one physical link, see {doc}`csi2-virtual-channels`.

## Include overhead in the lane budget

Use the transmitter's emitted byte or packet count for the selected mode. For an illustrative 3840 × 2160 RAW10 stream at 60 fps, suppose the combined per-line overhead is 8 bytes and the combined per-frame metadata budget is 256 bytes. These are hypothetical budget inputs and should be replaced with counts for the actual mode.

| Budget item | Calculation | Rate |
| --- | --- | --- |
| Active image | 3840 × 2160 × 60 × 10 bits | 4,976.64 Mb/s |
| Illustrative line overhead | 8 × 2160 × 60 × 8 bits | 8.29 Mb/s |
| Illustrative frame metadata | 256 × 60 × 8 bits | 0.12 Mb/s |
| Average per lane over two lanes | Sum divided by two | 2,492.53 Mb/s |

That leaves about 7.47 Mb/s per lane at 2.5 Gb/s before any additional traffic or idle time. Check burst timing and the negotiated lane rate as well as this average. For multiple streams, verify source identity with {doc}`csi2-virtual-channels` and compare aligned events using {doc}`camera-timestamp-skew`.

Translate the configured link modes into an [embedded vision acceptance checklist](embedded-vision-acceptance-checklist.md) for raw capture, processing and concurrent operation.
