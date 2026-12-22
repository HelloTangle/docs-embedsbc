---
content_updated: "2026-12-23"
---

# MediaTek Genio 520 vs. 720 for Embedded Cameras

~~~{eval-rst}
.. meta::
   :description: Compare MediaTek Genio 520 and 720 camera modes, ISP capacity and NPU ratings, and verify a common carrier design.
~~~

The Genio 520 and 720 share MediaTek's published 9 TOPS NPU rating and up to 10 TOPS platform rating. For camera products, the first sizing question is how many streams need image signal processing at once. MediaTek lists one ISP on Genio 520 and two on Genio 720. [MediaTek Genio 520](https://genio.mediatek.com/genio-520) · [MediaTek Genio 720](https://genio.mediatek.com/genio-720)

~~~{figure} https://cdn.embedsbc.com/docs/knowledge/compare/genio-520-vs-720/genio-camera-paths.webp
:alt: One Genio 520 camera path through a single ISP and two Genio 720 processed camera paths shown as alternative designs.
:class: engineering-diagram
:target: https://cdn.embedsbc.com/docs/knowledge/compare/genio-520-vs-720/genio-camera-paths.webp

Representative camera paths based on MediaTek's published ISP modes. Check the sensor and mode combination on your shipping image.
~~~

## Compare the published camera configurations

| Design input | Genio 520 (MT8371) | Genio 720 (MT8391) |
| --- | --- | --- |
| ISP count | One | Two |
| Published ISP modes | One 16 MP sensor at 30 fps | One 32 MP sensor or two 16 MP sensors, at 30 fps |
| CSI-2 interfaces | Two documented interfaces | Two documented interfaces |
| Inference rating | 9 TOPS NPU, up to 10 TOPS platform | 9 TOPS NPU, up to 10 TOPS platform |
| Software to qualify | Exact board image, sensor driver, ISP and model runtime | Same classes of deliverables, plus simultaneous pipelines where required |

Two CSI inputs give you two transport interfaces. The number of streams your product can process also depends on the selected ISP and software route. Define the required output for each sensor before deciding whether the Genio 520 can meet the design. For example, a second sensor used for raw diagnostics needs validation on a different path than a second camera delivering a processed video feed.

| Required concurrent outputs | What the published specifications support | What to verify on the carrier |
| --- | --- | --- |
| One processed 16 MP stream at 30 fps plus a raw diagnostic feed | The processed stream fits a published mode on either chip. That mode alone does not establish a concurrent raw capture path | Confirm that the BSP can route the diagnostic feed to a raw capture node while keeping the processed feed at 30 fps. Check both memory formats and per-stream drops |
| Two processed 16 MP streams at 30 fps | MediaTek lists this dual-camera ISP mode for the 720. The published 520 ISP specification lists one 16 MP stream at 30 fps | On the 720, verify both sensors, lane assignments, tuning profiles and ISP outputs together. Repeat while the required display, encoder or inference workload is active |

If the raw diagnostic feed is required, set its minimum resolution and frame rate before evaluating the 520. Testing a low-rate raw feed and later increasing it can change receiver and memory load. Record these targets alongside the processed stream's acceptance criteria. [MediaTek Genio 520 specifications](https://genio.mediatek.com/genio-520) · [MediaTek Genio 720 specifications](https://genio.mediatek.com/genio-720)

## Do two low-resolution cameras fit one ISP?

Two 1920 × 1080 cameras at 30 fps produce **124.416 million active pixels per second**. That is below the 480 million pixels per second implied by a single 16 MP30 stream. The arithmetic says nothing about the number of independent exposure loops, tuning contexts or simultaneous output queues.

For two Bayer sensors, disable automatic exposure during an identification test and change one sensor at a time. Then restore the intended controls and expose one scene to a brightness change. Verify the responding stream, its frame IDs and the continuity of the other feed. For a second camera delivering YUV from an external ISP, confirm the BSP can route that stream alongside the first processed output.

If an existing 510 design already processes both sensors, compare the {doc}`510 and 520 migration paths <genio-510-vs-520>` before moving to a single ISP.

## Qualify one carrier with two variants

MediaTek describes the processors as pin-to-pin and software compatible. Verify the module or carrier implementation and device image before reusing a design. Record sensor lane mapping, optics, tuning data, output formats, display and USB routing, and the thermal grade. On each variant, test the required streams first separately, then together with display, encode or inference active. Compare dropped frames and capture-to-result latency using the same measurement boundary.

For detailed specifications, see {doc}`/processors/mediatek/genio-520` and {doc}`/processors/mediatek/genio-720`. For shared camera links, see {doc}`/guides/linux/csi2-virtual-channels`.

## Document what each input must deliver

| Required path | Hardware resource to account for | Software evidence |
| --- | --- | --- |
| Raw diagnostic feed | Receiver and DMA route, independent of any processed output requirement. | Raw capture node, correct source identity, format and sustained frame count. |
| Processed camera feed | Receiver route plus ISP assignment, sensor tuning and processed output buffers. | Per-stream format, actual frame rate and the required image controls. |
| Two simultaneous feeds | Combined lane load, ISP occupancy and memory traffic for both outputs. | With both streams enabled, log per-node queue depth, misses and any dropped frames. |

Count sensor links and processed outputs separately. If a target image cannot expose the raw and processed paths together, record it as a BSP limitation for that release. Use the {doc}`media graph guide </guides/linux/v4l2-media-graph>` to identify the capture nodes before measuring.

For a design that needs more processed streams than these paths document, consult the {doc}`higher-capacity camera and software profile </processors/mediatek/genio-pro-5100>` and verify the BSP release for the intended sensor modes.
