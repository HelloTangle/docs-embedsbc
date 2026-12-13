---
content_updated: "2026-12-13"
soc_updated: "2026-12-13"
soc_summary: "Three CSI-2 receivers and up to four inference engines with a combined 32 TOPS rating."
---

# TI AM69A for Multi-Camera Edge AI

~~~{eval-rst}
.. meta::
   :description: TI AM69A specifications and block diagram, with a 12-camera example covering CSI-2, dual vision processors, 32 TOPS scheduling and Linux verification.
~~~

TI's AM69A combines three CSI-2 receivers, up to two vision processing accelerators and up to four deep-learning accelerators. Its **32 TOPS** figure is the aggregate of four engines rated at up to 8 TOPS each. A design with many independent streams can distribute work across engines if the runtime exposes that scheduling option. [TI AM69A specifications](https://www.ti.com/product/AM69A)

~~~{figure} https://cdn.embedsbc.com/docs/knowledge/processors/ti/am69a/official-block-diagram.webp
:alt: AM69A architecture with two application CPU clusters, four matrix accelerators, two vision processors and three CSI receive interfaces.
:class: soc-architecture
:target: https://cdn.embedsbc.com/docs/knowledge/processors/ti/am69a/official-block-diagram.webp

Follow the input, processing and memory blocks independently when allocating streams. [TI AM69A data sheet, Figure 3-1](https://www.ti.com/lit/ds/symlink/am69a.pdf#page=4).
~~~

## AM69A hardware resources

| Subsystem | TI specification | Allocation question |
| --- | --- | --- |
| Application CPU | Up to eight Cortex-A72 cores at up to 2 GHz | Which threads handle capture callbacks, postprocessing and storage? |
| Deep learning | Up to four 8 TOPS accelerators | Can the runtime place independent model instances on distinct engines? |
| Sensor links | Three four-lane CSI-2 receivers at up to 2.5 Gbit/s per lane | Which cameras share a link and reset domain? |
| Image processing | Up to two VPACs with ISP, lens correction and scaling | Which streams need RAW development and which arrive as YUV? |
| Codec | Two H.264/H.265 codec modules, each listed up to 4K60 | How many concurrent sessions does the selected software support? |
| Memory | Up to four 32-bit LPDDR4 interfaces at 4266 MT/s, inline ECC capability | Which interfaces are populated and how much bandwidth remains under load? |

[TI AM69A hardware details](https://www.ti.com/lit/ds/symlink/am69a.pdf) · [Linux and Edge AI SDK](https://www.ti.com/tool/PROCESSOR-SDK-AM69A)

## How would twelve cameras share four accelerators?

Assume twelve 1080p30 cameras with four streams on each CSI receiver. The application records every frame and runs inference on every third frame. The system must handle **360 captured frames and 120 inference requests per second**. This is a proposed workload for validation.

| Resource | Illustrative distribution | Test for imbalance |
| --- | --- | --- |
| Three receivers | Four RAW12 streams per receiver, about 2.99 Gbit/s active payload each receiver | Check sequence gaps and link errors per virtual channel. |
| Two vision processors | Six streams per processor, about 373.25 million active pixels/s each | Confirm simultaneous contexts, tuning, HDR exposures and scaler load. |
| Four inference engines | Three cameras per engine, 30 requests/s each | Record queue wait, execution time and p95 result age separately. |

For a serialized worker serving three cameras, average service time must stay below 33.3 ms per request to leave margin. If three requests arrive together and each takes 25 ms, the last result takes at least **75 ms** from that burst's arrival. A 60 ms result deadline would fail despite adequate average capacity.

Keep synchronized capture where required. If the application allows it, select a different frame phase for each stream's inference job. For synchronized analytics, preserve the frame group and measure when the last result becomes available.

## Verify the deployed schedule

For smaller systems, the {doc}`four-camera comparison </compare/am67a-vs-am68a-vs-am69a>` shows when additional inference engines can shorten the wait for the last result.

Log the receiver, virtual channel, frame sequence, engine assignment and completion time. Run one stream, one receiver group and finally all groups with recording active. If one engine backs up, compare the cost of the assigned graphs and any CPU fallback before redistributing work. Repeat after reconnecting a camera to catch stale frames.

Use {doc}`AM68A <am68a>` for a two-receiver alternative, the {doc}`DDR traffic guide </guides/linux/ddr-bandwidth-embedded-vision>` for memory passes and the {doc}`sustained vision test </guides/linux/validate-sustained-embedded-vision-performance>` for long runs.
