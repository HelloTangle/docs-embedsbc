---
content_updated: "2026-12-13"
---

# PCIe Bandwidth for Embedded AI Systems

~~~{eval-rst}
.. meta::
   :description: Calculate PCIe Gen1–Gen5 bandwidth per direction, check negotiated link speed and width on Linux, and size a shared uplink for cameras and accelerators.
~~~

A PCIe Gen3 ×1 link carries at most **984.6 MB/s in each direction** after line encoding and before packet overhead. To size a system, trace each transfer to the host, add traffic moving in the same direction on each shared segment, then compare the busiest segment with measured payload throughput.

~~~{figure} https://cdn.embedsbc.com/docs/knowledge/guides/linux/pcie-bandwidth-embedded-ai/pcie-link-budget.webp
:alt: Two cameras each send 720 MB/s through independent Gen3 x1 links. Their shared Gen3 x1 uplink cannot carry 1440 MB/s.
:class: engineering-diagram
:target: https://cdn.embedsbc.com/docs/knowledge/guides/linux/pcie-bandwidth-embedded-ai/pcie-link-budget.webp

Example switch topology. The 985 MB/s figure is a rounded encoding limit. Payload throughput is lower.
~~~

## Convert GT/s to GB/s

For Gen1 through Gen5, calculate one-way GB/s as `GT/s per lane × negotiated lanes × encoding efficiency ÷ 8`. Decimal GB/s uses one billion bytes per second. The table excludes transaction headers, acknowledgments, link management and idle time.

| Generation | GT/s per lane | Encoding | ×1 GB/s | ×2 GB/s | ×4 GB/s |
| --- | ---: | --- | ---: | ---: | ---: |
| Gen1 | 2.5 | 8b/10b | 0.250 | 0.500 | 1.000 |
| Gen2 | 5 | 8b/10b | 0.500 | 1.000 | 2.000 |
| Gen3 | 8 | 128b/130b | 0.985 | 1.969 | 3.938 |
| Gen4 | 16 | 128b/130b | 1.969 | 3.938 | 7.877 |
| Gen5 | 32 | 128b/130b | 3.938 | 7.877 | 15.754 |

A full-duplex link has separate budgets in each direction. For DMA reads, account for small requests in one direction and the larger completion payloads in the other. The achievable rate depends on payload size, outstanding requests and completion latency. [PCI Express performance and packet overhead](https://docs.amd.com/api/khub/documents/4uw~7uS2eK5x7lKbNdxWlw/content#page=3)

## Find the narrowest link on Linux

Run these read-only commands with the workload active. Replace the sample PCI address with the endpoint shown by the first command.

~~~sh
lspci -Dnn
lspci -t
device=0000:01:00.0
lspci -s "$device" -vv | grep -E 'LnkCap:|LnkSta:'
cat "/sys/bus/pci/devices/$device/current_link_speed"
cat "/sys/bus/pci/devices/$device/current_link_width"
~~~

Compare the capability line with the negotiated status. Repeat at each upstream port in the tree. A Gen4 ×4 endpoint behind a Gen3 ×2 upstream link has a path ceiling of 1.969 GB/s before overhead. The kernel's bandwidth helper also walks upstream to find the limiting device. [Linux PCI support library](https://www.kernel.org/doc/html/latest/driver-api/pci/pci.html)

## Work a camera and inference example

Each camera in the diagram delivers an assumed 12 MB per frame at 60 fps. Two cameras generate 1440 MB/s toward the host. A Gen3 ×1 uplink fails the arithmetic test. A Gen3 ×2 uplink would need **73.1%** of its encoding ceiling as useful payload. Measure that ratio with both devices active.

If the host forwards every captured frame to an accelerator behind the same switch, budget another 1440 MB/s downstream. The memory controller also sees the incoming writes and outgoing reads. Recalculate for actual transfers if preprocessing reduces each frame before dispatch.

| Test | Record | Failure to investigate |
| --- | --- | --- |
| Each endpoint alone | Payload bytes divided by elapsed time, negotiated width and speed | A single link trains below the expected width. |
| Both cameras together | Per-camera sequence gaps and aggregate throughput | The two rates flatten at a shared limit. |
| Add inference and recording | Result age, storage stalls and memory traffic | A queue grows even when average PCIe utilization looks low. |

Use {doc}`the DDR traffic calculation <ddr-bandwidth-embedded-vision>` for memory passes and {doc}`the storage comparison </compare/emmc-vs-nvme-embedded-linux>` for sustained recording.
