---
content_updated: "2026-12-08"
---

# Camera SoC vs. General-Purpose SoC for Embedded Vision

~~~{eval-rst}
.. meta::
   :description: Choose an embedded vision SoC by comparing camera input, ISP placement, recording concurrency, memory traffic, and Linux support.
~~~

Choose a camera-focused SoC when the required sensor modes and simultaneous image-processing, recording, and inference paths fit its supported hardware and software. A general-purpose SoC is a candidate when the camera delivers usable frames and the system meets its deadlines, memory, and thermal limits with the intended processing path. Start with the camera's output format and the application's required outputs.

~~~{figure} https://cdn.embedsbc.com/docs/knowledge/compare/camera-soc-vs-general-purpose-soc/vision-soc-paths.webp
:alt: Two example paths compare a raw sensor feeding a dedicated ISP with a processed-frame camera feeding a general-purpose host.
:class: engineering-diagram

Two candidate pipelines. Check the input and each concurrent output before choosing where image processing runs.
~~~

## Screen the host after choosing the interface

Use the {doc}`camera interface comparison <mipi-csi-2-vs-usb-vs-gige-cameras>` to settle the physical connection and stream protocol. Map the chosen connection from the actual connector to the receiver or host controller, then to the negotiated capture format and the required ISP route. Verify the sensor driver or acquisition stack, media links and tuning on the shipping BSP. With all cameras active, enable each required output together and record encode sessions, inference deadlines and any format conversions or copies.

## Compare the complete camera path

| Decision | Camera-focused SoC | General-purpose SoC | Evidence for either design |
| --- | --- | --- | --- |
| Sensor and image processing | A raw sensor may feed an integrated image signal processor (ISP). Confirm its Bayer or other input modes and the available tuning. | Use a camera that supplies processed frames, or qualify raw capture and software or accelerator-based processing. | Supported sensor mode, routed lanes or host interface, negotiated format, and image correctness under representative lighting. |
| Recording and delivery | A dedicated encoder can be a fit when its profiles and simultaneous sessions cover the recording workload. | A supported hardware encoder or software encoding can meet a modest workload. Budget CPU time for the software path. | Required codec, resolution, rate, retained frame count and output continuity with inference enabled. |
| Inference | Confirm which model operations and memory formats the accelerator supports. | Qualify the CPU, GPU or any available accelerator with the production model and preprocessing. | Capture-to-result latency distribution, deadline misses, actual execution placement and fallback cost. |
| Buffer and memory traffic | Check whether capture, ISP, encoder and inference can share the intended surfaces. | Check for decode, conversions, copies and contention with application threads. | Actual per-plane stride and allocation, queue age, peak memory and sustained output under load. |
| Linux support | Confirm the sensor driver, media routing, tuning data, firmware and accelerator runtime on the shipping image. | Confirm camera controls, timestamp semantics, codec support and the update path for the host stack. | Record the image and component versions. Repeat the test after cold boot and restart. |

Linux camera pipelines can place processing in the sensor module, in dedicated ISP hardware, or on other compute resources. A memory-to-memory codec can be shared across sessions, so qualify the required workload together. [libcamera pipeline architecture](https://docs.libcamera.org/master/guides/pipeline-handler.html) · [Linux V4L2 memory-to-memory devices](https://docs.kernel.org/userspace-api/media/v4l/dev-mem2mem.html)

## Work through two illustrative designs

**Single-stream detection.** A camera delivers 1280 × 720 processed frames at 30 fps. The application requires 10 analyzed frames per second, has an explicit sampling policy, and does not record. Test the general-purpose path first. Check that the timestamps survive conversion, the selected images meet the quality requirements, and capture-to-result latency stays within the application budget during sustained operation.

**Two-stream capture, recording, and inference.** Two raw 1920 × 1080 streams at 30 fps give about **124.4 million active pixels per second**. If both are written as tightly packed 8-bit NV12, the writes alone account for about **186.6 MB/s** in decimal units. This calculation covers one write per output frame and excludes raw surfaces, padding, encoder reads, inference and intermediate copies. Use the actual allocations and traffic to qualify memory. Check sensor transport separately for timing and protocol overhead. Compare a camera-focused candidate with any other design that can produce both records and results continuously.

## Make the selection with the same workload

Test capture alone, then capture with recording, then capture with all required outputs. Use the same scene, source settings, run duration and acceptance limits for both designs. Record input continuity, each output's rate and drops, capture-to-result latency, peak queue age and behavior after the system reaches operating temperature. A design passes when every required output meets its limit on the production image.

Use the {doc}`embedded vision acceptance checklist </guides/linux/embedded-vision-acceptance-checklist>` to record pass criteria and the {doc}`buffer sizing guide </guides/linux/size-embedded-vision-buffers>` to account for format conversions, shared surfaces and overload policies.
