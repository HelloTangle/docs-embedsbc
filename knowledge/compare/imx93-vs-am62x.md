---
content_updated: "2026-12-23"
---

# i.MX 93 vs. TI AM62x

```{eval-rst}
.. meta::
   :description: Compare NXP i.MX 93 (9352/9332) vs. TI AM62x (AM623/AM625) across Cortex-A55 vs. A53, Ethos-U65 NPU, 3D GPU, PRU real-time I/O, inline ECC and Linux BSPs.
```

Shortlist **NXP i.MX 93** (specifically NPU-equipped **MIMX9352** derivatives) when a low-power industrial gateway or smart sensor needs an integrated **Arm Ethos-U65 microNPU**, an EdgeLock Secure Enclave, faster 16-bit LPDDR4X memory (up to 3.7 GT/s) and a Cortex-M33 real-time core. Shortlist **TI AM62x** (AM623 or AM625) when the design prioritizes **dual 1080p60 HMI displays with 3D graphics (AM625)**, up to four Cortex-A53 cores, three native CAN FD (MCAN) controllers, or deterministic programmable I/O via **PRU cores** (ordering feature code C).

Both families use **variant-gated silicon**: on i.MX 93, `MIMX9352` includes the Ethos-U65 NPU while `MIMX9332` does not; on TI AM62x, `AM625` includes 3D graphics while `AM623` omits the GPU, and PRU availability requires feature code `C`. Always lock the full ordering code before evaluating a SoM.

```{figure} https://cdn.embedsbc.com/docs/knowledge/compare/imx93-vs-am62x/architecture-paths.webp
:alt: NXP i.MX 93 pairs one or two Cortex-A55 cores and a Cortex-M33 with an optional Ethos-U65 microNPU and 16-bit inline ECC memory up to 3.7 GT/s, while TI AM62x pairs one to four Cortex-A53 cores and a Cortex-M4F with optional 3D GPU on AM625, optional PRU cores and dual 1080p60 display output.
:class: engineering-diagram
:target: https://cdn.embedsbc.com/docs/knowledge/compare/imx93-vs-am62x/architecture-paths.webp

Industrial entry-tier split: i.MX 93 differentiates on integrated Ethos-U65 inference and EdgeLock security, while TI AM62x differentiates on AM625 dual-display 3D HMI, triple CAN FD and optional PRU real-time I/O.
```

## Screen on the hard requirements first

| Design question | NXP i.MX 93 | TI AM62x (AM623 / AM625) | What decides the shortlist |
| --- | --- | --- | --- |
| Need an integrated NPU for local ML inference? | Arm Ethos-U65 microNPU on supported derivatives (`MIMX9352`; absent on `MIMX9332`) | No integrated NPU on AM623/AM625 (CPU inference only; step up to AM62A7/AM67A for NPU) | Choose i.MX 9352 when tinyML or lightweight vision must run off-CPU within a low power envelope. |
| Need dual 1080p60 HMI with OpenGL ES / Vulkan 3D GPU? | 4-lane MIPI DSI, LVDS and parallel display options; no 3D GPU highlighted for HMI | AM625 / AM625-Q1 include 3D GPU (OpenGL ES 3.1, Vulkan 1.2) and dual 1080p60 output; AM623 omits GPU | Choose TI AM625 for rich dual-screen industrial HMIs; compare against {doc}`AM623 vs. AM625 <am623-vs-am625>`. |
| Need deterministic custom fieldbus / bit-banged I/O? | Cortex-M33 up to 250 MHz | Cortex-M4F up to 400 MHz + optional dual-core PRU (feature code C) + dedicated Cortex-R5F device manager | Choose TI AM62x with feature code C when sub-microsecond deterministic I/O calls for PRU cores. |
| Need up to 8 GB DRAM or higher memory clock? | 16-bit LPDDR4/4X with inline ECC, up to 3.7 GT/s | 16-bit DDR4 (up to 8 GB) or LPDDR4 (up to 4 GB) with inline ECC, up to 1600 MT/s | Both protect memory with inline ECC; i.MX 93 offers higher LPDDR4X rate, while AM62x supports DDR4 up to 8 GB. |
| Need multiple native CAN FD ports? | Industrial serial/Ethernet focus (check exact pinmux for CAN) | Three native MCAN (CAN FD) controllers + CPSW3G Gigabit Ethernet with TSN | Choose TI AM62x when multi-bus CAN FD connectivity is a primary gateway requirement. |

## Published SoC specifications

Specifications reflect NXP's i.MX 93 family documentation and TI's AM62x datasheet (`SPRSP58C`). Confirm exact SKU feature codes, speed grades and pin multiplexing before routing a carrier board.

