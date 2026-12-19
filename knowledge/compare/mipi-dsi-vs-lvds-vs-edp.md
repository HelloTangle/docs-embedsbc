---
content_updated: "2026-12-19"
---

# MIPI DSI vs. LVDS vs. eDP for Embedded Displays

~~~{eval-rst}
.. meta::
   :description: Match a panel to its host using DSI modes, LVDS bit mapping or eDP link training. Check a 1080p design and qualify a replacement panel.
~~~

If the panel is fixed, **match its native receiver first**. For a new design, shortlist MIPI DSI when you have a supported initialization sequence, LVDS when the timing and pixel mapping are fixed, or eDP when the host and panel can negotiate a suitable link. All three can serve a 1080p design. The integration risks differ.

~~~{raw} html
<figure class="selection-map">
  <div><span>DSI host</span><strong>D-PHY lanes</strong><span>Panel commands and video timing</span></div>
  <div><span>LVDS transmitter</span><strong>Clock + data pairs</strong><span>Bit mapping and link order</span></div>
  <div><span>eDP source</span><strong>AUX + main link</strong><span>Sink capabilities and training</span></div>
  <figcaption>Trace the path from the display controller to the panel receiver. Touch and backlight control need separate checks.</figcaption>
</figure>
~~~

## What must match at each end?

| Check | MIPI DSI over D-PHY | Panel LVDS / OpenLDI | Embedded DisplayPort |
| --- | --- | --- | --- |
| Data transport | Packets on data lanes with a clock lane | Serialized pixel bits on differential pairs with a forwarded clock | Main link with a separate AUX channel |
| First document to request | Supported lane count, command or video mode and panel initialization sequence | Timing sheet, JEIDA or VESA mapping, color depth and single or dual link | Supported lane counts, link rates, power sequence and AUX requirements |
| Typical integration fault | Panel remains asleep or the host uses the wrong video mode | Stable geometry with incorrect color weights, or interleaved pixels in the wrong order | AUX transactions succeed but link training fails |
| Cable review | Check clock and data routing, lane order and allowed skew | Check pair polarity, clock alignment and odd/even assignment | Check main-link loss, AUX routing and panel power timing |

These are panel interfaces. A matching pin count or connector pitch does not establish electrical compatibility. Check the actual cable drawing, including which side exposes the contacts.

## Worked choice for a 1920 × 1080 service panel

Assume a 60 Hz progressive panel with a 148.5 MHz pixel clock. The carrier exposes four DSI data lanes and a single LVDS link. There is no native eDP route.

1. **DSI candidate.** For RGB888, the timing-based estimate is 148.5 × 24 ÷ 4 = **891 Mb/s per lane**. Check packet timing and both PHY limits using the {doc}`display bandwidth calculation </guides/linux/calculate-display-bandwidth>`. Request the startup commands and confirm that the host supports the panel's video mode.
2. **LVDS candidate.** Suppose the panel requires two links carrying alternating pixels. The single routed link rules out a direct connection regardless of the advertised display resolution. A pin adapter cannot create the missing stream.
3. **eDP candidate.** A bridge would need a supported input mode, AUX access, reset control and a driver. Include bridge initialization and resume in the prototype schedule before treating it as a substitute.

The DSI panel is the first prototype candidate here. If its command sequence is unavailable, the decision remains open. A verified bridge design may be easier to maintain than an undocumented native panel.

## Can a replacement panel reuse the same software?

Start with a test image containing red, green and blue ramps, alternating columns and a one-pixel border. A solid color alone can hide a bit-order error. Record the active timing, inspect both edges and repeat at cold boot and after suspend.

| Observation | Next check |
| --- | --- |
| Color ramps have abrupt jumps | Compare the transmitted bit positions with the receiver's mapping table. |
| Adjacent columns swap in pairs | Check dual-link odd/even ordering and any bridge swap setting. |
| Only a warm reboot works | Compare power, reset and initialization order against the panel timing diagram. |

For a powered panel with no usable image, continue with the {doc}`Linux black-screen procedure </guides/linux/troubleshoot-black-screen>`. For a multi-screen design, allocate independent views in the {doc}`industrial HMI guide <industrial-hmi-platform-selection>` before ordering the harness.

## Sources

- [MIPI Alliance DSI overview](https://www.mipi.org/specifications/dsi)
- [DSI host application note AN4860, video modes and timing](https://www.st.com/content/ccc/resource/technical/document/application_note/group0/1d/b8/33/4f/dc/0a/45/52/DM00287601/files/DM00287601.pdf/jcr%3Acontent/translations/en.DM00287601.pdf)
- [TI LVDS and OpenLDI pixel mapping guide](https://www.ti.com/lit/an/slla325c/slla325c.pdf)
- [Linux DRM helpers for DisplayPort AUX and link configuration](https://docs.kernel.org/gpu/drm-kms-helpers.html)
