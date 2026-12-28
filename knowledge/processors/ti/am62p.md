---
content_updated: "2026-12-28"
soc_updated: "2026-12-17"
soc_summary: Multi-display HMI processors with two or four Cortex-A53 cores, a video codec and variant-specific 3D graphics.
---

(ti-am62p-am62px-sitara-processors)=
# TI AM62P (AM62Px) Specifications and Triple Display Setup

~~~{eval-rst}
.. meta::
   :description: Compare AM62P54, AM62P52, AM62P34 and AM62P32. Map three screens to two display controllers, budget DDR reads and verify Linux plane assignments.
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

TI specifies up to three independent display outputs, four display pipelines and at most two pipelines per display. An OLDI dual-link panel uses two physical links for one image. Count the images, the connections and the layers separately.

The GPU renders pixels into memory. A display pipeline fetches a surface from memory. The display controller combines eligible surfaces and sends the result to a panel. A GPU can precompose several layers into one surface when the available hardware planes cannot represent the scene.

| Resource | Published capability | Carrier check |
| --- | --- | --- |
| OLDI | Single-link up to 1920 × 1080 at 60 Hz or dual-link up to 3840 × 1080 at 60 Hz | Match panel mapping and verify how many links it consumes. |
| MIPI DSI | Four lanes, up to 3840 × 1080 at 60 Hz | Check the panel initialization sequence and pixel clock. |
| DPI | 24-bit parallel RGB up to 1920 × 1080 at 60 Hz | Reserve pins alongside other active interfaces. |
| Memory | 32-bit LPDDR4 with inline ECC, up to 8 GB | Budget scanout, decode buffers and UI rendering together. |
| Camera | One CSI-2 receiver with up to four lanes | Verify input formats and DMA routing on the target image. |

These are individual limits from the [AM62Px data sheet](https://www.ti.com/lit/ds/symlink/am62p.pdf#page=1). Confirm the complete timing combination before laying out a carrier.

## Worked example: a dashboard, camera view and status panel

Consider a dashboard on OLDI, a status panel on DPI and a camera view on DSI. The camera needs live video with transparent UI graphics above it. The two display subsystem instances, DSS0 and DSS1, have separate resources. Start with this candidate mapping and check it against the actual device tree and panel timings.

~~~{raw} html
<figure class="selection-map">
  <div><span>Dashboard · 1080p</span><strong>DSS0 · VP0</strong><span>OLDI · one UI surface</span></div>
  <div><span>Status panel · 720p</span><strong>DSS0 · VP1</strong><span>DPI · one UI surface</span></div>
  <div><span>Camera view · 720p</span><strong>DSS1 · VP1</strong><span>DSI · video and UI overlay</span></div>
  <figcaption>Three independent images use four pipelines. VP identifies the video port that generates timing within each controller.</figcaption>
</figure>
~~~

Adding a separate alarm layer to the dashboard would require a third pipeline on DSS0 and a fifth overall. One solution is to redraw the alarm into the dashboard surface. A different failure occurs if both layers on the camera display need scaling. TI distinguishes a scaling-capable VID pipeline from a VIDL pipeline without scaling. Prepare the UI at panel resolution and reserve the scaler for video when routing permits.

[TI display clocking and output routing, section 2.3](https://www.ti.com/lit/an/spradj9/spradj9.pdf#page=3) · [Linux SDK display pipeline capabilities](https://software-dl.ti.com/processor-sdk-linux/esd/AM62PX/latest/exports/docs/linux/Foundational_Components/Kernel/Kernel_Drivers/Display/DSS7.html)

## Budget the fourth plane

Assume 60 Hz refresh on each screen, linear surfaces, no padding and one complete read per refresh. The camera UI uses ARGB8888 for transparency. Each 32-bit UI pixel occupies four bytes.

| Surface | Read calculation | MB/s |
| --- | --- | ---: |
| Dashboard, XRGB8888 | 1920 × 1080 × 4 × 60 | 497.664 |
| Status, XRGB8888 | 1280 × 720 × 4 × 60 | 221.184 |
| Camera UI, ARGB8888 | 1280 × 720 × 4 × 60 | 221.184 |
| Video, NV12 | 1280 × 720 × 1.5 × 60 | 82.944 |
| **Total scanout** | Four independent surface reads | **1,022.976** |

A 30 fps camera can still incur 60 video reads per second if each frame is fetched for two refreshes. If the compositor merges the UI and video into one buffer, replace their two scanout reads with the merged image read, then add composition inputs and writes. The {ref}`display bandwidth calculator <display-calculator>` helps verify a panel mode. Use the {ref}`DDR calculator <ddr-budget>` to include rendering, decoding and other memory clients.

## Software and acceptance

### Find both display controllers on Linux

With both display instances enabled, the kernel can expose two separate DRM cards for display plus a graphics device. Card numbers depend on driver registration. Inspect the nodes on the running image. On systems with `kmsprint`, the following commands list resources without requesting a mode change.

~~~sh
for card in /dev/dri/card[0-9]*; do
    [ -c "$card" ] || continue
    printf '\n%s\n' "$card"
    kmsprint --device="$card"
done
~~~

Locate OLDI, DPI and DSI by connector and active mode. A GPU-only node may have no display connectors. Confirm the application opens both display cards if it must drive both controllers. The [TI Linux display guide](https://software-dl.ti.com/processor-sdk-linux/esd/AM62PX/latest/exports/docs/linux/Foundational_Components/Kernel/Kernel_Drivers/Display/DSS7.html) describes the two driver instances. A compositor that opens only one can leave a working panel unused.

| Test | Capture | What the result means |
| --- | --- | --- |
| Cold boot with all panels | Card, connector, CRTC and selected timing per panel | A missing connector points first to routing, driver or panel initialization. |
| Start video and raise an alarm | Plane, pixel format, source and destination size, renderer and frame intervals | A change to composition may indicate scaling, alpha or plane constraints. |
| Blank and wake | First valid image on each panel, first accepted tap and missed deadlines | A lit backlight alone cannot confirm the UI has resumed. |

Save the [SDK release](https://www.ti.com/tool/PROCESSOR-SDK-AM62P), device tree, compositor configuration and panel timings with each run. Compare [DRM plane and controller state](https://docs.kernel.org/gpu/drm-kms.html) before and after the transition and {doc}`measure the first tap after wake </guides/linux/measure-touch-to-display-latency>`.

For one DSI or parallel RGB panel, review {doc}`AM62L <am62l>`. For one or two OLDI or DPI displays, check {doc}`AM62x <am62x>` against the required rendering path. For a full application test, use the {doc}`industrial HMI selection guide </compare/industrial-hmi-platform-selection>`.

For an example where three screens fit but one panel exceeds its layer limit, see {doc}`AM62x vs. AM62P </compare/am62x-vs-am62p>`.
