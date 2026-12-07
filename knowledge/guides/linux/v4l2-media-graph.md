---
content_updated: "2026-12-05"
---

# How to Read a V4L2 Media Graph

~~~{eval-rst}
.. meta::
   :description: Read media-ctl output, trace V4L2 entities and pads, and diagnose wrong nodes, disabled links and camera format mismatches.
~~~

A V4L2 Media Controller graph shows how media entities are connected. Follow a sensor's source pad to the next sink pad until you reach the capture entity for the output you need. A single board can expose several video nodes for capture, statistics, or processing. [Linux Media Controller API](https://docs.kernel.org/userspace-api/media/mediactl/media-controller.html)

~~~{figure} https://cdn.embedsbc.com/docs/knowledge/guides/linux/v4l2-media-graph/media-graph-example.webp
:alt: A sample Linux media pipeline with a sensor source pad, CSI receiver sink and source pads, an ISP, and a processed capture node.
:class: engineering-diagram
:target: https://cdn.embedsbc.com/docs/knowledge/guides/linux/v4l2-media-graph/media-graph-example.webp

Example topology for a processed camera output. A board can expose separate raw capture and ISP paths.
~~~

## Inspect the topology

~~~sh
v4l2-ctl --list-devices
media-ctl -d /dev/media0 -p
v4l2-ctl -d /dev/video2 --all
v4l2-ctl -d /dev/video2 --list-formats-ext
~~~

Replace the example device nodes with the nodes on your system. These commands inspect the graph and video node. Configure formats and routing through the board's documented camera stack when that stack manages the graph.

The following is a condensed, illustrative `media-ctl -p` excerpt. Pad numbering and formats vary by driver.

~~~text
sensor:0 [Source] [fmt:SRGGB10_1X10/1920x1080]
    -> "csi receiver":0 [ENABLED]
csi receiver:1 [Source] [fmt:SRGGB10_1X10/1920x1080]
    -> "isp":0 [ENABLED]
isp:1 [Source] [fmt:UYVY8_1X16/1920x1080]
    -> "processed capture":0 [ENABLED]
processed capture
    device node name /dev/video2
~~~

Match the bus code and frame dimensions across linked pads. A processing entity can legitimately change the format between its own sink and source. At the capture node, inspect the negotiated memory format separately. The media-bus code and the video-node FourCC describe different interfaces.

| Symptom | Evidence | Next check |
| --- | --- | --- |
| Sensor absent from the topology | No sensor entity associated with the expected receiver | Sensor driver binding and device-tree endpoint mapping |
| Sensor visible, graph has a break | Expected link disabled or route absent | The selected output and the driver's supported route |
| Enabled path, mismatched pad formats | Connected source and sink disagree on code or dimensions | Which subdevice or camera stack owns format negotiation |
| Frames appear on the wrong node | Capture node differs from the entity at the end of the desired path | Raw versus processed output, memory format and driver capabilities |

After the topology agrees with the intended output, capture frames using the supported application path and verify count, format and sustained frame rate. For lane mapping and bandwidth, see {doc}`mipi-csi-2-basics`. For sensor binding problems, see {doc}`device-tree-basics`.

Once the route and formats are known, see {doc}`v4l2-dmabuf-zero-copy` for verifying buffer handoffs and tracing copies.

## Check the active capture format

The graph shows the device-to-device bus format on linked pads. Query the capture node for the active memory format after the pipeline is configured. `--list-formats-ext` lists capabilities, and `--get-fmt-video` reports the active capture format for the supported queue.

~~~sh
v4l2-ctl -d /dev/video2 --get-fmt-video
~~~

| Where to look | Illustrative result | What it establishes |
| --- | --- | --- |
| Linked sensor and receiver pads in `media-ctl -p` | `SRGGB10_1X10/1920x1080` on both connected pads | The two ends describe the same raw bus format. |
| Link into the processed capture entity | Active link from the ISP source pad to the intended node | The chosen route reaches this capture device. |
| Capture node format | `1920x1080`, FourCC `NV12` on the processed output | The application receives the processed memory format. Check it against what the consumer can accept. |

Basic format agreement should be followed by validating actual frame count and content on the selected node. [Linux V4L2 format query](https://docs.kernel.org/userspace-api/media/v4l/vidioc-g-fmt.html)

Once the graph streams, use the [camera dropped-frame guide](diagnose-camera-dropped-frames.md) to locate the first stage where a frame is lost.
