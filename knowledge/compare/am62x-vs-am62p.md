---
content_updated: "2026-12-23"
---

# AM62x vs. AM62P for Multi-Display HMI

~~~{eval-rst}
.. meta::
   :description: Compare AM62x and AM62Px for OLDI, DPI and DSI panels. Check GPU variants, assign overlays and estimate display read traffic for a Linux HMI.
~~~

Start with **AM62x** for one or two panels that fit the available OLDI and DPI routes. Choose **AM62P** for evaluation when the design needs native MIPI DSI, three independent screens or a dedicated video codec. For a 3D interface on AM62P, shortlist **AM62P52 or AM62P54**.

~~~{raw} html
<figure class="selection-map">
  <div><span>One dual-link panel</span><strong>One image</strong><span>Reserve both OLDI links</span></div>
  <div><span>Two different views</span><strong>Two scanouts</strong><span>Check OLDI and DPI together</span></div>
  <div><span>Three views + video</span><strong>AM62P</strong><span>Allocate four pipelines</span></div>
  <figcaption>Count physical links, independent images and hardware layers separately.</figcaption>
</figure>
~~~

## AM62x and AM62Px specifications for panel design

TI uses AM62Px for the AM62P family. The final digits matter when a Linux application requires accelerated composition.

| Selection criterion | {doc}`AM62x </processors/ti/am62x>` | {doc}`AM62P </processors/ti/am62p>` |
| --- | --- | --- |
| Display combination | Dual display on supported devices. Check OLDI and parallel RGB pins. | Up to three outputs via OLDI, DPI and MIPI DSI. Check the combined timing set. |
| 3D graphics | AM625 includes a GPU. AM623 lacks it. | P54 and P52 include a GPU. P34 and P32 omit it. |
| Video playback | Budget decoding for the chosen software path. | The four listed variants include video encode and decode hardware. Confirm stream format and driver support. |
| DRAM interface | 16-bit DDR4 or LPDDR4 | 32-bit LPDDR4 |

**Can a single screen justify AM62P?** Yes, especially when a native DSI panel also needs hardware video decoding. For a single DSI status screen, first check whether the {doc}`AM62L display pipeline </processors/ti/am62l>` can handle the final image. For OLDI or DPI, use the {doc}`AM623 and AM625 variant table <am623-vs-am625>` to separate a GPU requirement from the panel connection.

## Does a three-screen layout fit the compositor?

Assume the main panel shows video, an instrument layer and a warning banner. Two smaller displays each need one independent image. AM62P provides four display pipelines with at most two assigned to any one display.

| Proposed allocation | Main | Second | Third | Result |
| --- | ---: | ---: | ---: | --- |
| Each layer scanned out separately | 3 | 1 | 1 | Exceeds both limits |
| Render the banner into the instrument layer | 2 | 1 | 1 | Fits the count. Test blending and scaling. |
| Blank the third display only | 3 | 1 | 0 | Still exceeds the main display limit |

The second layout requires the renderer to update the combined surface when a warning changes. Check whether alpha blending works over the decoded video and how long a warning takes to appear while the video is playing.

## Estimate the extra traffic before testing

A full 1920 × 1080 XRGB8888 surface at 60 Hz requires **497.664 MB/s** of active pixel reads at four bytes per pixel. Two additional 1280 × 720 surfaces at the same rate add 442.368 MB/s. Together they account for about **940 MB/s** before the video plane, composition writes and other clients. This example assumes uncompressed linear surfaces and decimal MB. It is a traffic estimate, not a measured DRAM limit.

On the target, save the active plane assignments and renderer name. Trigger a warning while video plays, then repeat after suspend and resume. Record the longest interval between the input event and visible warning, per-screen missed refreshes and any software rendering fallback. Compare with the acceptance targets in the {doc}`industrial HMI guide <industrial-hmi-platform-selection>`.

## Sources

- [TI AM62x datasheet, display features and device comparison](https://www.ti.com/lit/ds/symlink/am625.pdf)
- [TI AM62Px datasheet, page 1 and Table 4-1](https://www.ti.com/lit/ds/symlink/am62p.pdf)
- [Linux DRM/KMS display objects and planes](https://docs.kernel.org/gpu/drm-kms.html)
