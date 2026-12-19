---
content_updated: "2026-12-17"
soc_updated: "2026-12-17"
soc_summary: Cortex-A53 and Cortex-M4 processor family with DSI, CSI and variant-dependent hardware video for embedded Linux.
---

# NXP i.MX 8M Mini SoC

~~~{eval-rst}
.. meta::
   :description: Compare i.MX 8M Mini Quad, Dual, Solo and Lite variants. Check VPU availability, CSI and DSI routing and Linux video playback before a board change.
~~~

The **NXP i.MX 8M Mini** combines up to four Cortex-A53 application cores with a Cortex-M4. For a panel that plays or records video, check the **Lite** designation before comparing CPU speed. The consumer data sheet lists a video processing unit (VPU) on Quad, Dual and Solo configurations and omits it from their Lite counterparts.

## Which i.MX 8M Mini variants include the VPU?

| Configuration | A53 cores | Part differentiator | GPU | VPU |
| --- | ---: | ---: | --- | --- |
| Quad | 4 | 6 | Yes | Yes |
| QuadLite | 4 | 5 | Yes | No |
| Dual | 2 | 4 | Yes | Yes |
| DualLite | 2 | 3 | Yes | No |
| Solo | 1 | 2 | Yes | Yes |
| SoloLite | 1 | 1 | Yes | No |

Read the differentiator in the position marked `@` in [NXP's part number diagram, Figure 2](https://cache.nxp.com/docs/en/data-sheet/IMX8MMCEC.pdf#page=7). For example, `MIMX8MM6DVTLZAA` and `MIMX8MM5DVTLZAA` both have four application cores. Only the former lists the VPU in [Table 2](https://cache.nxp.com/docs/en/data-sheet/IMX8MMCEC.pdf#page=6). Check the complete suffix for the required grade and revision.

## Architecture and official block diagram

~~~{figure} https://cdn.embedsbc.com/docs/knowledge/processors/nxp/imx8mmini/official-block-diagram.webp
:alt: i.MX 8M Mini A53 application cluster, M4, multimedia engines, DDR interfaces, Ethernet and PCIe.
:class: soc-architecture
:target: https://cdn.embedsbc.com/docs/knowledge/processors/nxp/imx8mmini/official-block-diagram.webp

NXP i.MX 8M Mini SoC. [Manufacturer data sheet, page 5](https://cache.nxp.com/docs/en/data-sheet/IMX8MMCEC.pdf#page=5). Select the diagram to enlarge it.
~~~

The diagram shows a Quad configuration. For a Lite design, omit the VPU from the processing plan. The GPU can still render the UI while an application uses a different path for video decoding.

## Interfaces and application boundaries

| Subsystem | Family capability | Design question |
| --- | --- | --- |
| Application and control | Cortex-A53 up to 1.8 GHz and Cortex-M4 up to 400 MHz | Which core owns time-sensitive I/O during Linux startup and restart? |
| DRAM | LPDDR4, DDR4 or DDR3L | Does the actual board leave room for both video and application buffers? |
| Camera and display | Four-lane MIPI CSI and four-lane MIPI DSI, up to 1080p60 display | Where does image processing occur, and does the panel need a bridge? |
| Video on VPU-equipped devices | Up to 1080p60 H.264 and H.265 decode, H.264 encode | Does the selected software support the required profile and concurrent sessions? |
| Expansion | PCIe Gen 2 x1, Gigabit Ethernet and USB 2.0 | Check negotiated links and the bandwidth of the external capture or storage device. |

See the [NXP family overview](https://www.nxp.com/products/i.MX8MMINI) and [consumer data sheet, Table 1](https://cache.nxp.com/docs/en/data-sheet/IMX8MMCEC.pdf#page=2) for operating limits.

## Test a Quad to QuadLite substitution

Consider a kiosk that plays a local clip behind an animated menu. A static boot screen exercises neither sustained decoding nor composition under load. Use the same clip, panel timing, cooling and UI sequence on both assemblies.

1. Record codec, resolution, frame rate and the decoder selected by the player. Check the GPU renderer separately.
2. Run playback alone, then animate the menu. Log dropped frames, UI response time, CPU utilization and temperature after warm-up.
3. Restart playback after suspend and measure the first valid frame. Check audio synchronization and whether the same backend is selected.

If the required hardware decode path disappears, hold the substitution until the alternative passes the workload limits. Use the {doc}`video decoder checklist </guides/linux/verify-hardware-video-decoding>` to collect evidence.

## Linux and Cortex-M4 integration

Pin the Linux BSP, boot firmware, device tree and M4 firmware together. Record who controls each shared clock and pin before testing a Linux restart. For camera designs that require an on-chip ISP and neural accelerator, examine the {doc}`i.MX 8M Plus <imx8m-plus>` and verify the full sensor-to-model route.
