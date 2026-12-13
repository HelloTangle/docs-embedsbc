---
content_updated: "2026-12-13"
---

# How to Calculate DDR Bandwidth for Embedded Vision

~~~{eval-rst}
.. meta::
   :description: Calculate DDR traffic from NV12 stride, frame rate and memory passes. Compare camera capture, preview and encoding against measured memory bandwidth.
~~~

For each image plane, multiply the bytes touched per row by the rows accessed and the number of passes per second. Add reads and writes across all streams. A tightly packed 1080p30 NV12 camera writes **93.31 MB/s**. One encoder read and one display read at the same rate bring the estimate to **279.94 MB/s**.

~~~{figure} https://cdn.embedsbc.com/docs/knowledge/guides/linux/ddr-bandwidth-embedded-vision/frame-traffic.webp
:alt: A shared 1080p30 frame needs three memory passes. A separate copy raises the total to five.
:class: engineering-diagram
:target: https://cdn.embedsbc.com/docs/knowledge/guides/linux/ddr-bandwidth-embedded-vision/frame-traffic.webp

Illustrative uncompressed traffic in decimal MB/s. Each consumer reads the entire surface once per frame.
~~~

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
