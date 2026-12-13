---
content_updated: "2026-12-07"
---

# Sizing Buffers and Backpressure in Embedded Vision Pipelines

~~~{eval-rst}
.. meta::
   :description: Estimate queue occupancy and memory use, choose a backpressure policy and verify latency under both bursts and sustained overload.
~~~

A queue absorbs short bursts by holding work until the consumer catches up. If arrivals remain faster than completions, every finite queue eventually fills. Size it for the intended burst, then decide what the pipeline does when it reaches the limit.

~~~{figure} https://cdn.embedsbc.com/docs/knowledge/guides/linux/size-embedded-vision-buffers/vision-queue-budget.webp
:alt: Compare incoming frames and completed work to determine queue growth, then apply an explicit overflow policy.
:class: engineering-diagram
~~~

| Choice | Use it where | Acceptance evidence |
| --- | --- | --- |
| Block the producer | The source can slow down without violating a requirement | No unexpected upstream loss and a bounded recovery time |
| Drop the newest frame | The accepted work must retain its order and older frames remain useful | Logged drop count and acceptable age of completed results |
| Drop or replace the oldest queued frame | Freshness matters more than processing every frame | Bounded age at output and a visible skip reason |
| Reduce the sampling rate | The workload allows a lower rate before expensive processing | A stated selection policy, required accuracy and valid sustained output |

## Budget occupancy and memory together

Six tightly packed 1080p NV12 buffers occupy about 17.8 MiB. Increasing the pool to twelve doubles that allocation. At a fixed frame rate with the same readers and writers, the steady transfer rate can stay constant. Include the pool in the {doc}`RAM estimate </guides/edge-ai/estimate-ram-edge-ai>` and count full-frame passes in the {doc}`DDR calculation <ddr-bandwidth-embedded-vision>`.

In an illustrative constant-rate case, 30 frames/s arrive and the consumer completes 25 frames/s. The queue grows by 5 frames/s, so 20 free slots absorb about **4 seconds** before filling. A backlog of 20 frames ahead of an item at that fixed service rate implies roughly **0.8 s of waiting** before its own processing, assuming a FIFO without drops or priority changes.

Use actual per-plane allocation sizes, including stride and padding, when estimating allocated memory. Track buffers held by the driver, queued in userspace and retained by devices. Shared references can keep storage pinned. Count shared backing allocations once, and count real copies separately. [Linux DMA buffer sharing](https://docs.kernel.org/driver-api/dma-buf.html)

Measure supported queue depth, oldest item age, drops, valid throughput and end-to-end delay under burst and sustained load. See {doc}`diagnose-camera-dropped-frames` for sequence tracking and {doc}`/guides/edge-ai/benchmark-an-npu` for inference timing.
