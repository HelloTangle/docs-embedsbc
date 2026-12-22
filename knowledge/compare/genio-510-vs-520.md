---
content_updated: "2026-12-23"
---

# Genio 510 vs. 520 for Cameras and Board Migration

~~~{eval-rst}
.. meta::
   :description: Compare MT8370 and MT8371 pinouts, ISP modes, NPU support and display routing. Download a Genio 510 to 520 migration checklist for hardware and Linux.
~~~

**Genio 510 and Genio 520 are not pin-compatible.** The 510 (MT8370) lists two ISPs and a 3.2 TOPS NPU. The 520 (MT8371) offers a 9 TOPS NPU but lists one ISP. If a design needs two simultaneous 16 MP30 processed streams, moving to the 520 removes the documented dual-camera mode.

For more processing capacity on an existing 510 layout, investigate the 700 first. For a new design that needs the 520's accelerator and two processed cameras, evaluate the 720.

~~~{raw} html
<figure class="selection-map">
  <div><span>Genio 510 · MT8370</span><strong>Compatible pinout</strong><span>Genio 700 · MT8390</span></div>
  <div><span>Genio 510 · MT8370</span><strong>New chip layout</strong><span>Genio 520 · MT8371</span></div>
  <div><span>Genio 520 · MT8371</span><strong>Compatible pinout</strong><span>Genio 720 · MT8391</span></div>
  <figcaption>Chip-level migration paths. For a system on module, check the module connector and power contract separately.</figcaption>
</figure>
~~~

## MT8370 vs. MT8371 specifications

| Decision | {doc}`Genio 510 (MT8370) </processors/mediatek/genio-510>` | {doc}`Genio 520 (MT8371) </processors/mediatek/genio-520>` |
| --- | --- | --- |
| Can the same solder footprint be used? | 15 × 15 mm VFBGA, 0.4 mm pitch | 13.8 × 11.8 mm VFBGA, 0.4 mm pitch |
| What changes on the CPU? | 2 × Cortex-A78 and 4 × Cortex-A55 | 2 × Cortex-A78 and 6 × Cortex-A55 |
| How much memory is listed? | Up to 8 GB LPDDR4X, 32-bit or 64-bit | Up to 8 GB LPDDR4X or 16 GB LPDDR5(X), 32-bit |
| What can the ISPs process? | One 32 MP30 camera or two 16 MP30 cameras | One 16 MP30 camera |
| How many CSI links are present? | Two four-lane links | Two four-lane links |
| What is the NPU rating? | 3.2 TOPS, fifth generation | 9 TOPS, eighth generation |
| What about the built-in panel? | Two four-lane DSI links at 1.2 Gb/s per lane | One four-lane DSI link at 2.5 Gb/s per lane with an LVDS alternative |
| Is UFS an option? | Storage list includes eMMC 5.1, SD and SPI NOR | Adds two-lane UFS 3.1 |

The [Genio 510 specifications and FAQ](https://genio.mediatek.com/genio-510) and [Genio 520 specifications and FAQ](https://genio.mediatek.com/genio-520) confirm the package and compatibility differences. For AI comparisons, use the NPU figures on both sides. The 520's 10 TOPS figure covers the platform.

## Can the existing panel move to the 520?

Suppose a panel accepts two synchronized four-lane DSI inputs. The 510 lists an aggregate raw lane capacity of **2 × 4 × 1.2 = 9.6 Gb/s** across its two ports. The 520 lists **1 × 4 × 2.5 = 10 Gb/s** on one port. The higher total on the 520 cannot supply a missing second input.

First confirm that the original board drives the panel in dual-link mode. Check the panel's timing sheet for a supported single-link mode and confirm the receiver's lane-rate limit. If dual link is mandatory, include a bridge or a panel change in the redesign estimate. For a single-link alternative, verify timing with the {ref}`display bandwidth calculator <display-calculator>`.

## Which camera and AI workloads favor each chip?

| Requirement | First candidate | Test that can change the decision |
| --- | --- | --- |
| Two Bayer sensors need independent image processing at 16 MP30 | 510, subject to ISP software access | Run both sensors with distinct exposure settings. Confirm independent output and retained frame counts. |
| One 16 MP30 sensor feeds a model that misses its deadline | 520 | Profile preprocessing, inference and display wait separately. Check accuracy and end-to-end delay after conversion. |
| Two inputs arrive already processed | Evaluate both | Verify the required capture paths, memory layouts and timestamps with both active. The ISP count alone cannot settle this case. |
| Two processed cameras plus the newer accelerator | {doc}`Genio 720 </processors/mediatek/genio-720>` | Confirm the dual ISP mode and concurrent recording on the target image. |

The operating system can change the shortlist. In [IoT Yocto v26.0](https://genio.mediatek.com/doc/iot-yocto/latest/sw/yocto/release-notes/iot-yocto-v26.0-release-note.html), ONNX Runtime runs on the CPU on the 510 and supports NPU acceleration on the 520. The public build also excludes ISP support for RAW and YUV sensors on the 510. Document the build configuration and runtime when reporting a result. A comparison between CPU and NPU execution measures the two software paths as well as the chips.

## How much of the design can be reused?

For a **soldered processor**, reopen the schematic and PCB layout. Audit the power sequence, memory topology, boot storage, display, camera and high-speed pins. Equal ball pitch alone cannot preserve a layout.

For a **system on module**, the processor sits on the module. The carrier may survive a change if both modules expose compatible connector signals, rail requirements, reset timing and mechanical clearances. Check each required route against the {doc}`carrier compatibility procedure </guides/linux/som-carrier-board-compatibility>`.

Download the {download}`Genio migration checklist <templates/genio-migration.csv>`. Use one copy per proposed assembly and mark each decision with a schematic reference or a test result.

1. Eliminate combinations that cannot drive the installed panel or deliver the required camera outputs.
2. Run the same clip and model inputs on both images. Keep the input resolution, precision, accuracy target, enclosure and measurement boundaries fixed. Record any differences in operator placement.
3. Estimate one-time changes from engineering hours, prototype quotes and qualification work. Include recurring memory, panel, bridge and assembly costs in each complete unit quote.
4. If the redesign saves money per unit, divide the extra one-time cost by the verified per-unit saving and round up to a whole unit. If unit cost stays flat or rises, volume alone cannot recover that expense.

For a reusable design within the newer family, see {doc}`Genio 420 vs. 520 vs. 720 <genio-420-vs-520-vs-720>`. To separate a raw diagnostic path from a second processed stream, use the {doc}`520 vs. 720 camera tests <genio-520-vs-720>`.
