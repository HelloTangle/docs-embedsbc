---
content_updated: "2026-12-07"
---

# How to Validate an Embedded Linux Kernel or BSP Upgrade

~~~{eval-rst}
.. meta::
   :description: Compare a known-good and candidate image on the same board, using subsystem regression tests and a versioned recovery record.
~~~

A kernel or BSP upgrade is ready only when the intended board performs its required workloads and can recover. Start with one known-good image and one candidate on the same hardware revision. Record the kernel and configuration, DTB and overlays, firmware, bootloader, modules, root filesystem and application versions before comparing results.

~~~{figure} https://cdn.embedsbc.com/docs/knowledge/guides/linux/validate-embedded-linux-kernel-bsp-upgrade/bsp-upgrade-regression.webp
:alt: Pin the old and new builds, run the same tests and keep the first point where their results differ.
:class: engineering-diagram
~~~

## Run the same gates on both images

| Gate | Evidence to collect |
| --- | --- |
| Cold boot and readiness | Serial trace, root device, boot slot and first valid external operation. |
| Device enumeration | Live device tree, bus and driver binding for every required peripheral. |
| Workload behavior | Confirm the intended execution path and compare correctness, throughput, latency, errors and sustained operation. |
| Update and recovery | Confirm the old image still boots or can be restored using the documented procedure. Verify access to shared data. |

Use the {download}`BSP upgrade regression CSV <templates/bsp-upgrade-regression.csv>`. Set pass limits before measuring. Keep the same peripherals, workload and environment for both runs. Kernel selftests may help isolate a changed subsystem. Product acceptance still needs workload and peripheral checks on the target. [Linux kernel selftests](https://docs.kernel.org/dev-tools/kselftest.html)

## Isolate a peripheral regression after a successful boot

In this illustrative case both images start, but the candidate cannot read a sensor. Compare the live device tree node and its parent bus first. If the device is absent, confirm which DTB and overlays were loaded. If the device exists without a driver link, compare driver configuration, module availability and probe logs. If it is bound, compare the application-visible interface and check a known sensor value. Change one component at a time and retain the evidence that identifies the first failing boundary.

Use {doc}`device-tree-basics` to verify the live tree, the {doc}`versioned Linux feature matrix <rk3588-mainline-linux-support>` for a hardware-specific support record, and {doc}`embedded-linux-production-acceptance` for sign-off.
