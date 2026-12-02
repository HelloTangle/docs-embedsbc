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

| Test on a recovery-capable unit | Expected outcome | Evidence |
| --- | --- | --- |
| Installation is interrupted before activation | The known-good slot remains bootable | Active slot, boot log and reported update state |
| Trial slot fails to boot or pass health checks | The configured attempt policy leads to fallback | Attempt count, selected slot and application version |
| Trial passes health checks | The slot remains active across later boots | Slot confirmation, application readiness and essential I/O |
| Old image starts after a data migration | The old application can use the data or a documented recovery path restores it | Schema version, health checks and representative records |

## Treat persistent data as a compatibility boundary

Imagine release B adds an application database field. Make the early migration additive when possible, and test that the previous application can open data written by B before it is marked good. For an incompatible migration, design a recoverable snapshot or a staged change with an explicit compatibility window. Rolling back a root filesystem leaves separately mounted data in its current state.

## Define the health gate before deployment

Confirm the actual product function, such as a sensor reading that must be published or a service that must access its database. Allow realistic startup time and align it with the boot attempt policy. Validate signed-bundle rejection, repeat the failure tests with the shipping storage layout, and document a recovery method for cases where neither slot boots. These are acceptance scenarios, with results to be captured on the target. [RAUC concepts and reference](https://rauc.readthedocs.io/en/latest/reference.html)

For the broader release record, see {doc}`what-is-a-board-support-package`.
