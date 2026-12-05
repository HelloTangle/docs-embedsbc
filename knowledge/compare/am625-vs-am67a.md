---
content_updated: "2026-12-05"
---

# TI AM625 vs. AM67A — Choosing Between HMI and Edge Vision

~~~{eval-rst}
.. meta::
   :description: Compare TI AM625 and AM67A for dual-display HMI, camera and ISP pipelines, inference, and Linux SDK qualification.
~~~

The AM625 and AM67A can both run Linux on Cortex-A53 application cores. Pick a candidate based on the data path that dominates the product. For an interface that primarily renders to displays, TI documents AM625 HMI configurations. For multiple camera inputs, image processing and dedicated inference, TI documents the AM67A vision path. [TI AM625 product page](https://www.ti.com/product/AM625) · [TI AM67A product page](https://www.ti.com/product/AM67A)

~~~{figure} https://cdn.embedsbc.com/docs/knowledge/compare/am625-vs-am67a/hmi-vision-workflows.webp
:alt: Two illustrated product workflows, from HMI rendering to display outputs on an AM625 candidate and from image sensor to ISP, inference and application on an AM67A candidate.
:class: engineering-diagram
:target: https://cdn.embedsbc.com/docs/knowledge/compare/am625-vs-am67a/hmi-vision-workflows.webp

Two representative design paths. Verify the board configuration and all outputs that must work at once.
~~~

## Compare the paths you need to qualify

| Decision | AM625 | AM67A |
| --- | --- | --- |
| Primary design fit | HMI, with TI documenting dual-display Full HD configurations | Vision processing, including camera ingest, ISP and inference, plus display capability |
| Display and graphics | Verify the output pair, timings and graphics workload on the exact board | Verify that display and compositing meet requirements alongside the vision workload |
| Camera pipeline | Confirm the sensor, receiver and Linux capture path. Budget any image processing required by the application | TI documents the VPAC vision processing block and ISP. Verify the end-to-end camera count and formats on your design |
| Inference | Benchmark the CPU or external acceleration path selected for the design | TI rates AM67A's dedicated deep-learning accelerators at up to 4 TOPS total. Qualify real model offload and latency |
| Software | Match the AM62x SDK and image to board revision, graphics and display | Match the AM67A-capable SDK release, camera drivers, ISP tuning and inference runtime |

Use exact variant and board limits when designing the interfaces. [TI multi-display HMI design brief](https://www.ti.com/document-viewer/lit/html/SPRADI1)

## Two acceptance scenarios

**Dual-display HMI.** Record the panel interfaces, refresh rates, rendering resolution and UI workload. Exercise both panels together. Log frame pacing and CPU or GPU headroom during animation, and test wake-up and display reconnection if the product needs them.

**Multi-camera inspection.** Record the camera formats, frame rates, exposure modes and channel mapping. Run the required ISP outputs and the production model together. Record per-camera drops and the elapsed time from frame capture to result. Repeat with encoding or display active if required. Use the same unit of output at the application boundary when comparing configurations.

For more detail, see {doc}`/processors/ti/am62x`, {doc}`/processors/ti/am67a` and {doc}`/guides/linux/mipi-csi-2-basics`.

## Write the acceptance result for each workload

| Gate | Pass evidence | Investigate if it fails |
| --- | --- | --- |
| HMI | The required panel mode and refresh rate stay active with the production UI and background traffic. Repeat blanking and wake and retain the mode and error logs. | Separate panel or bridge bring-up from compositor load. Confirm the selected interface and mode before changing application settings. |
| Vision | All required sensors deliver their specified frame counts, and the complete capture-to-result path meets the deadline with encoding or display active. | Isolate CSI routing, ISP processing, input conversion and inference, in that order. Record where rates or frame IDs diverge. |

Set thresholds from the shipping workload. For the HMI branch, use the {doc}`panel, fieldbus and inference checks <industrial-hmi-platform-selection>` to exercise the combined load.
