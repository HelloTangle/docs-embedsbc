---
content_updated: "2027-01-02"
---

# Embedded Linux Engineering Calculators

```{eval-rst}
.. meta::
   :description: Free browser-based embedded Linux calculators for CSI-2, DDR, display, PCIe, CAN FD, 5G outage buffer, Edge AI RAM, flash endurance, power & Modbus.
```

Size embedded hardware bottlenecks before committing to a SoC, carrier board or cooling envelope. Every calculator below runs locally in your browser with zero login and pairs directly with Linux verification commands (`lspci`, `media-ctl`, `mmc extcsd`, `cgroup v2`, `tegrastats`) so you can reconcile first-order estimates against real hardware measurements.

## Camera, vision and display bandwidth

~~~{raw} html
<div class="calc-hub-grid">
  <article class="calc-card">
    <div>
      <h3>MIPI CSI-2 Lane Bandwidth</h3>
      <p>Check whether one or multiple sensors fit inside a receiver's D-PHY lane rate.</p>
      <ul>
        <li><strong>Inputs:</strong> Resolution, fps, bits/pixel, lane count, overhead</li>
        <li><strong>Outputs:</strong> Active pixel rate, per-lane Mb/s, headroom</li>
      </ul>
    </div>
    <a class="calc-launch" href="linux/mipi-csi-2-basics.html#camera-budget">Open CSI-2 calculator →</a>
  </article>
  <article class="calc-card">
    <div>
      <h3>Vision Frame Buffer Sizing</h3>
      <p>Budget capture, ISP and encoder buffer pools before running out of contiguous RAM.</p>
      <ul>
        <li><strong>Inputs:</strong> Width, height, pixel format, queue depth, stream count</li>
        <li><strong>Outputs:</strong> Per-frame size, total pool MiB, stride impact</li>
      </ul>
    </div>
    <a class="calc-launch" href="linux/size-embedded-vision-buffers.html#frame-budget">Open buffer calculator →</a>
  </article>
  <article class="calc-card">
    <div>
      <h3>Embedded Vision DDR Bandwidth</h3>
      <p>Sum concurrent camera writes, ISP reads, encoder reads and preview traffic on shared DRAM.</p>
      <ul>
        <li><strong>Inputs:</strong> Active streams, pixel format, pipeline passes, bus width/rate</li>
        <li><strong>Outputs:</strong> Aggregate MB/s, share of theoretical DRAM peak</li>
      </ul>
    </div>
    <a class="calc-launch" href="linux/ddr-bandwidth-embedded-vision.html#ddr-budget">Open DDR calculator →</a>
  </article>
  <article class="calc-card">
    <div>
      <h3>Display Panel Bandwidth</h3>
      <p>Verify pixel clock and link rate across MIPI DSI, LVDS, eDP and HDMI outputs.</p>
      <ul>
        <li><strong>Inputs:</strong> Resolution, refresh rate, color depth, blanking overhead</li>
        <li><strong>Outputs:</strong> Pixel clock (MHz), raw link rate (Gb/s)</li>
      </ul>
    </div>
    <a class="calc-launch" href="linux/calculate-display-bandwidth.html#display-calculator">Open display calculator →</a>
  </article>
</div>
~~~

## Edge AI, storage and expansion

~~~{raw} html
<div class="calc-hub-grid">
  <article class="calc-card">
    <div>
      <h3>Edge AI Peak RAM Budget</h3>
      <p>Separate staggered startup peaks from overlapped load-plus-inference OOM spikes.</p>
      <ul>
        <li><strong>Inputs:</strong> Model params, INT4/8/FP16/32, packing %, OS, loader, KV/buffers</li>
        <li><strong>Outputs:</strong> Packed weights, staggered vs. overlapped peak, headroom</li>
      </ul>
    </div>
    <a class="calc-launch" href="edge-ai/estimate-ram-edge-ai.html#edge-ai-ram-budget">Open Edge AI RAM calculator →</a>
  </article>
  <article class="calc-card">
    <div>
      <h3>PCIe Link Bandwidth</h3>
      <p>Compare bidirectional payload traffic against Gen1–Gen5 encoding ceilings on shared uplinks.</p>
      <ul>
        <li><strong>Inputs:</strong> Negotiated Gen1–Gen5, ×1–×16 width, upstream/downstream MB/s</li>
        <li><strong>Outputs:</strong> Directional ceiling (MB/s), link utilization %</li>
      </ul>
    </div>
    <a class="calc-launch" href="linux/pcie-bandwidth-embedded-ai.html#pcie-budget">Open PCIe calculator →</a>
  </article>
  <article class="calc-card">
    <div>
      <h3>eMMC &amp; NVMe Write Endurance</h3>
      <p>Estimate flash service life from capacity, rated P/E cycles, WAF and daily host writes.</p>
      <ul>
        <li><strong>Inputs:</strong> Usable GB, P/E cycles, WAF, GB/day, target service years</li>
        <li><strong>Outputs:</strong> Raw TBW, effective host TB, estimated years &amp; annual wear %</li>
      </ul>
    </div>
    <a class="calc-launch" href="storage/emmc-health-on-linux.html#storage-endurance-budget">Open endurance calculator →</a>
  </article>
  <article class="calc-card">
    <div>
      <h3>Offline Queue &amp; 5G Outage Buffer</h3>
      <p>Size local flash quota and reconnect drain time for multi-camera recording or IoT telemetry.</p>
      <ul>
        <li><strong>Inputs:</strong> Streams, Mbit/s, metadata kB/s, outage hours, uplink Mbit/s, GB quota</li>
        <li><strong>Outputs:</strong> Ingest MB/s, outage backlog GB, storage headroom &amp; drain time</li>
      </ul>
    </div>
    <a class="calc-launch" href="linux/embedded-linux-offline-telemetry-queue.html#offline-buffer-budget">Open outage buffer calculator →</a>
  </article>
