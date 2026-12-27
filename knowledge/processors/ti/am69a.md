---
content_updated: "2026-12-27"
soc_updated: "2026-12-13"
soc_summary: "AM69A98 and AM69A78 share three CSI-2 receivers and 32 TOPS of peak inference. Compare graphics support and multi-camera scheduling."
---

(ti-am69a-for-multi-camera-edge-ai)=
# TI AM69A Specifications, Block Diagram and Edge AI Performance

~~~{eval-rst}
.. meta::
   :description: Compare AM69A98 and AM69A78 graphics, 32 TOPS inference and CSI-2 inputs. Use a 12-camera example to budget ISP load, recording and result latency.
~~~

The **TI AM69A** has eight Cortex-A72 cores, three CSI-2 receivers and four deep-learning accelerators rated at up to 8 TOPS each. **AM69A98** includes a 3D GPU. **AM69A78** keeps the same 32 TOPS inference rating but omits the GPU. Check the renderer first if the system must show an accelerated operator interface while it processes cameras.

## AM69A98 vs. AM69A78

| Resource | AM69A98 | AM69A78 |
| --- | --- | --- |
| Application CPU | 8 × Cortex-A72 up to 2 GHz | Same |
| 3D graphics | IMG BXS-4-64 up to 800 MHz | No integrated 3D GPU |
| Deep learning | 4 × C7 DSP with MMA, 32 TOPS total peak | Same |
| Imaging | Two VPACs and a depth and motion accelerator | Same |
| Display subsystem | Two DSI transmitters, eDP and parallel DPI | Same |

A display controller can scan out a finished image even when a 3D GPU is absent. On AM69A78, measure the CPU and memory cost of drawing overlays together with capture and inference. If the application requires hardware 3D rendering, start with AM69A98 and verify the graphics driver on the intended Linux image.

