---
content_updated: "2026-12-07"
---

# Embedded Linux Production Acceptance Checklist

~~~{eval-rst}
.. meta::
   :description: Qualify an embedded Linux release with a downloadable acceptance checklist covering readiness, recovery, resource limits and evidence.
~~~

Production acceptance answers whether a specific hardware and software combination can ship. Start with the hardware revision, image ID, bootloader, kernel, device tree, firmware and configuration. Define the passing threshold for each mandatory test before collecting results. Download the {download}`production acceptance CSV <templates/production-acceptance.csv>` as a starting record.

~~~{figure} https://cdn.embedsbc.com/docs/knowledge/guides/linux/embedded-linux-production-acceptance/production-acceptance-flow.webp
:alt: A release moves from an identified build through entry tests and recovery tests to a recorded acceptance decision.
:class: engineering-diagram

Tie the decision to the exact hardware, image and evidence for each mandatory gate.
~~~

## Find the next check from the symptom

| What the field unit does | Start here | Evidence to bring back |
| --- | --- | --- |
| Boots slowly or repeatedly resets | {doc}`measure-embedded-linux-boot-time` and {doc}`linux-hardware-watchdog` | Trigger, first valid external operation and any reset cause or changed boot ID |
| Reboots and loses its diagnostic trail | {doc}`persistent-logs-embedded-linux` and {doc}`embedded-linux-offline-timekeeping` | Last recovered event, prior boot ID and timestamp quality |
| Falls behind under load | {doc}`measure-embedded-linux-scheduling-latency` and {doc}`diagnose-embedded-linux-oom` | Deadline misses, timer traces and memory events from the same run |
| Cannot clear queued data after an outage | {doc}`embedded-linux-offline-telemetry-queue` | Queue depth, unique event IDs, acknowledgement point and net drain rate |

## Verify the mandatory gates on a representative unit

| Gate | What passes | Related procedure |
| --- | --- | --- |
| Cold start and recovery | A representative operation succeeds within the defined boot or recovery window. | {doc}`measure-embedded-linux-boot-time` and {doc}`linux-hardware-watchdog` |
| Field diagnosis | The previous boot and essential events can be retrieved within the agreed storage budget. Memory limits and pressure are observable during the test. | {doc}`persistent-logs-embedded-linux` and {doc}`diagnose-embedded-linux-oom` |
| Load, power and thermal behavior | The device meets throughput, latency, input-power and temperature limits concurrently. | {doc}`measure-embedded-device-power` and {doc}`sbc-thermal-throttling` |
| Storage and interrupted update | The required data survives the defined interruption points and a known-good release remains recoverable. | {doc}`/compare/emmc-vs-nvme-embedded-linux`, {doc}`ab-ota-updates` and {doc}`/guides/storage/emmc-power-loss-recovery` |
| Field connectivity | Queued events follow the agreed retention, recovery and acknowledgement policy after an outage. | {doc}`embedded-linux-offline-telemetry-queue` and {doc}`/compare/mqtt-vs-http-device-telemetry` |

### Use the same evidence boundaries across tests

For cold boot, watchdog recovery and OTA trial confirmation, choose the same representative product operation and pass rule. Record the start trigger separately for each test. A watchdog test may need both fault-to-ready and reset-to-ready. An OTA trial records the same operation before confirming the slot under its own boot policy.

In the release record, distinguish local log persistence, successful transport and durable application acceptance. Attach the relevant acknowledgement and recovery evidence to each gate. Use the optional CSV rows for applications that also depend on offline clock quality or a bounded control-loop delay.

## Record the release decision

| What changed | Start with | Evidence before release |
| --- | --- | --- |
| Kernel or BSP | {doc}`validate-embedded-linux-kernel-bsp-upgrade` | Matched old and new results, first failing boundary and recovery evidence. |
| Root image or writable paths | {doc}`embedded-linux-read-only-root-filesystem` | Effective mounts, expected persistent data and a recoverable rollback. |
| OTA deployment scope | {doc}`staged-ota-rollouts-embedded-linux` | Pilot coverage, confirmed devices, outstanding reports and a tested pause. |

Run a known-good control and then repeat each mandatory fault window on recoverable lab hardware. For each run retain the threshold and units, observed value, sample count, result and a path to the raw evidence. Use separate outcomes for pass, fail and unmeasured. An unmeasured mandatory gate remains open. Record who owns it and when the team will retest it.

When a release changes the hardware, image or configuration, trace which gates are affected and record which evidence was collected on the revised combination. Each gate should show the device or run ID so the test can be reproduced. See {doc}`what-is-a-board-support-package` for the release artifacts to pin.
