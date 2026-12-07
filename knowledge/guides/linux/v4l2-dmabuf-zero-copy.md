---
content_updated: "2026-12-05"
---

# V4L2 DMA-BUF and Zero-Copy Camera Pipelines

~~~{eval-rst}
.. meta::
   :description: Share camera buffers across Linux devices and verify format, synchronization, buffer ownership and hidden copies.
~~~

DMA-BUF lets Linux devices share a buffer through a file descriptor. In a camera pipeline, the capture driver may export a buffer that an encoder, display stack or accelerator can import. A successful import establishes buffer interoperability. Whether the complete path avoids pixel copies also depends on formats, layout, synchronization and what each downstream component does with the buffer. [V4L2 DMA-BUF importing](https://docs.kernel.org/userspace-api/media/v4l/dmabuf.html) · [Linux DMA-BUF sharing and synchronization](https://docs.kernel.org/driver-api/dma-buf.html)

~~~{figure} https://cdn.embedsbc.com/docs/knowledge/guides/linux/v4l2-dmabuf-zero-copy/camera-buffer-handoff.webp
:alt: A V4L2 camera exporter passes a DMA-BUF descriptor to an importer. The application waits for the consumer before reusing the capture buffer.
:class: engineering-diagram
:target: https://cdn.embedsbc.com/docs/knowledge/guides/linux/v4l2-dmabuf-zero-copy/camera-buffer-handoff.webp

One possible exporter-to-importer path. The file descriptor identifies a buffer. Formats, synchronization and reuse still need to agree.
~~~

## Check the contract at each handoff

| Check | What to verify | Failure evidence |
| --- | --- | --- |
| Allocator and importer | Which component allocates the buffer and which accepts its file descriptor | Import fails, or the runtime switches memory modes |
| Format and layout | FourCC, dimensions, planes, offsets, strides, and format modifiers where relevant | Corrupt output, incompatible import, or an intermediate conversion |
| Completion and ownership | When the producer finishes writing, when the consumer finishes reading, and when reuse is permitted | Tearing, stale data, intermittent corruption or stalls |
| Full pipeline | Verify every handoff through capture, processing and output | Unexpected CPU work, conversion nodes or a downstream staging buffer |

V4L2 exposes buffer export using `VIDIOC_EXPBUF` for suitable MMAP buffers. A V4L2 importer uses `V4L2_MEMORY_DMABUF` when the selected queue supports it. A descriptor can be passed independently for each plane where the pipeline uses the multi-planar API. Follow the producer and consumer APIs for synchronization. When a DMA-BUF is mapped for CPU access, the kernel's DMA-BUF API describes a separate CPU access synchronization protocol. [V4L2 buffer export](https://docs.kernel.org/userspace-api/media/v4l/vidioc-expbuf.html) · [DMA-BUF CPU access rules](https://docs.kernel.org/driver-api/dma-buf.html)

## Verify that the copy is gone

Compare two runs on the same board. Keep frame size, output format, queue depth and consumer behavior fixed. Start with a known copied path, then use shared buffers at the handoff under review. Inspect negotiated formats and available runtime traces for staging or conversion. Track frame count, drops, CPU time and capture-to-result latency. Low CPU use alone cannot tell you whether hardware or the driver copied the frame.

A tightly packed 1920 × 1080 NV12 frame has about 3.11 MB of active image data. At 60 fps, one extra full-frame read plus write represents about **373 MB/s** of data movement before stride padding and hardware effects. This is a sizing example. Measure workload performance and memory traffic using the platform's supported instrumentation. See {doc}`v4l2-media-graph` for tracing the upstream capture route.

## Record the evidence at every handoff

| Observation | Evidence to keep | Conclusion you can report |
| --- | --- | --- |
| Import succeeds | Log the exporter and importer, the DMA-BUF allocation identity, buffer layout and frame or sequence ID. Different file descriptor numbers can refer to the same buffer. | The importer accepted the shared allocation at this boundary. |
| Processing uses an intermediate allocation | Capture the negotiated format and trace or runtime report showing which buffer the next device reads. Record whether the operation is a copy, a format conversion or a new processing output. | Name the stage that writes a different allocation and account for its memory traffic. |
| Shared backing is observed through each claimed handoff | Record the backing buffer at each producer-consumer boundary, synchronization, and evidence for any extra transfers. | Claim zero-copy for the verified boundaries. Report unobserved parts of the pipeline as unverified. |

Capture a known-copy run using the same trace configuration as the proposed shared path. Check that the instrumentation can actually see the known copy. Compare frame loss and latency as well as copy evidence, since changing the buffer ownership can also change queue behavior. For pairing frames across two capture streams, see {doc}`camera-timestamp-skew`.

Use the [vision buffer sizing guide](size-embedded-vision-buffers.md) to track the lifetime of each shared surface and the latency cost of queued frames.
