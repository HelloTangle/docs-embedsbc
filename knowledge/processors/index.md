# Processors

```{eval-rst}
.. meta::
   :description: Browse embedded SoC profiles by vendor, with specifications, official architecture diagrams, Linux support, and design constraints.
```

Explore embedded SoCs by architecture, accelerators, memory, I/O, software support, and manufacturer-stated applications. Each profile identifies its device scope and links to the underlying documentation.

## Allwinner processors by application

| Design | Processor profiles | Compare or verify |
| --- | --- | --- |
| Display and local inference | {doc}`A523 <allwinner/a523>`, {doc}`A733 <allwinner/a733>` | {doc}`Panel and accelerator choices </compare/a523-vs-a733>` |
| Industrial control | {doc}`T527 <allwinner/t527>`, {doc}`T536 <allwinner/t536>` | {doc}`Fieldbus and MCU requirements </compare/t527-vs-t536>` |
| Linux panels | {doc}`T113 <allwinner/t113>`, {doc}`D1 <allwinner/d1>` | {doc}`Arm and RISC-V migration </compare/t113-vs-d1>` |
| Camera recording | {doc}`V853 <allwinner/v853>`, {doc}`V851S <allwinner/v851s>` | {doc}`Capture buffer sizing </guides/linux/size-embedded-vision-buffers>` |
| Industrial dual displays | {doc}`T507 <allwinner/t507>` | {doc}`Panel interfaces </compare/mipi-dsi-vs-lvds-vs-edp>` |
| HDMI playback | {doc}`H616 <allwinner/h616>`, {doc}`H618 <allwinner/h618>` | {doc}`Codec and output limits </compare/h616-vs-h618>` |
| Wireless audio | {doc}`R128 <allwinner/r128>` | Check analog outputs and PSRAM by variant. |

## Recently added

- {doc}`Rockchip RK3506 <rockchip/rk3506>` for industrial panels and dual RMII. Compare {doc}`RK3506 and T113-S3 </compare/rk3506-vs-t113-s3>`.
- Allwinner {doc}`T507 <allwinner/t507>` for camera terminals, {doc}`H616 <allwinner/h616>` for playback and {doc}`R128 <allwinner/r128>` for wireless audio.

- {doc}`TI AM62P <ti/am62p>` for multi-screen HMI and {doc}`TI AM64x <ti/am64x>` for industrial communication and real-time control.
- {doc}`Rockchip RK3566 <rockchip/rk3566>` for mirrored displays and {doc}`RK3568 <rockchip/rk3568>` for storage and network gateways.
- {doc}`NXP i.MX 8M Mini <nxp/imx8mmini>` for Linux panels with variant-specific video acceleration.

- Allwinner {doc}`T536 <allwinner/t536>` for industrial control, {doc}`D1 <allwinner/d1>` for RISC-V applications and {doc}`V853 <allwinner/v853>` and {doc}`V851S <allwinner/v851s>` for embedded cameras.

- {doc}`TI AM68A <ti/am68a>` and {doc}`TI AM69A <ti/am69a>` for multi-camera capture and parallel inference.
- {doc}`NXP i.MX 91 <nxp/imx91>` for Linux gateways with dual Ethernet and CAN FD.

- {doc}`MediaTek Genio 420 <mediatek/genio-420>` for single-camera systems sharing a design with the 520 or 720.
- {doc}`Genio 360 <mediatek/genio-360>` and {doc}`Genio 360P <mediatek/genio-360p>` for display, camera capture and local inference.

- {doc}`Rockchip RK3572 <rockchip/rk3572>` for camera, display and industrial embedded designs.
- {doc}`AMD Ryzen AI Embedded X100 <amd/ryzen-ai-embedded-x100>` for x86 embedded compute and on-device inference.
- {doc}`Amlogic A123X and C305X2 <amlogic/a123x-c305x2>` for industrial vision and low-power camera designs.
- {doc}`Amlogic A311Y3 <amlogic/a311y3>` for multi-camera, multimedia and local inference.

- {doc}`TI AM62A7 <ti/am62a7>` for embedded vision with an RGB-IR ISP and dedicated inference.
- {doc}`NXP i.MX 8M Plus <nxp/imx8m-plus>` for Linux vision, imaging and on-device inference.
- {doc}`NXP i.MX 93 <nxp/imx93>` for Linux control applications and Ethos-U65 edge inference.
- {doc}`NXP i.MX 94 <nxp/imx94>` for TSN networking and real-time control.
- {doc}`MediaTek Genio Pro 5100 <mediatek/genio-pro-5100>` for multi-camera vision, higher-speed I/O and on-device models.

- {doc}`TI AM67A <ti/am67a>` for industrial vision, multi-camera input and dedicated inference.
- {doc}`Samsung Exynos Auto V920 <samsung/exynos-auto-v920>` for automotive cockpit graphics, camera processing and infotainment.
- {doc}`NXP i.MX 952 <nxp/imx952>` for RGB-IR vision, sensor fusion and heterogeneous real-time processing.
- {doc}`MediaTek Genio 720 <mediatek/genio-720>` and {doc}`Genio 520 <mediatek/genio-520>` for edge inference and multimedia, with different ISP configurations.
- {doc}`Qualcomm Dragonwing IQ10 <qualcomm/dragonwing-iq10>` for multi-camera robotics perception and real-time control.
- {doc}`Allwinner A733 <allwinner/a733>` for heterogeneous Arm and RISC-V processing, display, and multimedia acceleration.
- {doc}`SpacemiT K3 <spacemit/k3>` for RVA23 Linux applications and vector AI acceleration.
- {doc}`NVIDIA Jetson Thor <nvidia/jetson-thor>` for Blackwell-based robotics, sensor processing, and edge inference.

