---
content_updated: "2026-12-13"
soc_updated: "2026-12-13"
soc_summary: "One 16 MP ISP, a 6.2 TOPS NPU and a shared pinout with Genio 520 and 720."
soc_diagram_source: https://genio.mediatek.com/getContentAsset/2feb20bb-bf1e-4ba2-b5a7-04bb713d9ee0/bb3b3afb-22bd-4001-bd3c-74091b9fe131/Genio-420(MT8371LV)-Block-Diagram_260130-(for-web).png?language=en
---

# MediaTek Genio 420 (MT8371LV)

~~~{eval-rst}
.. meta::
   :description: Genio 420 MT8371LV specifications, NPU and system TOPS, CSI inputs, ISP limits and carrier checks for migration to Genio 520 or 720.
~~~

Genio 420 is a 6 nm embedded processor for designs that combine a display with local inference. For a single 16 MP camera at 30 fps, it has the same published ISP mode as Genio 520. The first reason to test a 520 is a model that misses its deadline on the 420. A second full-resolution processed stream changes the shortlist to Genio 720.

~~~{figure} https://cdn.embedsbc.com/docs/knowledge/processors/mediatek/genio-420/official-block-diagram.webp
:alt: Genio 420 architecture with Cortex-A78 and A55 clusters, accelerator, display, camera and memory interfaces.
:class: soc-architecture
:target: https://cdn.embedsbc.com/docs/knowledge/processors/mediatek/genio-420/official-block-diagram.webp

Trace the two camera interfaces separately from the single ISP. [MediaTek block diagram](https://genio.mediatek.com/genio-420).
~~~

## MT8371LV specifications

| Block | Published capability | Design consequence |
| --- | --- | --- |
| CPU and GPU | Consumer configuration with 2 × Cortex-A78 at 1.8 GHz, 6 × Cortex-A55 at 1.6 GHz and Mali-G57 MC2 | Include preprocessing and UI composition in a sustained test. |
| AI | 6.2 TOPS NPU, 7.2 TOPS total system | Use 6.2 when comparing NPU ratings. Measure the model at the required precision. |
| Memory | 32-bit LPDDR4X-4266 up to 8 GB or LPDDR5(X)-6400 up to 16 GB | Confirm the fitted memory and trained rate on each assembly. |
| Imaging | Two four-lane CSI inputs, six FHD30 virtual channels listed, one ISP rated for 16 MP30 | Ask which streams arrive as processed YUV and which require the ISP. |
| Display and video | Single 4K60 or ultrawide 5K60 display. H.264/H.265 decode at 4K60 and encode at 4K30 | A 60 Hz preview can coexist with a lower recording target in the design brief. Verify both together. |

MediaTek's highlights also use 7.2 TOPS in the NPU description. The overview separates system and engine ratings, and the detailed NPU row gives 6.2 TOPS. [MediaTek Genio 420 specifications](https://genio.mediatek.com/genio-420)

## Can six virtual channels deliver six processed images?

Six 1920 × 1080 streams at 30 fps carry **373.25 million active pixels per second**. At 16 bits per pixel for packed YUV422, that amounts to 5.97 Gbit/s of payload before packet overhead. Divide the load according to the actual receiver assignments. A single link carrying all six streams must carry the full payload.

The pixel count alone cannot establish six independent ISP contexts. Request a routing table with the virtual channel ID, incoming format, processing stage and capture node for every stream. Check the sequence counters on all nodes while recording. See {doc}`the CSI-2 virtual channel guide </guides/linux/csi2-virtual-channels>`.

## Reusing a Genio 520 design

At the listed 32-bit width, LPDDR4X-4266 gives a theoretical 17.06 GB/s and LPDDR5(X)-6400 gives 25.60 GB/s. Check whether the workload exceeds the smaller configuration's capacity during model loading or slows only when several engines share memory. Measure {doc}`peak RAM </guides/edge-ai/estimate-ram-edge-ai>` and {doc}`frame traffic </guides/linux/ddr-bandwidth-embedded-vision>` separately before changing the memory population.

MediaTek describes the 420 as pin-compatible with the 520 and 720. The v26.0 Linux release groups 420 and 520 under MT8371. Record the full ordering code from the assembly list so a shared software target cannot obscure which part was tested. Verify power sequencing, memory initialization and camera tuning on each population option. [IoT Yocto v26.0 supported platforms](https://genio.mediatek.com/doc/iot-yocto/latest/sw/yocto/release-notes/iot-yocto-v26.0-release-note.html)

For a carrier with more than one processor option, compare {doc}`Genio 420, 520 and 720 </compare/genio-420-vs-520-vs-720>`.
