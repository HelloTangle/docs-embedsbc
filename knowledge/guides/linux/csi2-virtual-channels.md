---
content_updated: "2026-12-05"
---

# MIPI CSI-2 Virtual Channels on Embedded Linux

~~~{eval-rst}
.. meta::
   :description: Plan virtual channel IDs, V4L2 stream routes and aggregate bandwidth for multiple cameras sharing a CSI-2 link.
~~~

A CSI-2 virtual channel identifies traffic on a shared physical link. A deserializer or bridge can combine camera streams using distinct channel IDs. The receiver must recognize the incoming data and direct each source to a usable capture path. Check supported combinations along the full chain before committing to a board. [MIPI Alliance CSI-2 overview](https://www.mipi.org/specifications/csi-2)

~~~{figure} https://cdn.embedsbc.com/docs/knowledge/guides/linux/csi2-virtual-channels/virtual-channel-routing.webp
:alt: Two camera streams receive separate virtual channel IDs before sharing one CSI-2 link. The receiver routes the streams to separate capture paths.
:class: engineering-diagram
:target: https://cdn.embedsbc.com/docs/knowledge/guides/linux/csi2-virtual-channels/virtual-channel-routing.webp

Illustrative two-camera topology. Virtual channel IDs identify streams on the CSI-2 link. The Linux driver determines how it exposes capture paths.
~~~

## Record the identifiers at each boundary

| Boundary | Example mapping | What to verify |
| --- | --- | --- |
| Sensor to aggregator | Camera A on input 0, camera B on input 1 | Each sensor's mode, bit depth, frame timing and synchronization requirements |
| Shared CSI-2 output | Camera A on VC 0, camera B on VC 1 | Unique IDs for the intended route, correct data types and aggregate link capacity |
| Linux receiver subdevice | Sink pad streams routed to capture contexts | Active routes and stream formats exposed by the receiver driver |
| Application | One identifiable output per required camera | Start and sustain both outputs at once, with frame counters and camera identity logged |

V4L2 stream identifiers are pad-local identifiers. A receiver may assign them differently from the channel values on the wire. Follow the driver's routing model and the complete route from the transmitter to each capture entity. A visible media link by itself leaves open which streams are routed over it. [Linux V4L2 subdevice streams and routing](https://docs.kernel.org/userspace-api/media/v4l/dev-subdev.html)

### Match two virtual channels to the capture nodes

On a driver that supports stream routing queries, use the media graph to find the receiver subdevice, then inspect its routing table. Replace the example node numbers with those on your board.

~~~sh
media-ctl -d /dev/media0 -p
v4l2-ctl -d /dev/v4l-subdev2 --get-routing
~~~

The following is an illustrative mapping, normalized as sink pad/stream → source pad/stream. It assumes the receiver driver maps incoming VC 0 and VC 1 to streams 3 and 4 on sink pad 0.

| CSI-2 channel on the wire | Receiver route | Capture link shown by the graph |
| --- | --- | --- |
| VC 0, Camera A | `0/3 → 1/0`, active | Receiver source pad 1 → `/dev/video4` |
| VC 1, Camera B | `0/4 → 2/0`, active | Receiver source pad 2 → `/dev/video5` |

Use the transmitter configuration and receiver driver's documented mapping to identify the VC. The routing query provides V4L2 pad and stream identifiers. Confirm the capture links are active and verify source identity with distinguishable camera images. On drivers that do not expose this ioctl, use the BSP's routing and capture documentation. [Linux subdevice routing ioctl](https://docs.kernel.org/userspace-api/media/v4l/vidioc-subdev-g-routing.html)

## Budget simultaneous streams and verify identity

Two 1920 × 1080 RAW12 streams at 60 fps carry about 2.99 Gb/s of active image payload together. Four D-PHY data lanes would carry about 0.75 Gb/s per lane before packet overhead. Check the aggregator's actual output link frequency, packet overhead and burst behavior, along with receiver contexts and ISP throughput. The IDs do not create extra capacity.

During bring-up, validate one camera at a time, then capture both together. Use a distinct test pattern or scene for each input to catch swapped or duplicated streams. Record negotiated formats, frame count and timestamps from each output. That distinguishes a routing or source-identity problem from dropped frames under contention. See {doc}`mipi-csi-2-basics` for lane-rate sizing and {doc}`v4l2-media-graph` for media topology inspection.

| Check on the illustrative routing above | Expected image on video4 | Expected image on video5 |
| --- | --- | --- |
| Enable only camera A with a vertical pattern | Camera A's vertical pattern | No new image from camera B |
| Enable only camera B with a horizontal pattern | No new image from camera A | Camera B's horizontal pattern |
| Capture both | Vertical pattern and its own frame sequence | Horizontal pattern and its own frame sequence |

If both nodes show the same marker, verify the transmitter's channel assignment and the active receiver routes before treating it as a bandwidth problem. If the markers are correct but sequences have gaps under load, check receiver errors, downstream throughput and buffer queues. When source identity is confirmed, use the {doc}`paired-frame timestamp test <camera-timestamp-skew>` to quantify skew.
