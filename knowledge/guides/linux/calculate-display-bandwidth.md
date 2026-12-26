---
content_updated: "2026-12-26"
---

# Display Bandwidth & Pixel Clock Calculator for Embedded Linux

~~~{eval-rst}
.. meta::
   :description: Interactive display bandwidth & pixel clock calculator for embedded Linux: check DSI D-PHY lane rates, line-time limits, blanking & framebuffer traffic.
~~~

**Formula:** For progressive scan, **pixel clock = horizontal total × vertical total × refresh rate**. Use active pixels to estimate visible payload, total timing (including blanking) to check the pixel clock and DSI line time, and the stored memory format to estimate framebuffer scanout traffic.

[Jump to Calculator](#display-calculator) · [Step 1: Panel Timing](#step-1-read-the-complete-panel-timing) · [Step 2: 4-Lane DSI Check](#step-2-can-four-dsi-lanes-carry-rgb888) · [Step 3: Framebuffer Memory](#step-3-estimate-memory-traffic-independently) · {doc}`All Calculators </guides/calculators>`

(display-calculator)=
## Display bandwidth calculator

Enter total pixels per line and total lines per frame **including blanking**. The DSI check assumes uncompressed video with one active row delivered within each line period. Choose the transmitted pixel format and the stored framebuffer format separately.

~~~{raw} html
<form id="display-budget" class="engineering-budget" hidden>
  <div class="db-head">
    <strong>Display timing</strong>
    <div><button type="button" data-mode="hd">720p60</button>
    <button type="reset">Reset to 1080p60</button></div>
  </div>
  <fieldset>
    <legend>Progressive scan</legend>
    <div class="db-grid">
      <label>Active width (px)<input name="width" type="number" min="1" value="1920" required></label>
      <label>Active height (lines)<input name="height" type="number" min="1" value="1080" required></label>
      <label>Refresh (Hz)<input name="hz" type="number" min="0.001" step="any" value="60" required></label>
      <label>Horizontal total (px)<input name="ht" type="number" min="1" value="2200" required></label>
      <label>Vertical total (lines)<input name="vt" type="number" min="1" value="1125" required></label>
      <label>Stored format<select name="bytes">
        <option value="4">XRGB8888</option><option value="3">RGB888</option><option value="2">RGB565</option>
      </select></label>
    </div>
  </fieldset>
  <fieldset>
    <legend>DSI over D-PHY</legend>
    <div class="db-grid">
      <label>Wire format<select name="bits">
        <option value="24">RGB888</option><option value="18">RGB666 packed</option><option value="24">RGB666 loose</option><option value="16">RGB565</option>
      </select></label>
      <label>Data lanes<select name="lanes"><option>1</option><option>2</option><option>3</option><option selected>4</option></select></label>
      <label>Rate per lane (Mb/s)<input name="rate" type="number" min="0.001" step="any" value="900" required></label>
    </div>
  </fieldset>
  <div class="db-results" aria-live="polite" aria-atomic="true">
    <dl class="db-grid">
      <div><dt>Pixel clock</dt><dd data-value="clock"></dd></div>
      <div><dt>Active payload</dt><dd data-value="payload"></dd></div>
      <div><dt>Scanout reads</dt><dd data-value="memory"></dd></div>
      <div><dt>Average per lane</dt><dd data-value="average"></dd></div>
      <div><dt>Raster rate per lane</dt><dd data-value="raster"></dd></div>
      <div><dt>One framebuffer</dt><dd data-value="frame"></dd></div>
    </dl>
    <p class="db-status"></p>
  </div>
</form>
~~~

Try **750 Mb/s** per lane at the default timing. Compare the line-time warning with Step 2. Positive time remaining still needs to cover packets and PHY transitions. Memory estimates assume a tightly packed, linear framebuffer with one read per refresh.

~~~{raw} html
<figure class="selection-map">
  <div><span>Active area × refresh</span><strong>Pixels per second</strong><span>Multiply by transmitted bits per pixel</span></div>
  <div><span>Total raster × refresh</span><strong>Pixel clock</strong><span>Check line time and link mode</span></div>
  <div><span>Stored stride × height</span><strong>Bytes per frame</strong><span>Multiply by scanout rate</span></div>
  <figcaption>Three calculations for one display. A link rate is measured in bits per second and memory traffic in bytes per second.</figcaption>
</figure>
~~~

## Step 1. Read the complete panel timing

Consider this illustrative progressive 60 Hz mode. Use the specified mode for the actual panel, including its allowed clock tolerance. A resolution label alone omits the blanking intervals.

| Direction | Active | Front porch | Sync width | Back porch | Total |
| --- | ---: | ---: | ---: | ---: | ---: |
| Horizontal, pixels | 1920 | 88 | 44 | 148 | 2200 |
| Vertical, lines | 1080 | 4 | 5 | 36 | 1125 |

The pixel clock is **2200 × 1125 × 60 = 148.5 MHz**. One line takes 2200 ÷ 148.5 MHz = **14.81 µs**. If a Linux mode reports a clock of 148500 kHz, convert to Hz before dividing by the totals. Use the actual clock for fractional refresh rates.

## Step 2. Can four DSI lanes carry RGB888?

Assume 24 transmitted bits per pixel, four D-PHY data lanes, no compression and a continuously refreshed video stream. The clock lane carries no pixel payload.

| Calculation | Result | Interpretation |
| --- | ---: | --- |
| 1920 × 1080 × 60 × 24 | 2.986 Gb/s | Visible pixels across all lanes |
| Visible payload ÷ 4 | 746.496 Mb/s | Per-lane frame average before packet overhead |
| 148.5 MHz × 24 ÷ 4 | 891 Mb/s | Per-lane estimate at the raster pixel rate |

**Would 750 Mb/s per lane work?** The frame average appears to fit. But one active line contains 46,080 bits. At four lanes of 750 Mb/s each, it takes **15.36 µs** to send the pixels alone. A host that must deliver each active line within its 14.81 µs line period would already miss the deadline.

At 900 Mb/s per lane the same payload takes 12.8 µs. The remaining 2.01 µs must accommodate the required timing and packet activity. Check sync packets, headers, checksums, blanking policy and high-speed transitions in the selected host mode. A burst transfer can have a shorter usable window. Neither the average nor the 891 Mb/s estimate guarantees a valid configuration.

## Step 3. Estimate memory traffic independently

An XRGB8888 framebuffer typically stores four bytes per pixel even when the panel receives RGB888. For a tightly packed linear surface the stride is 7680 bytes. One scanout reads roughly **7680 × 1080 × 60 = 497.664 MB/s** in decimal units.

| Change | Effect on the estimate |
| --- | --- |
| Allocate three scanout buffers | Capacity rises to 23.73 MiB. Reading one per refresh still costs about 497.664 MB/s. |
| Add a second independent 1280 × 720 XRGB8888 display at 60 Hz | Add 221.184 MB/s for a combined 718.848 MB/s. |
| Composite video into the UI | Count source reads and destination writes separately. A direct overlay has a different traffic pattern. |

Use the allocated stride for capacity and check actual fetched bytes for traffic. Padding, cropping, compression and cache behavior can change memory bus counters. See the {doc}`RAM sizing example </guides/edge-ai/estimate-ram-edge-ai>` and {doc}`vision DDR worksheet <ddr-bandwidth-embedded-vision>`.

## Verify the selected mode

Record the active totals and clock, the programmed lane rate, the on-wire pixel packing and each plane's format. Repeat with all outputs running and check for display underruns under sustained load. For LVDS or eDP, replace the DSI calculation with that link's mapping or coding rules using the {doc}`display interface comparison </compare/mipi-dsi-vs-lvds-vs-edp>`.

## Sources

- [Linux DRM user API, mode timing fields](https://docs.kernel.org/gpu/drm-uapi.html)
- [AN4860, DSI video mode bandwidth and timing](https://www.st.com/content/ccc/resource/technical/document/application_note/group0/1d/b8/33/4f/dc/0a/45/52/DM00287601/files/DM00287601.pdf/jcr%3Acontent/translations/en.DM00287601.pdf)
- [Linux DRM/KMS framebuffers and planes](https://docs.kernel.org/gpu/drm-kms.html)
