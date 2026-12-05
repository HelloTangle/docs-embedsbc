---
content_updated: "2026-12-05"
---

# How to Check eMMC Health on Linux

~~~{eval-rst}
.. meta::
   :description: Read eMMC lifetime and pre-EOL indicators on Linux, interpret wear bands and trend write volume on embedded devices.
~~~

An eMMC device can expose health fields through its Extended CSD register. Supported devices report separate lifetime estimates for memory types A and B, plus a pre-end-of-life warning. Identify the exact device first. An SD card can also appear as `mmcblkN`. [Linux mmc-utils EXT_CSD decoder](https://kernel.googlesource.com/pub/scm/utils/mmc/mmc-utils/+/c6692d5f9bf1ab6fbf5694a0b61477621cc4d016/mmc_cmds.c)

~~~{figure} https://cdn.embedsbc.com/docs/knowledge/guides/storage/emmc-health-on-linux/emmc-health-check.webp
:alt: The eMMC health workflow identifies the device, reads EXT_CSD, records wear bands and then compares snapshots against host write volume.
:class: engineering-diagram
:target: https://cdn.embedsbc.com/docs/knowledge/guides/storage/emmc-health-on-linux/emmc-health-check.webp

Use a baseline and repeatable snapshots. The device reports coarse wear indicators and does not provide an exact replacement date.
~~~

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
