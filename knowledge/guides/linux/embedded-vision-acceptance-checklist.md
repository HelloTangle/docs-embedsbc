---
content_updated: "2026-12-09"
---

# Embedded Vision Pipeline Acceptance Checklist

~~~{eval-rst}
.. meta::
   :description: Verify camera routes, image correctness, throughput, latency and long-run behavior using a downloadable vision acceptance record.
~~~

An embedded vision release passes when every required output reaches its intended consumer correctly and on time on the shipping image. Start with the actual board, sensor modes, DTB, ISP tuning, runtime and model version. Download the {download}`vision acceptance CSV <templates/vision-pipeline-acceptance.csv>` and set limits before testing.

When comparing architectures before board selection, use the {doc}`camera SoC selection guide </compare/camera-soc-vs-general-purpose-soc>` to choose the candidate pipelines for these tests.

~~~{figure} https://cdn.embedsbc.com/docs/knowledge/guides/linux/embedded-vision-acceptance-checklist/vision-acceptance-flow.webp
:alt: Qualify the production camera pipeline from correct routing and images through concurrent load and long-run recovery.
:class: engineering-diagram
~~~

| Gate | Measure on the target | Pass evidence |
| --- | --- | --- |
| Routing and image correctness | Sensor identity, active route, memory format and a controlled image pattern | Every output carries its intended source and format |
| Concurrent performance | Offered frames, intended sampling, valid outputs and per-stage loss | Production streams meet their stated rate and loss limits together |
| Timing | Capture timestamp source, result-ready timestamp and matching IDs | End-to-end latency and deadline misses meet the stated limits |
| Sustained operation | Queue age, input power, temperatures, drops and failures during the specified run | No unbounded growth, and throughput and thermal limits are met |
| Recovery | Restart or disconnect the required component on recoverable test hardware | The pipeline restores the intended routes and produces a correct result within the allowed time |

Keep the test conditions and actual evidence with the record. Distinguish planned frame sampling, late results and missing records. Validate the output with display, encoding and inference active when they are part of the production design. A single-stream test serves as a useful baseline before adding concurrent work.

## Check concurrent recording and recovery

Choose between {doc}`single-stream and full-pipeline restart </compare/camera-reconnect-stream-vs-pipeline>`, then use {doc}`verify-multi-camera-recording-after-reconnect` to reconcile saved segments with the capture log.

Use {doc}`validate-concurrent-camera-capture-encoding-inference` to add outputs one at a time and locate the first stage to fail. Set the pairing policy with {doc}`hardware-trigger-vs-timestamp-matching` before measuring synchronized recovery.

| Gate | Test condition | Evidence to retain |
| --- | --- | --- |
| All cameras recording | Enable every production camera and recorder, with required inference and display active. | Per-stream captured and retained frames, allowed drops, queue age and recording continuity over the stated run. |
| First correct frame | Interrupt one stream using a method supported by the test hardware, then restore it. | Restore event, time to the first correctly identified frame and whether unaffected cameras stayed within limits. |
| First valid paired set | Continue the normal pairing rule after the interrupted stream returns. | First complete set within tolerance, time from restore, timestamp source, and unmatched or rejected frames during the recovery window. |

For a synchronized application, record the first correct frame and the first valid paired set as separate events. Repeat the test under production load. Use the {doc}`camera interface comparison </compare/mipi-csi-2-vs-usb-vs-gige-cameras>` to choose which cable, controller or network interruption to exercise on the bench.

Start with {doc}`mipi-csi-2-basics` and {doc}`v4l2-media-graph` for capture. Follow {doc}`diagnose-camera-dropped-frames` and {doc}`size-embedded-vision-buffers` for loss and backlog. Use {doc}`camera-timestamp-skew` when two streams need a common timing basis.
