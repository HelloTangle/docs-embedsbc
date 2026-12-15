---
content_updated: "2026-12-15"
---

# What Is a Board Support Package (BSP) for Embedded Linux?

```{eval-rst}
.. meta::
   :description: Learn what an embedded Linux board support package includes and how to qualify boot, peripherals, updates, and recovery on your target hardware.
```

A board support package (BSP) is the software and build configuration that enables an operating system to run on a particular hardware platform. An embedded Linux BSP typically specifies how to build and boot the system, how Linux discovers the board's hardware, and which drivers and firmware are needed. A vendor may deliver it as source and build metadata, a release image, or both. In Yocto, the board-specific machine configuration and recipes are commonly organized in a BSP layer. The layer can be used to build different Linux images for the same board. [Yocto Project BSP Developer’s Guide](https://docs.yoctoproject.org/5.3/bsp-guide/bsp.html)

The scope depends on the exact board. Two products with the same SoC can use different DRAM, Ethernet PHYs, storage layouts, or camera wiring. Ask which module, carrier, and board revision the vendor tested, then check your required features against that release.

```{figure} https://cdn.embedsbc.com/docs/knowledge/guides/linux/what-is-a-board-support-package/bsp-boot-path.webp
:alt: A typical embedded Linux boot path. The boot ROM loads early firmware and the bootloader, which hand off the kernel and board DTB. Linux starts userspace from the root filesystem. Board configuration and release metadata determine which pieces go into the image.
:class: engineering-diagram
:target: https://cdn.embedsbc.com/docs/knowledge/guides/linux/what-is-a-board-support-package/bsp-boot-path.webp

A typical devicetree-based Linux boot path. The board-specific BSP ties the boot components, hardware configuration, and software together for the target release.
```

## What a BSP contains

| Component | What it provides | Evidence to collect |
| --- | --- | --- |
| Boot firmware and bootloader | Early hardware initialization, selection of the boot device, and handoff to Linux | Bootloader release, boot media, serial log, and recovery procedure |
| Linux kernel, configuration, and modules | The enabled drivers, patches, and kernel interfaces for the target | Exact source revision, configuration, module set, and patch provenance |
| Devicetree and overlays | The wiring and configuration Linux needs to identify devices and configure their resources | The DTB actually loaded at boot, matched to the carrier and peripheral |
| Device firmware and userspace support | Firmware blobs, libraries, or services required by particular devices | Firmware and library versions, redistribution terms, and a working application test |
| Build metadata and release artifacts | Machine definitions, recipes, source revisions, installation tooling, and any supplied images | A source manifest, toolchain or build environment, and a documented path from source to a bootable image |

Linux uses devicetree data for platform identification, runtime configuration, and device creation. U-Boot can also use its own devicetree for configuration. During bring-up, check which DTB the bootloader passes to Linux, especially when testing overlays or swapping carrier boards. [Linux devicetree usage model](https://docs.kernel.org/devicetree/usage-model.html) · [U-Boot devicetree introduction](https://docs.u-boot.org/en/stable/develop/devicetree/intro.html)

## Choose between a vendor BSP and upstream Linux

Start with the capabilities you need to ship. A vendor release may supply a camera ISP pipeline or an accelerator runtime that depends on a specific userspace and kernel combination. An upstream-oriented build can reduce the downstream kernel patch set when your hardware and workloads already work on that stack. Check each required feature on the release you intend to maintain.

For example, consider a product that needs a MIPI camera and NVMe root storage. First qualify cold boot from the intended storage configuration. Then test the exact camera module, sensor mode, resolution, and frame rate on the target carrier. Sensor detection proves a small part of the path. Streaming into your application at the required settings is the acceptance test. For a worked example of checking individual subsystems, see {doc}`rk3588-mainline-linux-support`.

## Qualify the release before committing to a board

1. **Identify the hardware and software.** Record the board and carrier revisions, bootloader and kernel commits, deployed DTB, root filesystem release, and any separately packaged firmware.
2. **Rebuild and boot.** Build from the documented source revisions on a clean host and boot the result on the intended hardware. Capture the serial log and confirm the installed image and the actual boot source.
3. **Run workload checks.** Exercise each must-have peripheral through the application or its normal userspace API. Record the board revision, operating mode, measured result, and expected result.
4. **Exercise updates and recovery.** On a test unit, run the intended update procedure and verify the documented recovery path under a representative failure. Record which bootloader, kernel, DTB, and root filesystem combinations the release supports.
5. **Confirm maintenance ownership.** Identify who supplies kernel and firmware fixes, how long the release will receive updates, and which artifacts you may redistribute.

On a devicetree-based Linux target, these read-only commands provide a starting point for the release record. Bootloader versions and revision details may still need to come from the serial boot log and the vendor's build manifest.

```sh
uname -r
cat /etc/os-release
tr -d '\000' < /proc/device-tree/model; printf '\n'
findmnt -no SOURCE /
```

Keep the results with the exact source manifest and the tested image. That gives the next release a baseline for comparing boot behavior, peripheral support, and recovery.

For DTB selection and peripheral bring-up, see {doc}`device-tree-basics`.

For update and recovery testing, see {doc}`ab-ota-updates`.

## Assign ownership for every release artifact

| Artifact | Typical owner in a board project | Evidence before release |
| --- | --- | --- |
| Boot firmware and boot media layout | Board bring-up or firmware team | Source revision, configuration, selected boot media and a recovery procedure that works on the intended hardware. |
| Kernel, device tree and modules | Kernel and hardware integration team | Matching builds and a record of the actual DTB, driver binding, storage path and required peripherals. |
| Root filesystem and application services | System image and application teams | Source manifest, software versions, essential service tests and a record of persistent data compatibility. |
| Update policy and factory recovery | Release engineering | Signed or otherwise authenticated artifact IDs under the project policy, boot slot checks, and recovery evidence for failed updates. |

On a smaller project, one person may own multiple rows. Keep the owner and acceptance evidence with each tested artifact, especially where coordinated changes are needed. Start with the {doc}`boot-chain guide <embedded-linux-boot-chain>` to verify the handoffs before testing updates.

Use the {doc}`production acceptance checklist <embedded-linux-production-acceptance>` to carry those artifact versions into the final release decision.

When replacing a working kernel or BSP, use the {doc}`side-by-side regression record <validate-embedded-linux-kernel-bsp-upgrade>` to capture changes and compare results on the same board.

## Who maintains a custom carrier BSP?

When a prototype moves from a development carrier to a production board, list every changed connection. For example, moving a serial transceiver enable signal to a different pad can affect the bootloader, kernel pin state and application startup sequence.

| Handoff | Deliverable | Acceptance check |
| --- | --- | --- |
| Module to carrier | Supported module revision, firmware set and connector map | Boot the production carrier from a cold start. |
| Carrier to Linux | Board DTB, overlay list and driver configuration | Trace the {doc}`actual pin assignment <debug-linux-pinmux-pinctrl>` during a transfer. |
| Linux to release engineering | Reproducible image and recovery procedure | Restore a blank replacement unit and repeat the peripheral test. |

Include the engineering time for these handoffs in the {doc}`SoM versus SBC estimate </compare/som-vs-sbc>`.