</div>
~~~

## Power, thermal and industrial fieldbuses

~~~{raw} html
<div class="calc-hub-grid">
  <article class="calc-card">
    <div>
      <h3>Power, Battery &amp; Thermal Budget</h3>
      <p>Size average wall/battery draw, runtime hours and closed-enclosure temperature margin.</p>
      <ul>
        <li><strong>Inputs:</strong> Idle/active W, duty %, Wh, efficiency %, ambient °C, Rθ</li>
        <li><strong>Outputs:</strong> Average input W, battery runtime, sustained °C &amp; margin</li>
      </ul>
    </div>
    <a class="calc-launch" href="linux/measure-embedded-device-power.html#power-thermal-budget">Open power/thermal calculator →</a>
  </article>
  <article class="calc-card">
    <div>
      <h3>Modbus RTU Scan Time</h3>
      <p>Check whether every serial field device can be polled inside your control-loop deadline.</p>
      <ul>
        <li><strong>Inputs:</strong> Baud rate, framing, device count, turnaround delay, retries</li>
        <li><strong>Outputs:</strong> Per-device cycle time, total scan cycle (ms)</li>
      </ul>
    </div>
    <a class="calc-launch" href="../compare/modbus-rtu-vs-tcp.html#modbus-scan">Open Modbus calculator →</a>
  </article>
  <article class="calc-card">
    <div>
      <h3>CAN &amp; CAN FD Bus Load</h3>
      <p>Estimate frame wire time, payload throughput and bus utilization across dual bit rates.</p>
      <ul>
        <li><strong>Inputs:</strong> Classical/FD mode, 11/29-bit ID, arb/data kbit/s, bytes, fps</li>
        <li><strong>Outputs:</strong> Frame time (µs), bus load %, kB/s throughput &amp; max fps</li>
      </ul>
    </div>
    <a class="calc-launch" href="linux/can-fd-socketcan.html#can-fd-budget">Open CAN FD calculator →</a>
  </article>
</div>
~~~

## How to pair estimates with Linux measurements

| Sizing stage | Calculator | Confirm on target hardware |
| --- | --- | --- |
| Sensor-to-display path | {ref}`CSI-2 <camera-budget>` · {ref}`Buffers <frame-budget>` · {ref}`DDR <ddr-budget>` · {ref}`Display <display-calculator>` | Inspect `media-ctl -p`, V4L2 negotiated stride, `modetest` panel timings and dropped-frame counters. |
| Model & accelerator fit | {ref}`Edge AI RAM <edge-ai-ram-budget>` · {ref}`PCIe <pcie-budget>` | Check `cgroup v2` `memory.peak`, `sudo lspci -vv` (`LnkSta`) and CPU fallback logs. |
| Field longevity & cooling | {ref}`Storage endurance <storage-endurance-budget>` · {ref}`Outage buffer <offline-buffer-budget>` · {ref}`Power & thermal <power-thermal-budget>` | Trend `mmc extcsd read`, `df -h`, `iostat -xm 5`, input wattmeter and closed-box soak temps. |
| Industrial fieldbus timing | {ref}`Modbus RTU <modbus-scan>` · {ref}`CAN FD bus load <can-fd-budget>` | Measure turnaround delay (`stty`) or live bus load (`canbusload`, `ip -details -statistics link show can0`). |

For end-to-end worked sizing examples, walk through the {doc}`dual 1080p60 camera budget <linux/dual-camera-bandwidth>`, {doc}`all platform comparisons </compare/index>` and the {doc}`processor directory </processors/index>`.
