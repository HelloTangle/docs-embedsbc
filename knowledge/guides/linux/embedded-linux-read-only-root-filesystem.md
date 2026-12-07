---
content_updated: "2026-12-07"
---

# Read-Only Root Filesystems on Embedded Linux

~~~{eval-rst}
.. meta::
   :description: Plan writable paths, verify where writes land, and test persistence across reboot, power loss and slot rollback.
~~~

A read-only root filesystem keeps the operating system image stable while the device runs. Before enabling it, inventory every writer and decide which files must survive a reboot or rollback. The mount layout should make that decision visible.

~~~{figure} https://cdn.embedsbc.com/docs/knowledge/guides/linux/embedded-linux-read-only-root-filesystem/readonly-root-layout.webp
:alt: Separate the read-only system image, volatile runtime data and persistent application state before release.
:class: engineering-diagram
~~~

## Assign each write to a lifetime

| Data | Intended location | What to verify |
| --- | --- | --- |
| System binaries and release defaults | Read-only root or release image | Files follow the selected image or boot slot. |
| Runtime sockets, locks and temporary state | Volatile filesystem such as tmpfs | The service recreates the files after boot. Budget the RAM consumed. |
| Configuration, credentials and application state | Explicit persistent mount, with access appropriate to the data | Each service starts with the expected ownership and survives reboot and update. |
| Logs | Bounded persistent storage, remote retention or a documented volatile policy | The fault evidence is available for the promised retention window. |

Inventory service writes on the shipping image. Check the effective mounts with `findmnt /` and `findmnt -T /path/to/data` using the real paths. Confirm that required persistent mounts exist before starting services that write there. Test what happens if a mount is missing or full. A writable directory in the root image is not evidence that the intended persistent filesystem was mounted.

## Choose where overlay writes go

An overlay can present a read-only lower directory with a writable upper layer. With a volatile upper layer, changes disappear across reboot. With a persistent upper, changes can survive and, if the same layer is reused, mask files shipped in a new lower image. Plan the upper-layer lifecycle per slot or place long-lived data in explicit mounts. An overlay does not independently authenticate the lower layer or guarantee that acknowledged writes survive a cut. [Linux OverlayFS](https://docs.kernel.org/filesystems/overlayfs.html)

Test three cases on a recovery-capable unit: clean reboot, power loss around an acknowledged write, and rollback after the new image changes shared data. Keep the active slot, effective mounts and recovered file or record checksums with the result. See the {doc}`power-loss procedure </guides/storage/emmc-power-loss-recovery>` and {doc}`ab-ota-updates` for separate durability and rollback checks.
