---
content_updated: "2026-12-28"
---

# How to Diagnose Dropped Frames in an Embedded Linux Camera Pipeline

~~~{eval-rst}
.. meta::
   :description: Trace frame loss through capture, processing, inference and output using matched frame IDs and queue evidence.
~~~

A frame can disappear at the receiver, in a userspace queue or after an otherwise successful inference. Define which results should be produced and follow their identifiers across the pipeline. Start with one stream and then repeat with the planned concurrent load.

~~~{figure} https://cdn.embedsbc.com/docs/knowledge/guides/linux/diagnose-camera-dropped-frames/camera-loss-boundaries.webp
:alt: Follow a frame identifier from capture through processing and output and find the first boundary that loses it.
:class: engineering-diagram
~~~

| Boundary | Evidence | What to check when counts diverge |
| --- | --- | --- |
| Sensor and receiver | Expected cadence, receiver errors and driver diagnostics where exposed | Sensor mode, lane mapping and link conditions |
| Capture to userspace | V4L2 buffer sequence, flags and dequeue time | Receiver and driver reports, buffer availability and application service rate |
| Processing or inference | Source frame ID, submitted and completed counts, queue depth and explicit skip reason | Sampling policy, backlog, slow processing and hidden copies |
| Encoder or output | Input frame ID or timestamp mapping, completed output and delivery records | Reordering, intentional rate conversion and downstream drops |

A V4L2 sequence gap can help locate loss, but its coverage depends on the driver and capture path. Retain the sequence with the stream and run identity. After restarting a stream or encountering counter wrap, start a new comparison segment or handle the transition explicitly. For reordering or frame sampling, compare IDs after the intended output mapping. [Linux V4L2 buffer semantics](https://docs.kernel.org/userspace-api/media/v4l/buffer.html)

If adding a second camera changes the first stream's delivery rate, keep the first camera's format fixed. For USB cameras, {doc}`check the shared hub uplink <check-usb-3-speed-linux>`. For RAW sensors, compare the {doc}`load on each ISP <calculate-multi-camera-isp-throughput>`. Repeat with the second stream on an independent path if one is available.

## Locate the first unexpected difference

Record the same cohort at each boundary or account for work still in flight at cutoff. In an illustrative run, the expected 300 frames reach capture, policy selects 150 for inference, and 146 results arrive by the cutoff. The 150 unselected frames are expected. Inspect the remaining four in the queue, completion and error records before calling them dropped.

Use {doc}`v4l2-media-graph` to find the active route, {doc}`v4l2-dmabuf-zero-copy` to check buffer transfers, and {doc}`size-embedded-vision-buffers` to test overload policy.
