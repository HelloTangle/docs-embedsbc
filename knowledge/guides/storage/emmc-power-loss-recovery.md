# How to Test eMMC Power-Loss Recovery on Linux

~~~{eval-rst}
.. meta::
   :description: Design a recoverable eMMC power-cut test and verify durable application records, filesystem recovery and boot behavior.
~~~

An application can finish a write while data remains in a software or device cache. A power-loss test checks which acknowledgements match data actually recovered after reboot. Begin by defining what the application promises to retain and at what point it acknowledges the operation. [Linux write-back cache control](https://docs.kernel.org/block/writeback_cache_control.html)

~~~{figure} https://cdn.embedsbc.com/docs/knowledge/guides/storage/emmc-power-loss-recovery/emmc-durability-path.webp
:alt: A durable-record test traces the application's acknowledgement through filesystem synchronization and block cache handling to the eMMC, then checks the result after reboot.
:class: engineering-diagram
:target: https://cdn.embedsbc.com/docs/knowledge/guides/storage/emmc-power-loss-recovery/emmc-durability-path.webp

Check the complete storage path on the shipping image and the exact eMMC part.
~~~

## Define the expected recovery behavior

| Fault window | Expected result | Evidence to collect |
| --- | --- | --- |
| Before the application acknowledges a record | It may be absent. Any recovered record must pass validation | Record ID, checksum and external acknowledgement log |
| After a durable acknowledgement | The acknowledged record must be present and intact | Recovered IDs and checksums compared with the external log |
| While replacing a configuration file | Recovery follows the documented old-or-new file policy | File checksum, path name, and the application's startup behavior |
| During boot or after repeated cuts | The unit recovers according to the product's boot policy | Boot log, filesystem state and time to service readiness |

On Linux, synchronizing a file and synchronizing a newly changed directory entry are separate concerns. For a same-filesystem file replacement that must survive a power cut, test the intended sequence of synchronizing the new file, renaming it and synchronizing its containing directory. Always check synchronization errors before acknowledging success. Filesystem journaling can aid recovery, but application durability still depends on the sync contract and correct handling of flushes through the device stack. [Linux fsync manual](https://man7.org/linux/man-pages/man2/fsync.2.html) · [Linux ext4 documentation](https://docs.kernel.org/admin-guide/ext4.html)

## Measure with an independent record

Use a recoverable lab unit and a test fixture. Keep an external log of acknowledgements so the same cut cannot erase your test evidence. Write known records with IDs and checksums, apply cuts at defined stages, and compare recovered data with that log. Repeat with the shipping filesystem, mount options, eMMC part and storage fill level. Report acknowledged records missing after recovery, checksum failures, unacknowledged records recovered and boot failures separately.

For lifetime telemetry, see {doc}`emmc-health-on-linux`. For switching system images and testing update interruption, see {doc}`/guides/linux/ab-ota-updates`.
