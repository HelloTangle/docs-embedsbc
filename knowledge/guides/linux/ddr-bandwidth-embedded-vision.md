---
content_updated: "2026-12-20"
---

# How to Calculate DDR Bandwidth for Embedded Vision

~~~{eval-rst}
.. meta::
   :description: Use the DDR bandwidth calculator to compare trained MT/s and bus width with camera writes, encoding, scanout and extra copies in an embedded vision pipeline.
~~~

For each image plane, multiply the bytes touched per row by the rows accessed and the number of passes per second. Add reads and writes across all streams. A tightly packed 1080p30 NV12 camera writes **93.31 MB/s**. One encoder read and one display read at the same rate bring the estimate to **279.94 MB/s**.

~~~{figure} https://cdn.embedsbc.com/docs/knowledge/guides/linux/ddr-bandwidth-embedded-vision/frame-traffic.webp
:alt: A shared 1080p30 frame needs three memory passes. A separate copy raises the total to five.
:class: engineering-diagram
:target: https://cdn.embedsbc.com/docs/knowledge/guides/linux/ddr-bandwidth-embedded-vision/frame-traffic.webp

Illustrative uncompressed traffic in decimal MB/s. Each consumer reads the entire surface once per frame.
~~~

(ddr-budget)=
## DDR bandwidth calculator

Enter the bytes touched in one full pass over one surface. The default models one 1080p30 NV12 capture write, one encoder read per frame and a 60 Hz preview. Use the {ref}`frame buffer calculator <frame-budget>` for linear layouts. Enter zero for inactive paths.

~~~{raw} html
<form class="engineering-budget" data-vision="ddr" hidden>
  <div class="db-head">
    <strong>DDR traffic and capacity</strong>
    <div><button type="button" data-preset>Dual 1080p60</button><button type="reset">Reset</button></div>
  </div>
  <fieldset>
    <legend>Workload</legend>
    <div class="db-grid">
      <label>Bytes per surface<input type="number" name="bytes" min="1" max="10000000000" step="1" required value="3110400"></label>
      <label>Identical streams<input type="number" name="streams" min="1" max="256" step="1" required value="1"></label>
      <label>Writes / stream (fps)<input type="number" name="capture" min="0" max="100000" step="any" required value="30"></label>
      <label>Reads / stream (fps)<input type="number" name="encode" min="0" max="100000" step="any" required value="30"></label>
      <label>Total scanouts / s<input type="number" name="display" min="0" max="100000" step="any" required value="60"></label>
      <label>Copies / stream / s<input type="number" name="copies" min="0" max="100000" step="any" required value="0"></label>
    </div>
  </fieldset>
  <fieldset>
    <legend>Memory controller</legend>
    <div class="db-grid">
      <label>Transfer rate (MT/s)<input type="number" name="mt" min="1" max="100000" step="any" required value="4266"></label>
      <label>Total data bits<select name="bus"><option value="8">8</option><option value="16">16</option><option value="24">24</option><option value="32" selected>32</option><option value="48">48</option><option value="64">64</option><option value="96">96</option><option value="128">128</option><option value="192">192</option><option value="256">256</option><option value="512">512</option><option value="1024">1024</option></select></label>
      <label>Usable peak (%)<input type="number" name="efficiency" min="0.001" max="100" step="any" required value="60"></label>
      <label>Other traffic (MB/s)<input type="number" name="other" min="0" max="100000000" step="any" required value="0"></label>
    </div>
  </fieldset>
  <div class="db-results" aria-live="polite" aria-atomic="true">
    <dl class="db-grid">
      <div><dt>Surface writes</dt><dd data-value="writes" data-unit="MB/s"></dd></div>
      <div><dt>Surface reads</dt><dd data-value="reads" data-unit="MB/s"></dd></div>
      <div><dt>Total demand</dt><dd data-value="demand" data-unit="MB/s"></dd></div>
      <div><dt>Theoretical peak</dt><dd data-value="peak" data-unit="MB/s"></dd></div>
      <div><dt>Assumed usable</dt><dd data-value="available" data-unit="MB/s"></dd></div>
      <div><dt>Headroom</dt><dd data-value="balance" data-unit="MB/s"></dd></div>
    </dl>
    <p class="db-status"></p>
  </div>
