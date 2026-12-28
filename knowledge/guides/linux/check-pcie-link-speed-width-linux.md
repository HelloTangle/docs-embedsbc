---
content_updated: "2026-12-28"
---

# How to Check PCIe Link Speed and Width on Linux

~~~{eval-rst}
.. meta::
   :description: Read LnkCap and LnkSta with lspci, check PCIe speed and width in sysfs, and trace a slow NVMe drive through a switch to the limiting upstream link.
~~~

Run `lspci -Dnn` to find the device address, then `lspci -s 0000:01:00.0 -vv` with your address. Read **LnkSta** for the current speed and lane width. **LnkCap** gives the capability of the port or device you inspected. To explain a slow transfer, repeat the check on the path back to the host.

If the endpoint is absent from the PCI device list, start with the {doc}`NVMe detection procedure </guides/storage/nvme-not-detected-linux>`. There is no endpoint link status to read until it enumerates.

## Read the negotiated link

Keep the domain in the address, especially on systems with several PCI host controllers. In the example below, `0001:03:00.0` is the domain, bus, device and function of an illustrative SSD.

~~~sh
lspci -Dnn
lspci -D -t
device=0001:03:00.0
lspci -s "$device" -vv | grep -E 'LnkCap:|LnkSta:'
~~~

A shortened example of the two fields follows.

~~~text
LnkCap: Port #0, Speed 16GT/s, Width x4
LnkSta: Speed 16GT/s, Width x2
~~~

This endpoint supports Gen4 ×4 and currently uses Gen4 ×2. **The generation is as expected. The width needs investigation.** A carrier may intentionally route two lanes to a four-lane socket. Check the port at the other end and the lane map before diagnosing a fault.

| Speed per lane | PCIe generation | Width example | One-way ceiling after line encoding |
| --- | --- | --- | ---: |
| 5 GT/s | Gen2 | ×4 | 2.000 GB/s |
| 8 GT/s | Gen3 | ×2 | 1.969 GB/s |
| 16 GT/s | Gen4 | ×2 | 3.938 GB/s |
| 32 GT/s | Gen5 | ×1 | 3.938 GB/s |

These decimal rates exclude packet overhead and contention. GT/s counts transfers per second on one lane. The {ref}`PCIe bandwidth calculator <pcie-budget>` applies encoding efficiency and width, then compares payload in each direction. For command options, see the [pciutils lspci manual](https://github.com/pciutils/pciutils/blob/master/lspci.man).

## Walk the upstream path in sysfs

The kernel exposes current and maximum link attributes on supported PCIe devices. The following read-only shell function resolves the endpoint symlink and walks its parent directories. Replace the final address with one from your system. It also works on a minimal image without `lspci` if you already know the address.

~~~sh
show_pcie_path() {
    path=$(readlink -f "/sys/bus/pci/devices/$1") || return 1
    [ -d "$path" ] || return 1
    while [ "$path" != / ] && [ -n "$path" ]; do
        if [ -r "$path/current_link_speed" ]; then
            printf '%s\n' "${path##*/}"
            for field in current_link_speed current_link_width max_link_speed max_link_width; do
                if [ -r "$path/$field" ]; then
                    printf '  %s = %s\n' "$field" "$(cat "$path/$field")"
                fi
            done
        fi
        path=${path%/*}
    done
}
show_pcie_path 0001:03:00.0
~~~

If the fields are missing, check the address, sysfs mount, kernel support and permissions. Missing data does not establish a zero-width link. An `lspci` report with restricted access may also omit the capabilities. The kernel reads current speed and width from the [PCIe link status register](https://github.com/torvalds/linux/blob/master/drivers/pci/pci-sysfs.c).

### Which link actually limits the SSD?

Suppose the SSD sits behind a switch. Four entries in the path can describe just **two physical links**. Pair the endpoint with the switch downstream port, then pair the switch upstream port with the root port. The switch fabric connects the two ports internally.

~~~{raw} html
<figure class="selection-map">
  <div><span>SSD · 03:00.0</span><strong>Gen4 ×2</strong><span>Switch downstream · 02:01.0</span></div>
  <div><span>Switch upstream · 01:00.0</span><strong>Gen2 ×4</strong><span>Host root port · 00:00.0</span></div>
  <figcaption>Illustrative topology in PCI domain 0001. The wider host link carries fewer bytes per second than the two-lane SSD link.</figcaption>
</figure>
~~~

The SSD link allows 3.938 GB/s before packet overhead. The shared uplink allows 2.000 GB/s. A requirement for sustained **2.4 GB/s reads into host memory** already fails at the uplink, even with no other traffic. Restoring four lanes at the SSD would leave the same bottleneck. A different host route or a faster supported uplink would change the result.

The Linux [PCI support library](https://docs.kernel.org/driver-api/pci/pci.html) also walks upstream to find the limiting link. If several endpoints share that link, add only the payloads crossing it in the same direction. Do not count the same bytes twice because both ends reported them.

## Is a lower speed or width a fault?

| Observation | Evidence to collect | Decision |
| --- | --- | --- |
| ×4 device consistently links at ×2 | Both ends' capabilities, carrier drawing and selected lane split | If the route has two lanes, treat ×2 as the design limit. |
| Speed is lower at idle | Repeat the same reads during an active transfer and after it ends. | If speed rises, use the active value for sustained throughput and measure wake delay separately. |
| A known four-lane route alternates between ×1 and ×4 | Compare cold boots and resumes with the same endpoint, link partner and firmware. Save kernel link and error logs. | Investigate training, power, reset and signal integrity before changing the bandwidth estimate. |
| All links meet their target but throughput falls under load | Measure the endpoint alone, then with other switch users active. Record temperatures and queue depth. | Separate shared traffic from device throttling, host memory pressure and storage stalls. |

For a repeatable comparison, save the topology, link attributes and useful bytes transferred over the same interval on both a passing and a failing run. If only long writes slow down, continue with the {doc}`sustained storage checks </compare/emmc-vs-nvme-embedded-linux>`. For a lane conflict before layout, review the {doc}`SoC I/O plan <embedded-soc-io-planning>`.
