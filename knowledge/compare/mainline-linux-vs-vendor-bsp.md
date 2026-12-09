---
content_updated: "2026-12-09"
---

# Mainline Linux vs. Vendor BSP for Embedded SoCs

~~~{eval-rst}
.. meta::
   :description: Choose an embedded Linux software stack by qualifying drivers, firmware, media acceleration, updates and rollback on the production image.
~~~

Choose the software stack that passes the product's required hardware and lifecycle checks on the target board. An upstream-based release can simplify working with shared drivers and updates. A vendor BSP can supply enablement or userspace that a selected upstream-based release does not provide. Compare complete images, including bootloader, kernel, device tree, firmware and applications.

~~~{figure} https://cdn.embedsbc.com/docs/knowledge/compare/mainline-linux-vs-vendor-bsp/linux-stack-qualification.webp
:alt: Two paths compare an upstream-based distribution and a vendor BSP before applying the same acceptance tests.
:class: engineering-diagram
~~~

## Compare the two software paths

| Decision | Upstream-based image | Vendor BSP image | Release evidence |
| --- | --- | --- | --- |
| Board boot and I/O | Confirm exact board support and any patches carried by the distribution. | Check the supported carrier and its configuration. | Cold boot, correct DTB, connector routing and recovery. |
| GPU, camera, codec or NPU | Confirm driver, required firmware, userspace interfaces and tested mode. | Confirm supported formats, firmware delivery, runtime and redistribution terms. | Production workload with required outputs and actual acceleration. |
| Security maintenance | Identify who integrates fixes into the shipping image and for how long. | Identify supported releases, update cadence and who backports fixes. | Owned update process and a tested rebuild and rollout. |
| Field upgrade | Exercise the supported boot and rollback path. | Check dependencies among BSP components and release migration constraints. | Tested upgrade, rollback and preservation of required persistent state. |

A kernel release number identifies a base. The operating image may carry backports, different configuration and firmware dependencies. Save the exact versions and package provenance when recording support. [Kernel release categories](https://www.kernel.org/category/releases.html) · [Linux firmware-loading interface](https://docs.kernel.org/driver-api/firmware/request_firmware.html)

## Apply the same gates to both images

Build a checklist from product needs rather than copying an evaluation-board feature list. For a generic camera gateway, require correct capture, useful hardware encoding, sustained recording and recoverable updates. Run both images on the same board revision and sensor mode. Record each gate as pass, fail or untested and retain the evidence. If a hardware path or maintenance requirement fails, identify the necessary driver, firmware, runtime or board change before committing the release.

Use the {doc}`peripheral support matrix guide </guides/linux/build-embedded-linux-peripheral-support-matrix>` to capture the evidence and the {doc}`kernel and BSP upgrade guide </guides/linux/validate-embedded-linux-kernel-bsp-upgrade>` to verify a later move between releases.
