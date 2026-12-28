---
content_updated: "2026-12-28"
soc_updated: "2026-12-12"
soc_summary: "Embedded x86 APUs with Zen 5 cores, integrated Radeon graphics and up to 50 NPU TOPS."
---

(amd-ryzen-ai-embedded-x100-series-socs)=
# AMD Ryzen AI Embedded X100: X199 vs. X188 Specifications

~~~{eval-rst}
.. meta::
   :description: Compare X199, X199i, X188 and X188i CPU cores, GPU units, NPU TOPS and junction limits. Check PCIe routing, cooling and Linux inference on the target board.
~~~

The **AMD Ryzen AI Embedded X100** family combines x86 CPU cores, integrated graphics and a neural processing unit (NPU). The X199 pair has 16 CPU cores and 40 graphics compute units. The X188 pair has 12 cores and 32 graphics compute units. All four parts list the same **50 TOPS NPU peak**. For a camera pipeline, find out whether preprocessing, inference or graphics limits the frame rate before choosing the larger part.

## Compare representative processor SKUs

| Processor | Cores / threads | CPU base → max | GPU units | Junction range |
| --- | ---: | --- | ---: | --- |
| [X199](https://www.amd.com/en/products/embedded/ryzen-ai/x100-series/ryzen-ai-embedded-x199.html) | 16 / 32 | 3.0 → 5.1 GHz | 40 | 0 to 105°C |
| [X199i](https://www.amd.com/en/products/embedded/ryzen-ai/x100-series/ryzen-ai-embedded-x199i.html) | 16 / 32 | 3.0 → 5.1 GHz | 40 | −40 to 105°C |
| [X188](https://www.amd.com/en/products/embedded/ryzen-ai/x100-series/ryzen-ai-embedded-x188.html) | 12 / 24 | 3.2 → 5.0 GHz | 32 | 0 to 105°C |
| [X188i](https://www.amd.com/en/products/embedded/ryzen-ai/x100-series/ryzen-ai-embedded-x188i.html) | 12 / 24 | 3.2 → 5.0 GHz | 32 | −40 to 105°C |

**What does the i suffix change?** For these pairs, AMD specifies a lower minimum junction temperature on the industrial variants. Qualify the memory, regulators, connectors and cooling separately. A processor junction rating cannot establish the ambient range of an enclosed system.

## Is X100 rated at 50 or 126 TOPS?

AMD lists up to **126 system TOPS** for the [X100 family](https://www.amd.com/en/products/embedded/ryzen-ai.html) and up to **50 NPU TOPS** on the individual processor pages. Use the NPU figure when screening an NPU-only workload. The system figure cannot predict how quickly one model will finish on that engine.

Consider a hypothetical 30 fps inspection stream with a 33.3 ms response deadline. If preprocessing takes 14 ms, NPU execution 11 ms and postprocessing 12 ms in series, one frame takes **37 ms** before queueing. Overlapping stages across frames can improve throughput while the individual frame still misses its deadline. Measure capture-to-result time as well as completed results per second.

## APU architecture

~~~{figure} https://cdn.embedsbc.com/docs/knowledge/processors/amd/ryzen-ai-embedded-x100/official-apu-architecture.webp
:alt: AMD X100 functional diagram showing CPU, GPU, NPU and multimedia blocks connected through Infinity Fabric to unified memory and a last-level cache.
:class: soc-architecture
:target: https://cdn.embedsbc.com/docs/knowledge/processors/amd/ryzen-ai-embedded-x100/official-apu-architecture.webp

AMD's functional overview shows the 16-core configuration. Use the SKU table above for model-specific CPU and graphics counts. [AMD X100 architecture infographic](https://www.amd.com/content/dam/amd/en/documents/products/embedded/ryzen/ryzen-ai-embedded-x86-physical-ai-infographic.pdf).
~~~

### What shares memory during a vision workload?

| Resource | Published X100 specifications for the four parts above | What to verify |
| --- | --- | --- |
| CPU and cache | 16 MB L2 on X199 variants, 12 MB on X188 variants, 64 MB L3 on both pairs | Time the busiest preprocessing thread and inspect CPU fallback. |
| Graphics | Up to 2.9 GHz on the X199 pair and 2.8 GHz on the X188 pair | Measure inference with preview enabled and disabled at the same camera rate. |
| System memory | Eight-channel LPDDR5X-8533 controller with link ECC | Check fitted capacity, trained rate and the protection required across the complete memory path. |
| Media and display | Up to 4K60 hardware video encode/decode and a separate single-display maximum of 7680 × 4320 at 60 Hz | Verify the actual codec, profile, stream count and simultaneous outputs. |
| Expansion | 16 PCIe Gen4 lanes | Trace the host ports through connectors and any external switches. |

A 3840 × 2160 frame in tightly packed NV12 occupies 12.44 MB. At 60 fps, one extra full-frame copy reads and writes **1.493 GB/s** in total. Check whether the decoder, graphics stage and inference runtime can share the same allocation. Reformatting or staging a surface can add traffic even when all three engines share physical memory. Use the {ref}`DDR traffic calculator <ddr-budget>` to compare the two paths.

## Separate the processor, module and carrier

~~~{figure} https://cdn.embedsbc.com/docs/knowledge/processors/amd/ryzen-ai-embedded-x100/x100-embedded-deployment.webp
:alt: Conceptual deployment flow for selecting an X100 SKU, confirming module and carrier I/O, pinning software, and measuring the complete workload.
:class: engineering-diagram

EmbedSBC selection diagram. Check device-specific routing and software on the intended board.
~~~

A silicon lane count describes the host. A module pinout determines what reaches a carrier, and the carrier determines which endpoints can run together. For example, a capture adapter and a storage controller can each report a four-lane link while sharing a narrower upstream path.

On Linux, use the {doc}`PCIe link inspection procedure </guides/linux/check-pcie-link-speed-width-linux>` to record the negotiated speed and width at each hop. Test simultaneous capture and writes before adding a network controller. Keep a diagram of the measured path with the module revision and firmware configuration.

## Interpret software and benchmark evidence

AMD lists a nominal 55 W TDP and a configurable 45–120 W range for these four parts. The selected firmware limit and sustained board input power answer different questions. Record both. Check the [benchmark methodology](https://www.amd.com/en/products/embedded/ryzen-ai/x100-advantage.html) for the actual test processor, power settings and runtime before using a published result to size an enclosure.

| Linux test | Hold constant | Record |
| --- | --- | --- |
| CPU reference | Model, input sequence and output tolerance | Correctness, latency distribution and memory peak |
| NPU or GPU run | Same frames, documented precision and batch size | Compiled operator placement, host fallbacks and output differences |
| Add preview, capture and storage | Same input cadence and recording quality | Missed frames, p95 result age and PCIe traffic |
| Repeat after thermal stabilization | Enclosure, ambient temperature and cooling policy | Clocks, temperatures, board input energy and accepted results |

Check that the intended Linux release supports the chosen backend and exact device. Save the BIOS, kernel, firmware, graphics driver, compiler and inference runtime versions. If the measured NPU time stays flat but result age rises, inspect preprocessing, buffer waits and host-side operators before increasing the power limit.

Use {doc}`the inference-backend comparison </compare/cpu-vs-gpu-vs-npu-embedded-inference>` and {doc}`the inference energy guide </guides/edge-ai/measure-energy-per-inference>` for repeatable results.
