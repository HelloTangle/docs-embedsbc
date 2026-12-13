---
content_updated: "2026-12-13"
soc_updated: "2026-12-13"
soc_summary: "Two CSI-2 receivers, a vision processor and an 8 TOPS accelerator for multi-camera designs."
---

# TI AM68A Vision Processor

~~~{eval-rst}
.. meta::
   :description: TI AM68A specifications, 8 TOPS accelerator, two CSI-2 receivers and an eight-camera bandwidth example with Linux capture and ISP checks.
~~~

The AM68A combines up to two Cortex-A72 cores with an 8 TOPS deep-learning accelerator and a vision processor. TI positions it for one to eight cameras. The chip has two four-lane CSI-2 receivers, so an eight-camera design needs a way to combine streams before they reach the receivers. [TI AM68A product specifications](https://www.ti.com/product/AM68A)

~~~{figure} https://cdn.embedsbc.com/docs/knowledge/processors/ti/am68a/official-block-diagram.webp
:alt: TI AM68A functional diagram with two application cores, C7x processing, a matrix accelerator, VPAC, two CSI receivers and two LPDDR4 interfaces.
:class: soc-architecture
:target: https://cdn.embedsbc.com/docs/knowledge/processors/ti/am68a/official-block-diagram.webp

The two CSI RX blocks receive camera traffic. CSI TX blocks carry traffic out. [TI AM68A data sheet, Figure 3-1](https://www.ti.com/lit/ds/symlink/am68a.pdf#page=4).
~~~

## AM68A specifications

| Function | Published capability | Check on the target |
| --- | --- | --- |
| Application processing | Up to two Cortex-A72 cores at up to 2 GHz | Profile preprocessing, tracking and storage threads while all sensors run. |
| Inference | C7x processing with a matrix accelerator, up to 8 TOPS | Inspect which operators execute on the accelerator. |
| Imaging | VPAC with ISP and vision assist functions | Confirm the supported input format, tuning and number of concurrent contexts. |
| Camera transport | Two CSI-2 RX interfaces, up to four lanes each at 2.5 Gbit/s per lane | Map each source to a receiver, virtual channel and capture node. |
| Memory and expansion | Two 32-bit LPDDR4 interfaces with inline ECC capability, PCIe Gen3 up to four lanes | Verify fitted memory, routing and actual link training. |
| Video | H.264 and H.265 hardware codec with a published 4K60 headline | Request a supported multi-session configuration for the required codec and profile. |

[AM68A device features and data sheet](https://www.ti.com/lit/ds/symlink/am68a.pdf)

## Can two receivers carry eight 1080p30 cameras?

Assume four synchronized cameras per receiver. Each sends packed 1920 × 1080 RAW12 at 30 fps. The active payload per receiver is **4 × 1920 × 1080 × 30 × 12 = 2.986 Gbit/s**. This averages 0.746 Gbit/s per lane across four lanes. At 16 bits per pixel for YUV422, the same group needs 3.981 Gbit/s.

Both estimates fit below a four-lane link's nominal 10 Gbit/s capacity at the maximum rate. Check packet overhead, actual sensor line timing, burst overlap and the aggregator's output speed. A two-lane board route changes the calculation. The eight images also require a processing plan after reception.

| Mapping to validate | Receiver 0 | Receiver 1 |
| --- | --- | --- |
| Illustrative camera group | A through D | E through H |
| Proposed virtual channels | 0 through 3 | 0 through 3 |
| Evidence | Four distinct counters and timestamps | Four distinct counters and timestamps |

Receiver identity is part of the stream key. A restart of channel 0 on receiver 1 must leave channel 0 on receiver 0 intact. See {doc}`CSI-2 virtual channels </guides/linux/csi2-virtual-channels>`.

## Linux acceptance sequence

Use the {doc}`AM67A, AM68A and AM69A comparison </compare/am67a-vs-am68a-vs-am69a>` to decide whether pairing cameras on each link leaves enough timing margin.

Start with the exact SDK release and record the enabled sensor drivers, receiver routes, ISP tuning files and model compiler. Capture one stream on each receiver, then bring up all virtual channels. Add ISP processing, inference and recording in that order. At each step, compare per-stream frame counts and the oldest pending frame. Check for CPU saturation if capture succeeds but results arrive late.

Review the software deliverables linked from [TI's AM68A resources](https://www.ti.com/product/AM68A#software-development). Compare {doc}`AM67A <am67a>` for smaller designs and {doc}`AM69A <am69a>` when a third receiver or more parallel inference resources are required.
