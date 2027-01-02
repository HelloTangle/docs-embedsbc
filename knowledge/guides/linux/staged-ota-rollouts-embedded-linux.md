---
content_updated: "2027-01-02"
---

# Staged OTA Rollouts for Embedded Linux Fleets: Gates & Recovery

~~~{eval-rst}
.. meta::
   :description: Plan staged OTA rollouts for embedded Linux fleets: pilot cohorts, observation windows, pause criteria and rollback verification on intermittent links.
~~~

**Short answer:** A **staged OTA rollout** releases an update to a small, representative pilot cohort before expanding across the fleet. Define quantitative **promotion and pause gates** upfront—keeping assigned, installed, confirmed, failed, and unreported devices strictly separate—because an offline device that has not reported back cannot be counted as healthy.

[Promotion & Pause Gates](#define-the-promotion-rules-before-rollout) · [Intermittent-Link Test](#exercise-an-intermittent-connectivity-scenario) · {doc}`A/B OTA Updates <ab-ota-updates>` · {doc}`Offline Queue Calculator <embedded-linux-offline-telemetry-queue>`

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

Keep logs for each device and ensure state changes reference the exact release and device identity. On a target unit (for example, one managed with RAUC and systemd), record the booted slot, OS release, and service readiness before marking a pilot cohort healthy:

```sh
cat /etc/os-release
systemctl is-system-running
sudo rauc status --detailed 2>/dev/null
```

Continue with {doc}`ab-ota-updates` for slot mechanics and {doc}`embedded-linux-production-acceptance` for the shared readiness criterion. [RAUC boot confirmation documentation](https://rauc.readthedocs.io/en/latest/using.html#marking-a-boot-as-successful-or-failed)
