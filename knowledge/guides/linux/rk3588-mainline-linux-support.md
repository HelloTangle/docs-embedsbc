---
content_updated: "2026-12-05"
---

# RK3588 Mainline Linux Support for GPU, Video, Camera, and NPU

```{eval-rst}
.. meta::
   :description: Check RK3588 mainline Linux support for Mali-G610 graphics, H.264 and HEVC decoding, camera capture, ISP and NPU, with commands to verify your board image.
```

An RK3588 board can boot mainline Linux while an application still falls back to software rendering or decoding. Check the exact board, kernel configuration, device tree and userspace. Start with the feature required by your product. The open graphics and NPU paths have upstream components, and upstream H.264 and HEVC decoding have a documented V4L2 path. For a CSI camera, qualify the sensor-to-capture and sensor-to-processed-output paths separately.

**Evidence.** EmbedSBC Docs reviewed the linked maintainer and vendor documentation on December 5, 2026. The commands below are acceptance checks for your own image. This guide contains no EmbedSBC board measurements.

For a board-level release checklist, see {doc}`what-is-a-board-support-package`.

```{figure} https://cdn.embedsbc.com/docs/knowledge/guides/linux/rk3588-mainline-linux-support/driver-to-application.webp
:alt: RK3588 Linux paths for GPU, video decode, camera and NPU, from kernel driver through userspace to application verification.
:class: engineering-diagram
:target: https://cdn.embedsbc.com/docs/knowledge/guides/linux/rk3588-mainline-linux-support/driver-to-application.webp

From driver to application on RK3588. Each row ends with the evidence to collect on the board image you intend to ship. The support matrix below identifies the upstream sources and qualifications.
```

## Mainline and vendor support matrix

| Required feature | Upstream Linux and userspace | What to verify on the selected board |
| --- | --- | --- |
| Mali-G610 GPU | Panthor is the kernel driver. Mesa provides the Panfrost OpenGL and PanVK Vulkan paths. | Verify the actual renderer under your compositor or headless session. Run the application's required API and extensions. |
| H.264 and HEVC decode | Collabora documents merged RK3588 `rkvdec` support and the V4L2 stateless userspace integration in GStreamer 1.28. | Check the codec, bit depth, resolution and stream count. Record which decoder the application selected. |
| CSI capture | Collabora documents VICAP and CSI receiver bring-up with a Sony IMX415. Its report describes ongoing work for the full ISP path. | Verify the sensor driver, media graph, negotiated bus format and capture endpoint for your own module. Track the exact kernel and device tree. |
| ISP and camera processing | Treat raw capture, hardware ISP and libcamera processing as separate checks. The linked upstream report describes the work on the ISP driver, routing and camera pipeline. | Verify a processed frame, the input sensor, tuning files and the sustained frame rate required by the product. |
| NPU inference | Linux `rocket` submits work to the NPU. Mesa Teflon offers a TensorFlow Lite delegate and documents tested models on the PINE64 QuartzPro64. | Confirm the runtime loaded the delegate and capture delegated operators. Compare outputs against CPU inference. For RKNN artifacts, qualify the vendor RKNN runtime and matching driver separately. |

[Mesa GPU driver documentation](https://docs.mesa3d.org/drivers/panfrost.html) · [Collabora decoder integration](https://www.collabora.com/news-and-blog/news-and-events/rk3588-and-rk3576-video-decoders-support-merged-in-the-upstream-linux-kernel.html) · [Collabora camera and ISP status](https://www.collabora.com/news-and-blog/news-and-events/mainline-video-capture-and-camera-support-for-rockchip-rk3588.html) · [Linux Rocket driver](https://www.kernel.org/doc/html/latest/accel/rocket/index.html) · [Mesa Teflon](https://docs.mesa3d.org/teflon.html) · [Rockchip RKNN-Toolkit2](https://github.com/airockchip/rknn-toolkit2)

## Verify your board image

Run the following from the intended operating system. Install the corresponding diagnostic utilities for that distribution. Record the image filename and build date alongside the output.

```sh
uname -r
tr -d '\000' </proc/device-tree/model; printf '\n'
ls -l /dev/dri /dev/accel /dev/media* /dev/video* 2>/dev/null
eglinfo -B
vulkaninfo --summary
gst-inspect-1.0 v4l2codecs
v4l2-ctl --list-devices
```

| Observation | Next check |
| --- | --- |
| `llvmpipe` or `lavapipe` is the active renderer | Check the Panthor device, permissions, and the Mesa packages loaded by the application. A render node alone does not demonstrate hardware acceleration. |
| Video plays, but CPU use is high | Check the application's decoder logs, then repeat with a known H.264 or HEVC test clip. `gst-inspect` establishes element availability; an application log establishes what it used. |
| `/dev/media0` exists, but no image is captured | Inspect the correct graph with `media-ctl -d /dev/mediaX -p`, replacing `X` with the media device associated with your sensor. Follow links from the sensor to the capture node. |
| An accelerator node exists, but inference stays on the CPU | Check the loaded delegate and delegated operators. Run the same model and representative inputs on both execution paths and compare outputs before measuring latency. |

For a release decision, keep one row per workload with board revision, kernel, userspace build, input, actual execution path, acceptance threshold and result. For example, a video row can require a 10-bit HEVC sample at the target resolution with hardware decoding confirmed in the log. Treat playback, decoder selection and sustained performance as three separate observations.

## When to start with the vendor BSP

Start with the board vendor's image if your deployment depends on its tuned camera stack, its packaged media pipeline or a specific RKNN runtime. Identify the exact components your application relies on before moving to mainline. Conversely, for a long-lived system that needs standard Linux interfaces, use the matrix to qualify each required feature on the intended upstream image. Radxa lists different software options by board. [Radxa Rockchip software support matrix](https://docs.radxa.com/en/software-support-matrix/rockchip)

See the {doc}`RK3588 hardware profile </processors/rockchip/rk3588>`, the {doc}`ROCK 5B NVMe boot guide </guides/storage/rock-5b-nvme-boot>` and the {doc}`RK3588 vs. RK3576 comparison </compare/rk3588-vs-rk3576>`.

## Record the component versions behind each result

| Path | Dated upstream evidence | What to identify on the shipping image |
| --- | --- | --- |
| Graphics | The Panthor path for the GPU was enabled in Linux 6.10. | Kernel and device tree, firmware packaged with the image, Mesa OpenGL or Vulkan build, and the renderer selected by the application. |
| Stateless decode | The H.264 and HEVC decoder support was added for this silicon in Linux 7.0. | Decoder node and codec capability, media userspace version, selected decoder and output format. |
| Camera capture and ISP | The Linux 7.0 contributor notes document a CSI-2 receiver driver alongside continuing camera work. | Sensor driver and device tree, receiver graph, ISP and tuning packages if used, and a captured frame from each required route. |
| NPU | The kernel documents the Rocket interface; the userspace delegate has a separate support list. | Kernel interface, delegate or vendor runtime build, model placement and any fallback. |

Source review December 5, 2026. A merge version identifies an upstream milestone. Distribution backports, device tree and packaged userspace can change what a board image exposes. [Linux 6.10 graphics contribution](https://www.collabora.com/news-and-blog/news-and-events/kernel-610-keep-the-updates-coming.html) · [Linux 7.0 media contribution](https://www.collabora.com/news-and-blog/news-and-events/from-panthor-to-rk3588-advancing-graphics-video-soc-support-linux-kernel-7.html)