[TI AM69x data sheet, device comparison, Table 4-1](https://www.ti.com/lit/ds/symlink/am69a.pdf#page=6) · [TI AM69A overview](https://www.ti.com/product/AM69A)

## AM69A functional block diagram

~~~{figure} https://cdn.embedsbc.com/docs/knowledge/processors/ti/am69a/official-block-diagram.webp
:alt: AM69A architecture with two application CPU clusters, four matrix accelerators, two vision processors and three CSI receive interfaces.
:class: soc-architecture
:target: https://cdn.embedsbc.com/docs/knowledge/processors/ti/am69a/official-block-diagram.webp

[TI AM69x data sheet, Figure 3-1](https://www.ti.com/lit/ds/symlink/am69a.pdf#page=4). The family diagram includes the GPU present on AM69A98. Trace each camera from its receiver through image processing to memory before assigning an inference engine.
~~~

## AM69A hardware resources

| Subsystem | TI specification | Allocation question |
| --- | --- | --- |
| Application CPU | Two clusters of four Cortex-A72 cores | Which threads handle capture callbacks, postprocessing and storage? |
| Real-time control | Two dual-core R5F subsystems for device management and multimedia control | Which functions does the supplied firmware expose to the application? |
| Deep learning | Up to four 8 TOPS accelerators | Can the runtime place independent model instances on distinct engines? |
| Sensor links | Three four-lane CSI-2 receivers at up to 2.5 Gbit/s per lane | Which cameras share a link and reset domain? |
| Image processing | Two VPACs with ISP, lens correction and scaling. TI lists 480 Mpixel/s for the ISP. | Which streams need RAW processing, multiple exposures or scaling? |
| Codec | Two H.264/H.265 codec modules, each listed up to 4K60 | How many concurrent sessions does the selected software support? |
| Memory | Up to four 32-bit LPDDR4 interfaces at 4266 MT/s with inline ECC capability | Which interfaces are populated, starting at DDRSS0, and what traffic remains during recording? |

**Firmware limits matter.** TI reserves both R5F subsystems and the C7/MMA engines for TI-provided code. Plan to deploy supported models through the SDK. A custom model can use the accelerator through the runtime, but a design that needs its own real-time firmware must identify a separate supported execution target. See [Table 4-1, notes 11 and 12](https://www.ti.com/lit/ds/symlink/am69a.pdf#page=8).

For a recorder with network uplinks, map PCIe, USB 3, SGMII and DisplayPort together. These interfaces share 16 SerDes lanes. Check the permitted lane groups and the carrier connections before counting available ports. [TI memory and SerDes constraints, notes 4 and 5](https://www.ti.com/lit/ds/symlink/am69a.pdf#page=7)

## How would twelve cameras share four accelerators?

Suppose twelve 1920 × 1080 RAW12 cameras each deliver 30 frames/s. Three aggregators each send four streams on distinct {doc}`CSI-2 virtual channels </guides/linux/csi2-virtual-channels>` to one receiver. The application records every frame and runs inference on every third frame. That means **360 captured frames and 120 inference requests per second**. This is a sizing example. The exact sensor, aggregator, driver and SDK combination still needs a board test.

| Resource | Illustrative distribution | Test for imbalance |
| --- | --- | --- |
| Three receivers | Four RAW12 streams per receiver, about 2.99 Gbit/s active payload each receiver | Check sequence gaps and link errors per virtual channel. |
| Two vision processors | Six streams per processor, about 373.25 million active pixels/s each | Confirm simultaneous contexts, tuning, HDR exposures and scaler load. |
| Two encoders | Six 1080p30 streams per module, 373.25 million active pixels/s each | Confirm simultaneous session count, codec profile, buffer sizes and sustained frame retention. |
| Four inference engines | Three cameras per engine, 30 requests/s each if the runtime distributes work evenly | Record queue wait, execution time and p95 result age separately. |

**Where can this design fail?** Each receiver carries 4 × 1920 × 1080 × 30 × 12 ≈ 2.99 Gbit/s before packet overhead. If one ISP has to process eight streams instead of six, its active input rises to **497.66 Mpixel/s**. That exceeds the published 480 Mpixel/s figure even before other processing costs. Check the supported routes before assuming that two ISPs can split the load evenly. The [TI feature summary](https://www.ti.com/lit/ds/symlink/am69a.pdf#page=1) gives silicon limits. Session counts and supported modes depend on software.

**Why can 120 requests/s still miss a deadline?** A serialized worker handling 30 requests/s needs an average service time below 33.3 ms for headroom. If three requests arrive together and each takes 25 ms, the last result takes at least **75 ms** from arrival. A 60 ms result deadline would fail despite adequate average capacity.

Keep synchronized capture where required. If the application allows it, select a different frame phase for each stream's inference job. For synchronized analytics, preserve the frame group and measure when the last result becomes available.

## Verify the deployed schedule

Start with the [AM69A Linux SDK overview](https://software-dl.ti.com/jacinto7/esd/processor-sdk-linux-edgeai/AM69A/latest/exports/docs/common/sdk_overview.html). Record the SDK release, camera drivers, model artifacts, runtime and input shape. Use the same input sequence for each run.

| Test stage | Evidence to keep | Investigate if it fails |
| --- | --- | --- |
| One receiver, four sources | Route and sequence count for every virtual channel | Missing or duplicated channel mappings |
| All receivers with recording | Per-stream captured and encoded frame counts, queue depth and write stalls | ISP imbalance, codec session limits or storage backpressure |
| Add inference, then reconnect a camera | Runtime placement, p95 and worst result age, first fresh frame from the recovered source | Host fallback, uneven queues or stale buffers after recovery |

For smaller systems, the {doc}`four-camera comparison </compare/am67a-vs-am68a-vs-am69a>` shows when additional inference engines can shorten the wait for the last result.

Use a common clock to measure from capture to result. For a synchronized group, report the time of the last result and count incomplete groups separately. Follow the {doc}`concurrent capture, encoding and inference procedure </guides/linux/validate-concurrent-camera-capture-encoding-inference>` to isolate the first stage that misses its target.

Use {doc}`AM68A <am68a>` for a two-receiver alternative, the {doc}`DDR traffic guide </guides/linux/ddr-bandwidth-embedded-vision>` for memory passes and the {doc}`sustained vision test </guides/linux/validate-sustained-embedded-vision-performance>` for long runs.
