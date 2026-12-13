---
content_updated: "2026-12-13"
---

# TI AM67A vs. AM68A vs. AM69A for Multi-Camera Vision

~~~{eval-rst}
.. meta::
   :description: Compare TI AM67A, AM68A and AM69A camera inputs, inference engines and DDR interfaces with a four-camera RAW12 routing and timing example.
~~~

For four independent CSI-2 camera connections, start with **AM67A**. It has four receivers. **AM68A** fits a design that can combine the cameras onto two links and needs more inference throughput. **AM69A** is the candidate for several concurrent models or heavier image processing, provided the software can distribute the work.

~~~{figure} https://cdn.embedsbc.com/docs/knowledge/compare/am67a-vs-am68a-vs-am69a/camera-routes.webp
:alt: Four cameras connect directly to AM67A, in two pairs to AM68A, or as one pair and two direct links to AM69A.
:class: engineering-diagram
:target: https://cdn.embedsbc.com/docs/knowledge/compare/am67a-vs-am68a-vs-am69a/camera-routes.webp

Example receiver assignments for four active cameras. Each grouped link requires compatible aggregation hardware and stream routing.
~~~

## What changes between the three processors?

| Resource | AM67A | AM68A | AM69A |
| --- | --- | --- | --- |
| Application cores | 4 × Cortex-A53 | Up to 2 × Cortex-A72 | Up to 8 × Cortex-A72 |
| CSI-2 receivers | 4 × four lanes | 2 × four lanes | 3 × four lanes |
| Published accelerator peak | 2 × 2 TOPS | 8 TOPS | Up to 4 × 8 TOPS |
| Vision processing | VPAC3L with RGB-IR support | VPAC with ISP | Up to two VPACs with ISP |
| LPDDR4 interfaces | 1 × 32-bit | 2 × 32-bit | Up to 4 × 32-bit |
| First design question | Can the board expose all four inputs? | Can each pair share a link and recover independently? | Can the runtime balance simultaneous jobs? |

The table counts physical receiver blocks. The number of streams depends on virtual channels, sensor formats, processing contexts and driver support. Compare the functional diagrams in the [AM67A data sheet](https://www.ti.com/lit/ds/symlink/am67a.pdf), [AM68A data sheet](https://www.ti.com/lit/ds/symlink/am68a.pdf) and [AM69A data sheet](https://www.ti.com/lit/ds/symlink/am69a.pdf).

## Will four 1080p60 cameras fit?

Assume four sensors delivering packed RAW12 at 1920 × 1080 and 60 fps. One sensor generates **1.493 Gbit/s** of active image data. The four together generate 5.972 Gbit/s. Changing the cable layout redistributes that traffic across receivers.

| Proposed layout | Busiest link | Payload per lane with two active lanes |
| --- | ---: | ---: |
| Four direct links | 1.493 Gbit/s | 0.746 Gbit/s |
| Two aggregated pairs | 2.986 Gbit/s | 1.493 Gbit/s |
| One pair and two direct links | 2.986 Gbit/s | 1.493 Gbit/s |

A two-lane link running at 1.5 Gbit/s per lane would have less than 0.5% headroom for a pair before packet overhead. Check the actual line schedule and aggregation overhead. If the design permits four lanes, the pair's average active payload falls to 0.746 Gbit/s per lane. Verify the {doc}`receiver and virtual-channel mapping </guides/linux/csi2-virtual-channels>` for each connection.

After reception, the image processors still face about **498 million active pixels per second**. Ask for the exact RAW-to-YUV mode with all four streams active. If the cameras provide processed YUV instead, recalculate the link payload for that pixel format.

## When does more inference capacity help?

Suppose each camera needs 15 results per second. A single serialized worker must complete 60 jobs per second, leaving an average of 16.7 ms per job before allowing for overhead. If four synchronized jobs arrive together and each takes 12 ms, the fourth completes at 48 ms. A 40 ms group deadline fails even though the average rate fits.

Test the compiled graph on one engine first. Then run independent contexts where supported and record the time when the last result in each group arrives. If the delay occurs before submission, inspect scaling and CPU preprocessing. If it occurs after dispatch, compare engine occupancy and shared memory traffic.

## What should decide the shortlist?

- **AM67A** deserves the first prototype when four direct routes remove external aggregation components. Confirm the selected derivative's graphics capability if the system also renders a UI.
- **AM68A** deserves a trial when the two-link topology already exists and one model dominates execution time. Check how a reset on a shared link affects both cameras.
- **AM69A** merits the additional integration work when measurements show parallel jobs or image processing are the limiting stages. Repeat with recording active and one camera reconnecting.

Record the same output quality, missed-frame count, result age and energy per accepted result for each candidate. See the {doc}`AM67A </processors/ti/am67a>`, {doc}`AM68A </processors/ti/am68a>` and {doc}`AM69A </processors/ti/am69a>` profiles and the {doc}`concurrent capture test </guides/linux/validate-concurrent-camera-capture-encoding-inference>`.