```{list-table}
:header-rows: 1
:class: spec-table

* - Subsystem
  - NXP i.MX 93 (9352 / 9332)
  - TI AM62x Sitara (AM623 / AM625)
* - Application CPU
  - 1 or 2 × Cortex-A55, up to 1.7 GHz
  - 1, 2 or 4 × Cortex-A53, up to 1.4 GHz (speed-grade dependent)
* - Real-time & control
  - Cortex-M33 up to 250 MHz
  - Cortex-M4F up to 400 MHz (256 KB SRAM), dedicated Cortex-R5F device manager, optional 2 × PRU (feature code C)
* - AI & 3D graphics
  - Arm Ethos-U65 microNPU on `MIMX9352` (no NPU on `MIMX9332`)
  - 3D GPU (OpenGL ES 3.1 / Vulkan 1.2) on AM625/AM625-Q1 (omitted on AM623); no NPU
* - Memory interface
  - 16-bit LPDDR4 or LPDDR4X with inline ECC, up to 3.7 GT/s
  - 16-bit DDR4 (up to 8 GB) or LPDDR4 (up to 4 GB) with inline ECC, up to 1600 MT/s
* - Camera & display
  - 2-lane MIPI CSI, 4-lane MIPI DSI, LVDS and parallel display options
  - 1 × MIPI CSI-2 (1–4 lanes, up to 1.5 Gb/s/lane); dual 1080p60 display (up to 165 MHz pixel clock)
* - Networking & fieldbus
  - 2 × Gigabit Ethernet (one with TSN), 2 × USB 2.0
  - CPSW3G Gigabit Ethernet (TSN-capable), 3 × MCAN (CAN FD), 2 × USB 2.0
* - Storage & security
  - SD/SDIO/eMMC, Octal SPI; EdgeLock Secure Enclave
  - 1 × 8-bit eMMC, 2 × SD/SDIO, OSPI/QSPI; security management subsystem
* - Package
  - 11 × 11 mm (check derivative package options)
  - 425-ball FCCSP (ALW) or 441-ball FCBGA (AMC)
```

[NXP i.MX 93 family page](https://www.nxp.com/products/i.MX93) · [NXP i.MX 93 ordering matrix](https://www.nxp.com/docs/en/fact-sheet/iMX93FAMFS.pdf#page=4) · [TI AM62x datasheet SPRSP58C](https://www.ti.com/lit/ds/sprsp58c/sprsp58c.pdf) · [TI AM62x silicon errata SPRZ487G](https://www.ti.com/lit/er/sprz487g/sprz487g.pdf)

## Real-time partitioning, NPU vs. GPU, and software lifecycle

Both platforms are designed for long-lifecycle industrial deployments with inline ECC and explicit Linux-to-MCU partitioning, but their co-processor architectures serve different workloads:

- **i.MX 93**: NXP's [i.MX Machine Learning User's Guide](https://www.nxp.com/docs/en/user-guide/UG10166.pdf#page=38) documents a combined Cortex-A, Cortex-M33 and Ethos-U65 inference path. If you plan to run both local ML inference and a deterministic control loop on the Cortex-M33, verify which M33 resources the Ethos-U software claims before assigning timing-critical peripherals.
- **TI AM62x**: TI separates device/power management onto a dedicated Cortex-R5F, leaves the Cortex-M4F (400 MHz) and optional dual PRU cores free for customer real-time tasks under TI MCU+ SDK and Processor SDK Linux, and provides a clean HMI path on AM625. Always check silicon revision errata—such as TI erratum **i2307** covering ROM OSPI clocking modes—before finalizing boot flash designs.

For HMI responsiveness checks on either platform, use the {doc}`touch-to-display latency measurement guide </guides/linux/measure-touch-to-display-latency>` and {doc}`display bandwidth calculator </guides/linux/calculate-display-bandwidth>`. For enclosure power and thermal sizing, use the {ref}`power and thermal budget calculator <power-thermal-budget>`.

## Workload acceptance checks

| Target product | First candidate | Verification gate before design-in |
| --- | --- | --- |
| Industrial sensor / gateway with local INT8 microNPU inference | NXP i.MX 93 (`MIMX9352`) | Verify full ordering code (exclude `9332`), confirm Ethos-U65 delegate placement and measure M33 loop jitter during model reloads. |
| Dual-1080p60 industrial HMI with 3D UI | TI AM625 | Confirm AM625 SKU with 3D GPU, verify active panel modes via `modetest` (or `/sys/class/drm/*/modes`), and measure end-to-end UI lag with {doc}`touch-to-display latency </guides/linux/measure-touch-to-display-latency>`. |
| Multi-bus CAN FD gateway or custom real-time I/O controller | TI AM623 / AM625 (feature code C) | Verify three MCAN pinmux allocations, test CAN FD frame integrity with `candump`/`cansend`, and check PRU firmware recovery on Linux reboot. |
| Cost-optimized headless industrial Linux node (no GPU/NPU) | Compare `MIMX9332`, `AM623` or `AM62L` | Check power baseline, flash endurance ({ref}`storage endurance calculator <storage-endurance-budget>`) and {doc}`TI AM62L </processors/ti/am62l>` for lower-cost tiers. |

## Next steps

- Inspect full subsystem details in the {doc}`NXP i.MX 93 profile </processors/nxp/imx93>` and {doc}`TI AM62x profile </processors/ti/am62x>`.
- Explore intra-family steps in {doc}`i.MX 91 vs. i.MX 93 <imx91-vs-imx93>`, {doc}`i.MX 93 vs. i.MX 94 <imx93-vs-imx94>`, {doc}`AM623 vs. AM625 <am623-vs-am625>` and {doc}`AM62x vs. AM62P <am62x-vs-am62p>`.
- Review HMI and gateway selection checklists in {doc}`industrial HMI platform selection <industrial-hmi-platform-selection>` and {doc}`industrial gateway platform migration <industrial-gateway-platform-migration>`.
