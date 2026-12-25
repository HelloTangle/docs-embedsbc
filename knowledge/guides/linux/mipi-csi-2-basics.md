---
content_updated: "2026-12-25"
---

# MIPI CSI-2 Basics & D-PHY Lane Bandwidth Calculator for Linux

```{eval-rst}
.. meta::
   :description: MIPI CSI-2 guide & interactive D-PHY lane bandwidth calculator for embedded Linux: budget 4K60/dual-camera RAW links and debug frames with media-ctl.
```

**Short answer:** **MIPI CSI-2** defines the packetized image-data protocol from a camera sensor or bridge to an SoC receiver over **D-PHY** or **C-PHY** lanes, while a separate control bus (usually **I²C**) configures the sensor. Because data and control are separate, a sensor that probes cleanly over I²C can still output zero frames if the lane count, link frequency, pixel format, or Media Controller routing disagrees.

[Interactive Bandwidth Calculator](#camera-budget) · [Stage-by-Stage Checks](#what-to-verify-at-each-stage) · [4K60 Lane Math](#budget-the-lane-rate-for-the-actual-sensor-mode) · [Linux `media-ctl` Debug](#trace-a-missing-frame-on-linux) · {doc}`CSI-2 vs. USB vs. GigE </compare/mipi-csi-2-vs-usb-vs-gige-cameras>`

[MIPI Alliance CSI-2 overview](https://www.mipi.org/specifications/csi-2) · [Linux transmitter and receiver driver documentation](https://docs.kernel.org/driver-api/media/tx-rx.html)

```{figure} https://cdn.embedsbc.com/docs/knowledge/guides/linux/mipi-csi-2-basics/camera-to-capture.webp
:alt: Four checks along an embedded camera path. Configure a sensor mode, verify the CSI-2 link, inspect receiver and ISP routing, and confirm frame capture in Linux.
:class: engineering-diagram
:target: https://cdn.embedsbc.com/docs/knowledge/guides/linux/mipi-csi-2-basics/camera-to-capture.webp

The path from a sensor mode to a captured frame. Depending on the SoC and the selected output, raw capture can bypass the ISP.
```

Still deciding how to connect an external camera? Compare {doc}`CSI-2, USB and GigE </compare/mipi-csi-2-vs-usb-vs-gige-cameras>` for cable routing, synchronization and host load. The calculator below assumes a D-PHY link.

(camera-budget)=
## Camera bandwidth calculator

Enter the transmitted RAW dimensions and the number of identical streams sharing **one** conventional clock-lane D-PHY link. Use the lower of the transmitter and receiver lane limits. The default 4K60 example assumes eight extra bytes per active line and another 256 bytes per frame **per stream**. Replace these examples with packet counts for your mode.

~~~{raw} html
<form class="engineering-budget" data-vision="camera" hidden>
  <div class="db-head">
    <strong>CSI-2 over D-PHY</strong>
    <div><button type="button" data-preset>Dual 1080p60</button><button type="reset">Reset</button></div>
  </div>
  <fieldset>
    <legend>Sensor output</legend>
    <div class="db-grid">
      <label>Width (pixels)<input type="number" name="width" min="1" max="65536" step="1" required value="3840"></label>
      <label>Height (lines)<input type="number" name="height" min="1" max="65536" step="1" required value="2160"></label>
      <label>Frame rate (fps)<input type="number" name="fps" min="0.001" max="100000" step="any" required value="60"></label>
      <label>RAW bits per pixel<select name="bits"><option value="8">8</option><option value="10" selected>10</option><option value="12">12</option><option value="14">14</option><option value="16">16</option></select></label>
      <label>Identical streams<input type="number" name="streams" min="1" max="256" step="1" required value="1"></label>
      <label>Shared data lanes<select name="lanes"><option value="1">1</option><option value="2" selected>2</option><option value="3">3</option><option value="4">4</option></select></label>
    </div>
  </fieldset>
  <fieldset>
    <legend>Link and packet assumptions</legend>
    <div class="db-grid">
      <label>Lane limit (Mb/s)<input type="number" name="limit" min="0.001" max="100000" step="any" required value="2500"></label>
      <label>Transmit window (%)<input type="number" name="duty" min="0.001" max="100" step="any" required value="95"></label>
      <label>Extra bytes / line<input type="number" name="lineExtra" min="0" max="1000000" step="1" required value="8"></label>
      <label>Extra bytes / frame<input type="number" name="frameExtra" min="0" max="1000000000" step="1" required value="256"></label>
    </div>
  </fieldset>
  <div class="db-results" aria-live="polite" aria-atomic="true">
    <dl class="db-grid">
      <div><dt>All active pixels</dt><dd data-value="payload" data-unit="Mb/s"></dd></div>
      <div><dt>All extra data</dt><dd data-value="overhead" data-unit="Mb/s"></dd></div>
      <div><dt>Average per lane</dt><dd data-value="average" data-unit="Mb/s"></dd></div>
      <div><dt>Required per lane</dt><dd data-value="required" data-unit="Mb/s"></dd></div>
      <div><dt>Min. link frequency</dt><dd data-value="frequency" data-unit="MHz"></dd></div>
      <div><dt>Margin per lane</dt><dd data-value="margin" data-unit="Mb/s"></dd></div>
    </dl>
    <p class="db-status"></p>
  </div>
</form>
~~~

The calculator divides the aggregate frame-average rate by the data lane count and the fraction of time available for transmission. The minimum clock frequency in MHz is half the required lane bit rate in Mb/s for this D-PHY mode. Choose an actual supported frequency and check both endpoints. This model excludes C-PHY, compression and embedded-clock modes.

### What changes when two sensors share a receiver?

Choose **Dual 1080p60**. The two RAW10 streams use an average of 1,248.43 Mb/s per lane with the example overhead. That appears to fit a 1,250 Mb/s link. If packets must fit into 95% of the interval, each lane needs 1,314.14 Mb/s. Change to four lanes to see the requirement fall to 657.07 Mb/s per lane.

For separate physical receivers, run the calculation once per link. For streams with different modes sharing a link, add their individual payload and extra-data rates before dividing by the shared lane count. Check line bursts and aggregation buffers with the {doc}`dual-camera example <dual-camera-bandwidth>`. A positive frame-average margin cannot establish that two simultaneous line bursts fit.

## What to verify at each stage

| Stage | What to verify | Evidence to collect |
| --- | --- | --- |
| Sensor | Resolution, frame rate, transmitted bit depth, lane mode and link frequency | Exact sensor mode, driver configuration and module pinout |
| PHY and CSI-2 receiver | PHY type, lane count and mapping, link frequency and supported data types | Receiver limits, the carrier wiring and any available receiver error counters |
| Virtual channels and routing | Stream IDs, receiver mappings and the number of capture paths supported by hardware and drivers | Active routes and stream formats on each relevant pad |
| Capture and ISP | Supported raw or processed output, ISP throughput, and memory bandwidth | Captured frames, negotiated formats and rates under the intended load |

A virtual channel identifies a stream sharing a physical link. For example, an aggregator can send two cameras over one CSI-2 connection using different virtual channels. The streams share the lane bandwidth. Check whether the receiver and its driver can route both to the outputs you need.

## Budget the lane rate for the actual sensor mode

For a 3840 × 2160 RAW10 camera at 60 fps, start with **width × height × frames per second × transmitted bits per pixel**. The active image alone requires 2,488.32 Mb/s per lane on two D-PHY data lanes. A receiver rated at 2,500 Mb/s per lane has only 11.68 Mb/s per lane left for everything else.

### Include overhead in the lane budget

Use the transmitter's emitted byte or packet count for the selected mode. For this mode, suppose the combined per-line overhead is 8 bytes and the combined per-frame metadata budget is 256 bytes. These are hypothetical budget inputs and should be replaced with counts for the actual mode.

| Budget item | Calculation | Rate |
| --- | --- | --- |
| Active image | 3840 × 2160 × 60 × 10 bits | 4,976.64 Mb/s |
| Illustrative line overhead | 8 × 2160 × 60 × 8 bits | 8.29 Mb/s |
| Illustrative frame metadata | 256 × 60 × 8 bits | 0.12 Mb/s |
| Average per lane over two lanes | Sum divided by two | 2,492.53 Mb/s |
| Average per lane over four lanes | Sum divided by four | 1,246.26 Mb/s |

**Two lanes leave about 7.47 Mb/s per lane** after the assumed overhead. That is an average over the frame. If the transmitter has only 95% of the frame interval available for these packets, it needs at least 2,492.53 / 0.95 ≈ **2,624 Mb/s per lane** during transmission. That exceeds this receiver's limit. A four-lane alternative requires a supported sensor mode and four wired lanes.

Check the actual transmitter timing and receiver limit. For conventional clock-lane D-PHY, a 1.25 GHz link frequency corresponds to 2.5 Gb/s per data lane. The ISP pixel rate and memory write bandwidth need separate checks because RAW10 can be unpacked in memory. [Linux link frequency guidance](https://docs.kernel.org/driver-api/media/tx-rx.html)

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
4. **Frames drop only at the target rate.** Compare a supported lower-rate mode with the target mode. Record frame sequence gaps and receiver error counters over equal intervals. If raw capture stays clean, repeat with ISP output and recording enabled one at a time to isolate downstream pressure.

Use {doc}`device-tree-basics` for a missing sensor and {doc}`v4l2-media-graph` for routing. For multiple streams, verify source identity with {doc}`csi2-virtual-channels` and compare aligned events using {doc}`camera-timestamp-skew`. Record the combined test in the {doc}`embedded-vision-acceptance-checklist`.
