---
content_updated: "2026-12-12"
---

# How to Verify Hardware Video Decoding on Embedded Linux

~~~{eval-rst}
.. meta::
   :description: Verify the actual hardware video decoder, identify software fallback, and measure frame delivery with the production pipeline enabled.
~~~

Verify hardware video decoding on the shipping image with the actual encoded stream. Check which decoder the application selects, confirm it submits work through the expected driver, and measure the decoded output under production load. A registered plugin, an exposed device node, or low CPU use alone does not show which decoder handled the stream.

~~~{figure} https://cdn.embedsbc.com/docs/knowledge/guides/linux/verify-hardware-video-decoding/hardware-video-decode-path.webp
:alt: A four-stage diagram shows parsing the stream, selecting a decoder, verifying active hardware execution and checking delivered frames.
:class: engineering-diagram
~~~

## Check the evidence at each boundary

| Boundary | What to verify | Evidence to keep |
| --- | --- | --- |
| Encoded input | Codec, profile, pixel format, bit depth, size and frame rate. | A pinned test clip or live input description and its negotiated coded format. |
| Driver and userspace | The intended decoder API and driver support the format. Where applicable, the device is accessible to the same service user as production. | Kernel, board image, device and supported formats, plus the decoder plugin and its version. |
| Actual execution | The application selected the expected hardware-backed decoder and produced frames through it. | Pipeline or runtime trace, negotiated formats, and decoder-device evidence where available. |
| Delivered output | Decoded frames reach the intended display or application at the target rate. | Expected, decoded, delivered and dropped frame counts over a stated interval, plus relevant errors. |

V4L2 stateful and stateless decoders use different interfaces. A stateless client provides codec-specific controls through the Request API. Match the userspace decoder to the interface on your image. For V4L2 memory-to-memory decoders, `OUTPUT` takes coded input and `CAPTURE` supplies decoded frames. [Linux V4L2 stateless decoder interface](https://docs.kernel.org/userspace-api/media/v4l/dev-stateless-decoder.html) · [GStreamer stateless V4L2 codec elements](https://gstreamer.freedesktop.org/documentation/v4l2codecs/index.html)

## Run a forced check, then inspect the production path

1. Use a reproducible clip that matches a production mode. On a V4L2-based image, list devices and inspect the relevant decoder node's coded inputs. Check the pipeline's negotiated raw output as well.
2. If the image exposes the GStreamer stateless H.264 decoder, use the following example with a compatible H.264 elementary stream. A failing forced run is evidence to investigate. Keep the logs before testing automatic selection.

~~~bash
v4l2-ctl --list-devices
v4l2-ctl -d /dev/videoX --list-formats-out  # Replace X with the decoder node number.
gst-inspect-1.0 v4l2slh264dec
gst-launch-1.0 -v filesrc location=sample.h264 ! h264parse ! v4l2slh264dec ! fakesink sync=false
~~~

3. Run the production player or application with its actual sink and capture the pipeline or runtime logs. Confirm the selected decoder while buffers flow. For automatically assembled pipelines, save the graph after negotiation. Check for format conversion or copies after decode and distinguish decoder failures from display-side drops.
4. Run at the intended playback rate with camera capture, display or recording enabled where required. An unsynchronized test sink can help isolate decode, but does not simulate playback timing. Keep a software baseline if available. A drop in CPU use can support the diagnosis when settings match, alongside decoder selection and device evidence.

**Illustrative acceptance result:** A 30 fps clip supplies 1,800 expected frames over 60 seconds. The decoder produces all 1,800 but the display presents 1,770. The report records 30 display-path losses and a passed decoder-count check for that window. Inspection should continue downstream of decode.

Use the {doc}`peripheral support matrix <build-embedded-linux-peripheral-support-matrix>` to track pass evidence by image and {doc}`validate-concurrent-camera-capture-encoding-inference` when the application also needs encoding. Verify encode through its own API and workload.
