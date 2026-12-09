---
content_updated: "2026-12-09"
---

# How to Validate Recording Integrity After Power Loss

~~~{eval-rst}
.. meta::
   :description: Measure retained playable footage, lost recording time and restart-to-recording time after an abrupt power interruption.
~~~

A recorder passes a power-loss test when footage it promised to preserve can still be found and decoded, any lost footage falls within the accepted limit, and recording resumes on schedule. Test with the production container, encoder settings, segment interval, filesystem and storage device.

~~~{figure} https://cdn.embedsbc.com/docs/knowledge/guides/linux/validate-recording-integrity-after-power-loss/recording-persistence-boundaries.webp
:alt: Four stages distinguish encoded output, completed media segments, filesystem synchronization and post-boot decoding.
:class: engineering-diagram
~~~

## Trace the recording to a persistent file

| Boundary | Record during the run | Check after reboot |
| --- | --- | --- |
| Encoder output | Stream and frame identity, encoder output position and keyframe cadence. | Identify which expected frames reach the final recovered segment. |
| Muxer finalization | Segment ID, start and end position, and finalization status. | Open and decode the segment from its intended start through its last usable frame. |
| File and directory sync | Completion and errors for the file sync and any directory sync required by the publish procedure. | Verify that committed segment names and media remain reachable. Check any recording index against the recovered files. |
| Restart to recording | Power-return event, recorder start, and time of the first restored decodable segment. | Check stream identity, file order, retention rules and the transition to new recording. |

A segmented muxer can start another file while it finalizes the previous one. Keyframe cadence can also affect where files split. On Linux, syncing a file does not by itself persist a newly created or renamed directory entry. For a recorder that publishes a temporary file under its final name, verify the implemented finalization, file-sync, rename and directory-sync sequence and check its error handling. Validate the whole storage path with power loss. [GStreamer segment splitting and finalization](https://gstreamer.freedesktop.org/documentation/multifile/splitmuxsink.html) · [Linux file and directory synchronization](https://man7.org/linux/man-pages/man2/fsync.2.html)

## Test interrupted and completed segments

1. Set limits for lost footage and recovery time. Use bench equipment intended for power-cycle tests, a test device with recoverable data, and an external record of the cut and restore events. Run every production camera and the normal storage workload.
2. Repeat interruptions during an open segment, during rollover and finalization, and after the recorder reports a committed segment. Include the production storage fill condition. Record the observed phase and whether an expected application acknowledgment was issued.
3. After boot, preserve the recovered files and logs before repair or cleanup where possible. Decode the preceding completed segment and the last affected segment. If an incomplete file can only be salvaged by repair, record that separately from a segment usable as recovered.
4. Calculate each stream's loss from the interruption boundary to the last usable pre-cut frame, using an external marker or another common time basis. Report earlier gaps separately. Measure recovery from power return to the first newly recorded segment that can be decoded.

**Illustrative result:** The last usable frame precedes the cut by 2.4 s, and the first verified post-boot segment is available 9.1 s after power returns. With limits of 3 s of tail loss and 12 s to restored recording, those two gates pass. A missing earlier segment that had been acknowledged as committed is a separate failure.

Use the {doc}`storage power-loss procedure </guides/storage/emmc-power-loss-recovery>` for storage-level evidence and {doc}`verify-multi-camera-recording-after-reconnect` for gaps and duplicates around a camera-only interruption.
