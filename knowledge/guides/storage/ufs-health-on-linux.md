---
content_updated: "2026-12-28"
---

(how-to-check-ufs-storage-health-in-linux)=
# UFS Health Check on Linux: Read Lifetime A, B and Pre-EOL

~~~{eval-rst}
.. meta::
   :description: Find the Linux UFS health descriptor, interpret lifetime and pre-EOL codes, and distinguish flash wear from controller resets and filesystem errors.
~~~

For a Linux **UFS health check**, trace the disk to its Universal Flash Storage controller and read `life_time_estimation_a`, `life_time_estimation_b` and `eol_info` under `health_descriptor`. Keep the three readings separate. For example, `0x03` means 20–30% of estimated life used in a lifetime field and a critical reserve status in `eol_info`.

**Quick check.** [Identify the disk](#find-the-ufs-controller-for-the-correct-disk), [run the read-only loop](#read-the-ufs-health-descriptor-in-sysfs), then [decode the three values](#what-do-the-three-values-mean). If a read fails, record the error alongside the device identity. A failed read gives no evidence that the flash is healthy.

These checks read existing information. They require a kernel that exposes the UFS health attributes and permission to read them. A device named `sda` could also be a USB or SATA disk.

~~~{raw} html
<figure class="selection-map">
  <div><span>Application directory</span><strong>findmnt and lsblk</strong><span>Identify the backing disk</span></div>
  <div><span>Disk in sysfs</span><strong>Follow parent devices</strong><span>Locate the UFS health descriptor</span></div>
  <div><span>Two wear bands</span><strong>Read pre-EOL separately</strong><span>Check errors and maintenance history</span></div>
  <figcaption>Start at the data you care about. Several logical units can lead to the same physical flash device.</figcaption>
</figure>
~~~

## Find the UFS controller for the correct disk

Suppose a recorder writes under `/var/lib/recorder`. Replace that path with an existing directory on the target. For a root filesystem check, use `/`.

~~~sh
findmnt -T /var/lib/recorder -o TARGET,SOURCE,FSTYPE
lsblk -o NAME,TYPE,PKNAME,SIZE,MODEL,MOUNTPOINTS
~~~

If the source is `/dev/sda3` and its parent disk is `sda`, start at `/sys/class/block/sda/device`. For encryption, logical volumes or an overlay, resolve the underlying storage first. A RAM-backed directory has no flash health descriptor of its own.

Linux exposes UFS logical units through the SCSI stack. The [Linux UFS driver overview](https://docs.kernel.org/scsi/ufs.html) explains that relationship. Use the actual disk's parent chain to avoid picking the first controller returned by a wildcard.

## Read the UFS health descriptor in sysfs

Set `disk` to the verified whole-disk name. Run the following in a shell with `readlink -f`. The loop prints the matched directory, preserves the raw values and reports missing or unreadable fields individually.

~~~sh
disk=sda
(
    node=$(readlink -f "/sys/class/block/$disk/device") || exit 1
    while [ "$node" != /sys ] && [ "$node" != / ]; do
        health="$node/health_descriptor"
        if [ -d "$health" ]; then
            printf 'Health path    %s\n' "$health"
            for field in life_time_estimation_a life_time_estimation_b eol_info; do
                if value=$(cat "$health/$field") && [ -n "$value" ]; then
                    printf '%-24s %s\n' "$field" "$value"
                else
                    printf '%-24s unavailable\n' "$field"
                fi
            done
            exit 0
        fi
        node=$(dirname "$node")
    done
    printf 'No readable health directory found for %s\n' "$disk" >&2
    exit 1
)
~~~

The [Linux UFS sysfs ABI](https://github.com/torvalds/linux/blob/master/Documentation/ABI/testing/sysfs-driver-ufs) documents these read-only attributes. On some platforms the directory is also visible through `/sys/bus/platform/devices/*.ufs/health_descriptor`. Compare resolved paths before using a reading from an alias.

### Example output from a controller

The following is a simulated result for the second snapshot in the worked case below. The controller path varies by platform.

~~~text
Health path    /sys/devices/platform/soc/12340000.ufs/health_descriptor
life_time_estimation_a   0x03
life_time_estimation_b   0x01
eol_info                 0x02
~~~

- **Health path** ties the reading to a controller. Check that the selected logical unit sits below it.
- **Lifetime A** falls in the 20–30% used band. The code cannot tell you the exact wear percentage.
- **Lifetime B** falls in the 0–10% used band. A and B may track different memory populations. Check the device documentation for the mapping.
- **Pre-EOL** reports a reserve-block warning. The lower B reading does not clear that warning.

## What do the three values mean?

| Raw value | Lifetime A or B | Pre-EOL (`eol_info`) |
| --- | --- | --- |
| `0x00` | Estimate unavailable | Status undefined |
| `0x01` | 0–10% of estimated life used | Normal |
| `0x02` | 10–20% used | Warning |
| `0x03` | 20–30% used | Critical |
| `0x04` through `0x09` | Successive 10-point bands from 30–40% through 80–90% used | Outside the standard states above |
| `0x0A` | 90–100% used | Outside the standard states above |
| `0x0B` | Estimated lifetime exceeded | Outside the standard states above |

The same byte means different things in different fields. The [UFS device health descriptor definitions](https://learn.microsoft.com/windows-hardware/drivers/ddi/ufs/ns-ufs-ufs_device_health_descriptor) describe the encoding. Confirm what A and B represent for the installed part. Preserve unknown codes for review. Avoid averaging the two bands or converting them into a replacement date.

### Worked case with a warning and stable wear bands

These illustrative snapshots describe one physical device. Both samples have the same firmware and boot ID.

| Observation | First sample | Second sample |
| --- | ---: | ---: |
| Lifetime A | `0x03` | `0x03` |
| Lifetime B | `0x01` | `0x01` |
| Pre-EOL | `0x01` | `0x02` |
| Sectors written on the selected logical unit | 12,582,912 | 16,777,216 |

The two wear estimates stayed in their bands while the reserve status moved to warning. Verify the device identity, repeat the read and check the first I/O error or controller reset in the logs. If the warning persists, confirm the recovery copy is usable and arrange a service review. Treat a critical state or unreadable application data as an immediate escalation under the device's maintenance policy.

## Is the fault in the flash, the link or the filesystem?

Start with the earliest event in the same boot. A controller timeout followed by a filesystem error warrants a different investigation from a persistent reserve warning with clean I/O logs.

~~~{raw} html
<figure class="selection-map">
  <div><span>Reserve status changes</span><strong>Confirm the same device</strong><span>Repeat the read and check recovery readiness</span></div>
  <div><span>Timeout or reset first</span><strong>Trace the UFS host</strong><span>Correlate link, power and resume events</span></div>
  <div><span>Filesystem error first</span><strong>Preserve the error log</strong><span>Review shutdown history and storage errors</span></div>
  <figcaption>These observations select the next investigation. A health code alone cannot establish the cause of data loss.</figcaption>
</figure>
~~~

| Observation | Evidence to collect | Maintenance decision |
| --- | --- | --- |
| Wear band advances, pre-EOL remains normal | Compare writes per day across several samples with unchanged firmware. | Review the write workload and sampling interval. A band change cannot predict a failure date. |
| Warning repeats or reserve status becomes critical | Confirm the physical device, last verified backup and any unreadable files. | Bring forward service review for a warning. Escalate a critical reading under the site's recovery procedure. |
| Resets appear only after wake | Save the first controller error and compare a cold boot with a resume on the same image. | Investigate power transitions and driver recovery before attributing the problem to wear. |
| Filesystem reports errors after interrupted writes | Preserve the filesystem and block-layer messages in timestamp order. | Protect the data and follow the filesystem's recovery procedure. A normal descriptor cannot certify file integrity. |

## Track host writes and avoid double counting

In the same shell, take a snapshot with the selected disk name.

~~~sh
date -u '+%Y-%m-%dT%H:%M:%SZ'
cat /proc/sys/kernel/random/boot_id
awk '{print $7}' "/sys/class/block/$disk/stat"
dmesg | grep -Ei 'ufshcd|ufs.*(error|reset|timeout)|I/O error'
~~~

The [Linux block statistics](https://docs.kernel.org/block/stat.html) count writes in 512-byte sectors. In the example, the difference is 4,194,304 sectors, or **2 GiB**. This measures host traffic on one logical unit. It excludes other logical units and internal flash writes. Avoid adding a partition's count to its parent disk's count. Start a new interval after a reboot, counter reset or device replacement.

Download the {download}`flash health log <templates/flash-health-log.csv>`. Use one row per sample and logical unit. Group rows by physical device when reviewing the health descriptor. For an endurance estimate, use the existing {ref}`storage write calculator <storage-endurance-budget>` with a representative daily write volume and documented assumptions.

### Compare a fleet without counting one warning twice

Group samples by physical device first, then by boot ID and logical unit. If two logical units lead to the same controller and physical storage, count a repeated pre-EOL warning once for maintenance. Keep both write counters for workload analysis. For example, a 2 GiB increase on one unit and 1 GiB on a second distinct unit give 3 GiB of host writes for that interval and one device to inspect.

Keep an independent list of devices that failed to report. When a software rollout makes an entire group stop exporting the directory, compare kernel configuration and access policy on one working and one affected system before scheduling hardware replacements.

## What if health_descriptor is missing?

| Symptom | Next step |
| --- | --- |
| The path leads to a USB bridge or another controller | Recheck the mount source and bus. For an MMC device use the {doc}`eMMC health procedure <emmc-health-on-linux>`. |
| A UFS controller is present but the directory is absent | Check the running kernel and board support package for exported health attributes. Ask for the supported readout method. |
| A file returns a permission or I/O error | Record the exact error. Check access policy or controller logs as appropriate. Mark the reading unavailable. |
| Pre-EOL is normal but applications report corrupt data | Investigate the transport, filesystem and {doc}`power-loss recovery path <emmc-power-loss-recovery>` independently. |

A successful read establishes only what the device reported at that moment. Keep the error log and a verified recovery procedure alongside the wear history.
