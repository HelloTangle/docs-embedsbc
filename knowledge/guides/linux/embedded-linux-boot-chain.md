---
content_updated: "2026-12-05"
---

# Embedded Linux Boot Chain: From Boot ROM to Root Filesystem

~~~{eval-rst}
.. meta::
   :description: Trace an embedded Linux boot from Boot ROM and U-Boot SPL to the kernel and root filesystem, using serial logs to isolate the failed handoff.
~~~

An embedded Linux board starts in its SoC Boot ROM. On a common U-Boot design, the ROM loads a small first-stage loader, U-Boot SPL initializes enough hardware to continue, and full U-Boot prepares Linux. The kernel then reaches userspace through the root filesystem, sometimes via an initramfs. For bring-up, capture the complete serial log and identify the last stage you can positively verify. [U-Boot boot phases](https://docs.u-boot.org/en/latest/usage/spl_boot.html)

~~~{figure} https://cdn.embedsbc.com/docs/knowledge/guides/linux/embedded-linux-boot-chain/boot-handoffs.webp
:alt: Boot ROM loads SPL, which prepares memory for full U-Boot. U-Boot passes the kernel and device tree to Linux, which starts userspace.
:class: engineering-diagram

An example U-Boot boot path. Some boards add a platform firmware stage or use a different second-stage loader.
~~~

## Find the last successful handoff

| What the bench shows | What that establishes | Likely next check |
| --- | --- | --- |
| No UART output from reset | The console has shown no evidence yet. Some Boot ROMs and builds are silent on UART. | Check UART selection, voltage, ground, baud and direction. Compare power, boot straps and media with a known-good setup. |
| SPL banner or memory-init output | The first loader is executing. | Check the exact board's DDR configuration, next-stage image location and console settings for the next stage. |
| U-Boot lists storage but cannot load Linux | Full U-Boot is running and has found a controller or device. | Identify the boot target, partition, image format and board DTB actually selected. Check the specific load error. |
| Last line resembles `Starting kernel ...` | U-Boot reached the handoff. | Check the Linux console and, where supported, early console, along with kernel architecture, entry requirements and DTB selection. |
| Linux reports a root-device or mount failure | Linux is executing and has reached the root filesystem path. | Compare `root=` with the intended device or partition ID. Check early storage drivers, filesystem support and initramfs contents. |
| Login is available but the product is unready | Userspace has started. | Check the active slot, service failures, mounts and product-specific readiness. |

These are diagnostic checkpoints. Message text varies by build, and the next stage can be running before its console is configured. Save a good log from the same board revision and image family to make the comparison meaningful. [Linux kernel parameters](https://docs.kernel.org/admin-guide/kernel-parameters.html)

## Track the bootloader, kernel and root locations separately

A board can start its loader from SPI flash, load Linux from one medium, and mount root from another. Write down all three locations before changing images. On the embedded target, establish separately whether U-Boot can read any files it needs from the NVMe drive and whether Linux can mount it at the required point.

If the kernel must mount root directly, the necessary controller and filesystem support must be available before it can read modules from that root. An initramfs can bring up storage or device-mapper first, then switch to a persistent root. Bare `rootwait` waits indefinitely for the root device when the kernel handles the mount. Some kernel versions support `rootwait=<seconds>` to bound the wait. An initramfs can implement its own timeout, so identify which component issued the waiting message. [Linux initramfs documentation](https://docs.kernel.org/filesystems/ramfs-rootfs-initramfs.html) · [Linux kernel parameters](https://docs.kernel.org/admin-guide/kernel-parameters.html)

## Worked example: SPI boot with an NVMe root

On this illustrative design, SPI holds the bootloader, a separate boot partition provides the kernel and DTB, and Linux mounts an ext4 root from NVMe without an initramfs. The following checkpoints summarize possible serial output. Real messages vary with the build and console level.

| Checkpoint | Known-good sequence | Sequence that stalls |
| --- | --- | --- |
| Handoff | U-Boot hands off and Linux prints its command line | Same handoff, with the expected `root=PARTUUID=…` |
| Storage discovery | PCIe endpoint appears, then the NVMe namespace and its partitions | No NVMe namespace appears before the root-device wait |
| Root mount | Linux reports mounting ext4 and then starts init | Linux keeps waiting for the configured root device |

### Compare the first point of divergence

The following paired serial excerpts are illustrative. Device names, identifiers and exact messages depend on the target.

~~~text
Known-good boot                          Boot stalled before root mount
Starting kernel ...                      Starting kernel ...
Command line: root=PARTUUID=... rootwait  Command line: root=PARTUUID=... rootwait
nvme nvme0: pci function ...              Waiting for root device PARTUUID=...
 nvme0n1: p1 p2
VFS: Mounted root (ext4 filesystem) ...
~~~

| First missing checkpoint | Next diagnostic branch |
| --- | --- |
| Linux finds no NVMe namespace | Compare the PCIe link and NVMe probe logs. Check device tree, lane routing, power and early driver availability. |
| Namespace and partition appear, but root is still waiting | Check the effective `root=` against the intended partition ID and slot from the rescue image. |
| Correct partition appears, but mounting fails | Inspect the filesystem error, filesystem support and mount options. Keep the failing image and reproduce the condition on a lab unit. |

1. Compare the effective kernel command line with the known-good unit. From a working rescue image, run `lsblk -o NAME,PARTUUID,FSTYPE,MOUNTPOINT` to match the intended partition to `root=`.
2. If the namespace is absent in the failing Linux log, compare PCIe link and NVMe probe messages. Check the shipped DTB, controller power and link, and confirm the PCIe host and NVMe drivers are available at early boot. With this direct-mount design they must be built into the kernel.
3. If Linux lists the namespace and partition but still waits, compare the effective partition identifier again. If it finds the partition but cannot mount it, check filesystem type, driver availability and filesystem integrity.

The fix passes when a cold boot on the shipping image enumerates the expected namespace, mounts the intended partition and reaches userspace. Keep both the failing and passing serial logs with the image ID.

## Record a boot baseline

On a running reference unit, collect `cat /proc/cmdline`, `lsblk -o NAME,PARTUUID,FSTYPE,MOUNTPOINT`, and `findmnt /`. The last command may report a mapped or overlay filesystem. Record the underlying devices as well if your design uses them. Keep these records with the bootloader build, DTB name and serial log. Then reproduce the failure on a recovery-capable bench unit while changing one variable at a time.

Continue with {doc}`device-tree-basics` for hardware description, {doc}`secure-boot-vs-verified-boot` for authentication, {doc}`ab-ota-updates` for trial boot and fallback, and {doc}`linux-hardware-watchdog` if the board repeatedly resets before reaching service.

After the boot path is working, use the {doc}`boot-time measurement guide <measure-embedded-linux-boot-time>` to quantify each delay and verify product readiness.
