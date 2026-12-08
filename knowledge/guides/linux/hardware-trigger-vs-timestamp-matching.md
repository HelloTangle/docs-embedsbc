---
content_updated: "2026-12-08"
---

# Hardware Trigger vs. Timestamp Matching for Multi-Camera Systems

~~~{eval-rst}
.. meta::
   :description: Choose a camera synchronization method, budget exposure skew, reject uncertain frame pairs and verify recovery on embedded Linux.
~~~

Use hardware triggering when the application requires exposures to begin in a controlled relationship and the cameras expose compatible trigger inputs. Use timestamp matching when independently captured frames are acceptable within a defined tolerance. A shared trigger coordinates capture. Matching assigns captured frames to the same observation. Many systems use both.

~~~{figure} https://cdn.embedsbc.com/docs/knowledge/guides/linux/hardware-trigger-vs-timestamp-matching/trigger-and-match-timing.webp
:alt: Two timing panels show a shared trigger followed by slightly offset exposure windows and independent frames evaluated against a bounded matching window.
:class: engineering-diagram

In the first panel, both exposures follow a shared trigger and have a measurable offset. In the second, one candidate is inside the allowed window and a later frame is outside it. The drawing is illustrative.
~~~

## Choose the timing method

| Requirement | Method | Evidence needed |
| --- | --- | --- |
| The same moving object must be observed at nearly the same instant | Distribute a shared hardware trigger, or qualify scheduled acquisition supported by the cameras. | Measure the trigger-to-exposure delay on each path and the exposure skew under production settings. |
| A small difference in capture time is acceptable | Match capture timestamps in a common clock domain using an explicit tolerance. | Confirm event semantics, clock error, unmatched rate and maximum age at delivery. |
| A missed frame must never shift later associations | Match by reliable common trigger ID when available. Otherwise use bounded one-to-one pairing and leave gaps unmatched. | Deliberately omit or delay a frame on a bench and check the next valid pairs. |
| Corresponding rows or an overlapping exposure interval matter | Include shutter type, row time and integration time in the test. | A common trigger can still yield different exposure intervals. Check the region used by the application. |

PTP can provide a common time base where supported. The clock setup and the action that starts acquisition are separate parts of the design. On V4L2 capture, record the timestamp flags and event source, and use an optical marker or a camera exposure output when the timestamp event is insufficient. Rolling-shutter rows start at different times during a frame. [Linux V4L2 buffer timestamps](https://docs.kernel.org/userspace-api/media/v4l/buffer.html) · [Rolling-shutter synchronization study](https://arxiv.org/abs/1902.11084)

## Set a match window and an ambiguity rule

Suppose the application permits **1.0 ms** of exposure-start skew. If the combined clock mapping and timestamp-event uncertainty is bounded by **0.2 ms**, accept a measured absolute offset of at most **0.8 ms**. A measured offset of 0.6 ms fits this budget. A measured 0.9 ms does not establish that the 1.0 ms limit was met. This illustration assumes timestamps for the same type of event and a bounded worst-case uncertainty.

Consume each frame at most once. Hold candidates for a stated time to allow reordering, cap their age, and report unmatched and ambiguous cases. If two candidates fall inside the window and identity cannot be resolved, mark the pair ambiguous. Only compute exposure skew for valid pairs with an established exposure timing basis. Use the {doc}`paired-frame measurement guide <camera-timestamp-skew>` for timestamp collection and the downloadable run record.

## Verify recovery as a new timing segment

Interrupt one stream on the bench and continue recording the other. Invalidate pending candidates from the interrupted segment. After restore, confirm stream identity and clock lock, where applicable, before accepting a new pair. Report signed bias, absolute skew percentiles and maximum, unmatched frames by source, ambiguities, and time to the first valid synchronized set. Keep the matching tolerance and hold time with those results. Record the recovery gate in the {doc}`vision acceptance checklist <embedded-vision-acceptance-checklist>`.
