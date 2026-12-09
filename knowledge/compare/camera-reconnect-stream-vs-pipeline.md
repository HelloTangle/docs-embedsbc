---
content_updated: "2026-12-09"
---

# Camera Reconnect: Restart One Stream or the Entire Pipeline?

~~~{eval-rst}
.. meta::
   :description: Choose a restart boundary for multi-camera recovery and measure the impact on recording, shared buffers and synchronized frame sets.
~~~

Start with a per-stream restart when the failed input can be detached without resetting a shared receiver, buffer pool or downstream state. Rebuild the complete pipeline when shared resources cannot be recovered independently or the application requires a fresh synchronized session. Decide what constitutes successful recovery before enabling automatic retries.

~~~{figure} https://cdn.embedsbc.com/docs/knowledge/compare/camera-reconnect-stream-vs-pipeline/camera-restart-boundaries.webp
:alt: Two recovery paths show a single stream being stopped and reattached, or all streams being rebuilt together.
:class: engineering-diagram
~~~

## Compare the restart boundaries

| Decision | Restart the failed stream | Rebuild the complete pipeline |
| --- | --- | --- |
| Shared resources | Keep only if the receiver, ISP route and pool allow independent teardown. | Reinitialize shared media routes and buffers in a known order. |
| Unaffected cameras | Keep their capture and recording active. Measure real continuity. | Expect downtime on all paths. Measure it against their allowed outage. |
| Recording | Close or mark the affected segment, then start a verified recording epoch. | Account for every open segment. Reopen outputs after capture is stable. |
| Synchronization | Reject pending pairs from the interrupted stream and requalify its clock. | Reset pairing for all streams and start a clean epoch. |
| Escalation | Bound retries and escalate if the route stays invalid or the problem spreads. | Bound total recovery time and preserve logs across retries. |

Stopping a V4L2 stream removes its queued buffers. Requeue the buffers required by the restarted stream before calling stream-on again. If buffers are shared, account for outstanding consumers before releasing the pool. Reapply the media links and formats needed by the affected route. [Linux V4L2 STREAMON and STREAMOFF](https://docs.kernel.org/userspace-api/media/v4l/vidioc-streamon.html) · [Linux DMA buffer sharing](https://docs.kernel.org/driver-api/dma-buf.html)

## Test both with the same interruption

On a bench, interrupt Camera B while both cameras record. For each policy, capture the same milestones from the restore event: first validated B frame, first segment that can be decoded, and first valid A/B pair. Check Camera A for gaps, duplicates and extra downtime. An illustrative requirement might allow a 2 s interruption on B but zero loss on A. A full rebuild that interrupts A cannot pass that requirement, even if B returns before its deadline.

Use the {doc}`recording continuity procedure </guides/linux/verify-multi-camera-recording-after-reconnect>` to inspect the saved output and the {doc}`trigger and pairing guide </guides/linux/hardware-trigger-vs-timestamp-matching>` to reset the matching window safely.
