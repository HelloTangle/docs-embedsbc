---
content_updated: "2026-12-20"
---

# ROCK 5B NVMe Boot with SPI Firmware and Recovery

```{eval-rst}
.. meta::
   :description: Boot Radxa ROCK 5B from NVMe, verify the SPI bootloader and root filesystem, and isolate SSD detection, U-Boot and recovery failures.
```

The Radxa ROCK 5B can cold-boot from an NVMe SSD without a microSD card. Radxa's documented setup stores the bootloader in onboard SPI NOR and the operating system on the SSD. First establish a working microSD boot, then prove that Linux sees the SSD before changing firmware. After installation, remove microSD and verify the mounted root filesystem. [Radxa ROCK 5B FAQ](https://docs.radxa.com/en/rock5/rock5b/faq) · [Radxa NVMe installation guide](https://docs.radxa.com/en/rock5/rock5b/getting-started/install-os/nvme)

**Scope.** EmbedSBC Docs reviewed the Radxa procedure. This guide covers the ROCK 5B and the Radxa OS workflow. The checks identify evidence to capture on your board. This guide contains no EmbedSBC cold-boot measurements.

```{figure} https://cdn.embedsbc.com/docs/knowledge/guides/storage/rock-5b-nvme-boot/spi-to-nvme-boot-chain.webp
:alt: ROCK 5B NVMe boot sequence from Boot ROM and SPI NOR firmware to PCIe SSD detection and the Linux root mount.
:class: engineering-diagram
:target: https://cdn.embedsbc.com/docs/knowledge/guides/storage/rock-5b-nvme-boot/spi-to-nvme-boot-chain.webp

ROCK 5B boot sequence and evidence checkpoints. Based on [Radxa's NVMe installation guide](https://docs.radxa.com/en/rock5/rock5b/getting-started/install-os/nvme).
```

## What each part of the boot path does

| Stage | What you should be able to observe |
| --- | --- |
| Boot ROM loads SPI firmware | A board-compatible bootloader starts with removable boot media disconnected. Capture the debug serial log if it does not. |
| Bootloader initializes PCIe and finds the SSD | The bootloader can use the SSD without assistance from a Linux installation on microSD. |
| Linux mounts the root filesystem | `findmnt` reports `/` on an NVMe partition or a block mapping backed by NVMe. |

## 1. Boot from microSD and verify the SSD

If the SSD is missing from `lsblk`, check {doc}`PCIe enumeration and NVMe namespaces <nvme-not-detected-linux>` before changing SPI firmware. Save the drive serial number so you can identify the same device after a reboot.

Confirm the board marking and hardware revision. Use the matching Radxa OS image, a compatible PCIe NVMe SSD in the M-key slot and a power supply appropriate for the board. With the board powered off, seat the SSD. Boot the microSD image and collect the baseline.

```sh
findmnt -no SOURCE /
lsblk -e 7 -o NAME,SIZE,TYPE,MODEL,TRAN,MOUNTPOINTS
lspci -nn | grep -i 'non-volatile'
```

`lsblk` should show a whole device such as `nvme0n1` with the expected capacity and model. Identify it from the output because device numbering can change. If the PCIe controller is visible and the namespace is missing, check `sudo dmesg | grep -Ei 'pcie|nvme'` before attempting an image write.

## 2. Update the SPI bootloader and write the system image

In Radxa OS, open `rsetup`, choose **System Maintenance** and then **Update SPI Bootloader**. Select the entry matching the ROCK 5B and wait for the tool to report success. Use images and firmware provided for that board revision. The subsequent image write erases data on the selected SSD. Back it up, verify model and capacity against `lsblk`, and unmount any mounted partitions on the destination before writing. Follow Radxa's image-writing instructions for your operating system. [Radxa NVMe installation procedure](https://docs.radxa.com/en/rock5/rock5b/getting-started/install-os/nvme) · [ROCK 5B image and firmware downloads](https://docs.radxa.com/en/rock5/rock5b/download)

## 3. Prove the cold boot

Shut down, disconnect power, and remove microSD and any other boot media you can safely disconnect. Power on with the NVMe installed. Once logged in, confirm the root mount and underlying block devices.

```sh
findmnt -no SOURCE,FSTYPE /
lsblk -o NAME,TYPE,PKNAME,MOUNTPOINTS
```

A plain installation may show `/dev/nvme0n1p2` as the root source. Partition numbers vary. If the system uses LVM or encryption, follow the mapping in `lsblk` back to an NVMe namespace. Record the bootloader and OS image build so the same test can be repeated after updates.

## Troubleshoot by the last stage that worked

| Symptom | Evidence to collect | Next action |
| --- | --- | --- |
| SSD absent when Linux boots from microSD | `lspci`, `lsblk` and kernel PCIe logs | Confirm the drive uses NVMe, reseat it with power removed, and verify power and drive compatibility. |
| SSD visible with microSD, but removal stops boot | Serial log from power-on without microSD | Check the board-specific SPI bootloader and its SSD detection before rewriting the OS image. |
| Bootloader sees the SSD, but Linux cannot find root | Bootloader output, kernel command line and partition identifiers | Check that a complete disk image was written and that the boot configuration references the expected root partition. |
| Firmware update failed and the board will not boot | USB recovery detection from a separate computer | Follow Radxa's ROCK 5B Maskrom and SPI recovery procedures for the board revision. |

[Radxa ROCK 5B Maskrom guide](https://docs.radxa.com/en/rock5/rock5b/low-level-dev/install-os/rkdevtool_maskrom) · [Radxa SPI firmware recovery](https://docs.radxa.com/en/rock5/rock5b/low-level-dev/install-os/rkdevtool_spi)

For chip-versus-board I/O differences, see the {doc}`RK3588 hardware profile </processors/rockchip/rk3588>` and the {doc}`RK3588 vs. RK3576 comparison </compare/rk3588-vs-rk3576>`.

## Save the hardware, image and recovery baseline

Before following the flashing steps, record the board revision and image filename, the matching SPI firmware file, and the recovery tools and loader intended for that revision. Keep a working removable recovery image available. Confirm that the documented recovery mode and host-side connection are available before changing SPI.

| Intended operation | Evidence to keep |
| --- | --- |
| Update SPI for NVMe boot | Board revision, SPI image identifier, tool result and working removable recovery baseline. |
| Identify the SSD target | Device identifier, reported capacity and unmounted destination partitions. |
| Recover a failed SPI boot | The board enters the documented recovery mode and is detected by the host. Use the recovery instructions for that exact board and loader. |

See the {doc}`generic boot-chain troubleshooting guide </guides/linux/embedded-linux-boot-chain>` for distinguishing a firmware failure from Linux root discovery. [Board downloads](https://docs.radxa.com/en/rock5/rock5b/download) · [SPI erase and recovery documentation](https://docs.radxa.com/en/rock5/rock5b/low-level-dev/install-os/rkdevtool_spi)
