---
content_updated: "2026-12-07"
---

# Secure Boot vs. Verified Boot on Embedded Linux

~~~{eval-rst}
.. meta::
   :description: Design and test an embedded Linux boot trust chain from hardware-rooted firmware authentication through signed U-Boot FIT images and dm-verity.
~~~

Secure boot commonly describes hardware-rooted authentication of early firmware. Verified boot can describe the chain that extends those checks to the operating system and its root filesystem. Vendors use these terms differently. For a product specification, name each verified artifact, the key or hash it trusts, and the action taken if verification fails. [U-Boot verified boot](https://docs.u-boot.org/en/latest/usage/fit/verified-boot.html)

~~~{figure} https://cdn.embedsbc.com/docs/knowledge/guides/linux/secure-boot-vs-verified-boot/boot-trust-chain.webp
:alt: A hardware trust anchor authenticates early firmware, trusted U-Boot verifies a signed FIT configuration, and Linux checks root blocks against an authenticated root digest.
:class: engineering-diagram

One possible trust chain. Each stage needs an authenticated input from the preceding stage or a separately trusted anchor.
~~~

## Assign a verifier to each artifact

| Bench test | Verification stage | Evidence and pass condition |
| --- | --- | --- |
| Start the approved release | Boot ROM, trusted U-Boot, Linux | Record the image ID, selected FIT configuration and active verity-backed slot. The expected release reaches the health gate. |
| Present an unauthorized first-stage lab image | SoC Boot ROM using the provisioned trust anchor | The lab image never reaches its first-stage marker. Record the platform's error or recovery indication if available. |
| Present a FIT with a failed signature check | Trusted U-Boot enforcing the selected FIT configuration | Record the verification failure and selected fallback or halt. The rejected configuration never reaches Linux. |
| Read a known damaged block through the verified mapping | Linux dm-verity | Record the read failure or reset dictated by the policy. Identify the slot and confirm recovery remains available. |
| Start the authorized recovery image | Platform-specific signed recovery path | The provisioned unit accepts the authorized image and reaches the documented recovery state. |
| Try an older authorized release if a version floor is required | Component enforcing the rollback policy | Record the rejected version and verify that the permitted recovery path still works. |

A FIT can hold several images and configurations. Configure verification for the configuration that actually boots and protect the trusted public key in the bootloader's trusted configuration. A digest stored beside a file is useful for detecting accidental changes, but only a trusted verification path establishes who authorized it. Review which boot sources, configuration overrides and recovery routes the shipping image permits. [U-Boot FIT signature verification](https://docs.u-boot.org/en/latest/usage/fit/signature.html)

## Authenticate the root digest and test a real read

Dm-verity checks blocks as they are accessed and exposes a read-only mapped device. Bind its expected root digest to authenticated release metadata, such as a signed boot configuration that the target implementation actually enforces. Keep writable application data in a separately managed area. Its integrity and compatibility require their own policies. [Linux dm-verity](https://docs.kernel.org/admin-guide/device-mapper/verity.html)

For each release slot, record the selected FIT configuration, the root partition identifier and the signed source of the expected root digest together. After a successful boot, confirm the mounted verity device resolves to that slot's root partition. Exercise the same check after fallback. A passing test ties the observed root mapping to the digest authorized for that release.

On a recovery-capable lab unit, keep a known-good slot and modify a block in a disposable test copy of the other slot. Force a read of that block through the verified device and record the error, reset or other configured response. Reaching userspace alone proves little about blocks that have yet to be read. Verify that a surviving slot and the signed recovery image still work under the production-like policy.

## Test recovery with the shipping policy

Record which keys and versions are accepted for normal and recovery boot, how you confirm the loaded slot, and what happens if both slots fail. Test the rollback policy independently. A valid signature establishes authorization under the key policy. A minimum-version rule is what can reject a correctly signed but obsolete image. Use lab hardware and vendor provisioning instructions when exercising policies that depend on irreversible device state.

See the {doc}`embedded-linux-boot-chain` to place these checks in the boot log and {doc}`ab-ota-updates` for slot health and fallback.

## Tie the running root to the authenticated release

| What to record | Source of expected value | Evidence from the running unit |
| --- | --- | --- |
| Release ID and selected FIT configuration | Approved release manifest and signed configuration | Bootloader report identifying the selected configuration and verification result. |
| Active slot and root partition ID | Storage layout associated with that release | Root mount source and the underlying data device for the verity mapping. Match the physical partition to the expected slot. |
| Root digest and verification mode | Authenticated release metadata for the selected slot | The active mapping's root digest and error policy, collected with the platform's supported status tool. |
| Fallback after a failed trial | Known-good release record with its own configuration, partition and digest | The fallback boot reports a matching set of evidence for the known-good release. |

Compare all three identifiers from the same boot. A mapping name or a successful mount alone says little about which release is running. Keep the read-validation result and recovery outcome with the record. [U-Boot FIT signatures](https://docs.u-boot.org/en/latest/usage/fit/signature.html) · [Linux dm-verity target parameters](https://docs.kernel.org/admin-guide/device-mapper/verity.html)

If writable data sits beside a verified root, validate its lifetime separately. See {doc}`embedded-linux-read-only-root-filesystem` for mount layout and rollback tests.
