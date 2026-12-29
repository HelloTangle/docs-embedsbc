---
content_updated: "2026-12-29"
---

# Linux Hardware Watchdog: Setup, systemd Config & Recovery Testing

~~~{eval-rst}
.. meta::
   :description: Configure a Linux hardware watchdog with systemd (RuntimeWatchdogSec & WatchdogSec), inspect /sys/class/watchdog safely, and test reset vs. restart.
~~~

**Short answer:** A **Linux hardware watchdog** (`/dev/watchdog0`) forces a board reset if the kernel or PID 1 (`systemd` with `RuntimeWatchdogSec=`) stops refreshing it, while a **service watchdog** (`WatchdogSec=`) restarts a stalled application without rebooting the host. Always inspect `/sys/class/watchdog/` read-only first—opening `/dev/watchdog0` directly can arm the timer on some drivers—and test both recovery layers separately.

[Identify Timer & Owner](#identify-the-timer-and-its-owner) · [systemd Config](#example-systemd-configuration) · [Fault Injection Tests](#test-one-failure-at-a-time) · [Process Restart vs. Reboot](#distinguish-a-process-restart-from-a-system-reboot)

[Linux watchdog API](https://docs.kernel.org/watchdog/watchdog-api.html) · [systemd hardware watchdog settings](https://www.freedesktop.org/software/systemd/man/latest/systemd-system.conf.html)

~~~{figure} https://cdn.embedsbc.com/docs/knowledge/guides/linux/linux-hardware-watchdog/watchdog-timing.webp
:alt: Two successful refreshes move the hardware timeout forward. After the last refresh, the timer expires and the reset begins.
:class: engineering-diagram

Illustrative timing. The reset occurs after the effective hardware timeout measured from the last successful refresh. Time to a usable application includes the next boot.
~~~

## Identify the timer and its owner

Inspect `/sys/class/watchdog/watchdog*/identity` and available attributes such as `timeout`, `state` and `bootstatus`. Confirm the driver and reset wiring in your board documentation. A software watchdog can expose a watchdog device too. Verify that the hardware timer covers the reset domain you need and whether any peripherals stay powered. Check that the designated watchdog owner is the only process opening the device. Opening it for a probe can arm it on some systems. [Linux watchdog sysfs ABI](https://www.kernel.org/doc/Documentation/ABI/testing/sysfs-class-watchdog)

Read-only inspection commands (safe without opening `/dev/watchdog0`):

```sh
head /sys/class/watchdog/watchdog*/{identity,state,timeout,bootstatus} 2>/dev/null
systemctl show -p RuntimeWatchdogUSec -p RebootWatchdogUSec
```

With systemd, `RuntimeWatchdogSec=` sets the host watchdog policy. The manager services the timer at least once per half-timeout under normal operation. Hardware can round the requested value. For a service, `WatchdogSec=` expects notifications such as `WATCHDOG=1`, and `Restart=on-failure` can recover the process under the configured rate limits. Send service notifications only when the application is making the progress you intend to supervise. [systemd manager settings](https://www.freedesktop.org/software/systemd/man/latest/systemd-system.conf.html) · [systemd service settings](https://www.freedesktop.org/software/systemd/man/latest/systemd.service.html)

### Example systemd configuration

On a recovery-capable unit where systemd owns the hardware timer, the following manager drop-in requests a 30-second timeout. Set `WatchdogDevice=` to the verified device when your system uses a different watchdog. Read back the effective hardware timeout after activation.

~~~ini
# /etc/systemd/system.conf.d/60-hardware-watchdog.conf
[Manager]
WatchdogDevice=/dev/watchdog0
RuntimeWatchdogSec=30s
~~~

For an existing service whose main process supports systemd notifications, a separate service drop-in can request a five-second progress deadline. The process must send `READY=1` when startup completes and send `WATCHDOG=1` at a suitable interval, such as half the deadline reported through `WATCHDOG_USEC`. The timeouts here are illustrative. Size them for the production workload and keep a bounded restart policy for the service.

~~~ini
# /etc/systemd/system/edge-agent.service.d/60-watchdog.conf
[Service]
Type=notify
NotifyAccess=main
WatchdogSec=5s
Restart=on-failure
RestartSec=2s
~~~

## Test one failure at a time

Use an isolated bench unit with serial logging and a way to restore its image. Record the board revision and effective timeout. Use an external capture clock across reboot and mark fault injection, last confirmed refresh (if observable), reset and first successful product operation. Record service restarts and board resets separately.

| Fault to test | Expected recovery layer | What to verify |
| --- | --- | --- |
| Business worker stops processing requests while PID 1 runs | Health-gated service watchdog and restart policy | The progress notification stops, systemd restarts the service, and an external client sees the function recover within its service budget. The board remains up. |
| Hardware watchdog refreshes stop after it is armed | Hardware watchdog | The board resets around the effective timeout after the last known refresh and meets the product recovery target. Collect reset cause where exposed. |
| Trial firmware repeatedly fails before readiness | Boot attempt budget and slot policy | Record the attempts and active slot. The unit returns to the known-good slot or configured recovery within the allowed attempt budget. |

Use a controlled watchdog-owner test to stop refreshing without an orderly close. Closing the device can disarm the timer on configurations that allow it. Check the driver's behavior for Magic Close and `nowayout` in advance. If the bootloader arms the timer before Linux, measure the longest supported boot and update paths as part of the same test. [Linux watchdog API](https://docs.kernel.org/watchdog/watchdog-api.html)

## Budget recovery time from the fault to readiness

Size the timeout above the longest legitimate gap between refreshes under the target load. For example, an illustrative effective timeout of 30 seconds and a 45-second reset-to-ready interval can put recovery around 75 seconds after the last refresh. Measure each interval on the product, including startup with storage checks or other slow tasks. Check the worst case against the system's recovery requirement.

Keep reboot count and reset cause where your platform can report them. A reset merely returns control to the boot sequence. See {doc}`ab-ota-updates` for fallback policy and {doc}`embedded-linux-boot-chain` to identify a repeated failure during startup.

## Distinguish a process restart from a system reboot

Read `/proc/sys/kernel/random/boot_id` before the fault and again after recovery. Keep the IDs with serial output and the external client's first successful operation. When the driver exposes a watchdog reset indication, record it separately from the changed boot ID.

| Illustrative observation from separate tests | Boot ID before → after | Reset cause and readiness evidence |
| --- | --- | --- |
| A worker stalls and the service manager starts a new process | A → A | No system boot occurred. An external request succeeds again 8 seconds after the fault. |
| Hardware refresh stops in a controlled bench test | B → C | Board booted again. The platform reports a watchdog reset and the first external request succeeds 63 seconds after the fault. |
| Reset cause is unavailable | D → E | A fresh boot is confirmed. Record the reset cause as unknown and correlate with the external trace. |

The identifiers and timings are illustrative. A changed boot ID shows Linux started again. Use the platform reset indication or independent capture to attribute the restart to the watchdog. [Linux watchdog sysfs attributes](https://www.kernel.org/doc/Documentation/ABI/testing/sysfs-class-watchdog)

Use the {doc}`boot and recovery timing record <measure-embedded-linux-boot-time>` with the same external readiness probe as the production checklist. Preserve both the fault and reset timestamps so fault-to-ready and reset-to-ready can be reported separately.
