---
content_updated: "2026-12-28"
---

# Embedded SoC I/O Planning for Industrial Gateways

~~~{eval-rst}
.. meta::
   :description: Plan PCIe, SATA, USB and Ethernet together on an embedded SoC. Map shared lanes to carrier connectors and verify concurrent I/O on Linux.
~~~

An embedded gateway can expose fewer usable interfaces than its SoC advertises. A high-speed PHY lane can be shared by multiple controller modes, and a carrier can route only some of the available interfaces. Capture those decisions in an I/O budget that traces each required connection from the controller to the physical port and its Linux driver.

~~~{figure} https://cdn.embedsbc.com/docs/knowledge/guides/linux/embedded-soc-io-planning/gateway-io-budget.webp
:alt: Four checks trace a gateway port through its controller, PHY lane, carrier routing and Linux validation.
:class: engineering-diagram

Trace each required port through four checks. Repeat the checks with the full set of peripherals attached.
~~~

## Plan an illustrative gateway

This example needs NVMe for event storage, native SATA for a maintenance drive, SuperSpeed USB for a peripheral and two wired Ethernet ports. The requirement is for all four functions to work concurrently.

| Requirement | Silicon and carrier check | Evidence from Linux and the bench |
| --- | --- | --- |
| NVMe | Record the PCIe controller, lane allocation, connector and power. | {doc}`Trace PCIe speed and width <check-pcie-link-speed-width-linux>` from the drive through each bridge. Exercise sustained writes. |
| Native SATA | Confirm the selected PHY mode, connector and power. Mark any lane shared with USB. | Check the device enumerates and continues transferring while the USB peripheral is active. |
| SuperSpeed USB | Confirm the routed SuperSpeed pairs and host mode. Identify any external hub and its upstream connection. | {doc}`Check the peripheral and hub speeds <check-usb-3-speed-linux>`, then run traffic while both storage devices are active. |
| Two wired Ethernet ports | Confirm the two physical ports, PHYs or switch arrangement, and network isolation requirements. | Bring up both ports and sustain simultaneous traffic. Record link state, counters and application packet loss. |

[Linux PCI resources](https://docs.kernel.org/PCI/sysfs-pci.html)

## Resolve conflicts before validating throughput

Consider two combo PHYs. One supports PCIe or SATA. The other supports PCIe, SATA or USB 3. If the design requires both an NVMe SSD and a SATA disk, neither PHY remains available for USB. Trace a separate USB path or change the storage design. A PCIe switch adds downstream PCIe ports but leaves a shared {ref}`upstream bandwidth limit <pcie-budget>`.

Suppose the proposed carrier routes one configurable lane to either SATA or USB. That allocation fails the simultaneous-use requirement. Check available alternate routes or revise the storage arrangement, then verify the chosen combination on the schematic and the shipping device tree. If a separate bridge is considered, budget its upstream bandwidth, power and recovery behavior.

On the bench, record hardware revision, image ID, active interfaces and baseline error counters before running the full workload. Keep both network links active during storage writes and USB transfers. Pass the design when the required interfaces stay available, measured performance meets the workload budget, and errors and resets stay within the product's acceptance limits.

See {doc}`device-tree-basics` for board configuration and {doc}`/compare/industrial-gateway-platform-migration` for migration gates.

If the workload also drives a panel and runs local inference, use the {doc}`industrial HMI acceptance checks </compare/industrial-hmi-platform-selection>` to test those functions under concurrent fieldbus load.

## Record lane assignments before and after a design change

| Required path | Example initial route | Example revised route | What passes on the target |
| --- | --- | --- | --- |
| Native SATA | Shared PHY lane in SATA mode | Keep SATA on the shared lane | Drive enumerates and transfers while USB is active. |
| SuperSpeed USB | Same PHY lane in USB mode | Route USB through a separate controller and available upstream link | Device negotiates SuperSpeed and sustains its workload alongside both drives. |
| NVMe and dual Ethernet | Independent routes in this design | Retain them and recheck the complete allocation | NVMe link width and both active Ethernet ports meet the original requirements under combined load. |

This is a hypothetical reroute. Confirm that the proposed controller has a real, independent route and that the extra traffic fits its upstream bandwidth and power budget. Copy the table into the design record with actual lane names, connector numbers, the matching device tree and the measured result for each row.

## Separate a missing route from a pin conflict

If a required signal terminates on the module, changing Linux pin settings cannot bring it to the carrier. Compare the {doc}`module and SBC options </compare/som-vs-sbc>` before redesigning the board. If the route is complete but a control signal disappears after another driver loads, compare the {doc}`pinmux owner <debug-linux-pinmux-pinctrl>` before and after that driver starts. Record both consumers and the affected pad in the lane worksheet.
