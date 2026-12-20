---
content_updated: "2026-12-20"
---

# NVMe SSD Not Detected on Embedded Linux

~~~{eval-rst}
.. meta::
   :description: Find why an NVMe SSD is missing from lsblk. Trace PCIe enumeration, driver binding, controller state, namespaces and root filesystem selection on Linux.
~~~

If an NVMe SSD is missing from `lsblk`, check **`lspci -Dnnk` first**. A missing PCIe endpoint points to the host controller, board or link. A visible endpoint with no NVMe driver points to the kernel image or driver probe. A live controller with no disk calls for a namespace check.

This procedure covers a local **PCIe-attached** NVMe drive. A USB enclosure usually presents a USB storage device and needs a different diagnostic path. If the board cannot boot from the SSD, start from a known-good alternative image with the drive installed.

~~~{raw} html
<figure class="selection-map">
  <div><span>PCIe endpoint</span><strong>lspci -Dnnk</strong><span>Find the address and bound driver</span></div>
  <div><span>NVMe controller</span><strong>/dev/nvme0</strong><span>Check state and controller identity</span></div>
  <div><span>Namespace</span><strong>/dev/nvme0n1</strong><span>Find the disk, partitions and mount points</span></div>
  <figcaption>Three observations on the same drive. Device names are examples. Match the PCI address and serial number before comparing boots.</figcaption>
</figure>
~~~

## Which layer is missing?

Run these read-only commands in the host OS. The examples use `pciutils`, `util-linux` and later `nvme-cli`. Some images restrict kernel logs or controller queries to an administrator. A missing command or permission error leaves that check unresolved.

~~~sh
lspci -Dnnk
lspci -t
lsblk -o NAME,TYPE,SIZE,FSTYPE,PARTUUID,MOUNTPOINTS
dmesg | grep -Ei 'pcie|nvme|link down|timeout|aer'
~~~

| Observation | Next check | What it establishes |
| --- | --- | --- |
| Expected root port and endpoint both absent | Boot log, active device tree and PCIe host driver | Whether Linux initialized the expected host path |
| Root port visible, expected endpoint absent | Socket protocol, power, reference clock, reset and lane assignment | Whether the drive can establish a PCIe link |
| NVMe PCI function visible, no `Kernel driver in use: nvme` | Driver configuration, competing owner and probe messages | Whether the NVMe driver claimed this function |
| Controller visible, no namespace disk | Controller state and namespace list | Whether an active storage namespace is exposed |
| Disk visible, application path missing | Partition identity, filesystem and mount configuration | Which device actually backs the path |

The [lspci manual](https://man7.org/linux/man-pages/man8/lspci.8.html) distinguishes the driver in use from candidate kernel modules. [lsblk](https://man7.org/linux/man-pages/man8/lsblk.8.html) lists block devices. An unpartitioned namespace can still appear as a disk.

## If the PCIe endpoint is absent

Check the schematic for the exact board revision. An M.2 socket can be wired for SATA, PCIe or another function. Trace the SSD lanes to a controller, then check whether the active PHY selection assigns those pins to USB or SATA. On a device-tree system, compare the deployed and {doc}`live device trees </guides/linux/device-tree-basics>` for the controller, PHY, regulator and reset references.

Compare logs from a full power cycle and a warm reboot using the same image and drive. If only the warm boot works, preserve the first failing log. Check rail sequencing, reference clock availability and reset release against the board and drive requirements. That observation alone cannot identify the failing signal.

## If lspci sees a controller but lsblk shows no disk

Replace the address with the domain, bus, device and function from `lspci -Dnnk`. On a board with multiple host controllers the domain may be nonzero.

~~~sh
bdf=0001:01:00.0
lspci -Dnnk -s "$bdf"
readlink "/sys/bus/pci/devices/$bdf/driver"
for c in /sys/class/nvme/nvme*; do
    [ -d "$c" ] || continue
    printf '%s  ' "$c"
    readlink -f "$c/device"
    cat "$c/state"
done
~~~

Compare the PCI address at the end of each resolved device path with `$bdf`. If the PCI function exists but has no driver link, check `CONFIG_BLK_DEV_NVME` in the running kernel's build configuration and inspect the probe log. A modular driver needed for the root disk must be available during early boot. If the state repeatedly changes from `live` to `resetting`, collect the first timeout and PCIe errors before investigating filesystems. [Linux PCI sysfs](https://docs.kernel.org/PCI/sysfs-pci.html) · [NVMe host driver configuration](https://github.com/torvalds/linux/blob/master/drivers/nvme/host/Kconfig)

### Does the controller expose an active namespace?

A namespace is a logical storage address space. Use the controller that matched the PCI address above. The example uses `/dev/nvme0`.

~~~sh
nvme list -v
nvme id-ctrl /dev/nvme0
nvme list-ns /dev/nvme0
nvme list-ns /dev/nvme0 -a
~~~

Compare the model and serial number with the intended drive. For a conventional NVM namespace, the default list reports active IDs. The `-a` query includes allocated but inactive namespaces where supported. If an ID appears only in the second list, check the intended provisioning and controller attachment with the storage owner. An unsupported query or failed command is inconclusive.

If an active ID appears yet the disk remains absent, inspect the kernel log for namespace identification or format errors. Compare `/sys/class/block` with `/dev` to distinguish missing device nodes from missing kernel block devices. Keep the existing data intact. Formatting, deleting or recreating a namespace can destroy data and has no place in this detection test.

[nvme list](https://manpages.debian.org/testing/nvme-cli/nvme-list.1.en.html) · [nvme id-ctrl](https://manpages.debian.org/testing/nvme-cli/nvme-id-ctrl.1.en.html) · [nvme list-ns](https://manpages.debian.org/testing/nvme-cli/nvme-list-ns.1.en.html)

## Worked case with a visible SSD and the wrong root disk

Suppose `lspci` shows the expected controller bound to `nvme` and `lsblk` lists `nvme0n1p2`. The system still starts with an old configuration. Check the mounted root and the kernel command line.

~~~sh
findmnt -no SOURCE,FSTYPE /
cat /proc/cmdline
lsblk -o NAME,SERIAL,UUID,PARTUUID,MOUNTPOINTS
~~~

If `findmnt` reports `/dev/mmcblk0p2` and `root=PARTUUID=...` identifies that same partition, the board has detected the SSD and booted a different root. Check the boot entry and whether a cloned image created duplicate identifiers. For an overlay or mapped root, follow the backing devices before identifying the physical medium. [findmnt manual](https://man7.org/linux/man-pages/man8/findmnt.8.html)

Repeat the intended cold boot with a recovery path available. Save the image revision, drive identity, controller state, active namespace, mounted root and time to first successful application read. Once detection is repeatable, use the {doc}`PCIe link budget </guides/linux/pcie-bandwidth-embedded-ai>` and {doc}`sustained storage test </compare/emmc-vs-nvme-embedded-linux>` to qualify throughput.
