---
content_updated: "2026-12-22"
---

# How to Check eMMC Health on Linux

~~~{eval-rst}
.. meta::
   :description: Check eMMC health on Linux via EXT_CSD lifetime and pre-EOL fields, trend host write volume, and estimate eMMC or NVMe service life with our endurance calculator.
~~~

An eMMC device can expose health fields through its Extended CSD register. Supported devices report separate lifetime estimates for memory types A and B, plus a pre-end-of-life warning. Identify the exact device first. An SD card can also appear as `mmcblkN`. [Linux mmc-utils EXT_CSD decoder](https://kernel.googlesource.com/pub/scm/utils/mmc/mmc-utils/+/c6692d5f9bf1ab6fbf5694a0b61477621cc4d016/mmc_cmds.c)

~~~{figure} https://cdn.embedsbc.com/docs/knowledge/guides/storage/emmc-health-on-linux/emmc-health-check.webp
:alt: The eMMC health workflow identifies the device, reads EXT_CSD, records wear bands and then compares snapshots against host write volume.
:class: engineering-diagram
:target: https://cdn.embedsbc.com/docs/knowledge/guides/storage/emmc-health-on-linux/emmc-health-check.webp

Use a baseline and repeatable snapshots. The device reports coarse wear indicators and does not provide an exact replacement date.
~~~

(storage-endurance-budget)=
## Storage write endurance calculator

Estimate usable host writes and service life from raw capacity, rated NAND program/erase (P/E) cycles, estimated write amplification factor (WAF) and daily host write volume. Compare the estimate against periodic `mmc extcsd read` or NVMe SMART snapshots on the shipping workload.

~~~{raw} html
<form id="storage-endurance" class="engineering-budget" hidden>
  <div class="db-head">
    <strong>eMMC &amp; NVMe write endurance</strong>
    <div>
      <button type="button" data-example="emmc">32 GB eMMC logs</button>
      <button type="button" data-example="nvme">256 GB NVMe 4×1080p</button>
    </div>
  </div>
  <fieldset>
    <legend>Flash media and workload</legend>
    <div class="db-grid">
      <label>Usable capacity (GB)<input name="capacity" type="number" min="1" step="any" value="32" required></label>
      <label>Rated P/E cycles<input name="pe" type="number" min="100" step="any" value="3000" required></label>
      <label>Write amplification (WAF)<input name="waf" type="number" min="1" step="any" value="3.0" required></label>
      <label>Daily host writes (GB/day)<input name="daily" type="number" min="0.1" step="any" value="10" required></label>
      <label>Target service life (years)<input name="target" type="number" min="0.5" step="any" value="5" required></label>
    </div>
  </fieldset>
  <div class="db-results" aria-live="polite" aria-atomic="true">
    <dl class="db-grid">
      <div><dt>Raw media endurance</dt><dd data-value="raw"></dd></div>
      <div><dt>Effective host writes</dt><dd data-value="host"></dd></div>
      <div><dt>Estimated service life</dt><dd data-value="years"></dd></div>
      <div><dt>Estimated wear rate</dt><dd data-value="wear"></dd></div>
    </dl>
    <p class="db-status"></p>
  </div>
</form>
~~~

The `32 GB eMMC logs` preset models a 3,000-cycle TLC part with a 3.0× WAF under 10 GB/day of mixed telemetry and journal writes. The `256 GB NVMe 4×1080p` preset models four continuous 6 Mbps video streams (259.2 GB/day) with a lower 1.5× sequential WAF. For pSLC eMMC partitions, substitute the vendor-documented pSLC P/E rating (often 20,000–30,000 cycles) and the reduced pSLC usable capacity.

The calculator uses `Effective host writes = (Usable capacity × Rated P/E cycles) / WAF` and `Estimated service life = Effective host writes / (Daily host writes × 365.25)`. Treat the output as a first-order planning budget—not a warranty substitute for vendor TBW ratings or live `EXT_CSD` / SMART wear tracking.

## Read a baseline

~~~sh
lsblk -o NAME,PATH,SIZE,TYPE,MOUNTPOINTS
cat /sys/block/mmcblk0/device/type
sudo mmc extcsd read /dev/mmcblk0
~~~

Replace the example device with the verified eMMC on your board. Use the whole device and confirm the reported type is `MMC`. The `extcsd read` subcommand reads metadata. Record the part identity and reported EXT_CSD revision with each snapshot.

| Reported field | How to use it |
| --- | --- |
| Lifetime estimate A/B | Compare each value against the part's documentation. Where the standard encoding is supported, `0x01` represents the first 10% band and `0x02` the next band. `0x00` does not give a usable estimate. |
| Pre-EOL information | `0x01` is normal, `0x02` is warning, and `0x03` is urgent where defined. `0x00` is undefined. These states describe the device's reserved-block usage and should be tracked independently of the A/B bands. |
| Host writes | Use device statistics over a known interval to relate wear changes to your workload. Host writes do not reveal internal NAND write amplification. |
| Storage errors | Collect kernel I/O errors and application integrity failures as separate evidence. Health bands can stay unchanged while other faults occur. |

### What if the eMMC indicators disagree?

Read each byte in context. For example, `0x03` in a lifetime field means an estimated 20–30% used under the standard encoding. The same byte in `PRE_EOL_INFO` means urgent. Verify the raw field names before scheduling service. [EXT_CSD field decoder](https://kernel.googlesource.com/pub/scm/utils/mmc/mmc-utils/+/c6692d5f9bf1ab6fbf5694a0b61477621cc4d016/mmc_cmds.c)

| Observation | Interpretation and next step |
| --- | --- |
| A stays at `0x02` while pre-EOL rises to `0x02` | The reserve block warning warrants a repeat read, a recovery check and a review of storage errors even though the wear band stayed constant. |
| A reaches `0x0A` or `0x0B` with normal pre-EOL | The reported band is 90–100% used or the estimate has been exceeded. Review replacement readiness independently of the reserve status. |
| B reads `0x00` or a previously high value drops after a repair | Mark an undefined field as unknown. Compare the part identity and firmware before continuing the trend. |

Save the raw bytes in the {download}`flash health log <templates/flash-health-log.csv>`. If a hardware revision replaces eMMC with UFS, start a separate series using the {doc}`UFS health descriptor <ufs-health-on-linux>`.

## Read a sample and calculate host writes

Illustrative health fields, with unrelated lines omitted:

~~~text
DEVICE_LIFE_TIME_EST_TYP_A: 0x02
DEVICE_LIFE_TIME_EST_TYP_B: 0x01
PRE_EOL_INFO:               0x01
~~~

Using the standard encoding, sample A reports 10–20% of estimated life used, sample B reports 0–10%, and the pre-EOL state is normal. Check the manufacturer's definition of A and B for that part. [Toradex eMMC health guidance](https://developer.toradex.com/software/linux-resources/linux-features/emmc-linux/)

Read field 7 of the whole-device statistics at the start and end of an interval on the same device:

~~~sh
date -Is
awk '{print $7}' /sys/block/mmcblk0/stat
~~~

If the counter increases from 8,388,608 to 10,485,760, the difference is 2,097,152 sectors. The block statistics use 512-byte sectors, so the host completed **1 GiB of writes** in that interval. Discard comparisons across a reboot, device reinitialization or counter reset unless the collector accounts for that gap. This counter measures host writes rather than writes inside the flash. [Linux I/O statistics](https://docs.kernel.org/admin-guide/iostats.html) · [Linux block statistics units](https://docs.kernel.org/block/stat.html)

Scale that measured host-write rate to a 24-hour total (noting that `stat` reports binary GiB while vendor flash capacities and the calculator above use decimal GB, where 1 GiB ≈ 1.074 GB) and enter it into the **Daily host writes** field of the {ref}`storage endurance calculator <storage-endurance-budget>` to check whether your observed workload stays within the target service life.

Compare health samples by part and firmware. A wear-band transition cannot tell you the exact remaining service life. If high write volume accompanies a change, investigate logs, databases, update frequency and free-space policy before sizing a replacement.

For a separate validation of deployment and recovery, see {doc}`/guides/linux/ab-ota-updates`.

To confirm which application records survive a cut, follow the {doc}`independent power-loss test <emmc-power-loss-recovery>` with the shipping storage configuration.

## Track the trend before setting a maintenance action

| Sample field | What to keep | How to use it |
| --- | --- | --- |
| Device and firmware identity | Traceable device identifier, part, firmware revision and sample timestamp | Compare a continuous series for the same device and use the part's health guidance. |
| Lifetime bands and pre-EOL | Both raw lifetime bytes, raw pre-EOL value and the part-specific interpretation | Escalate a repeated abnormal status using the maintenance policy. A change to the next band gives no exact failure date. |
| Host-write interval | Whole-device write-sector counts and boot or reset boundary | Convert a valid counter delta using the block-statistics unit. Label gaps as unknown. Host writes omit internal flash write amplification. |
| Operational signal | I/O errors, periods of unusual write load, and backup or recovery readiness | Investigate persistent errors promptly. Use the observed trend and service requirements to choose a maintenance window. |

For illustration, a device can remain in one lifetime band even during a large increase in weekly host writes. Confirm that the counter intervals are comparable, then investigate the write source and confirm its durability requirements. A fleet replacement threshold should combine device-specific guidance, observed errors and the operational cost of failure.
