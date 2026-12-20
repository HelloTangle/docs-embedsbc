---
content_updated: "2026-12-20"
---

# Sizing Buffers and Backpressure in Embedded Vision Pipelines

~~~{eval-rst}
.. meta::
   :description: Calculate frame buffer size for NV12, P010, RAW10 and RGB with stride padding. Estimate pool memory and time to exhaustion when a camera consumer stalls.
~~~

A queue absorbs short bursts by holding work until the consumer catches up. If arrivals remain faster than completions, every finite queue eventually fills. Size it for the intended burst, then decide what the pipeline does when it reaches the limit.

~~~{figure} https://cdn.embedsbc.com/docs/knowledge/guides/linux/size-embedded-vision-buffers/vision-queue-budget.webp
:alt: Compare incoming frames and completed work to determine queue growth, then apply an explicit overflow policy.
:class: engineering-diagram
~~~

| Choice | Use it where | Acceptance evidence |
| --- | --- | --- |
| Block the producer | The source can slow down without violating a requirement | No unexpected upstream loss and a bounded recovery time |
| Drop the newest frame | The accepted work must retain its order and older frames remain useful | Logged drop count and acceptable age of completed results |
| Drop or replace the oldest queued frame | Freshness matters more than processing every frame | Bounded age at output and a visible skip reason |
| Reduce the sampling rate | The workload allows a lower rate before expensive processing | A stated selection policy, required accuracy and valid sustained output |

(frame-budget)=
## Frame buffer size calculator

Select the **in-memory** format. Leave stride blank for tightly packed rows or enter the driver-reported bytes per line. For NV12 and P010 the estimate assumes even dimensions and equal byte strides for both planes. Count distinct backing buffers still held by any consumer, including reserved buffers that capture cannot reuse.

~~~{raw} html
<form class="engineering-budget" data-vision="buffers" hidden>
  <div class="db-head">
    <strong>Linear frame storage</strong>
    <div><button type="button" data-preset>Dual 1080p60</button><button type="reset">Reset</button></div>
  </div>
  <fieldset>
    <legend>Surface layout</legend>
    <div class="db-grid">
      <label>Width (pixels)<input type="number" name="width" min="1" max="65536" step="1" required value="1920"></label>
      <label>Height (lines)<input type="number" name="height" min="1" max="65536" step="1" required value="1080"></label>
      <label>Stride (bytes)<input type="number" name="stride" min="1" max="1000000" step="1" placeholder="Auto"></label>
      <label>Stored pixel format<select name="format"><option value="nv12" selected>NV12</option><option value="p010">P010</option><option value="raw10">RAW10 packed</option><option value="raw16">RAW in 16 bits</option><option value="rgb">RGB888</option><option value="xrgb">XRGB8888</option></select></label>
    </div>
  </fieldset>
  <fieldset>
    <legend>Pool occupancy</legend>
    <div class="db-grid">
      <label>Buffers per pool<input type="number" name="count" min="1" max="1024" step="1" required value="6"></label>
      <label>Identical pools<input type="number" name="pools" min="1" max="256" step="1" required value="1"></label>
      <label>Held per pool<input type="number" name="held" min="0" max="1024" step="1" required value="2"></label>
      <label>FPS per pool<input type="number" name="fps" min="0.001" max="100000" step="any" required value="30"></label>
    </div>
  </fieldset>
  <div class="db-results" aria-live="polite" aria-atomic="true">
    <dl class="db-grid">
      <div><dt>Row stride</dt><dd data-value="pitch" data-unit="B"></dd></div>
      <div><dt>Bytes per frame</dt><dd data-value="bytes" data-unit="B"></dd></div>
      <div><dt>One frame</dt><dd data-value="frame" data-unit="MiB"></dd></div>
      <div><dt>All pools</dt><dd data-value="total" data-unit="MiB"></dd></div>
      <div><dt>Row padding in pools</dt><dd data-value="padding" data-unit="MiB"></dd></div>
      <div><dt>Free slot coverage</dt><dd data-value="duration" data-unit="ms"></dd></div>
    </dl>
    <p class="db-status"></p>
  </div>
</form>
~~~

The calculator multiplies the stride by the number of stored rows, then by the number of buffers and pools. It excludes extra plane gaps, vertical alignment and allocation tails. For multi-planar layouts with unequal strides, sum the allocated lengths of the unique planes instead. Check the [V4L2 format fields](https://docs.kernel.org/userspace-api/media/v4l/pixfmt-v4l2.html) against the actual buffer allocations.

### Why does a RAW10 buffer take more than ten bits per pixel?

A CSI-2 sensor can transmit RAW10 while the capture node returns a 16-bit word for each sample. Compare these tightly packed 1920 × 1080 layouts before allocating a six-buffer pool.

| Memory format | Bytes per row | Bytes per frame | Six buffers |
| --- | ---: | ---: | ---: |
| [Packed RAW10](https://docs.kernel.org/userspace-api/media/v4l/pixfmt-srggb10p.html) | 2,400 | 2,592,000 | 14.83 MiB |
| [RAW10 in 16-bit words](https://docs.kernel.org/userspace-api/media/v4l/pixfmt-srggb10.html) | 3,840 | 4,147,200 | 23.73 MiB |
| NV12 after processing | 1,920 | 3,110,400 | 17.80 MiB |

Enter 2048 for NV12 stride at the default resolution. The six buffers now take 18.98 MiB. An extra **1.19 MiB** goes to row padding alone. Carry the bytes per frame into the {ref}`DDR calculator <ddr-budget>` only if a full pass actually transfers that padding.

With **Dual 1080p60**, four of six slots per pool are free. They cover four frame periods, about 66.67 ms, if no buffers return. The next arrival can be imminent, so this interval is a capacity estimate. Record the first missed capture and the oldest frame age on the target. See the {doc}`two-pool worked example <dual-camera-bandwidth>`.

## Budget occupancy and memory together

Six tightly packed 1080p NV12 buffers occupy about 17.8 MiB. Increasing the pool to twelve doubles that allocation. At a fixed frame rate with the same readers and writers, the steady transfer rate can stay constant. Include the pool in the {doc}`RAM estimate </guides/edge-ai/estimate-ram-edge-ai>` and count full-frame passes in the {doc}`DDR calculation <ddr-bandwidth-embedded-vision>`.

In an illustrative constant-rate case, 30 frames/s arrive and the consumer completes 25 frames/s. The queue grows by 5 frames/s, so 20 free slots absorb about **4 seconds** before filling. A backlog of 20 frames ahead of an item at that fixed service rate implies roughly **0.8 s of waiting** before its own processing, assuming a FIFO without drops or priority changes.

Use actual per-plane allocation sizes, including stride and padding, when estimating allocated memory. Track buffers held by the driver, queued in userspace and retained by devices. Shared references can keep storage pinned. Count shared backing allocations once, and count real copies separately. [Linux DMA buffer sharing](https://docs.kernel.org/driver-api/dma-buf.html)

Measure supported queue depth, oldest item age, drops, valid throughput and end-to-end delay under burst and sustained load. See {doc}`diagnose-camera-dropped-frames` for sequence tracking and {doc}`/guides/edge-ai/benchmark-an-npu` for inference timing.
