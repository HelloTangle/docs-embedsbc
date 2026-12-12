---
content_updated: "2026-12-12"
---

# RK3588 Mainline Linux Support for GPU, Video, Camera, and NPU

```{eval-rst}
.. meta::
   :description: Check RK3588 mainline Linux support for Mali-G610 graphics, H.264 and HEVC decoding, camera capture, ISP and NPU, with commands to verify your board image.
```

An RK3588 board can boot mainline Linux while an application still falls back to software rendering or decoding. Check the exact board, kernel configuration, device tree and userspace. Start with the feature required by your product. The open graphics and NPU paths have upstream components, and upstream H.264 and HEVC decoding have a documented V4L2 path. For a CSI camera, qualify the sensor-to-capture and sensor-to-processed-output paths separately.

**Evidence.** EmbedSBC Docs reviewed the linked maintainer and vendor documentation. The commands below are acceptance checks for your own image. This guide contains no EmbedSBC board measurements.

For a board-level release checklist, see {doc}`what-is-a-board-support-package`.

```{figure} https://cdn.embedsbc.com/docs/knowledge/guides/linux/rk3588-mainline-linux-support/driver-to-application.webp
:alt: RK3588 Linux paths for GPU, video decode, camera and NPU, from kernel driver through userspace to application verification.
:class: engineering-diagram
:target: https://cdn.embedsbc.com/docs/knowledge/guides/linux/rk3588-mainline-linux-support/driver-to-application.webp

From driver to application on RK3588. Each row ends with the evidence to collect on the board image you intend to ship. The support matrix below identifies the upstream sources and qualifications.
```

## Mainline and vendor support matrix

| Required feature | Kernel evidence | Firmware and board configuration | Userspace and acceptance check |
| --- | --- | --- | --- |
| Mali-G610 GPU | Panthor enablement documented in Linux 6.10. | Record the DTB and firmware supplied with the booted image. | Record Mesa Panfrost or PanVK build and the renderer selected by the application. Exercise the required API and extensions. |
| H.264 and HEVC decode | Decode support documented in Linux 7.0. | Identify the active decoder node and image-specific board configuration. | Record the stateless userspace version, including the GStreamer 1.28 integration where used. Verify the selected decoder, stream format and sustained load. |
| CSI capture | The Linux 7.0 contributor notes document the CSI-2 receiver driver. | Confirm sensor driver, lane map, DTB route and negotiated bus format. | Trace the media graph, then verify raw frames from every required route. |
| ISP and camera processing | The upstream camera report describes separate ISP driver and camera pipeline work. | Record the sensor mode, tuning packages and configured ISP path on the board image. | Verify processed output and frame rate on the shipping stack. Report raw capture and processed capture separately. |
| NPU inference | Linux documents the Rocket kernel interface. | Record the accelerator node, target image and driver. | Confirm Mesa Teflon delegate loading and operator placement where used. For RKNN artifacts, qualify the matching vendor runtime and driver separately. Compare against reference accuracy. |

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

For a detailed media test, follow the {doc}`hardware decoding verification guide <verify-hardware-video-decoding>`. Start from the published codec and profile limits. Confirm the exact kernel, driver and userspace path, then inspect the decoder selected while a production clip is playing. Record whether frames were lost before decode, after decode, or at display. Repeat with the required camera and display outputs active. Keep separate rows for decoding and encoding, including the observed implementation for each. The Linux 7.0 decoder evidence in the matrix applies to H.264 and HEVC decode.

## When to start with the vendor BSP

Start with the board vendor's image if your deployment depends on its tuned camera stack, its packaged media pipeline or a specific RKNN runtime. Identify the exact components your application relies on before moving to mainline. Conversely, for a long-lived system that needs standard Linux interfaces, use the matrix to qualify each required feature on the intended upstream image. Radxa lists different software options by board. [Radxa Rockchip software support matrix](https://docs.radxa.com/en/software-support-matrix/rockchip)

See the {doc}`RK3588 hardware profile </processors/rockchip/rk3588>`, the {doc}`ROCK 5B NVMe boot guide </guides/storage/rock-5b-nvme-boot>` and the {doc}`RK3588 vs. RK3576 comparison </compare/rk3588-vs-rk3576>`.

## Record the component versions behind each result

Upstream milestones describe kernel changes. Distribution backports, the loaded device tree and userspace packaging determine what a particular image exposes. When switching images, repeat each required workload and keep separate versions and evidence for the old and new image in the {doc}`BSP upgrade regression record <validate-embedded-linux-kernel-bsp-upgrade>`. [Linux 6.10 graphics contribution](https://www.collabora.com/news-and-blog/news-and-events/kernel-610-keep-the-updates-coming.html) · [Linux 7.0 media contribution](https://www.collabora.com/news-and-blog/news-and-events/from-panthor-to-rk3588-advancing-graphics-video-soc-support-linux-kernel-7.html) · [GStreamer 1.28 notes](https://gstreamer.freedesktop.org/releases/1.28/)
