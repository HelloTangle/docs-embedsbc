---
content_updated: "2026-12-07"
---

# A/B OTA Updates for Embedded Linux

~~~{eval-rst}
.. meta::
   :description: Design and validate an embedded Linux A/B update with boot confirmation, rollback and compatible persistent data.
~~~

An A/B over-the-air update writes a new system image to an inactive slot while the current system runs. The bootloader selects the new slot for a trial boot. A service confirms it after product-specific health checks. If the trial fails and the configured boot policy supports fallback, the bootloader can return to a known good slot. [RAUC boot confirmation documentation](https://rauc.readthedocs.io/en/latest/using.html#marking-a-boot-as-successful-or-failed)

~~~{figure} https://cdn.embedsbc.com/docs/knowledge/guides/linux/ab-ota-updates/ab-update-flow.webp
:alt: An A/B update installs the inactive slot, tries it under a boot budget, marks it good after health checks, or returns to the previous slot after failure.
:class: engineering-diagram
:target: https://cdn.embedsbc.com/docs/knowledge/guides/linux/ab-ota-updates/ab-update-flow.webp

An A/B update lifecycle. The updater, bootloader and application each have a role in deciding whether a new release is usable.
~~~

## Decide what belongs to each slot

Keep the components that must change together in the same versioned release. Where the kernel and device tree live outside the root filesystem, the bootloader must still select copies compatible with the chosen slot. Record the update rules for shared boot firmware and persistent storage.

## Test one interruption point per run

Start each trial from the same known-good image and record the slot state before injecting a fault. Use an external log or fixture so interruption cannot erase the evidence. The expected outcomes below describe an example policy. Use the actual write, activation and confirmation boundaries of your updater and bootloader.

| Interruption point or control run | Expected outcome under the stated policy | Evidence to keep |
| --- | --- | --- |
| Power cut while writing the inactive slot | The active slot remains bootable. The incomplete slot is ineligible for trial boot. | Initial and recovered slot, updater state, and boot log. |
| Power cut just before and just after the boot selection changes, in separate runs | The earlier cut leaves the old slot active. Once activation is durable, the later cut can enter the trial with the configured attempt policy. | Last durable updater state, first selected slot, attempt count, package version. |
| Reset after the trial has started, before health confirmation | The unit either retries within the attempt budget or returns to the known-good slot. Repeated failed trials reach fallback. | Attempt count per boot, active slot, application version and readiness. |
| Cut after durable confirmation, with a successful health check as the control | The confirmed slot remains selected across subsequent boots under the normal policy. | Confirmation state, successful service check and recovered slot. |
| Force fallback after the new image writes shared data | The earlier image reads compatible data, or the documented recovery path restores usable data. | Schema and record versions, integrity checks and regained product function. |

For these tests, log the fault window and device revision, the cut or reset time, image ID, selected slot and time to service readiness. Repeat each window and report the run count and failures per window. If a hardware watchdog initiates trial resets, measure its behavior with the {doc}`linux-hardware-watchdog` guide. For persistent-storage guarantees, follow the {doc}`eMMC power-loss test </guides/storage/emmc-power-loss-recovery>`.

## Treat persistent data as a compatibility boundary

Imagine release B adds an application database field. Make the early migration additive when possible, and test that the previous application can open data written by B before it is marked good. For an incompatible migration, design a recoverable snapshot or a staged change with an explicit compatibility window. Rolling back a root filesystem leaves separately mounted data in its current state.

## Define the health gate before deployment

Confirm the actual product function, such as a sensor reading that must be published or a service that must access its database. Allow realistic startup time and align it with the boot attempt policy. Validate signed-bundle rejection, repeat the failure tests with the shipping storage layout, and document a recovery method for cases where neither slot boots. These are acceptance scenarios, with results to be captured on the target. [RAUC concepts and reference](https://rauc.readthedocs.io/en/latest/reference.html)

For the broader release record, see {doc}`what-is-a-board-support-package`.

Define trial readiness with the same essential operation as the {doc}`production acceptance checklist <embedded-linux-production-acceptance>`. Record when that operation first succeeds and when the updater durably confirms the slot. Each timestamp answers a different recovery question.

Slot confirmation describes one device. Use {doc}`staged-ota-rollouts-embedded-linux` to decide when enough devices have confirmed to expand the rollout. For writable paths that must survive switching slots, follow {doc}`embedded-linux-read-only-root-filesystem`.