</form>
~~~

The **60% usable share** is an adjustable example. Replace it with a sustained fraction measured under a comparable access pattern. Enter the trained data rate in MT/s and the aggregate active data width once. If other traffic is already subtracted from the usable budget, leave the other-traffic field at zero to avoid charging it twice.

| Input | How the calculator counts it |
| --- | --- |
| Writes and reads per stream | Each rate applies to every identical stream. For two cameras at 30 fps, enter 30 for each capture path and set streams to two. |
| Total scanouts per second | A single display reading one surface at 60 Hz adds 60 reads across the entire system. Two full-size planes read at 60 Hz add 120. |
| Copies per stream per second | Each full copy adds one read and one write. Use zero for direct buffer sharing. |
| Other traffic | Add measured background traffic or accesses to differently sized surfaces in decimal MB/s. |

### What if the ISP writes RAW frames to memory first?

Select **Dual 1080p60**. The example charges 995.328 MB/s for two streams of 16-bit RAW frames written once and read once before NV12 output. Set other traffic to zero to model a direct ISP path without that intermediate pool. Only remove the term after checking the data path. The {doc}`dual-camera calculation <dual-camera-bandwidth>` shows why this change can reverse a sizing decision.

## Start with the memory layout

Linear 8-bit NV12 stores a full-resolution luma plane and interleaved chroma with half as many rows. For even dimensions and equal strides, one full surface occupies `stride × height × 1.5` bytes. When the driver supplies different plane strides, calculate each plane separately. [Linux V4L2 planar formats](https://docs.kernel.org/userspace-api/media/v4l/pixfmt-yuv-planar.html)

| NV12 surface | Bytes per full pass | One pass at 30 fps |
| --- | ---: | ---: |
| 1920 × 1080, 1920-byte stride | 3,110,400 | 93.31 MB/s |
| 1920 × 1080, 2048-byte stride | 3,317,760 | 99.53 MB/s |
| 3840 × 2160, 3840-byte stride | 12,441,600 | 373.25 MB/s |

The padded row assumes the device transfers every stride byte. A device that skips padding may transfer less. Record negotiated bytes per line, plane height and pixel format. Allocation size can also include unused tail space. Tiled or compressed surfaces require their own layout and counter measurements.

## Give each consumer its own rate

Consider a 30 fps camera, a 30 fps encoder and a 60 Hz display that scans out the same full-resolution surface twice per camera frame. With the tightly packed 1080p layout, the read and write estimate becomes **3,110,400 × (30 + 30 + 60) = 373.25 MB/s**. Add one full copy at 30 fps and the total reaches 559.87 MB/s. If a scaler first writes a smaller preview, charge its input read and output write, then calculate scanout at the smaller size.

A shared DMA buffer can remove a copy while both consumers still read the frame. Check the {doc}`DMA-BUF handoff <v4l2-dmabuf-zero-copy>` and calculate {doc}`buffer capacity <size-embedded-vision-buffers>` separately. Six resident frames consume capacity even while the stream is paused.

## Compare demand with the memory controller

Use the {doc}`LPDDR4X, LPDDR5 and LPDDR5X bandwidth table </compare/lpddr4x-vs-lpddr5-vs-lpddr5x>` to compare alternative bus widths and trained rates.

A 32-bit bus at 4266 MT/s has a theoretical peak of **4266 × 32 / 8 = 17,064 MB/s**. Use the aggregate active data width once. The transfer rate already includes both clock edges. Reads and writes share the bus. Refresh, arbitration and other workloads reduce available throughput.

1. Record the trained memory rate and the memory controller's read and write counter units. Convert bursts or beats to bytes using the controller documentation.
2. Measure an idle interval, then enable capture, encoding, preview and inference in sequence. Divide each counter delta by the elapsed time. Keep the aggregate for capacity planning and the differences for diagnosis.
3. Repeat with all streams synchronized. Check short windows around simultaneous frame arrivals alongside average throughput, dropped frames and p95 completion time.

If measured traffic exceeds the estimate, disable one consumer at a time and look for an intermediate conversion surface. If traffic is lower, investigate caching, compression and skipped frames. A lower byte count is useful only when the required outputs still arrive. See {doc}`concurrent workload validation <validate-concurrent-camera-capture-encoding-inference>`.
