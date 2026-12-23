---
content_updated: "2026-12-23"
soc_updated: "2026-12-23"
soc_summary: "Single-screen HMI processors with one or two Cortex-A53 cores, a four-lane DSI or parallel RGB output and three CAN FD controllers."
---

# TI AM62L (AM62L31 and AM62L32) Sitara Processors

~~~{eval-rst}
.. meta::
   :description: Compare AM62L31 and AM62L32 CPU cores, memory and I/O. Check the single DSI or DPI display path, Linux composition costs and panel limits for an HMI.
~~~

The **TI AM62L** family suits a single operator panel with a native MIPI DSI or parallel RGB connection. The **AM62L31** has one Cortex-A53 core and the **AM62L32** has two. Both share one display pipeline. Moving to the dual-core device can give software more CPU time, but a second independent screen still calls for a different display architecture.

## AM62L31 vs. AM62L32 specifications

| Design choice | Published capability | What to check on the design |
| --- | --- | --- |
| CPU | AM62L31 has one A53, AM62L32 has two. Speed grades E and O specify ceilings of 833 MHz and 1.25 GHz respectively. | Check the complete order code. A second core helps only if the workload can use it. |
| External memory | 16-bit DDR4 up to 4 GB or LPDDR4 up to 2 GB, up to 1600 MT/s | Verify memory type and density before setting the application budget. |
| Panel | One display up to 1920 × 1080 at 60 fps, via four-lane MIPI DSI or 24-bit DPI | Match the panel timing, pixel format and initialization sequence. Native OLDI/LVDS is absent. |
| Network and field I/O | Two external Gigabit Ethernet ports, three CAN FD controllers and two USB 2.0 controllers | Map both PHYs, transceivers and pin assignments alongside the display. |
| Storage and package | One 8-bit eMMC interface, two 4-bit SD/SDIO interfaces and one configurable OSPI/QSPI interface. ANB package with 373 balls, 11.9 × 11.9 mm | Check boot mode, escape routing and shared pads for the complete assembly. |

[TI AM62Lx data sheet, sections 1 and 3 and Table 4-1](https://www.ti.com/lit/ds/symlink/am62l.pdf#page=6) · [Speed grades, Table 6-1](https://www.ti.com/lit/ds/symlink/am62l.pdf#page=70)

## AM62Lx functional block diagram

~~~{figure} https://cdn.embedsbc.com/docs/knowledge/processors/ti/am62l/official-block-diagram.webp
:alt: AM62Lx diagram showing two application cores above memory, Ethernet and CAN interfaces and one display block with a choice of DPI or DSI.
:class: soc-architecture
:target: https://cdn.embedsbc.com/docs/knowledge/processors/ti/am62l/official-block-diagram.webp

[TI AM62Lx data sheet, Figure 3-1](https://www.ti.com/lit/ds/symlink/am62l.pdf#page=4). The drawing shows the dual-core configuration. Read the device table for AM62L31.
~~~

## Can the display show a live trend and an alarm together?

Yes, if the application or compositor combines them into a single image in time. TI's [Linux display driver guide](https://software-dl.ti.com/processor-sdk-linux/esd/AM62LX/latest/exports/docs/linux/Foundational_Components/Kernel/Kernel_Drivers/Display/DSS7.html) lists **one VIDL pipeline and one video port** for DSS7 Nano. VIDL lacks hardware scaling. A chart drawn at half resolution must be resized elsewhere before presentation. Budget for that work if an alarm also covers the chart.

Consider a 1280 × 800 panel at 60 Hz with a tightly packed XRGB8888 buffer. The following numbers describe an example layout, with no board measurements implied.

| Operation | Calculation | Result |
| --- | --- | ---: |
| Store one image | 1280 × 800 × 4 bytes | 4.096 MB |
| Reserve two images | 2 × 4.096 MB | 8.192 MB |
| Read one complete image per refresh | 4.096 MB × 60 | 245.76 MB/s |
| Also rewrite the whole image 30 times per second | 4.096 MB × 30 | 122.88 MB/s of additional writes |

Updating only the alarm rectangle can reduce drawing work while scanout still reads a full image. These decimal byte counts exclude stride padding, source reads and other bus users. For the DSI link, use the **transmitted** pixel format and panel timing in the {ref}`display bandwidth calculator <display-calculator>`. A four-byte memory pixel can feed a three-byte RGB888 link.

## Linux bring-up and selection checks

1. **Confirm the route.** On an image with the `tidss` driver and DRM utilities, run `modetest -M tidss -c -p`. Match the connector, mode list, plane formats and CRTC to the panel. Inspect the active mode separately after the UI starts. For a dark screen, trace the {doc}`panel bring-up sequence </guides/linux/troubleshoot-black-screen>`.
2. **Stress the redraw.** Replay a fixed trend trace, open the alarm overlay and keep both network and CAN traffic active. Record frame intervals, CPU time by thread and {doc}`touch-to-display latency </guides/linux/measure-touch-to-display-latency>`. Repeat after wake. If the UI thread alone saturates one core, test a smaller redraw area before assuming the second core solves it.
3. **Choose the fallback from the failed check.** For native OLDI or integrated 3D graphics, review {doc}`AM623 vs. AM625 </compare/am623-vs-am625>`. For multiple independent displays, compare {doc}`AM62x and AM62P </compare/am62x-vs-am62p>`. Check each option against the exact panel and Linux image.
