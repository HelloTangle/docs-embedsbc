---
content_updated: "2026-12-05"
---

# NXP i.MX 95 vs. i.MX 952 for Embedded Vision

```{eval-rst}
.. meta::
   :description: Compare NXP i.MX 95 and i.MX 952 for camera inputs, RGB-IR imaging, PCIe, Ethernet and BSP qualification.
```

The i.MX 95 and i.MX 952 both combine Cortex-A55 application cores, real-time Cortex-M processing, imaging hardware and an eIQ Neutron NPU. Start with the camera wiring and the interfaces that must run simultaneously. The i.MX 95 is a candidate for designs that need 10 GbE or two PCIe x1 links on an enabled 19 × 19 mm derivative. The i.MX 952 is a candidate for RGB-IR imaging and sensor fusion, provided the selected package, camera pipeline and network routing meet the design. NXP lists i.MX 95 as active and i.MX 952 as preproduction on its family pages. Confirm the status of the orderable part. [NXP i.MX 95](https://www.nxp.com/products/i.MX95) · [NXP i.MX 952](https://www.nxp.com/products/i.MX-952)

```{figure} https://cdn.embedsbc.com/docs/knowledge/compare/imx95-vs-imx952/vision-platform-checks.webp
:alt: A selection sequence for i.MX 95 and i.MX 952. Check camera lanes and ISP modes, then Ethernet and PCIe routing, then the part number, BSP and real workload.
:class: engineering-diagram
:target: https://cdn.embedsbc.com/docs/knowledge/compare/imx95-vs-imx952/vision-platform-checks.webp

Selection sequence for a vision design. Check routing and concurrency before choosing the silicon and qualifying the complete pipeline.
```

## Camera and I/O comparison

| Design constraint | i.MX 95 | i.MX 952 |
| --- | --- | --- |
| Application CPU ceiling | Up to six Cortex-A55 cores, up to 1.8 GHz under specified conditions | Up to four Cortex-A55 cores, up to 1.7 GHz under specified conditions |
| CSI-2 lane allocation | Two four-lane interfaces, with one multiplexed with DSI | One four-lane or two two-lane interfaces |
| Imaging | ISP up to 500 Mpixel/s with documented multi-camera modes | ISP up to 500 Mpixel/s with documented RGB-IR support |
| Ethernet | Two 1 GbE controllers, plus 10 GbE on the 19 × 19 mm package where enabled | Two 1 GbE controllers. The MAC1 SGMII interface shares the PCIe PHY |
| PCIe Gen 3 | Up to two x1 links on 19 × 19 mm or one x1 on 15 × 15 mm | One x1 link, with the shared-PHY constraint when SGMII is needed |
| USB | One USB 3.0 and one USB 2.0 interface | Two USB 2.0 interfaces |

These are family or package limits. Verify feature enables and signal routing on the selected device and carrier. [NXP i.MX 95 industrial data sheet](https://docs.nxp.com/bundle/IMX95IEC/page/topics/introduction.html) · [NXP i.MX 952 industrial data sheet](https://www.nxp.com/docs/en/data-sheet/IMX952IEC.pdf#page=2)

## Work through a two-camera design

Consider two 3840 × 2160 sensors at 30 frames/s each with RAW12 output. Multiply width × height × frame rate × bits per pixel to get **2.99 Gb/s of active image payload per stream**. Divide by two lanes to get about **1.49 Gb/s per lane** before CSI-2 overhead. For the ISP budget, multiply width × height × frame rate × number of streams to get about **498 Mpixel/s**, close to the published 500 Mpixel/s ceiling. These are illustrative calculations. NXP documents a two-4K30 configuration. Use the actual sensor link frequency, packet overhead, ISP mode and concurrent processing requirements to confirm that the selected pipeline can sustain it.

If the design also needs an NVMe drive and a second Ethernet connection using SGMII, check the i.MX 952's shared PHY before laying out the board. An alternative MAC interface may fit if the selected package and carrier expose it. On i.MX 95, check the package and whether a camera interface shares pins with your intended DSI display. A part-family block diagram is a starting point for the routing review. [NXP i.MX 95 block diagram](https://www.nxp.com/assets/block-diagram/en/i.MX95.pdf) · [NXP i.MX 952 block diagram](https://www.nxp.com/assets/block-diagram/en/i.MX952.pdf)

## Check whether an existing design can migrate

Review board-level signal assignments separately from software images. For a common carrier using two module SKUs, use the module vendors' pin maps. For a board with the SoC soldered directly, use the ordering-specific package and pinout tables. NXP lists hardware compatibility and software migration application notes for the i.MX 95 and i.MX 952. [NXP i.MX 952 documentation](https://www.nxp.com/products/i.MX952#documentation)

| Reuse question | Evidence to gather before committing |
| --- | --- |
| Can the same camera connector and display be used? | Record the lane count and mapping for each sensor and panel. Check which combinations can run simultaneously on the proposed routing. |
| Can NVMe and the second Ethernet port run together? | Record the PHY interface selected by the schematic. Where SGMII shares the PCIe PHY, check whether RGMII or RMII is exposed and meets the network requirements. |
| Can the existing Linux image configuration be carried forward? | Identify the target boot configuration, DTB, camera driver and tuning files for each SKU. Keep an image manifest for each tested configuration. |

## Qualify the software on the target hardware

1. Select the orderable part and confirm the package, silicon revision, enabled features and production status.
2. Match the NXP Linux BSP, camera driver, ISP configuration and NPU runtime to that hardware. Record the exact versions. [NXP i.MX Linux BSPs](https://www.nxp.com/design/design-center/software/embedded-software/i-mx-software/embedded-linux-for-i-mx-applications-processors:IMXLINUX)
3. Run capture, inference and the required display, recording or networking workload together. Measure sustained frame rate, frame drops, end-to-end latency and temperature on the target system.

For full specifications, see {doc}`/processors/nxp/imx95` and {doc}`/processors/nxp/imx952`.

## Capture what changes before approving a migration

| Change | Pin down before board release | Verify before sign-off |
| --- | --- | --- |
| Package and board routing | Exact ordering codes, pinout, power rails, shared PHYs and carrier connectors. | Schematic review against both package tables. |
| Sensor and image processing | Sensor mode, lane assignments, controls, ISP tuning and output formats. | Raw and processed capture together, with the intended display and inference workload active. |
| Software image | BSP version, selected device tree, firmware, runtime and model export. | Cold boot, correct model execution, application acceptance and supported recovery. |

Estimate schematic work, sensor retuning, model conversion and regression time separately. Mark evidence tied to the previous design so it can be repeated on the target.
