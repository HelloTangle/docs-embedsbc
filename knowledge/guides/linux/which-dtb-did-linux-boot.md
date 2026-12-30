---
content_updated: "2026-12-30"
---

# Which DTB Did Linux Boot? Check the Device Tree in Use

~~~{eval-rst}
.. meta::
   :description: Trace a device tree change from a built DTB to the bootloader handoff and live Linux tree. Find stale boot slots, firmware edits and overlay changes.
~~~

To check **which device tree Linux is using**, read `/proc/device-tree`. Where available, `/sys/firmware/fdt` exposes the flattened device tree handed to the kernel. Neither interface reliably identifies the original device tree blob (DTB) filename. To identify the file, match the boot log and active boot entry to the deployed artifact, then follow one changed property into Linux.

If a newly enabled peripheral is still missing, start with a change you can recognize. Two builds may share the same board model, compatible strings and kernel version.

## Follow one property across the boot chain

~~~{raw} html
<figure class="selection-map">
  <div><span>Release and boot media</span><strong>Candidate DTB</strong><span>Did the selected boot slot receive the build?</span></div>
  <div><span>Firmware handoff</span><strong>/sys/firmware/fdt</strong><span>What did firmware pass after its edits?</span></div>
  <div><span>Running kernel</span><strong>/proc/device-tree</strong><span>Is the intended property live now?</span></div>
  <figcaption>Inspect the same node on the same boot. A missing observation leaves that stage unverified.</figcaption>
</figure>
~~~

The [Linux firmware ABI](https://github.com/torvalds/linux/blob/master/Documentation/ABI/testing/sysfs-firmware-ofw) recommends the `/proc/device-tree` link for userspace. Some kernels omit the raw handoff file. On systems configured through ACPI, the presence of a flattened tree alone cannot establish that Linux used it to enumerate devices.

## Identify the board and active boot entry

On the target, run these read-only checks. Device tree strings are NUL-terminated, so split the compatible list before reading it.

~~~sh
for prop in model compatible; do
    file="/proc/device-tree/$prop"
    if [ -r "$file" ]; then
        printf '%s\n' "$prop"
        tr '\000' '\n' < "$file"
    else
        printf '%s unavailable\n' "$file"
    fi
done
cat /proc/cmdline
~~~

Keep serial logs and command lines private if they contain credentials or device identifiers. A root partition on the command line identifies a requested root filesystem. The bootloader may have loaded the kernel and tree from another device.

| Boot arrangement | Evidence to collect |
| --- | --- |
| An explicit DTB path in a boot entry | Selected menu label, boot device, partition and exact path in that entry |
| A directory selected with `fdtdir` | Filename resolved by firmware, board revision and directory on the selected medium |
| A bundled image with several configurations | Selected configuration and its referenced device tree within the bundle |
| A/B update | Slot actually booted, fallback reason and the tree packaged with that slot |

With U-Boot, distinguish the [working FDT and control FDT](https://docs.u-boot.org/en/v2024.07/usage/cmd/fdt.html). The control tree configures the bootloader itself. The working tree is the one intended for the OS. For boot entries using `extlinux.conf`, inspect the [selection rules](https://docs.u-boot.org/en/stable/develop/distro.html) before assuming a file in the mounted `/boot` directory was used.

## Compare the candidate, handoff and live tree

This example uses the device tree compiler (`dtc`) and a fresh scratch directory. Set `candidate` to a readable copy of the deployed DTB. For a bundled image, extract the tree from the selected configuration first. The commands create local inspection files and leave the boot configuration unchanged.

~~~sh
(
    set -e
    candidate=./board.dtb
    work=$(mktemp -d)
    printf 'Inspection files in %s\n' "$work"
    dtc -I dtb -O dts -o "$work/candidate.dts" "$candidate"
    dtc -I fs -O dts -o "$work/live.dts" /proc/device-tree
    if [ -r /sys/firmware/fdt ]; then
        dtc -I dtb -O dts -o "$work/handoff.dts" /sys/firmware/fdt
    else
        printf 'Raw handoff unavailable\n'
    fi
)
~~~

On a small target, run the conversion of ordinary DTB files on a development host if needed. Keep the active tree capture tied to the same boot as the log. Compare one full node path, its parent and the property that changed. A whole-file difference may reflect firmware edits to memory or boot arguments. A byte-for-byte match can confirm identical contents, but two filenames can hold those same bytes.

## Worked example with a disabled serial port

Assume a board revision enables a spare serial port. The illustrative node is `/soc/serial@12340000`. Replace it with the path from the decompiled tree. If [`fdtget`](https://kernel.googlesource.com/pub/scm/utils/dtc/dtc.git/+/9b62ec84bb2da0ce42bc978ce8dc0ba197c9fa71/Documentation/manual.txt) is installed, check the same string property in both blobs directly.

~~~sh
node=/soc/serial@12340000
fdtget -t s ./board.dtb "$node" status
if [ -r /sys/firmware/fdt ]; then
    fdtget -t s /sys/firmware/fdt "$node" status
fi
~~~

If the tool reports a missing item, list the node's properties with `fdtget -p ./board.dtb "$node"`. A successful listing without `status` means the node exists and omits that property. If the listing itself fails, check the file and node path before interpreting the result.

Then inspect the port and its parent in the live tree.

~~~sh
for node in /proc/device-tree/soc /proc/device-tree/soc/serial@12340000; do
    printf '%s\n' "$node"
    if [ ! -d "$node" ]; then
        printf 'Node missing or inaccessible\n'
    elif [ ! -x "$node" ]; then
        printf 'Cannot inspect directory\n'
    elif [ ! -e "$node/status" ]; then
        printf 'No status property\n'
    else
        tr '\000' '\n' < "$node/status" || printf 'Read failed\n'
    fi
done
~~~

For example, the live check might print the following.

~~~text
/proc/device-tree/soc
No status property
/proc/device-tree/soc/serial@12340000
disabled
~~~

Here the parent bus has no explicit status and the serial port is disabled. [Linux](https://docs.kernel.org/6.5/devicetree/kernel-api.html) treats an existing node as available when `status` is absent or reads `okay` or `ok`. An available port still needs an active parent bus, a matching driver and the required resources.

| Candidate | Handoff | Live status | Where to investigate first |
| --- | --- | --- | --- |
| disabled | disabled | disabled | Check which board source and included files produced the candidate. |
| okay | disabled | disabled | Verify boot slot and file selection, then check firmware edits and boot-time overlays. |
| okay | unavailable | disabled | Capture the bootloader selection log. The missing handoff leaves the timing of the change open. |
| okay | okay | disabled | Look for a runtime change, such as a [Linux overlay](https://docs.kernel.org/devicetree/overlay-notes.html). |
| okay | okay | okay | Check driver binding, pin ownership and clocks. |

In the second row, suppose the installation log shows a write to slot B while the serial console shows a fallback to slot A. Inspect the tree in A and the reason for rollback before editing the driver. If both slots contain the same intended property, investigate the firmware changes next.

For the source and driver checks, continue with {doc}`device tree basics <device-tree-basics>`. If the driver binds but the pin stays quiet, check {doc}`pinmux ownership <debug-linux-pinmux-pinctrl>`. For a mismatch between boot media and root filesystems, use the {doc}`boot chain worksheet <embedded-linux-boot-chain>`.
