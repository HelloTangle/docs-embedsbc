---
content_updated: "2026-12-06"
---

# Diagnosing Out-of-Memory Failures on Embedded Linux

~~~{eval-rst}
.. meta::
   :description: Distinguish allocation failures, cgroup memory limits and system-wide pressure using Linux logs and memory counters.
~~~

An application can fail an allocation, be killed inside a memory-limited cgroup, or disappear during system-wide pressure. Capture evidence before the supervisor restarts it. Start by identifying the process, its cgroup, and the kernel or supervisor messages for the same time window.

~~~{figure} https://cdn.embedsbc.com/docs/knowledge/guides/linux/diagnose-embedded-linux-oom/oom-diagnostic-path.webp
:alt: A failed allocation or service exit is correlated with kernel logs, cgroup limits and system memory evidence.
:class: engineering-diagram

Identify the affected scope before deciding whether to increase a limit or reduce demand.
~~~

## Distinguish the three failure paths

| Observation | Evidence to collect | What to check next |
| --- | --- | --- |
| The process reports an allocation error and keeps running or exits itself | Error code, requested allocation size and application logs | Process limits, address space or allocator behavior, and whether the kernel logged memory pressure |
| A service reaches its cgroup limit | `memory.current`, `memory.max`, `memory.events.local` where available, and kernel messages | Which limit was reached, whether reclaim was attempted, and whether a member was killed |
| Multiple services are affected | Kernel log, system memory trend and memory pressure data where exposed | System-wide demand, reclaim behavior, and which workload grew before the event |

On cgroup v2, get the process path from `/proc/<pid>/cgroup` and inspect that path and any relevant ancestors under `/sys/fs/cgroup`. `memory.events` can include descendant events; `memory.events.local` reports local events. A rise in `oom_kill` shows a member was killed by an OOM killer, so corroborate the scope and victim with the kernel record. A supervisor's exit status alone is insufficient to identify the cause. [Linux cgroup v2 memory controller](https://docs.kernel.org/admin-guide/cgroup-v2.html)

## Save a short time series before changing the limit

Record the workload, boot ID, cgroup path and deployed image. Collect comparable snapshots of memory use, the configured limit, pressure and event counters. Keep the prior values so you can calculate deltas. A service restart may replace the cgroup, making two counter samples incomparable.

For an illustrative diagnosis, a service crosses its local limit while other services remain healthy. If the event counters and kernel record agree, test a lower concurrency or buffer budget on the same input load. Verify that peak usage falls and the required throughput still holds. Use {doc}`persistent-logs-embedded-linux` to retain the evidence across a restart or reboot.
