---
content_updated: "2026-12-13"
soc_updated: "2026-12-13"
soc_summary: "Eight CPU cores and a 7.4 TOPS NPU in the Genio 360 pinout."
---

# MediaTek Genio 360P (MT8367)

~~~{eval-rst}
.. meta::
   :description: Compare Genio 360P MT8367 with MT8366 by CPU grade, NPU rating and shared camera limits. Test an upgrade with a repeatable frame-latency measurement.
~~~

Genio 360P adds a second Cortex-A76, a sixth Cortex-A55 and a higher-rated NPU to the Genio 360 pinout. It is a candidate when preprocessing delays or inference queues cause stale results. A design limited by camera routing or memory capacity needs a separate review because the two variants share several limits.

~~~{figure} https://cdn.embedsbc.com/docs/knowledge/processors/mediatek/genio-360/official-block-diagram.webp
:alt: MediaTek family diagram for Genio 360P and 360, with compute engines, camera input, display and external I/O.
:class: soc-architecture
:target: https://cdn.embedsbc.com/docs/knowledge/processors/mediatek/genio-360/official-block-diagram.webp

Use the MT8367 configuration for the eight-core variant. [MediaTek block diagram](https://genio.mediatek.com/genio-360).
~~~

## Genio 360P vs. Genio 360

| Design input | Genio 360P (MT8367) | Genio 360 (MT8366) |
| --- | --- | --- |
| CPU | 2 × Cortex-A76 + 6 × Cortex-A55 | 1 × Cortex-A76 + 5 × Cortex-A55 |
| Consumer clocks | Up to 2.0 GHz on both clusters | Up to 2.0 GHz on both clusters |
| Industrial clocks | A76 at 1.9 GHz, A55 at 1.7 GHz | A76 at 1.9 GHz, A55 at 1.7 GHz |
| Published NPU rating | 7.4 TOPS | 5.1 TOPS |
| GPU and RAM | Mali-G57 MC2, up to 8 GB LPDDR4X | Same published GPU and capacity |
| Imaging and display | One 16 MP30 ISP mode, dual FHD60 or single 4K60 display | Same published modes |

[MediaTek series comparison](https://genio.mediatek.com/genio-360) · [CPU grades and common features](https://genio.mediatek.com/doc/android/hw/mt8366-soc.html)

## Will the upgrade fix late results?

The NPU rating rises by about **45%**. To estimate the value of that change, separate queue wait, CPU preprocessing, accelerator execution and result handling. Use the same model, precision, camera sequence and output accuracy target on both devices.

Consider an illustrative serial path taking 40 ms per frame, with 15 ms in accelerator execution and 25 ms elsewhere. Even if that 15 ms stage ran 1.45 times as fast, the new total would be **35.3 ms**. A 30 fps source delivers a frame every 33.3 ms. This serial design would still accumulate a backlog. These figures illustrate timing arithmetic, with no measured speedup assumed for either device.

| Observed symptom | What to measure on MT8367 |
| --- | --- |
| CPU queue grows before inference | Compare single-worker and two-worker preprocessing, checking core placement and memory traffic. |
| Accelerator execution dominates | Inspect graph assignment and compare device time at equal accuracy. |
| Throughput reaches 30 fps but results arrive late | Match frame IDs to results and report p95 age as well as dropped frames. |

A pipelined application can overlap stages. Measure completion intervals separately from capture-to-result latency. See {doc}`how to benchmark an NPU </guides/edge-ai/benchmark-an-npu>`.

## Shared software target and board revision

IoT Yocto v26.0 uses a shared machine configuration for both variants. MediaTek lists P2V3 as the supported evaluation board revision and reports DSI startup failures on P2V1 and P2V2. Record the board revision and confirm the online core count before interpreting a display failure or a performance result. For RAW camera work, request an explicit ISP demonstration on MT8367. [MediaTek release notes](https://genio.mediatek.com/doc/iot-yocto/latest/sw/yocto/release-notes/iot-yocto-v26.0-release-note.html)

See {doc}`Genio 360 camera paths <genio-360>` for transport checks and {doc}`CPU fallback diagnosis </guides/edge-ai/diagnose-cpu-fallback-edge-inference>` for model placement.
