---
content_updated: "2026-12-22"
---

# How to Check UFS Storage Health in Linux

~~~{eval-rst}
.. meta::
   :description: Find the UFS health descriptor for a Linux disk, read life_time_estimation_a, life_time_estimation_b and eol_info, and investigate missing or abnormal readings.
~~~

To check **Universal Flash Storage (UFS) health** on Linux, find the UFS controller behind the disk and read three files in its `health_descriptor` directory. The two lifetime values report coarse estimates of wear. The pre-end-of-life value reports pressure on the reserve block pool. Keep all three raw values.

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

The [Linux sysfs ABI](https://docs.kernel.org/admin-guide/abi-testing.html) documents these attributes under the UFS controller. On some platforms the directory is also visible through `/sys/bus/platform/devices/*.ufs/health_descriptor`. Compare resolved paths before using a reading from an alias.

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

## What if health_descriptor is missing?

| Symptom | Next step |
| --- | --- |
| The path leads to a USB bridge or another controller | Recheck the mount source and bus. For an MMC device use the {doc}`eMMC health procedure <emmc-health-on-linux>`. |
| A UFS controller is present but the directory is absent | Check the running kernel and board support package for exported health attributes. Ask for the supported readout method. |
| A file returns a permission or I/O error | Record the exact error. Check access policy or controller logs as appropriate. Mark the reading unavailable. |
| Pre-EOL is normal but applications report corrupt data | Investigate the transport, filesystem and {doc}`power-loss recovery path <emmc-power-loss-recovery>` independently. |

A successful read establishes only what the device reported at that moment. Keep the error log and a verified recovery procedure alongside the wear history.
