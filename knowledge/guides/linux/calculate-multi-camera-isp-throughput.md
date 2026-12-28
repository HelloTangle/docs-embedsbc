---
content_updated: "2026-12-28"
---

# How to Calculate Multi-Camera ISP Throughput

~~~{eval-rst}
.. meta::
   :description: Calculate ISP throughput in Mpixel/s per camera and per engine. Check a three-camera design for routing limits, HDR exposure load and missed frame deadlines.
~~~

For one linear RAW stream, **active input Mpixel/s = input width × input height × frames per second ÷ 1,000,000**. Add the streams assigned to each image signal processor (ISP) and compare that sum with the supported rate for the selected mode. A total across the chip can hide an overloaded engine.

Use the dimensions entering the stage you are sizing. A camera that supplies a 4K image to the ISP and produces a 720p preview still feeds 4K into that stage. If the sensor bins or crops before transmission, use the smaller transmitted image where it actually enters the ISP.

## Three cameras and two ISP engines

Suppose a recorder needs one 3840 × 2160 camera at 30 fps and two 1920 × 1080 cameras at 60 fps. All three send linear Bayer data. Assume two independent engines, each able to process 300 Mpixel/s in this mode. This is a hypothetical design limit for the arithmetic. Replace it with a documented operating point for the required processing features.

| Input | Active pixels per frame | Frames/s | Input Mpixel/s |
| --- | ---: | ---: | ---: |
| A · 3840 × 2160 | 8,294,400 | 30 | 248.832 |
| B · 1920 × 1080 | 2,073,600 | 60 | 124.416 |
| C · 1920 × 1080 | 2,073,600 | 60 | 124.416 |
| Total | | | **497.664** |

The total is 82.944% of the combined 600 Mpixel/s. Now check which receiver can feed which engine.

~~~{raw} html
<figure class="selection-map">
  <div><span>Fixed route · A + B</span><strong>ISP 0 · 373.248</strong><span>Over by 73.248 Mpixel/s</span></div>
  <div><span>Fixed route · C</span><strong>ISP 1 · 124.416</strong><span>Unused capacity on ISP 1</span></div>
  <div><span>Revised route · A</span><strong>ISP 0 · 248.832</strong><span>51.168 Mpixel/s left</span></div>
  <div><span>Revised route · B + C</span><strong>ISP 1 · 248.832</strong><span>Two contexts required</span></div>
  <figcaption>Active input rates in Mpixel/s. Moving B helps only if the receiver route, ISP contexts and driver can support the new assignment.</figcaption>
</figure>
~~~

**What if B cannot move?** With A fixed at 30 fps, ISP 0 has 51.168 Mpixel/s available. Dividing by 2.0736 megapixels per B frame gives a theoretical ceiling of **24.68 fps**. Even 25 fps would exceed the limit. At 24 fps the combined rate is 298.5984 Mpixel/s, leaving very little margin. Verify the sensor offers that mode and the application can accept it before changing the design.

Download the {download}`ISP routing worksheet <templates/multi-camera-isp-throughput.csv>`. It includes the fixed and revised assignments. Treat the two scenarios as alternatives. Group rows by scenario and engine, sum the input rates and compare each sum with the engine limit once.

## What counts as an ISP input pixel?

| Pipeline change | How to count it | What else to verify |
| --- | --- | --- |
| RAW10 becomes RAW12 at the same resolution and frame rate | The number of active pixel sites stays the same. | Recheck CSI-2 payload, memory packing and the ISP's supported rate at the new bit depth. |
| A preview is scaled from a full-resolution frame | Count one input pass if the two outputs share that pass. | Verify simultaneous scaler outputs and count both memory writes. |
| A second output requires a separate RAW replay | Add the pixels reprocessed by the affected stage. | Include the extra RAW read and queueing time. |
| An input arrives as processed YUV | Count it only at the blocks it traverses. | Check whether it bypasses RAW processing but still consumes a scaler or color converter. |
| Only every third frame goes to inference | Count all frames that reach the ISP before selection. | Verify where frames are discarded and whether the recording path still needs every frame. |

Linux describes [pad formats, cropping and internal routing](https://docs.kernel.org/userspace-api/media/v4l/dev-subdev.html) separately. Follow the actual route to decide which operations occur before and after the constrained stage.

### Does two-exposure HDR double throughput?

Start with the sensor output format. For a 1920 × 1080 HDR image at 30 fps, the final image rate is 62.208 Mpixel/s. If two complete RAW exposures enter the merge stage per output frame, that stage receives **124.416 million active samples/s** before metadata or padding. A sensor that merges exposures internally may send just one image per frame.

With interleaved exposures, the transported frame can contain extra lines, markers and blanking. Check the [digital overlap frame layout](https://docs.nvidia.com/jetson/l4t-multimedia/classArgus_1_1Ext_1_1IDolWdrSensorMode.html). If the reported input height already includes both exposures, multiplying that height by two again double-counts them. Compare against an HDR-specific limit with the same units. Do not infer the maximum HDR frame rate from a linear-mode rating alone.

## Check the frame deadline as well as the average

In the revised route, B and C both deliver a frame every 16.67 ms. If they arrive together and one engine processes complete frames serially at 300 Mpixel/s, the ideal service time is 2.0736 ÷ 300 seconds, or 6.912 ms per frame. The pair takes **13.824 ms**, leaving about **2.84 ms** before the next pair.

A 10 ms deadline for both results would fail in this model even though the average rate fits. Real hardware can overlap stages or stream lines as they arrive. Measure input-to-output delay and queue depth for the intended scheduling mode. Keep synchronized capture when the application requires it.

## Verify the assignment on Linux

On a system exposing a media controller and V4L2 nodes, identify the devices first. Substitute the actual media and video node numbers in these examples.

~~~sh
v4l2-ctl --list-devices
media-ctl -d /dev/media0 -p
v4l2-ctl -d /dev/video0 --all
~~~

The video node may describe a scaled output. Trace its upstream pads using the {doc}`media graph guide <v4l2-media-graph>`. If a proprietary pipeline hides internal routing, obtain an SDK trace or a supported mode table before assuming that two engines are available.

| Run | Evidence to collect | Decision |
| --- | --- | --- |
| Each camera alone | Input dimensions, frame interval, format and expected output count | Establish a baseline for each sensor mode. |
| B and C together | Identity of each stream, processed frames, queue depth and worst delay | Verify both contexts make progress during simultaneous arrivals. |
| Add A, then preview and recording | Per-stream counts and timestamps at capture, ISP output and encoder input | Find the first stage that misses its count or deadline. |

Use the same time window, account for queued frames at the end and check the driver's [sequence and timestamp semantics](https://docs.kernel.org/userspace-api/media/v4l/buffer.html). For separate checks, use the {ref}`CSI-2 lane calculator <camera-budget>` for transport, the {ref}`DDR calculator <ddr-budget>` for memory traffic and the {doc}`concurrent workload test <validate-concurrent-camera-capture-encoding-inference>` for sustained operation.
