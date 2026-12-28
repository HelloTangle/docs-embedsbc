---
content_updated: "2026-12-28"
---

# PCIe Bandwidth Calculator and Linux Link Checks

~~~{eval-rst}
.. meta::
   :description: Calculate PCIe Gen1 to Gen5 bandwidth for each direction. Verify speed and lane width on Linux and test whether a shared uplink can carry camera or NVMe traffic.
~~~

A PCIe Gen3 ×1 link carries at most **984.6 MB/s in each direction** after line encoding and before packet overhead. To size a system, trace each transfer to the host, add traffic moving in the same direction on each shared segment, then compare the busiest segment with measured payload throughput.

~~~{figure} https://cdn.embedsbc.com/docs/knowledge/guides/linux/pcie-bandwidth-embedded-ai/pcie-link-budget.webp
:alt: Two cameras each send 720 MB/s through independent Gen3 x1 links. Their shared Gen3 x1 uplink cannot carry 1440 MB/s.
:class: engineering-diagram
:target: https://cdn.embedsbc.com/docs/knowledge/guides/linux/pcie-bandwidth-embedded-ai/pcie-link-budget.webp

Example switch topology. The 985 MB/s figure is a rounded encoding limit. Payload throughput is lower.
~~~

(pcie-budget)=
## PCIe bandwidth calculator

Enter the **negotiated** generation and width of one link. Add all payloads that cross it toward the host in one field and all payloads going away from the host in the other. The two directions operate concurrently. Use decimal MB/s.

~~~{raw} html
<form id="pcie-link" class="engineering-budget" hidden>
  <div class="db-head">
    <strong>One PCIe link</strong>
    <div>
      <button type="button" data-example="capture">Two cameras</button>
      <button type="button" data-example="record">NVMe recording</button>
    </div>
  </div>
  <fieldset>
    <legend>Negotiated link</legend>
    <div class="db-grid">
      <label>PCIe generation
        <select name="generation">
          <option value="1">Gen1 · 2.5 GT/s</option>
          <option value="2">Gen2 · 5 GT/s</option>
          <option value="3" selected>Gen3 · 8 GT/s</option>
          <option value="4">Gen4 · 16 GT/s</option>
          <option value="5">Gen5 · 32 GT/s</option>
        </select>
      </label>
      <label>Link width
        <select name="lanes">
          <option value="1">×1</option>
          <option value="2">×2</option>
          <option value="4">×4</option>
          <option value="8">×8</option>
          <option value="16">×16</option>
        </select>
      </label>
    </div>
  </fieldset>
  <fieldset>
    <legend>Payload per direction</legend>
    <div class="db-grid">
      <label>To host (MB/s)<input name="up" type="number" min="0" step="any" value="1440" required></label>
      <label>From host (MB/s)<input name="down" type="number" min="0" step="any" value="0" required></label>
    </div>
  </fieldset>
  <div class="db-results" aria-live="polite" aria-atomic="true">
    <dl class="db-grid">
      <div><dt>Ceiling per direction</dt><dd data-value="limit"></dd></div>
      <div><dt>To host</dt><dd data-value="up"></dd></div>
      <div><dt>From host</dt><dd data-value="down"></dd></div>
    </dl>
    <p class="db-status"></p>
  </div>
</form>
~~~

The percentages show the share of the encoding ceiling required by each payload. At 100% there is no room for protocol overhead. A lower value still needs a throughput test. For a switch, run this check on every endpoint link and again on the shared uplink.

The camera preset sends two 720 MB/s streams to the host. The recording preset writes 373.248 MB/s from the host to an SSD, equivalent to two unpadded 1080p60 NV12 streams. See the {doc}`recording example </compare/rk3588-vs-rk3588s>` for the effect of a different pixel format.

## Convert GT/s to GB/s

For Gen1 through Gen5, calculate one-way GB/s as `GT/s per lane × negotiated lanes × encoding efficiency ÷ 8`. Decimal GB/s uses one billion bytes per second. The table excludes transaction headers, acknowledgments, link management and idle time.

| Generation | GT/s per lane | Encoding | ×1 GB/s | ×2 GB/s | ×4 GB/s |
| --- | ---: | --- | ---: | ---: | ---: |
| Gen1 | 2.5 | 8b/10b | 0.250 | 0.500 | 1.000 |
| Gen2 | 5 | 8b/10b | 0.500 | 1.000 | 2.000 |
| Gen3 | 8 | 128b/130b | 0.985 | 1.969 | 3.938 |
| Gen4 | 16 | 128b/130b | 1.969 | 3.938 | 7.877 |
| Gen5 | 32 | 128b/130b | 3.938 | 7.877 | 15.754 |

A full-duplex link has separate budgets in each direction. For DMA reads, account for small requests in one direction and the larger completion payloads in the other. The achievable rate depends on payload size, outstanding requests and completion latency. [PCI Express performance and packet overhead](https://docs.amd.com/api/khub/documents/4uw~7uS2eK5x7lKbNdxWlw/content#page=3)

## Find the narrowest link on Linux

If a PCIe SSD is missing entirely, start with the {doc}`NVMe detection guide </guides/storage/nvme-not-detected-linux>`. A missing endpoint has no negotiated width to measure.

Run these read-only commands with the workload active. Replace the sample PCI address with the endpoint shown by the first command.

~~~sh
lspci -Dnn
lspci -t
device=0000:01:00.0
lspci -s "$device" -vv | grep -E 'LnkCap:|LnkSta:'
cat "/sys/bus/pci/devices/$device/current_link_speed"
cat "/sys/bus/pci/devices/$device/current_link_width"
~~~

Compare the capability line with the negotiated status. Repeat at each upstream port in the tree. A Gen4 ×4 endpoint behind a Gen3 ×2 upstream link has a path ceiling of 1.969 GB/s before overhead. The kernel's bandwidth helper also walks upstream to find the limiting device. [Linux PCI support library](https://www.kernel.org/doc/html/latest/driver-api/pci/pci.html)

When a switch is present, {doc}`walk the PCIe path in sysfs <check-pcie-link-speed-width-linux>`. Pair the two ends of each physical link before entering rates here. A switch uplink and an endpoint link can have different generations and widths.

## Work a camera and inference example

Each camera in the diagram delivers an assumed 12 MB per frame at 60 fps. Two cameras generate 1440 MB/s toward the host. A Gen3 ×1 uplink fails the arithmetic test. A Gen3 ×2 uplink would need **73.1%** of its encoding ceiling as useful payload. Measure that ratio with both devices active.

If the host forwards every captured frame to an accelerator behind the same switch, budget another 1440 MB/s downstream. The memory controller also sees the incoming writes and outgoing reads. Recalculate for actual transfers if preprocessing reduces each frame before dispatch.

| Test | Record | Failure to investigate |
| --- | --- | --- |
| Each endpoint alone | Payload bytes divided by elapsed time, negotiated width and speed | A single link trains below the expected width. |
| Both cameras together | Per-camera sequence gaps and aggregate throughput | The two rates flatten at a shared limit. |
| Add inference and recording | Result age, storage stalls and memory traffic | A queue grows even when average PCIe utilization looks low. |

Use {doc}`the DDR traffic calculation <ddr-bandwidth-embedded-vision>` for memory passes and {doc}`the storage comparison </compare/emmc-vs-nvme-embedded-linux>` for sustained recording.
