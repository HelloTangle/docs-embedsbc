---
content_updated: "2026-12-23"
---

# How to Measure Power on an Embedded Linux Device

~~~{eval-rst}
.. meta::
   :description: Measure input power, peak load and energy per task on embedded Linux, and estimate average power, battery runtime and thermal headroom with our calculator.
~~~

Input power depends on the measurement boundary. A meter at the board input includes the board's conversion losses. A meter upstream of the supply can include the supply as well. Choose the boundary that matches the engineering decision and state whether displays, drives, radios and fans are included.

~~~{figure} https://cdn.embedsbc.com/docs/knowledge/guides/linux/measure-embedded-device-power/power-measurement-boundaries.webp
:alt: Input voltage and current are sampled at a defined boundary and aligned with workload markers and completed tasks.
:class: engineering-diagram

State which components are inside the measured boundary before quoting a power or energy figure.
~~~

(power-thermal-budget)=
## Power, battery runtime and thermal budget calculator

Enter measured idle and active board power, workload duty cycle, supply or regulator efficiency, optional battery capacity (use `0` for mains/DC powered systems) and effective system thermal resistance. The calculator estimates average input power (`Average input W = (Idle × (1 − Duty) + Active × Duty) / Efficiency`), battery runtime (`Wh / Average input W`) and steady-state junction/case temperature under sustained active load (`Ambient + Active W × Rθ`).

~~~{raw} html
<form id="power-thermal" class="engineering-budget" hidden>
  <div class="db-head">
    <strong>Power, battery &amp; thermal budget</strong>
    <div>
      <button type="button" data-example="gateway">14 W industrial gateway</button>
      <button type="button" data-example="handheld">37 Wh battery edge node</button>
    </div>
  </div>
  <fieldset>
    <legend>Power profile &amp; supply</legend>
    <div class="db-grid">
      <label>Idle board power (W)<input name="idle" type="number" min="0" step="any" value="4.5" required></label>
      <label>Sustained active power (W)<input name="active" type="number" min="0" step="any" value="14.0" required></label>
      <label>Active duty cycle (%)<input name="duty" type="number" min="0" max="100" step="any" value="60" required></label>
      <label>Battery capacity (Wh, 0=DC)<input name="battery" type="number" min="0" step="any" value="0" required></label>
      <label>Power-path efficiency (%)<input name="efficiency" type="number" min="1" max="100" step="any" value="88" required></label>
    </div>
  </fieldset>
  <fieldset>
    <legend>Thermal enclosure budget</legend>
    <div class="db-grid">
      <label>Ambient temp (°C)<input name="ambient" type="number" step="any" value="45" required></label>
      <label>Effective Rθ (°C/W)<input name="rtheta" type="number" min="0" step="any" value="2.8" required></label>
      <label>Max allowed temp (°C)<input name="tmax" type="number" min="20" step="any" value="95" required></label>
    </div>
  </fieldset>
  <div class="db-results" aria-live="polite" aria-atomic="true">
    <dl class="db-grid">
      <div><dt>Average input power</dt><dd data-value="avg"></dd></div>
      <div><dt>Estimated runtime</dt><dd data-value="runtime"></dd></div>
      <div><dt>Sustained active temp</dt><dd data-value="temp"></dd></div>
      <div><dt>Thermal headroom</dt><dd data-value="margin"></dd></div>
    </dl>
    <p class="db-status"></p>
  </div>
</form>
~~~

Treat these values as a first-order sizing budget before closed-enclosure testing. If your meter already sits upstream of the power supply, set **Power-path efficiency** to `100%` so conversion losses are not counted twice, and match **Effective Rθ** to the same boundary as **Sustained active power** (SoC-to-ambient vs. full-enclosure-to-ambient). Once you record **Idle after readiness** and **Sustained workload** below, replace the preset estimates with your measured numbers, capture cold-start current transients, and verify whether thermal throttling reduces active throughput over a full soak test.

## Capture voltage, current and workload together

| Window | What to record | Why it matters |
| --- | --- | --- |
| Cold startup | Peak current, peak input power, sample rate and time to readiness | Short transients can disappear from a slow average |
| Idle after readiness | Average input power, active interfaces and idle window | Background services and peripheral states affect the baseline |
| Sustained workload | Average and peak power, completed items, throughput and temperature | Throughput changes can make the same power figure misleading |
| Task or burst | Energy over a complete, explicitly marked interval and finished items | The interval must include the work needed to produce the result |

Use a meter and connection rated for the supply and expected peak. Record the sampling interval and any averaging or bandwidth limits. Capture voltage and current together where possible, and multiply samples before averaging if they vary during the run. Align the power trace with workload markers. Record ambient temperature, cooling, input voltage, image ID and payload. [NIST sampling wattmeter note](https://www.nist.gov/system/files/documents/calibrations/tn1221.pdf#page=9)

## Report energy over a clear interval

For regularly spaced paired samples, approximate energy by summing power × sample interval. Divide energy by valid completions in the corresponding window. In an illustrative steady run, 8 W for 20 s is 160 J. If 40 tasks complete, that is 4 J per completed task. Keep incomplete tasks and queue carry-over visible. Specify whether the number includes idle energy and report the baseline if using a baseline-subtracted result.

Repeat the run until temperature and throughput stabilize, or label it as a cold or transient result. See {doc}`sbc-thermal-throttling` for the cooling comparison and {doc}`/guides/edge-ai/benchmark-an-npu` for consistent throughput and latency windows.
