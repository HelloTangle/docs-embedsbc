---
content_updated: "2026-12-25"
---

# RK3588 Mainline Linux Support Matrix: GPU, Video, Camera and NPU

```{eval-rst}
.. meta::
   :description: RK3588 mainline Linux support matrix (Kernel 6.10–7.0): Panthor GPU, stateless H.264/HEVC decode, CSI-2 capture, Rocket NPU & verification commands.
```

**Short answer:** On mainline Linux, **Mali-G610 GPU** acceleration (Panthor) landed in Linux 6.10, **stateless H.264/HEVC decode** and **CSI-2 capture** reached Linux 7.0, and **Rocket NPU** (with Mesa Teflon) is documented upstream — while tuned multi-camera ISP pipelines and full RKNN operator coverage still depend on the vendor BSP. Always verify the booted kernel, DTB and userspace on your exact board image.

[Support Matrix](#mainline-and-vendor-support-matrix) · [Verification Commands](#verify-your-board-image) · [Mainline vs. Vendor BSP](#when-to-start-with-the-vendor-bsp) · {doc}`RK3588 SoC Profile </processors/rockchip/rk3588>` · {doc}`BSP Release Checklist <what-is-a-board-support-package>`

**Evidence.** EmbedSBC Docs reviewed the linked maintainer and vendor documentation. The commands below are acceptance checks for your own image. This guide contains no EmbedSBC board measurements.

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
gst-inspect-1.0 --version
gst-inspect-1.0 v4l2codecs
v4l2-ctl --list-devices
```

### How to interpret the output

| Check | Evidence to keep | What still needs a test |
| --- | --- | --- |
| GPU | From the application context, record the active renderer and Mesa version. Check for Mali-G610 on the intended API. | A device listed by Vulkan may differ from the device the application selected. |
| HEVC | For the GStreamer stateless path, look for `v4l2slh265dec` in the running pipeline and confirm decoded buffers reach the sink. | Check the required bit depth and resolution, then count drops during sustained playback. |
| Camera | Save the enabled sensor links, capture format and frame sequence. | A raw Bayer frame proves transport. Verify a tuned color output separately. |
| NPU | Save the runtime's graph partition report and CPU fallback list. | Compare output accuracy and total latency with the same input set. |

For a reproducible HEVC check, place a known HEVC elementary stream at `sample.h265` and run the following on a GStreamer image with the stateless decoder installed.

~~~sh
gst-inspect-1.0 v4l2slh265dec
gst-launch-1.0 -v filesrc location=sample.h265 ! h265parse ! v4l2slh265dec ! fakesink
~~~

The explicit decoder isolates the decode path from display and automatic selection. Check for negotiated raw video caps, completed decoding and end of stream. Repeat in the deployed application and compare the selected element. Linux 7.0 and GStreamer 1.28 are documented integration milestones. Record backports and the exact builds used. [GStreamer HEVC element](https://gstreamer.freedesktop.org/documentation/v4l2codecs/v4l2slh265dec.html) · [Decoder integration notes](https://www.collabora.com/news-and-blog/news-and-events/rk3588-and-rk3576-video-decoders-support-merged-in-the-upstream-linux-kernel.html)

### Troubleshoot a mismatch

| Observation | Next check |
| --- | --- |
| `llvmpipe` or `lavapipe` is the active renderer | Check the Panthor device, permissions, and the Mesa packages loaded by the application. A render node alone does not demonstrate hardware acceleration. |
| Video plays, but CPU use is high | Check the application's decoder logs, then repeat with a known H.264 or HEVC test clip. `gst-inspect` establishes element availability; an application log establishes what it used. |
| `/dev/media0` exists, but no image is captured | Inspect the correct graph with `media-ctl -d /dev/mediaX -p`, replacing `X` with the media device associated with your sensor. Follow links from the sensor to the capture node. |
| An accelerator node exists, but inference stays on the CPU | Check the loaded delegate and delegated operators. Run the same model and representative inputs on both execution paths and compare outputs before measuring latency. |

For a release decision, keep one row per workload with board revision, kernel, userspace build, input, actual execution path, acceptance threshold and result. For example, a video row can require a 10-bit HEVC sample at the target resolution with hardware decoding confirmed in the log. Treat playback, decoder selection and sustained performance as three separate observations.

Use the {doc}`hardware decoding verification guide <verify-hardware-video-decoding>` to isolate losses before decode, after decode and at display. Qualify encoding separately.

## When to start with the vendor BSP

Start with the board vendor's image if your deployment depends on its tuned camera stack, its packaged media pipeline or a specific RKNN runtime. Identify the exact components your application relies on before moving to mainline. Conversely, for a long-lived system that needs standard Linux interfaces, use the matrix to qualify each required feature on the intended upstream image. Radxa lists different software options by board. [Radxa Rockchip software support matrix](https://docs.radxa.com/en/software-support-matrix/rockchip)

See the {doc}`RK3588 hardware profile </processors/rockchip/rk3588>`, the {doc}`ROCK 5B NVMe boot guide </guides/storage/rock-5b-nvme-boot>` and the {doc}`RK3588 vs. RK3576 comparison </compare/rk3588-vs-rk3576>`.

## Record the component versions behind each result

Upstream milestones describe kernel changes. Distribution backports, the loaded device tree and userspace packaging determine what a particular image exposes. When switching images, repeat each required workload and keep separate versions and evidence for the old and new image in the {doc}`BSP upgrade regression record <validate-embedded-linux-kernel-bsp-upgrade>`. [Linux 6.10 graphics contribution](https://www.collabora.com/news-and-blog/news-and-events/kernel-610-keep-the-updates-coming.html) · [Linux 7.0 media contribution](https://www.collabora.com/news-and-blog/news-and-events/from-panthor-to-rk3588-advancing-graphics-video-soc-support-linux-kernel-7.html) · [GStreamer 1.28 notes](https://gstreamer.freedesktop.org/releases/1.28/)
