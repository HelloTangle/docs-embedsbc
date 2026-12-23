---
content_updated: "2026-12-23"
---

# Industrial HMI Platform Selection: Display, Control and Inference

~~~{eval-rst}
.. meta::
   :description: Compare embedded HMI architectures using panel compatibility, CAN FD timing and end-to-end inference measurements on the intended carrier.
~~~

An industrial HMI can run its display, fieldbus and light model on the application CPU, or delegate selected work to a real-time core or inference accelerator. Screen candidates using the actual panel and control requirements first. Then test whether offloading helps the complete workload within its power and latency limits.

~~~{figure} https://cdn.embedsbc.com/docs/knowledge/compare/industrial-hmi-platform-selection/hmi-control-paths.webp
:alt: A display path traces UI output to the panel, and a scoring path traces input through model execution to the checked output.
:class: engineering-diagram

Record the display path and model execution path on the same carrier and software image.
~~~

## Choose the panel route before comparing CPUs

~~~{raw} html
<figure class="selection-map">
  <div><span>Fixed panel</span><strong>Match the receiver</strong><span>Check DSI mode, LVDS mapping or eDP training</span></div>
  <div><span>Two connectors</span><strong>Count distinct views</strong><span>Map images to controllers and physical links</span></div>
  <div><span>Live overlay</span><strong>Allocate planes</strong><span>Check scaling and fallback composition</span></div>
  <figcaption>Use the panel drawing, the display controller limits and the production UI together.</figcaption>
</figure>
~~~

Start with the {doc}`display interface comparison </compare/mipi-dsi-vs-lvds-vs-edp>`. If a bridge is required, include its initialization and resume behavior in the test. For a terminal combining two panels with logging, use the {doc}`T527 and RK3568 workload example </compare/t527-vs-rk3568>`. If a serial port connects to a field device, confirm the {doc}`UART and line transceiver combination </compare/uart-vs-rs232-vs-rs485>` before ordering the cable.

## Compare two implementation approaches

The following approaches are generic design options. On the bench, record the board revision, panel interface, boot image ID, device tree, firmware and runtime version before repeating the test on another candidate.

| Workload | Application CPU path | Dedicated processing path |
| --- | --- | --- |
| User interface | Run the application and compositor on Linux. Check display controller and panel support. | Use the same display validation, and check contention when other processors or accelerators are active. |
| Fieldbus and control | Handle traffic in Linux and measure loop timing under concurrent load. | Assign timing-critical work and compatible peripherals to a real-time core. Confirm interrupt ownership and recovery behavior. |
| Local model scoring | Run the reference model on the application CPU and record the full latency and power budget. | Confirm which operations are delegated, which fall back to the CPU, and what firmware or shared memory the accelerator needs. |

## Qualify an LVDS panel, CAN FD and local scoring together

Consider an HMI with one LVDS panel, periodic CAN FD traffic and a quantized anomaly model. Use the same panel, traffic schedule, input set and enclosure conditions on both candidates.

| Gate | Pass evidence |
| --- | --- |
| Display | The panel reaches its specified timing, renders the production UI and recovers after blanking or wake. Check lane mapping, power sequencing and backlight control if the panel stays dark. |
| Touch response | Replay the same taps during a full redraw and model execution. Compare {doc}`touch-to-display latency </guides/linux/measure-touch-to-display-latency>` and missing responses against separate limits. Score the first tap after wake separately. |
| Fieldbus | A physical peer sees the required traffic. Measure missing frames, errors and worst-case loop jitter while the display and model are active. |
| Model | Record accuracy, p95 end-to-end latency and whole-board power. Include preprocessing and any fallback in the timing. The result meets the target with the HMI and CAN workload active. |

If both approaches meet the requirements, compare software maintenance and the time needed to validate changes. If either misses a hard display or control requirement, resolve that constraint before ranking inference performance. This is a selection workflow. Capture measured results on the intended hardware. [Linux display configuration](https://docs.kernel.org/gpu/drm-kms.html) · [Linux CAN documentation](https://docs.kernel.org/networking/can.html)

## Isolate the first failed gate

| Failure under combined load | First diagnostic check |
| --- | --- |
| Panel is dark or the requested mode never becomes active | Check whether the display stack selected the expected connector and mode. Verify the panel enable, backlight control and lane mapping before changing application load. |
| Touch highlight is late but the physical output is on time | Compare input delivery, event handler entry and frame submission under the same bus load. If only the full redraw adds delay, repeat with the changing region alone. |
| Control misses deadlines while the display is active | Compare the loop and interrupt timestamps with a baseline without display traffic. Check peripheral ownership and distinguish bus errors from scheduling delay. |
| Scoring p95 increases while accuracy holds | Compare end-to-end timing with the model profile. Look for queueing, CPU fallback and input or output transfers. |

Keep a passing baseline for each gate, then repeat with the other workloads enabled. For the individual procedures, see {doc}`SocketCAN bring-up </guides/linux/can-fd-socketcan>` and {doc}`end-to-end model benchmarking </guides/edge-ai/benchmark-an-npu>`.
