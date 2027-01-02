# Processors

```{eval-rst}
.. meta::
   :description: Find embedded SoCs by processor model or vendor. Compare camera, display, networking and inference requirements with block diagrams and Linux integration checks.
```

Look up a model for specifications and diagrams, or [choose by application](#choose-by-application) to compare designs.

## Find a processor

~~~{raw} html
<span id="core-profiles"></span><span id="additional-profiles"></span>
<div id="processor-filter" hidden>
  <label for="processor-query">Model or vendor</label>
  <div>
    <input type="search" id="processor-query" placeholder="Try i.MX 93 or RK35" autocomplete="off" spellcheck="false">
    <button type="button">Clear</button>
  </div>
  <p role="status"></p>
</div>
~~~

```{toctree}
:caption: Rockchip
:maxdepth: 1

RK3588 <rockchip/rk3588>
RK3588S <rockchip/rk3588s>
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

BCM2712 <broadcom/bcm2712>
```

```{toctree}
:caption: NVIDIA
:maxdepth: 1

Jetson Orin <nvidia/jetson-orin>
Jetson Thor <nvidia/jetson-thor>
```

```{toctree}
:caption: Qualcomm
:maxdepth: 1

Dragonwing IQ9 <qualcomm/dragonwing-iq9>
Dragonwing IQ8 <qualcomm/dragonwing-iq8>
Dragonwing IQ10 <qualcomm/dragonwing-iq10>
```

```{toctree}
:caption: MediaTek
:maxdepth: 1

Genio 720 (MT8391) <mediatek/genio-720>
Genio 520 (MT8371) <mediatek/genio-520>
Genio 420 (MT8371LV) <mediatek/genio-420>
Genio 700 (MT8390) <mediatek/genio-700>
Genio 510 (MT8370) <mediatek/genio-510>
Genio 360P <mediatek/genio-360p>
Genio 360 <mediatek/genio-360>
Genio Pro 5100 <mediatek/genio-pro-5100>
MT8883 (5G IoT) <mediatek/mt8883>
```

```{toctree}
:caption: Amlogic
:maxdepth: 1

A311Y3 (A9) <amlogic/a311y3>
A123X and C305X2 <amlogic/a123x-c305x2>
```

```{toctree}
:caption: AMD
:maxdepth: 1

Ryzen AI Embedded X100 <amd/ryzen-ai-embedded-x100>
```

```{toctree}
:caption: Intel
:maxdepth: 1

Processor N100 <intel/n100>
```

```{toctree}
:caption: Texas Instruments
:maxdepth: 1

AM62L (AM62L31, AM62L32) <ti/am62l>
AM62x (AM623, AM625) <ti/am62x>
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

Exynos Auto V920 <samsung/exynos-auto-v920>
```

```{toctree}
:caption: Allwinner
:maxdepth: 1

A733 <allwinner/a733>
A527 <allwinner/a527>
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
R328 <allwinner/r328>
```

```{toctree}
:caption: SpacemiT
:maxdepth: 1

Key Stone K3 <spacemit/k3>
```

## Choose by application

| Design | Compare candidates | First check |
| --- | --- | --- |
| Industrial control | {doc}`i.MX 93 vs. i.MX 94 </compare/imx93-vs-imx94>` | Which packets must pass between field ports? |
| Gateway with storage | {doc}`T527 vs. RK3568 </compare/t527-vs-rk3568>` | Can the storage link and network ports operate together? |
| Linux display and graphics | {doc}`AM623 vs. AM625 </compare/am623-vs-am625>` | Can the UI meet its response limit with software rendering? |
| Operator panel | {doc}`RK3506 vs. T113-S3 </compare/rk3506-vs-t113-s3>` | Trace the panel and both Ethernet paths to the carrier. |
| Multi-camera inference | {doc}`AM67A vs. AM68A vs. AM69A </compare/am67a-vs-am68a-vs-am69a>` | Count simultaneous ISP outputs and model inputs. |
| Camera recording over cellular | {doc}`MT8883 <mediatek/mt8883>` | Check concurrent encoders and how long uploads take to catch up after a 5G outage. |
| Reusing a Genio layout | {doc}`Genio 510 vs. 520 </compare/genio-510-vs-520>` | Check chip footprint, panel link count and Linux ISP access. |
| Camera and display | {doc}`Genio 520 vs. 720 </compare/genio-520-vs-720>` | Check sensor mode, preview and encoding together. |
| Recording to NVMe | {doc}`RK3588 vs. RK3588S </compare/rk3588-vs-rk3588s>` | Can a single Gen2 lane sustain the stored pixel format? |
| Multimedia and expansion | {doc}`RK3588 vs. RK3576 </compare/rk3588-vs-rk3576>` | Map the display, storage and PCIe routes. |
| Media throughput vs. industrial real-time | {doc}`RK3588 vs. i.MX 95 </compare/rk3588-vs-imx95>` | Decide between 64-bit bus / PCIe 3.0 ×4 and ECC / TSN / Cortex-M partitioning. |
| Edge CUDA vs. physical AI / VLMs | {doc}`Jetson Orin vs. Jetson Thor </compare/jetson-orin-vs-thor>` | Check power envelope (sub-40 W vs. 40–130 W), memory capacity and FP4 vs. INT8 precision. |
| Pi 5 / CM5 ecosystem vs. integrated NPU | {doc}`BCM2712 vs. RK3588S </compare/bcm2712-vs-rk3588s>` | Compare external PCIe Gen2 ×1 sharing against on-die 6 TOPS NPU and dual Combo PHYs. |
| Onboard 8K codecs vs. CUDA / TensorRT | {doc}`RK3588 vs. Jetson Orin </compare/rk3588-vs-jetson-orin>` | Check whether hardware video encode and PCIe 3.0 ×4 outweigh CUDA operator coverage. |
| Entry industrial NPU vs. dual-1080p HMI / PRU | {doc}`i.MX 93 vs. TI AM62x </compare/imx93-vs-am62x>` | Verify 9352 Ethos-U65 NPU against AM625 3D GPU, triple CAN FD and feature-code C PRUs. |
| x86 compatibility vs. Arm MIPI / 6 TOPS NPU | {doc}`Intel N100 vs. RK3588 </compare/intel-n100-vs-rk3588>` | Balance UEFI/Windows/Quick Sync against 64-bit LPDDR, MIPI CSI-2 and client-SKU limits. |
| RVA23 RISC-V vector AI vs. mature Arm64 | {doc}`SpacemiT K3 vs. RK3588 </compare/spacemit-k3-vs-rk3588>` | Weigh 60 TOPS RVV 1.0 and 8 PCIe 3.0 lanes against 8K codecs and Arm64 distro readiness. |
| Industrial vision: 10 GbE ECC vs. 4× CSI-2 | {doc}`NXP i.MX 95 vs. TI AM67A </compare/imx95-vs-am67a>` | Compare LPDDR5 ECC + TSN/10 GbE against four direct CSI-2 links, RGB-IR and DMPAC. |
| Low-power AI IPC: 4K45 AI-ISP vs. RGB-IR ECC | {doc}`RV1126B vs. TI AM62A7 </compare/rv1126b-vs-am62a7>` | Balance 12 MP / 4K45 RKNN encoding against LPDDR4 inline ECC and 12-bit RGB-IR ISP. |
| 2035 longevity & UFS 3.1 vs. PCIe 3.0 ×4 & 8K | {doc}`Genio 720 vs. RK3588 </compare/genio-720-vs-rk3588>` | Compare 6 nm 9 TOPS NPU / dual 16 MP ISP / TSN against 64-bit LPDDR and HDMI-in. |
| Pi 5 / CM5 Arm MIPI vs. x86-64 Quick Sync | {doc}`BCM2712 vs. Intel N100 </compare/bcm2712-vs-intel-n100>` | Weigh native CSI-2/GPIO and CM5 carrier design against 9 PCIe 3.0 lanes and UEFI. |
| 4× CSI-2 & R5F ECC vs. 64-bit & PCIe 3.0 ×4 | {doc}`TI AM67A vs. RK3588 </compare/am67a-vs-rk3588>` | Compare direct 4-camera RGB-IR/DMPAC and 4× CAN FD against 8K codecs and HDMI-in. |
| High-TOPS CUDA vs. industrial M7/M33 & TSN | {doc}`Jetson Orin vs. i.MX 95 </compare/jetson-orin-vs-imx95>` | Balance 34–275 TOPS TensorRT modules against LPDDR5 ECC, 10 GbE and EdgeLock. |
| Dual-VPAC 32 TOPS ECC vs. CUDA / TensorRT | {doc}`TI AM69A vs. Jetson Orin </compare/am69a-vs-jetson-orin>` | Compare 3× CSI-2, dual 4K60 codecs and ECC against 34–275 TOPS GPU modules. |
| M33 + ECC + TSN vs. PCIe 3.0 & SATA/USB3 | {doc}`i.MX 93 vs. RK3568 </compare/imx93-vs-rk3568>` | Weigh inline ECC, EdgeLock and TSN against 4×A55, NVMe/SATA and 4K60 HMI. |
| 16c Zen 5 + 16× PCIe 4 vs. CUDA modules | {doc}`AMD X100 vs. Jetson Orin </compare/ryzen-ai-x100-vs-jetson-orin>` | Compare 45–120 W x86 UEFI + 50 NPU TOPS against Arm CSI-2 and 34–275 TOPS TensorRT. |
| Dense 50/100 TOPS + TSN vs. CUDA / TRT | {doc}`Dragonwing IQ9 vs. Jetson Orin </compare/dragonwing-iq9-vs-jetson-orin>` | Balance 2/4-PMIC IQ-9075 + CAN FD/UFS against JetPack modules and CUDA coverage. |

For a different workload, browse {doc}`all platform comparisons </compare/index>`.

## Allwinner processors by application

| Design | Processor profiles | Compare or verify |
| --- | --- | --- |
| Two Ethernet links and a display | {doc}`A527 <allwinner/a527>`, {doc}`A733 <allwinner/a733>` | {doc}`Internal eDP or external HDMI </compare/a527-vs-a733>` |
| Display and local inference | {doc}`A523 <allwinner/a523>`, {doc}`A733 <allwinner/a733>` | {doc}`Panel and accelerator choices </compare/a523-vs-a733>` |
| Industrial control | {doc}`T527 <allwinner/t527>`, {doc}`T536 <allwinner/t536>` | {doc}`Fieldbus and MCU requirements </compare/t527-vs-t536>` |
| Linux panels | {doc}`T113 <allwinner/t113>`, {doc}`D1 <allwinner/d1>` | {doc}`Arm and RISC-V migration </compare/t113-vs-d1>` |
| Camera recording | {doc}`V853 <allwinner/v853>`, {doc}`V851S <allwinner/v851s>` | {doc}`Capture buffer sizing </guides/linux/size-embedded-vision-buffers>` |
| Industrial dual displays | {doc}`T507 <allwinner/t507>` | {doc}`Panel interfaces </compare/mipi-dsi-vs-lvds-vs-edp>` |
| HDMI playback | {doc}`H616 <allwinner/h616>`, {doc}`H618 <allwinner/h618>` | {doc}`Codec and output limits </compare/h616-vs-h618>` |
| Microphone arrays | {doc}`R328 <allwinner/r328>` | Input routing, package choice and capture memory |
| Wireless audio | {doc}`R128 <allwinner/r128>` | Check analog outputs and PSRAM by variant. |

## Recently added

- {doc}`MediaTek MT8883 <mediatek/mt8883>` for connected cameras. Check the Android inference path and size the local recording queue.

- {doc}`Allwinner R328 <allwinner/r328>` for microphone arrays. Compare S2 and S3 packages and size a pre-trigger audio buffer.
- {doc}`TI AM62L <ti/am62l>` for a single DSI or parallel RGB panel. Check which layers need software composition.
- MediaTek {doc}`Genio 510 <mediatek/genio-510>` and {doc}`Genio 700 <mediatek/genio-700>` for dual-camera and dual-display designs.
- {doc}`Allwinner A527 <allwinner/a527>` for networked displays. Check CPU speed grades, Ethernet PHYs and panel routing.
- {doc}`Rockchip RK3588S <rockchip/rk3588s>` for compact camera and display systems. Check the two shared PHYs before routing NVMe and USB.
- {doc}`Rockchip RK3506 <rockchip/rk3506>` for industrial panels and dual RMII.
- Allwinner {doc}`T507 <allwinner/t507>` for camera terminals, {doc}`H616 <allwinner/h616>` for playback and {doc}`R128 <allwinner/r128>` for wireless audio.
