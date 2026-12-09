---
content_updated: "2026-12-09"
---

# How to Verify Multi-Camera Recording After Reconnect

~~~{eval-rst}
.. meta::
   :description: Verify saved camera segments after a reconnect using frame identities, media timestamps, and a downloadable recording continuity worksheet.
~~~

A camera has recovered for recording when a correctly identified frame is retained in a segment that can be independently decoded. Check unaffected cameras in the same run. A file appearing on disk or a capture callback returning does not establish that the video is usable.

~~~{figure} https://cdn.embedsbc.com/docs/knowledge/guides/linux/verify-multi-camera-recording-after-reconnect/recording-reconnect-evidence.webp
:alt: Four stages show identity capture, segment finalization, playback validation and continuity reconciliation.
:class: engineering-diagram
~~~

## Record evidence at each boundary

| Check | Save | Pass evidence |
| --- | --- | --- |
| Source continuity | Stream identity, sequence, and a new epoch if counters reset. | The restored input is the intended camera. Frames from the old epoch stay separate. |
| Segment usability | Segment ID, close status, and first and last decoded frame or media timestamp. | The segment opens and decodes from its expected start through the tested interval. |
| Timeline | Capture-clock source, media time base, frame IDs or a visible test pattern. | Gaps and duplicates are within limits. Timestamp resets or discontinuities are identified. |
| Unaffected recordings | Retained frames and segment boundaries for all other cameras. | The recovery action stays within the approved interruption budget for each camera. |
| Synchronized output | First complete accepted pair or set, tolerance and reject counts. | Pairing resumes within the allowed time using the restored epoch. |

## Run the reconnect test

1. Set allowed loss and recovery times. Use a visible frame counter or a source ID trace where the encoded file does not carry the capture sequence.
2. Run all cameras and wait for a normal segment rollover. Interrupt one input on a test system. Repeat the test near a planned segment boundary and exercise both restart policies if supported.
3. Save first valid capture, segment close, first decodable restored output and first synchronized set as separate events. Inspect presentation order for continuity. Decode order can differ when the encoder reorders frames.
4. Reconcile capture evidence with decoded segments. Use the actual frame IDs where available. With timestamps alone, report uncertainty instead of treating two similar timestamps as proof of a duplicate.

Some segmented recorders split at keyframe boundaries or finalize a previous file asynchronously. Verify the actual behavior of the deployed muxer and encoder, including segment handoff. [GStreamer segment splitting and finalization](https://gstreamer.freedesktop.org/documentation/multifile/splitmuxsink.html) · [Linux V4L2 buffer identity and timestamps](https://docs.kernel.org/userspace-api/media/v4l/buffer.html)

Download the {download}`recording reconnect worksheet <templates/camera-recording-reconnect.csv>`. Use one row per gate or affected stream and attach the decoded segment and the frame log. See the {doc}`restart boundary comparison </compare/camera-reconnect-stream-vs-pipeline>` for choosing the recovery policy.
