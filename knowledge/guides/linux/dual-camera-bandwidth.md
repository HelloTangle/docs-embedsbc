---
content_updated: "2026-12-28"
---

# Dual 1080p60 Cameras: CSI-2, Buffer and DDR Budgets

~~~{eval-rst}
.. meta::
   :description: Size a two-camera RAW10 link, NV12 buffer pools and DDR traffic. Compare direct ISP processing with a RAW round trip and verify each estimate on Linux.
~~~

Two 1920 × 1080 RAW10 cameras at 60 fps each send **2,488.32 Mb/s** of active pixels. A shared pair of 1,250 Mb/s lanes looks just large enough. In the example below, the available transmit window rules it out. Moving to a wider link resolves that constraint, but an intermediate RAW buffer can still push memory traffic over budget.

~~~{raw} html
<figure class="selection-map">
  <div><span>Two RAW10 sensors</span><strong>Shared CSI-2 link</strong><span>Check the transmit window</span></div>
  <div><span>Receiver and ISP</span><strong>Optional RAW pool</strong><span>Count the write and read separately</span></div>
  <div><span>Two NV12 pools</span><strong>Two encoders</strong><span>One stream also feeds the display</span></div>
  <figcaption>Worked topology with one preview. The RAW pool exists only when the receiver writes to memory before ISP processing.</figcaption>
</figure>
~~~

## Reproduce the example

Select **Dual 1080p60** in each linked calculator. Each button loads the same system assumptions for its stage. Changes stay on the current page. All values are illustrative design inputs and exclude measured hardware performance.

| Question | Tool | Result to check |
| --- | --- | --- |
| Can both sensors share a two-lane output? | {ref}`Camera bandwidth <camera-budget>` | 1,314.14 Mb/s required per lane during transmission |
| What do six NV12 buffers per camera occupy? | {ref}`Frame buffer size <frame-budget>` | 35.60 MiB total |
| Does the RAW round trip fit a 1,920 MB/s budget? | {ref}`DDR bandwidth <ddr-budget>` | 1,928.45 MB/s total demand |

## 1. Check the shared receiver before allocating RAM

Assume one aggregator multiplexes the two cameras onto one conventional clock-lane D-PHY link. Each RAW10 row contains 1920 × 10 ÷ 8 = 2,400 payload bytes. Allow eight additional transmitted bytes per line and 256 extra bytes per frame per camera. Use measured packet counts for a real design.

- One frame on the link occupies (2,400 + 8) × 1,080 + 256 = **2,600,896 bytes**.
- Both streams together require 2,600,896 × 60 × 2 × 8 = **2,496.86 Mb/s** on average.
- With two lanes and 95% of the frame interval available, each lane needs 2,496.86 ÷ 2 ÷ 0.95 ≈ **1,314.14 Mb/s**.

Four lanes reduce the estimate to 657.07 Mb/s per lane if both ends support that configuration. Alternatively, two independent two-lane receivers each carry one stream. In either case check the actual transmitter timing, burst overlap and {doc}`virtual channel routes <csi2-virtual-channels>`. The rest of the example assumes capture has passed this check.

If both streams feed one ISP, it must process 2 × 1920 × 1080 × 60 = **248.832 Mpixel/s** of active input. Adding CSI-2 lanes changes the link rate per lane while leaving this demand unchanged. Check {doc}`ISP throughput and context limits <calculate-multi-camera-isp-throughput>` before sizing the buffers.

## 2. Compare the two memory layouts

Assume the ISP produces linear NV12 with a 1920-byte stride. Each image occupies 3,110,400 bytes. A direct path keeps six NV12 buffers per camera. A staged path additionally keeps four RAW buffers per camera with each sample expanded to a 16-bit word.

| Allocation | One frame | Count across both cameras | Capacity |
| --- | ---: | ---: | ---: |
| NV12 output | 3,110,400 B | 12 | 35.60 MiB |
| Optional RAW in 16-bit words | 4,147,200 B | 8 | 31.64 MiB |
| Combined staged pools | | 20 | 67.24 MiB |

To reproduce the second row, keep two pools, choose **RAW in 16 bits**, set four buffers per pool and leave stride on Auto. Add the two results because both pools are live at once. Count an imported display buffer once for capacity even if the encoder also holds it. Include codec reference surfaces and driver reservations separately.

## 3. Count traffic for one preview and two recordings

Each camera produces 60 NV12 frames per second. Each encoder reads every frame. The display reads only the first stream at 60 Hz. Assume full linear passes without compression, cache reuse or extra copies.

| Memory operation | Passes per second | Traffic in MB/s |
| --- | ---: | ---: |
| ISP writes NV12 | 120 | 373.248 |
| Two encoders read NV12 | 120 | 373.248 |
| One display reads NV12 | 60 | 186.624 |
| **Direct path total** | | **933.120** |
| Receiver writes expanded RAW | 120 | 497.664 |
| ISP reads expanded RAW | 120 | 497.664 |
| **Staged path total** | | **1,928.448** |

A 16-bit bus running at 1600 MT/s has a theoretical peak of 3,200 MB/s. Suppose the design permits 60% of peak for this workload. The staged path exceeds the assumed 1,920 MB/s budget by **8.448 MB/s**. That small deficit is a reason to measure before committing. It cannot predict a dropped-frame count.

Try changing the DDR calculator's other traffic to **0** for direct processing, then change total scanouts to **120** for two full-resolution previews. The second preview adds 186.624 MB/s. If both feeds are scaled into a smaller composite surface, calculate the scaler and composite passes separately.

## 4. Verify the design on Linux

1. Capture each camera alone and then both together. Save the configured lane rate, per-stream sequence gaps and receiver error counters. Confirm the full 60 fps from each source.
2. Record negotiated bytes per line, plane lengths and buffer identities. Look for an intermediate RAW capture allocation and verify whether the ISP actually reads it.
3. Enable both encoders and then the display. Compare memory controller read and write deltas over equal intervals. Check frame delivery alongside every counter change.
4. Trigger both sensors together if the application requires it. Short overlapping bursts can break a frame deadline despite a passing average. Use the {doc}`concurrent capture test <validate-concurrent-camera-capture-encoding-inference>` to record the first failing stage.

## References

- [Linux camera link frequency and transmitter configuration](https://docs.kernel.org/driver-api/media/tx-rx.html)
- [Packed RAW10](https://docs.kernel.org/userspace-api/media/v4l/pixfmt-srggb10p.html) and [expanded 10-bit Bayer samples](https://docs.kernel.org/userspace-api/media/v4l/pixfmt-srggb10.html)
- [Linux V4L2 NV12 plane layout](https://docs.kernel.org/userspace-api/media/v4l/pixfmt-yuv-planar.html)
