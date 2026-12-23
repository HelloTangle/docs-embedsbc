---
content_updated: "2026-12-23"
---

# How to Measure Touch-to-Display Latency on Embedded Linux

~~~{eval-rst}
.. meta::
   :description: Measure touchscreen latency with high-speed video, quantify frame uncertainty and use Linux input and display traces to isolate slow taps or missed responses.
~~~

To measure **touch-to-display latency**, film the instant a finger contacts the panel and the first visible change it triggers in the same recording. Count the frame intervals between those events and divide by the capture rate. Then use Linux timestamps to locate delays inside the system.

A button that lights up immediately can still take seconds to finish an operation. Give visual acknowledgment and operation completion separate limits. For a control panel, measure the physical output independently as well.

~~~{raw} html
<figure class="selection-map">
  <div><span>Camera start</span><strong>First contact</strong><span>Controller senses touch</span></div>
  <div><span>Linux input</span><strong>UI handles press</strong><span>Application submits frame</span></div>
  <div><span>Display controller</span><strong>Panel scans out</strong><span>Pixels change brightness</span></div>
  <div><span>Camera stop</span><strong>Visible feedback</strong><span>Score the same patch</span></div>
  <figcaption>The camera spans the full interaction. Input and presentation traces cover only parts of that interval.</figcaption>
</figure>
~~~

## Set two observable endpoints

1. **Define the input.** Use a single tap on a control that responds on press. For a control designed to act on release, score release separately. Otherwise finger dwell time enters the result. Use an oblique view or a mirror to make contact visible.
2. **Choose a visible target.** Pick a patch of the actual button highlight outside the finger's shadow. Lock exposure and focus. For a dark-to-light transition, one repeatable rule is the first frame where mean patch brightness reaches halfway between its initial and final levels. Keep the patch position fixed across runs.
3. **Check the recording.** Use the capture rate of the original frames. Slow-motion playback may use another rate. Verify the frame spacing and look for duplicates or gaps. With variable spacing, use original capture timestamps if available. Mark unscorable clips separately.
4. **Vary the timing.** Space taps irregularly so they land at different points in the display refresh cycle. Return to the same initial UI state before each tap. Keep camera position, panel refresh rate, brightness and software build in the run notes.

A diagnostic square drawn by a test application can establish a baseline. Repeat on the production control before accepting a release. The diagnostic path may skip animation, data binding or a busy event queue.

## Worked example at 240 fps

Suppose frame 104 first shows contact and frame 117 first meets the brightness threshold. At a verified 240 frames per second, one interval lasts 4.167 ms.

| Quantity | Calculation | Result |
| --- | --- | ---: |
| Elapsed intervals | 117 − 104 | 13 |
| Estimated delay | 1000 × 13 / 240 | 54.17 ms |
| Lower sampling bound | 1000 × 12 / 240 | 50.00 ms |
| Upper sampling bound | 1000 × 14 / 240 | 58.33 ms |

Each endpoint could have occurred anywhere in the interval before its first qualifying frame. Subtracting the two intervals gives a sampling uncertainty of up to one frame period in either direction. This example assumes uniform sampling and ideal event visibility. Motion blur, rolling shutter and inconsistent contact judgments can add error. Place the two observed features near the same camera sensor row where practical.

If the limit for this tap were 55 ms, the interval would straddle it. Repeat with finer timing, such as a calibrated contact sensor and a photodiode on a shared recorder. Check the sensor offset against actual contact. These numbers illustrate the calculation and do not describe tested hardware.

## Use Linux traces to locate a delay

Identify the touchscreen in `/proc/bus/input/devices`. On a test image with `evtest` installed, observe the corresponding `/dev/input/eventN` without grabbing the device. For a type B multitouch device, look for a new nonnegative `ABS_MT_TRACKING_ID` in an unused slot and the `SYN_REPORT` that closes its packet. If `SYN_DROPPED` appears, discard that trace segment and resynchronize the input state before interpreting later events.

| Observation | Investigate next |
| --- | --- |
| A visible tap has no matching input report | Check controller wake-up, filtering and interrupt delivery. Verify that the recorder captured the right input device. |
| The report arrives promptly but the handler runs late | Log handler entry and inspect event queue backlog, blocking calls and CPU scheduling. |
| The handler is prompt but the frame arrives late | Compare drawing time, buffer waits and compositor presentation feedback. Log frame IDs to identify the response frame. |
| Presentation appears timely but camera results vary with patch height | Repeat at fixed upper and lower positions. Check display scan direction and camera rolling shutter before blaming the renderer. |

Use the same clock domain for timestamp subtraction. A simple diagnostic is to log both handler entry and frame submission with `CLOCK_MONOTONIC` in the application. Check the clock used by input events and presentation feedback before including either. Never subtract a video frame time from a Linux timestamp without synchronizing the clocks. A page flip can precede the visible change at the chosen pixel.

## Decide whether the panel passes

Download the {download}`touch latency trial log <templates/touch-to-display-latency.csv>`. Use one row per attempt, including failures. Write the response deadline, observation window and allowed miss count before testing. Keep the camera running through the entire window.

| Run | What to keep separate | What a failure can reveal |
| --- | --- | --- |
| Warm idle | Normal taps at one screen position | Baseline variation from input sampling and refresh |
| Combined load | Same taps during chart redraw, bus traffic and logging | Competition for CPU time or buffers |
| First tap after wake | First tap per wake cycle, then the second tap | A wake-only tap, discarded input or delayed panel enable |

For each run, report attempts, unscorable recordings, missing responses, late responses and valid timed responses. A late response is still a timed result. Keep a missing response out of the percentile calculation and count it against the miss limit. Repeat unscorable trials and retain the original counts.

For nearest-rank p95, sort the timed responses and take entry `ceil(0.95 × N)` counting from one. With 100 scorable taps and two missing responses, p95 is the 94th of 98 timed responses. A good p95 still fails a zero-miss requirement. Report the maximum observed delay and sample count alongside p95.

For a missing first frame, follow the {doc}`black-screen and resume checks <troubleshoot-black-screen>`. If a separate control task also stalls, {doc}`measure Linux scheduling latency <measure-embedded-linux-scheduling-latency>` and compare the results with the {doc}`industrial HMI acceptance checks </compare/industrial-hmi-platform-selection>`.

## Measurement references

- [Kaaresoja and Brewster, measuring touchscreen feedback with a high-speed camera and mirror](https://www.dcs.gla.ac.uk/~stephen/papers/ICMI2010_topi.pdf)
- [Linux multitouch protocol](https://docs.kernel.org/input/multi-touch-protocol.html) and [input event synchronization and overrun handling](https://docs.kernel.org/input/event-codes.html)
- [Linux display controller and page flip semantics](https://docs.kernel.org/gpu/drm-kms.html)
