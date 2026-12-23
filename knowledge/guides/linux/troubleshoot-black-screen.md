---
content_updated: "2026-12-23"
---

# How to Troubleshoot a Black Screen on Embedded Linux

~~~{eval-rst}
.. meta::
   :description: Trace a black panel from bootloader handoff through DRM connectors, active planes and backlight control. Compare cold boot with resume using read-only checks.
~~~

First establish **when the last visible image disappears**. A logo that vanishes as Linux takes over points to a different transition from a panel that fails only after suspend. Capture logs through a separate console before changing display settings.

~~~{raw} html
<figure class="selection-map">
  <div><span>No DRM connector</span><strong>Driver binding</strong><span>Check panel and bridge dependencies</span></div>
  <div><span>Connector, dark panel</span><strong>Active scanout</strong><span>Check CRTC, plane and backlight</span></div>
  <div><span>Works until resume</span><strong>Power sequence</strong><span>Compare the last good and first bad states</span></div>
  <figcaption>Start at the first missing piece of evidence. A reported connection alone cannot prove that pixels reach the glass.</figcaption>
</figure>
~~~

## 1. Find the display controller and its connectors

These commands read state. Some logs and debug files require additional privileges. On a headless target, save the output through a serial or network console.

~~~sh
uname -r
ls -l /sys/class/drm/
for f in /sys/class/drm/card*-*/status; do
    [ -r "$f" ] || continue
    echo "$f"
    cat "$f" "${f%/status}/modes"
done
dmesg | grep -Ei 'drm|panel|bridge|backlight|dsi|edp|underflow|underrun|defer'
~~~

If the display controller never appears, check its driver and the active device tree. A GPU render node alone cannot drive a panel. If the controller exists but its connector is absent, follow the graph endpoints through the bridge to the panel. Look for an unresolved regulator, clock, GPIO or backlight dependency. An early deferred probe may resolve later, so confirm the final binding.

The modes list shows candidates. A fixed panel can report connected without detecting a cable. Compare the running tree against the board revision with the {doc}`device-tree guide <device-tree-basics>`.

## 2. Is an image actually being scanned out?

When available, use `modetest -c -p` on the correct DRM device to inventory connectors, controllers and planes. With debugfs already mounted and a driver exposing atomic state, inspect the live assignment while the application is running.

~~~sh
for f in /sys/kernel/debug/dri/*/state; do
    [ -r "$f" ] || continue
    echo "$f"
    cat "$f"
done
~~~

| Observation | Next discriminating test |
| --- | --- |
| Connector lists a mode but has no active CRTC | Check compositor output policy and mode-setting errors. Verify which DRM card the compositor opened. |
| CRTC is active but no visible plane covers the panel | Inspect framebuffer assignment, source crop, destination rectangle and alpha. |
| Scanout looks valid and a known pattern appears before login | Compare the desktop session's output layout and rendering path against the working pattern. |
| The screen blanks only during video | Correlate underrun timestamps with video start. Repeat with one plane and check the {doc}`bandwidth budget <calculate-display-bandwidth>`. |

Use the production application's test-pattern mode if possible. Avoid having a second display client take control while diagnosing the original compositor.

## 3. Separate illumination from pixel transport

~~~sh
for b in /sys/class/backlight/*; do
    [ -d "$b" ] || continue
    echo "$b"
    for k in brightness actual_brightness max_brightness bl_power; do
        [ -r "$b/$k" ] && echo "$k=$(cat "$b/$k")"
    done
done
~~~

For a backlit LCD, look for a faint moving pattern under oblique light. If visible, inspect the enable and PWM path. A nonzero driver readback does not measure optical output. An empty backlight directory can be normal for a self-emissive display or a controller managed outside Linux.

If illumination is present, check DSI sleep-exit commands and reset delays, LVDS bit mapping and link order, or eDP AUX and training errors. Use the {doc}`panel interface comparison </compare/mipi-dsi-vs-lvds-vs-edp>` to identify the relevant signals.

## 4. Prove a resume fix

For example, a panel shows the boot logo and desktop but goes dark after suspend. If the same mode and plane return and a faint moving clock remains visible, compare backlight enable timing before changing the pixel clock. If the clock freezes, examine scanout and panel reinitialization as well.

Record the first visible frame time, selected mode and error count across cold boot, warm reboot and repeated resume. Keep a passing and failing trace from the same hardware. A successful reboot alone leaves the original resume fault unresolved.

After the image returns, check whether the first tap wakes the backlight, triggers the control, or does both. Record the expected behavior before testing. If the panel lights up but the control seems frozen, compare the {doc}`first and second tap after wake <measure-touch-to-display-latency>` with the input event log.

## Sources

- [Linux DRM/KMS objects and atomic state](https://docs.kernel.org/gpu/drm-kms.html)
- [Linux backlight controls and readback semantics](https://docs.kernel.org/gpu/backlight.html)
- [Linux DRM bridge and panel helpers](https://docs.kernel.org/gpu/drm-kms-helpers.html)
