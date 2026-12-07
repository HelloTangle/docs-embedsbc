---
content_updated: "2026-12-07"
---

# Staged OTA Rollouts for Embedded Linux Fleets

~~~{eval-rst}
.. meta::
   :description: Plan trial cohorts, observation windows, rollout pauses and recovery for intermittently connected embedded Linux devices.
~~~

A staged OTA rollout exposes a release to a small, representative group before expanding. Choose devices across the supported hardware and software combinations, and include relevant network or workload conditions. Use the same health gate already defined for the device's trial boot.

~~~{figure} https://cdn.embedsbc.com/docs/knowledge/guides/linux/staged-ota-rollouts-embedded-linux/staged-rollout-gates.webp
:alt: A pilot cohort is observed before expansion, with separate actions to pause rollout and recover updated devices.
:class: engineering-diagram
~~~

## Define the promotion rules before rollout

| Decision | Evidence to record |
| --- | --- |
| Start the pilot | Known-good release, cohort IDs, supported starting versions and a tested recovery path. |
| Expand | Successful business health checks, supported minimum observation time and sufficient reports for the required device variants. |
| Pause | Stop new installations when a configured failure or evidence gap is reached. Keep tracking devices already updating or in trial. |
| Recover updated devices | Use the documented device rollback or remediation path and verify the resulting image, slot and service status. |

Keep the assigned, installed, confirmed, failed and still-unreported counts distinct. Use a defined denominator and observation window for each metric. A unit that never reported cannot be counted as healthy. Pause criteria can include missing evidence for a required cohort as well as an observed regression. [Deployment canarying guidance](https://sre.google/workbook/canarying-releases/)

## Exercise an intermittent-connectivity scenario

On a recoverable test fleet, disconnect one device during the pilot and cause another to fail its trial health check. Verify that the rollout controller can stop assigning updates, the failed trial follows its local recovery policy, and the offline device reports its real release and slot when it reconnects. A server-side pause does not reverse work a device already started. Confirm what happens to previously downloaded updates under the device's policy.

Keep logs for each device and ensure state changes reference the exact release and device identity. Continue with {doc}`ab-ota-updates` for slot mechanics and {doc}`embedded-linux-production-acceptance` for the shared readiness criterion. [RAUC boot confirmation documentation](https://rauc.readthedocs.io/en/latest/using.html#marking-a-boot-as-successful-or-failed)
