---
content_updated: "2026-12-20"
soc_updated: "2026-11-30"
soc_summary: Automotive cockpit SoC with Cortex-A78AE application cores, Xclipse graphics and a separate safety island.
---

# Samsung Exynos Auto V920 SoC

~~~{eval-rst}
.. meta::
   :description: Samsung Exynos Auto V920 published specifications, including Cortex-A78AE, Xclipse graphics, six displays, camera ISP and ASIL-B safety island scope.
~~~

Samsung positions the Exynos Auto V920 as an in-vehicle infotainment (IVI) processor. Its public product material describes application CPUs, graphics, camera and audio processing, and a separate safety island. Samsung's June 2023 announcement identified Hyundai Motor as a design win for next-generation infotainment.

## Public specifications

| Subsystem | Samsung-published capability | Engineering question to resolve |
| --- | --- | --- |
| Application CPU | Ten Cortex-A78AE cores arranged in two four-core clusters and one two-core cluster | Confirm clock, thermal and scheduling limits for the production configuration |
| Graphics | Xclipse GPU based on AMD RDNA 2 | Confirm graphics APIs and driver support for the target OS |
| Display | Up to six high-resolution displays | Obtain the supported resolution, refresh rate and simultaneous output combinations |
| Inference | Dual-core NPU rated up to 23.1 TOPS | Confirm the precision, model compiler, supported operators and sustained latency |
| Cameras and ISP | Up to 12 cameras. Samsung describes up to 144 dB HDR with on-die four-exposure merging | Confirm sensor modes, transport, frame rate and aggregate ISP limits |
| Audio | Three HiFi 5 DSP cores | Confirm supported audio routing, channel count and processing latency |
| Functional safety | Samsung describes its embedded safety island as ASIL-B compliant | Obtain the safety manual and verify the applicable scope and integration assumptions |
| Protected playback | Up to six concurrent DRM playback streams | Confirm the applicable DRM system, codec profiles and display constraints |

[Samsung Exynos Auto V920 product specifications](https://semiconductor.samsung.com/processor/automotive-processor/exynos-auto-v920/) · [Samsung automotive design-win announcement](https://news.samsung.com/global/samsungs-exynos-auto-v920-to-power-hyundai-motors-next-generation-in-vehicle-infotainment-systems)

## Architecture and documentation scope

~~~{figure} https://cdn.embedsbc.com/docs/knowledge/processors/samsung/exynos-auto-v920/official-product-image.webp
:alt: Official Samsung Exynos Auto V920 processor illustration
:class: soc-architecture
:target: https://cdn.embedsbc.com/docs/knowledge/processors/samsung/exynos-auto-v920/official-product-image.webp

Exynos Auto V920 product illustration. Source: [Samsung Global Newsroom](https://news.samsung.com/global/samsungs-exynos-auto-v920-to-power-hyundai-motors-next-generation-in-vehicle-infotainment-systems).
~~~

Samsung's public product material groups the design into application compute, graphics and display, neural inference, camera processing, audio and the safety island. The public sources reviewed for this profile provide product illustrations and feature descriptions. Request the functional block diagram, interface matrix, electrical limits, BSP support matrix and safety documentation from Samsung for hardware integration.

## Cockpit integration checks

~~~{raw} html
<figure class="selection-map">
  <div><span>Up to 12 cameras</span><strong>Image processing</strong><span>Check HDR mode and aggregate frame rate</span></div>
  <div><span>Graphics and video</span><strong>Up to six displays</strong><span>Check simultaneous modes and refresh rates</span></div>
  <div><span>Monitoring requirement</span><strong>Safety island</strong><span>Verify covered faults and response timing</span></div>
  <figcaption>Editorial map of separate qualification tasks. The published camera and display limits require a separate concurrency check.</figcaption>
</figure>
~~~

| Design decision | What to verify |
| --- | --- |
| Multiple displays | Record resolution, refresh, pixel format and content-protection requirements per screen. Test the combination with graphics compositing and video active |
| In-cabin vision | Qualify sensor modes, ISP exposure merging and model latency together. The published camera count alone does not determine simultaneous camera throughput |
| Diagnostics and recovery | Establish the safety island's responsibilities, software dependencies and expected response to failures. Evaluate the safety requirements at system level |

For a three-screen operator panel, first list the **independent images**. A mirrored status panel and a separate control screen require two distinct images, even if three cables leave the processor board. Use the {doc}`AM62x vs. AM62P display comparison </compare/am62x-vs-am62p>` for industrial HMI requirements. Automotive qualification and cockpit diagnostics require their own evidence.

## Manufacturer-stated applications and availability

Samsung identifies automotive infotainment as the target application, with examples including multi-screen graphics, in-cabin monitoring and protected entertainment. The 2023 announcement's expected vehicle rollout date is a program forecast. Confirm current procurement, orderable variants and lifetime support with Samsung. [Samsung product page](https://semiconductor.samsung.com/processor/automotive-processor/exynos-auto-v920/) · [Samsung automotive processor overview](https://semiconductor.samsung.com/applications/automotive/exynos-for-automotive/)

## Separate public documentation from integration evidence

The product image illustrates the device. The public feature overview identifies the main compute and multimedia blocks. For the integration record, mark exact pin routing, supported concurrent camera and display modes, software releases and safety evidence as requiring their own documentation. The public design-win announcement was dated June 2023. It establishes the announced selection at that time. [Samsung product documentation](https://semiconductor.samsung.com/processor/automotive-processor/exynos-auto-v920/) · [Dated announcement](https://semiconductor.samsung.com/news-events/news/samsungs-exynos-auto-v920-to-power-hyundai-motors-next-generation-in-vehicle-infotainment-systems/)
