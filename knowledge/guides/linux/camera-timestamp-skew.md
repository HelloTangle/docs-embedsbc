---
content_updated: "2026-12-08"
---

# How to Measure Camera Timestamp Skew in Linux

~~~{eval-rst}
.. meta::
   :description: Compare camera exposure and V4L2 buffer timestamps across two streams, and detect pairing errors, clock offsets and drops.
~~~

To measure skew between two cameras, pair frames representing the same trigger or a common visible event, then compare timestamps for the same point in each frame. A start-of-exposure timestamp, an end-of-frame timestamp and the time when userspace dequeues a buffer describe different events. V4L2 buffer flags expose timestamp type and source when supported by the driver. [Linux V4L2 buffer timestamps](https://docs.kernel.org/userspace-api/media/v4l/buffer.html)

~~~{figure} https://cdn.embedsbc.com/docs/knowledge/guides/linux/camera-timestamp-skew/camera-timing-boundaries.webp
:alt: A frame has separate exposure, end-of-frame and userspace dequeue events. Compare corresponding events across both cameras.
:class: engineering-diagram
:target: https://cdn.embedsbc.com/docs/knowledge/guides/linux/camera-timestamp-skew/camera-timing-boundaries.webp

Frame timestamps are meaningful only when the time base and the point in the frame are known.
~~~

Before testing, decide whether the application needs aligned exposure or accepts nearest-timestamp pairing within a defined tolerance. For aligned exposure, identify the trigger source and the sensor event to observe. For pairing, define a common clock, the matching window and how to count unmatched frames. Use the {doc}`camera interface comparison </compare/mipi-csi-2-vs-usb-vs-gige-cameras>` to check available controls and timestamp sources.

See {doc}`hardware-trigger-vs-timestamp-matching` to set an exposure or pairing requirement before choosing the measurement points below.

## Decide what the measurement represents

| Signal | What it can show | What to verify |
| --- | --- | --- |
| Common trigger or visual marker | A way to pair frames across cameras | How missed triggers, ambiguous matches and rolling-shutter effects are handled |
| V4L2 timestamp | The driver's timestamp for a frame | The timestamp flags, time base and source on each capture node |
| Application dequeue time | When the application obtained the buffer | Queue depth and scheduling effects before dequeue |
| PTP or another clock reference | A common time base where the camera and host chain uses it | How each device's timestamps are related to that reference |

## Run a paired-frame test

1. Save sensor mode, exposure, trigger method, timestamp flags and driver versions. Check whether both captures use the same event, such as start of exposure, and whether their clocks can be compared.
2. Run a common trigger or a repeatable visible event. Pair frames by trigger identity or the observed event sequence. Separate unmatched frames instead of forcing pairs by nearest arrival.
3. For each valid pair, calculate B minus A. Report signed bias, absolute skew percentiles, maximum observed skew, pair count and unmatched count. Repeat with the normal application load and camera settings.

For illustration, two paired start-of-exposure stamps of 1,000.000 ms and 1,000.180 ms on a common time base give **+180 µs** for B minus A. If those buffers are dequeued 5 ms apart, that is a separate application observation. If the driver uses end-of-frame timestamps, label the result accordingly. For clock validation across endpoints, see {doc}`linux-ptp-hardware-timestamping`. For two streams sharing one physical link, see {doc}`csi2-virtual-channels`.

## Record paired and unmatched frames

Use the {download}`paired-frame CSV template <templates/camera-timestamp-pairs.csv>`. Keep the raw timestamp and its clock domain for each stream. If clock conversion is necessary, record the conversion and its uncertainty with the run. Only fill the skew field for matching events mapped to a common clock.

| Common event | Camera A time | Camera B time | Pair result |
| --- | --- | --- | --- |
| Trigger 101 | 1,000,000 µs | 1,000,180 µs | +180 µs signed skew |
| Trigger 102 | 1,033,333 µs | Missing | Unmatched. Retain the row for the loss count. |

These are illustrative values. Use signed skew to report bias and absolute skew for p95 and maximum. Publish the pairing window, percentile method, valid-pair count, and unmatched count for each stream. Evaluate synchronization across many events under normal load before drawing a conclusion from a small sample. See {doc}`v4l2-dmabuf-zero-copy` if changes to the buffer path also affect delivery time.

Record the matching policy and its reject count in the [embedded vision acceptance checklist](embedded-vision-acceptance-checklist.md).