## Core profiles

- {doc}`Rockchip RK3588 <rockchip/rk3588>` for high-resolution multimedia and PCIe 3.0 expansion.
- {doc}`Rockchip RK3576 <rockchip/rk3576>` for embedded vision, UFS 2.0 and CAN FD.
- {doc}`NXP i.MX 95 <nxp/imx95>` for Linux and real-time workloads, industrial interfaces and on-chip inference.
- {doc}`Broadcom BCM2712 <broadcom/bcm2712>` for Cortex-A76 computing, VideoCore graphics and PCIe-connected I/O.
- {doc}`NVIDIA Jetson Orin <nvidia/jetson-orin>` for choosing among Orin Nano, NX and AGX modules.

## Additional profiles

- {doc}`Qualcomm Dragonwing IQ9 <qualcomm/dragonwing-iq9>` for industrial edge AI with IQ-9075 configuration choices.
- {doc}`Qualcomm Dragonwing IQ8 <qualcomm/dragonwing-iq8>` for IQ-8275-based vision and control workloads.
- {doc}`Rockchip RV1126B <rockchip/rv1126b>` for camera capture, ISP, inference and hardware video.
- {doc}`Intel Processor N100 <intel/n100>` for compact x86 systems and Quick Sync media acceleration.
- {doc}`TI AM62x <ti/am62x>` for HMI, gateways and programmable real-time I/O.

See the {doc}`RK3588 vs. RK3576 selection guide </compare/rk3588-vs-rk3576>` for a side-by-side view.

```{toctree}
:caption: Rockchip
:maxdepth: 1
:hidden:

RK3588 <rockchip/rk3588>
RK3576 <rockchip/rk3576>
RK3568 <rockchip/rk3568>
RK3566 <rockchip/rk3566>
RK3506 <rockchip/rk3506>
RK3572 <rockchip/rk3572>
RV1126B <rockchip/rv1126b>
```

```{toctree}
:caption: NXP
:maxdepth: 1
:hidden:

i.MX 8M Plus <nxp/imx8m-plus>
i.MX 8M Mini <nxp/imx8mmini>
i.MX 93 <nxp/imx93>
i.MX 91 <nxp/imx91>
i.MX 94 <nxp/imx94>
i.MX 95 <nxp/imx95>
i.MX 952 <nxp/imx952>
```

```{toctree}
:caption: Broadcom
:maxdepth: 1
:hidden:

BCM2712 <broadcom/bcm2712>
```

```{toctree}
:caption: NVIDIA
:maxdepth: 1
:hidden:

Jetson Orin <nvidia/jetson-orin>
Jetson Thor <nvidia/jetson-thor>
```

```{toctree}
:caption: Qualcomm
:maxdepth: 1
:hidden:

Dragonwing IQ9 <qualcomm/dragonwing-iq9>
Dragonwing IQ8 <qualcomm/dragonwing-iq8>
Dragonwing IQ10 <qualcomm/dragonwing-iq10>
```

```{toctree}
:caption: MediaTek
:maxdepth: 1
:hidden:

Genio 720 <mediatek/genio-720>
Genio 520 <mediatek/genio-520>
Genio 420 <mediatek/genio-420>
Genio 360P <mediatek/genio-360p>
Genio 360 <mediatek/genio-360>
Genio Pro 5100 <mediatek/genio-pro-5100>
```

```{toctree}
:caption: Amlogic
:maxdepth: 1
:hidden:

A311Y3 (A9) <amlogic/a311y3>
A123X and C305X2 <amlogic/a123x-c305x2>
```

```{toctree}
:caption: AMD
:maxdepth: 1
:hidden:

Ryzen AI Embedded X100 <amd/ryzen-ai-embedded-x100>
```

```{toctree}
:caption: Intel
:maxdepth: 1
:hidden:

Processor N100 <intel/n100>
```

```{toctree}
:caption: Texas Instruments
:maxdepth: 1
:hidden:

AM62x Sitara <ti/am62x>
AM62P <ti/am62p>
AM64x <ti/am64x>
AM62A7 <ti/am62a7>
AM67A <ti/am67a>
AM68A <ti/am68a>
AM69A <ti/am69a>
```

```{toctree}
:caption: Samsung
:maxdepth: 1
:hidden:

Exynos Auto V920 <samsung/exynos-auto-v920>
```

```{toctree}
:caption: Allwinner
:maxdepth: 1
:hidden:

A733 <allwinner/a733>
A523 <allwinner/a523>
T536 <allwinner/t536>
T527 <allwinner/t527>
T507 <allwinner/t507>
T113 <allwinner/t113>
D1 <allwinner/d1>
V853 <allwinner/v853>
V851S <allwinner/v851s>
H618 <allwinner/h618>
H616 <allwinner/h616>
R128 <allwinner/r128>
```

```{toctree}
:caption: SpacemiT
:maxdepth: 1
:hidden:

Key Stone K3 <spacemit/k3>
```
