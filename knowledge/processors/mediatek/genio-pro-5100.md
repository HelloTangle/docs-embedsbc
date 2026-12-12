---
content_updated: "2026-12-12"
soc_updated: "2026-11-30"
soc_summary: MT8894 with three imaging pipelines, 53 TOPS published NPU performance, and up to 30 GB of LPDDR5X.
soc_diagram_source: https://genio.mediatek.com/getContentAsset/4753125a-ac8f-453f-a1f1-acb6fe327b38/bb3b3afb-22bd-4001-bd3c-74091b9fe131/Genio-Pro-5100%28MT8894%29-Block-Diagram_261110-%28for-web%29.png?language=en
---

# MediaTek Genio Pro 5100 (MT8894)

~~~{eval-rst}
.. meta::
   :description: MediaTek Genio Pro 5100 MT8894 specifications, official block diagram, three ISP modes, Qwen3 benchmarks and comparison with Genio 720 and 520.
~~~

MediaTek's Genio Pro 5100 combines an eight-core Arm CPU, an Immortalis GPU and a 53-TOPS NPU in a 3 nm SoC. The MT8894 is a candidate for multi-camera vision and larger on-device models. MediaTek's developer center lists it as pre-release. Verify ordering, silicon status and the exact software deliverables for production. [MediaTek product specifications](https://genio.mediatek.com/genio-pro-5100) · [MediaTek Developer Center](https://genio.mediatek.com/)

## Specifications

| Subsystem | MediaTek published specification |
| --- | --- |
| Application CPU | One Cortex-X925 up to 3.1 GHz, three Cortex-X4 up to 2.8 GHz and four Cortex-A720 up to 2.3 GHz |
| GPU | Arm Immortalis-G925 MC11 at up to 1.1 GHz. Published APIs include OpenGL ES 3.2, Vulkan 1.3 and OpenCL 3.0 |
| NPU and co-processors | 53 TOPS published NPU rating. Four MDLA 5.5 engines, two MVPUs, three SCP microcontrollers and two HiFi 5 audio DSPs |
| Memory | 64-bit LPDDR5X-8533, up to 30 GB in the documented side-by-side arrangement |
| Storage | Two-lane UFS 4.1, two SD 3.0 interfaces and SPI NOR |
| Camera transport | Four four-lane MIPI CSI interfaces. MediaTek lists up to sixteen Full HD 30 fps virtual-channel inputs |
| ISP | Three ISPs. MediaTek lists one, two or three 36 MP cameras at 30 fps per camera in the corresponding modes |
| Video | Up to 8K30 H.264, H.265, VP9 or AV1 decode and up to 8K30 H.264 or H.265 encode |
| Display | Up to three 4K60 outputs. Interfaces include MIPI DSI, eDP 1.5 and DP 1.4 with MST |
| Networking and expansion | Two 2.5 GbE MACs with TSN/SGMII, two PCIe 4.0 x1 root ports and one PCIe 4.0 x2 root complex/endpoint. One USB 3.2 Gen 1 port shares resources with DP |
| Package and operating range | ETFC TFBGA, 15.9 × 16.6 × 0.946 mm, 0.35 mm pitch. Published junction range of −40°C to 105°C for the industrial grade |
| Security and lifecycle | TrustZone, secure boot and hardware cryptography. MediaTek lists availability through 2036 |

[MediaTek Genio Pro 5100 specifications](https://genio.mediatek.com/genio-pro-5100)

## Official block diagram

~~~{figure} https://cdn.embedsbc.com/docs/knowledge/processors/mediatek/genio-pro-5100/official-block-diagram.webp
:alt: MediaTek MT8894 Genio Pro 5100 functional block diagram with processor, multimedia, memory, I/O and companion components.
:class: soc-architecture
:target: https://cdn.embedsbc.com/docs/knowledge/processors/mediatek/genio-pro-5100/official-block-diagram.webp

Genio Pro 5100 functional block diagram, including companion components. Source: [MediaTek product page](https://genio.mediatek.com/genio-pro-5100).
~~~

## Genio Pro 5100 vs. Genio 720 vs. Genio 520

| Selection criterion | Genio Pro 5100 | Genio 720 | Genio 520 |
| --- | --- | --- | --- |
| Published NPU peak | 53 TOPS | 9 TOPS | 9 TOPS |
| CSI inputs | Four × four lanes. Up to 16 FHD30 streams by virtual channel | Two × four lanes. Up to 6 FHD30 streams by virtual channel | Two × four lanes. Up to 6 FHD30 streams by virtual channel |
| Published ISP modes | Three ISPs. Up to three 36 MP streams at 30 fps | Two ISPs. One 32 MP or two 16 MP streams at 30 fps | One ISP. One 16 MP stream at 30 fps |
| Maximum documented memory | 30 GB LPDDR5X-8533, 64-bit | 16 GB LPDDR5(X)-6400, 32-bit | 16 GB LPDDR5(X)-6400, 32-bit |
| Expansion and storage | PCIe 4.0 up to x2 per port, 2.5 GbE MACs, UFS 4.1 | PCIe 2.0 x1, GbE MAC, UFS 3.1 | PCIe 2.0 x1, GbE MAC, UFS 3.1 |
| Software status in cited sources | Yocto and Ubuntu roadmap dates. Model-specific LiteRT data available | Android and Yocto documented. Ubuntu 24.04 early access available | Android and Yocto documented. Ubuntu 24.04 early access available |

[MediaTek Genio 720 specifications](https://genio.mediatek.com/genio-720) · [MediaTek Genio 520 specifications](https://genio.mediatek.com/genio-520) · [Canonical early-access announcement](https://canonical.com/blog/canonical-expands-ubuntu-support-to-next-generation-mediatek-genio-520-and-720-platforms)

For one processed camera at up to 16 MP30, evaluate whether the {doc}`Genio 520 <genio-520>` meets the software and I/O needs. For two processed 16 MP30 streams, check the {doc}`Genio 720 <genio-720>` modes. Consider the 5100 if your workload needs a third documented ISP path, more memory or higher-speed I/O. The virtual-channel counts describe transport configurations. Validate simultaneous sensor routing and ISP modes with the intended drivers and format.

## Qualify three processed cameras and concurrent recording

| Decision | MediaTek's published scope | Evidence required before selection |
| --- | --- | --- |
| Receive cameras through CSI | Four four-lane interfaces and up to sixteen FHD30 virtual-channel inputs. | Route the actual sensors or aggregator. Record physical port, virtual channel, data type and loss for every stream. |
| Process three cameras | Published ISP modes include three 36 MP inputs at 30 fps per camera. | Verify three processed outputs with the intended sensor modes, tuning, format and board image. Evaluate additional virtual-channel streams separately. |
| Encode with all outputs active | Up to 8K30 H.264 or H.265 encode is a published codec limit. | Request supported concurrent sessions and combined operating modes. Measure retained rates, queue age and inference deadlines on the same image. |
| Deploy on Linux | The product page lists Yocto for Q1 2027 and Ubuntu for Q2 2027 as roadmap entries. | Request the BSP release and supported sensor and codec matrix for the intended silicon and carrier. Record which combined modes were exercised. |

Use the published limits to screen the design and record actual concurrent results in the {doc}`vision acceptance checklist </guides/linux/embedded-vision-acceptance-checklist>`. Use the {doc}`camera interface comparison </compare/mipi-csi-2-vs-usb-vs-gige-cameras>` if some cameras will use a separate acquisition path. [MediaTek product specifications and operating system roadmap](https://genio.mediatek.com/genio-pro-5100)

For multi-camera recovery, retain physical receiver, virtual channel and stream identity across each restart. Check any shared receiver or ISP route before choosing independent recovery. Measure how long unaffected outputs continue and verify the first decodable restored recording against the capture log. Use the {doc}`recording continuity procedure </guides/linux/verify-multi-camera-recording-after-reconnect>` on the exact carrier and BSP.

## Vendor benchmark example

MediaTek's LiteRT data reports the following Qwen3-8B rates. Prompt and generation here correspond to the vendor's two reported modes.

| Model and metric | Genio Pro 5100 | Genio 720 | Genio 520 |
| --- | --- | --- | --- |
| Qwen3-8B prompt, tokens/s | 536.44 | 80.17 | 79.95 |
| Qwen3-8B generation, tokens/s | 8.44 | 4.76 | 4.77 |

This vendor example illustrates why prompt processing and generated token rate should be specified separately. Before using it as a design target, record the model build, quantization, prompt length, runtime version and power mode, then reproduce the relevant workload. [MediaTek IoT AI Hub benchmarks](https://genio.mediatek.com/doc/iot-aihub/ai_hub/benchmark.html) · {doc}`What Is an NPU? </guides/edge-ai/what-is-an-npu>`

## Software status and manufacturer-stated applications

MediaTek lists Yocto for Q1 2027 and Ubuntu for Q2 2027 on the product page. IoT AI Hub v2.2 (2 October 2026) already documents model-specific benchmark data and downloads for the chip. Use that data to identify supported model paths and check the BSP release separately for peripheral and driver availability. [MediaTek product roadmap](https://genio.mediatek.com/genio-pro-5100) · [IoT AI Hub v2.2](https://genio.mediatek.com/doc/iot-aihub/ai_hub/releases/v2_2.html)

MediaTek targets robotics, edge AI, transportation and logistics. For multi-camera designs, qualify sensor timing, ISP assignment, memory pressure and end-to-end inference under simultaneous load. [MediaTek product overview](https://genio.mediatek.com/genio-pro-5100)

## Keep release and benchmark evidence together

| Evidence | What the public sources establish |
| --- | --- |
| Documentation snapshot | IoT AI Hub v2.2, dated October 2, 2026, announced benchmark coverage and model downloads for this profile. |
| Benchmark scope | The linked LiteRT table identifies the model and reports prompt processing and generation separately. Keep the table link and access date when citing either rate. |
| Reproduction inputs | The platform performance table omits quantization, prompt length, runtime build and power mode for the cited row. Confirm these from the exact artifact and test record before comparing results with a deployment run. |
| Board software | Check the target board's BSP release notes for available images, peripherals and drivers. Record that release separately from AI Hub model support. |

Use the model-specific LiteRT path in the IoT AI Hub v2.2 evidence. The Genio Pro 5100 LiteRT page reports both prompt and generation rates for Qwen3-8B, and reports vision-encoder time separately for listed vision-language models. The public table gives a runtime family and model results. Record the exact runtime package, firmware, model artifact, prompt and generation settings and any offload or placement evidence on the target board. The v2.2 label identifies the AI Hub release record. The BSP and runtime package versions must be pinned in the deployment record. [Genio Pro 5100 model-specific LiteRT results](https://genio.mediatek.com/doc/iot-aihub/ai_hub/model_zoo/litert_gai/litert_gai_geniopro5100.html)

When profiling a target workload, use the {doc}`execution placement procedure </guides/edge-ai/diagnose-cpu-fallback-edge-inference>` to separate CPU graph work from input handling and report the relevant end-to-end boundary.

A versioned benchmark record helps select what to reproduce on the shipping image. [AI Hub release record](https://genio.mediatek.com/doc/iot-aihub/ai_hub/releases/v2_2.html) · [Vendor performance benchmarks](https://genio.mediatek.com/doc/iot-aihub/ai_hub/benchmark.html)
