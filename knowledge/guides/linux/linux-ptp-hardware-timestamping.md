---
content_updated: "2026-12-09"
---

# Linux PTP and Hardware Timestamping Explained

~~~{eval-rst}
.. meta::
   :description: Follow the PTP clock path on Linux, inspect NIC timestamping capabilities and verify the time base an embedded application uses.
~~~

Precision Time Protocol (PTP) aligns clocks across a network. On an embedded Linux endpoint, an Ethernet interface may have a PTP Hardware Clock (PHC), while applications often read the system clock. Work out which clock timestamps packets and which clock your application actually reads. [Linux PTP hardware clock documentation](https://docs.kernel.org/driver-api/ptp.html)

~~~{figure} https://cdn.embedsbc.com/docs/knowledge/guides/linux/linux-ptp-hardware-timestamping/ptp-clock-domains.webp
:alt: The application can receive raw hardware packet timestamps in the NIC clock domain or read the system clock, which can be synchronized from the hardware clock.
:class: engineering-diagram

Two timestamp paths on a hardware-timestamped client. Record which clock and timescale each field uses before comparing the paths.
~~~

## Follow the time through the endpoint

| Layer | What to identify | Evidence to collect |
| --- | --- | --- |
| Network time source | Expected grandmaster, transport, domain and delay mechanism | Grandmaster identity, profile configuration and port state |
| Network interface | Hardware or software packet timestamps and the associated PHC | Timestamp capability report and PHC index for the real interface |
| Clock synchronization | Which servo adjusts the PHC and which clock follows it | `ptp4l` and `phc2sys` configuration, roles and offset logs |
| Application | The clock used to schedule work or timestamp samples | Time source in the application and an end-to-end alignment test |

With hardware timestamping on a receiving endpoint, `ptp4l` typically disciplines the PHC and `phc2sys` can synchronize the system clock from it. Check the direction before configuring a grandmaster or an endpoint disciplined by another source. Keep UTC and PTP timescale handling consistent with the chosen profile. [LinuxPTP ptp4l](https://www.linuxptp.org/documentation/ptp4l/) · [LinuxPTP phc2sys](https://www.linuxptp.org/documentation/phc2sys/)

## Diagnose good PTP logs and bad application timestamps

1. On the exact port in use, inspect capabilities with `ethtool -T eth0`, replacing `eth0` with the actual interface. A capability report shows what the driver advertises. The running configuration shows what the application uses.
2. Confirm the daemon is following the intended grandmaster and the configured mode is producing the expected timestamps. Collect the PHC offset and the system-clock offset over the same interval.
3. If the PHC looks aligned and the application still drifts, check whether it reads the system clock or the PHC directly. Check for two services trying to discipline the same clock, mismatched timescales or a log using a different time base.
4. Repeat while the network is busy and through a link or grandmaster change. Report maximum observed offset, reconvergence time and test duration against your own limits. For an independent check where hardware supports it, compare timestamped events or PPS edges against a common reference.

### Read the daemon's current state

On a LinuxPTP system, the following read-only requests query the local `ptp4l` instance. Use its management socket and matching domain if the deployment uses custom settings.

~~~sh
sudo pmc -u -b 0 'GET PORT_DATA_SET'
sudo pmc -u -b 0 'GET TIME_STATUS_NP'
~~~

Illustrative excerpt from a receiving endpoint, with unrelated fields omitted:

~~~text
portState       SLAVE
master_offset   -84
gmPresent       true
gmIdentity      001122.fffe.334455
~~~

In this example, the port reports that it is following a clock and shows a grandmaster identity to compare with the deployment record. The `master_offset` sample is the daemon's estimate relative to the grandmaster in nanoseconds. Compare samples over time with the application's time base and, where used, `phc2sys` offset logs. A missing or unexpected grandmaster points back to topology and profile checks. A small PHC offset alongside persistent system-clock error points to the local synchronization path. [LinuxPTP management client](https://www.linuxptp.org/documentation/pmc/)

For queue scheduling and under-load latency testing, see {doc}`tsn-embedded-linux`.

For two image streams, follow the {doc}`paired-frame timestamp test <camera-timestamp-skew>` to map timestamps to a common clock and count unmatched frames.

| Observation | Evidence to compare | Likely place to investigate |
| --- | --- | --- |
| Network offset and application offset are both small | Check grandmaster, PHC-to-system residual and the application's chosen clock against the deployment limits. | Record the result under the intended load. |
| PHC follows the grandmaster but application times differ by whole seconds | Check the PTP-to-UTC offset and its source, then identify the clock and timescale attached to each field. | Check clock conversion or configuration before changing the network servo. |
| Packet timestamp stays aligned but application time varies with CPU load | Compare the raw hardware packet timestamp with the timestamp taken at handling or dequeue. | Separate scheduling or queue delay from clock error. |

Use a hardware- or software-timestamped event whose source is explicit. Raw hardware packet timestamps can be in the PHC domain. A timestamp sampled with `CLOCK_MONOTONIC` is suitable for local intervals, but it needs a measured mapping before comparing it with PHC or wall-clock timestamps. [Linux socket timestamping](https://docs.kernel.org/networking/timestamping.html)

For a network test, use the [packet loss and latency guide](measure-packet-loss-and-latency.md) to record the timestamp source, peer clock offset and probe deadline together.

For production acceptance, use the {doc}`clock loss and recovery test <test-ptp-clock-loss-and-recovery>` to verify when application timestamps become degraded and when trust can resume.
