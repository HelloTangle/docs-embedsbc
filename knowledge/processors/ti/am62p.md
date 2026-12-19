---
content_updated: "2026-12-19"
soc_updated: "2026-12-17"
soc_summary: Multi-display HMI processors with two or four Cortex-A53 cores, a video codec and variant-specific 3D graphics.
---

# TI AM62P (AM62Px) Sitara Processors

~~~{eval-rst}
.. meta::
   :description: Compare AM62P54, AM62P52, AM62P34 and AM62P32. Check GPU availability, OLDI, DSI and DPI routing, display pipelines and Linux support for three screens.
~~~

The **TI AM62P** family targets embedded displays and human-machine interfaces. TI uses **AM62Px** for the family in its data sheet. If the interface requires 3D acceleration, shortlist **AM62P54 or AM62P52** first. A four-core part can still lack the GPU.

## AM62P54 vs. AM62P52 vs. AM62P34 vs. AM62P32

| Device | Cortex-A53 cores | 3D GPU | Video encoder and decoder |
| --- | ---: | --- | --- |
| AM62P54 | 4 | Yes | Yes |
| AM62P52 | 2 | Yes | Yes |
| AM62P34 | 4 | No | Yes |
| AM62P32 | 2 | No | Yes |

[TI device comparison, Table 4-1](https://www.ti.com/lit/ds/symlink/am62p.pdf#page=7) separates the video codec from the graphics engine. A hardware-decoded stream can still require CPU composition if the display cannot consume its output format directly. Check the renderer used by the actual UI.

## Architecture and official block diagram

~~~{figure} https://cdn.embedsbc.com/docs/knowledge/processors/ti/am62p/official-block-diagram.webp
:alt: AM62Px application cores, MCU and management domains, display pipelines, video codec and memory interfaces.
:class: soc-architecture
:target: https://cdn.embedsbc.com/docs/knowledge/processors/ti/am62p/official-block-diagram.webp

TI AM62P (AM62Px) Sitara Processors. [Manufacturer data sheet, page 5](https://www.ti.com/lit/ds/symlink/am62p.pdf#page=5). Select the diagram to enlarge it.
~~~

## What does triple display support mean?

TI describes three display outputs and four display pipelines, with at most two pipelines assigned to any one display. An OLDI dual-link panel uses two physical links for one image. Count the images, the connections and the layers separately.

| Resource | Published capability | Carrier check |
| --- | --- | --- |
| OLDI | Single-link up to 1920 × 1080 at 60 Hz or dual-link up to 3840 × 1080 at 60 Hz | Match panel mapping and verify how many links it consumes. |
| MIPI DSI | Four lanes, up to 3840 × 1080 at 60 Hz | Check the panel initialization sequence and pixel clock. |
| DPI | 24-bit parallel RGB up to 1920 × 1080 at 60 Hz | Reserve pins alongside other active interfaces. |
| Memory | 32-bit LPDDR4 with inline ECC, up to 8 GB | Budget scanout, decode buffers and UI rendering together. |
| Camera | One CSI-2 receiver with up to four lanes | Verify input formats and DMA routing on the target image. |

These are individual limits from the [AM62Px data sheet](https://www.ti.com/lit/ds/symlink/am62p.pdf#page=1). Confirm the complete timing combination before laying out a carrier.

## Worked example: a dashboard, camera view and status panel

Suppose each screen needs a base layer and the camera view also needs an overlay. If each layer consumes one hardware pipeline, the allocation is **1 + 2 + 1 = 4**. Adding a separate overlay to the dashboard would require a fifth pipeline. One option is to render that overlay into its base layer. Measure the extra rendering time and memory traffic before approving the change.

On Linux, capture the active connector, controller and plane assignments with the production compositor running. Compare them before and after the camera starts. If available, use `modetest -c -p` to inspect resources, then confirm the live allocation with driver state or compositor diagnostics. A list of supported modes alone cannot prove concurrent use.

## Budget the fourth plane

Consider three tightly packed XRGB8888 base layers at 60 Hz. A 1920 × 1080 dashboard and two 1280 × 720 displays require about **940.032 MB/s** of active reads. A fourth plane carrying a 1280 × 720 NV12 preview adds **82.944 MB/s** if fetched on every refresh. The combined estimate is **1022.976 MB/s** before composition writes and other clients.

Confirm the allocated plane supports the selected format, crop and scaling. If the compositor falls back to rendering video into a base layer, count its additional memory passes using the {doc}`display bandwidth worksheet </guides/linux/calculate-display-bandwidth>`.

## Software and acceptance

Use the [AM62P Processor SDK](https://www.ti.com/tool/PROCESSOR-SDK-AM62P) release documentation to check graphics, display and codec support. Keep the application image, panel timings and board revision with the test record. Cold boot with every display attached, exercise video and UI transitions together, then repeat after resume. Log blank intervals and missed frame deadlines per screen.

For a simpler panel, review {doc}`AM62x <am62x>`. For a full application test, use the {doc}`industrial HMI selection guide </compare/industrial-hmi-platform-selection>`.

For an example where three screens fit but one panel exceeds its layer limit, see {doc}`AM62x vs. AM62P </compare/am62x-vs-am62p>`.
