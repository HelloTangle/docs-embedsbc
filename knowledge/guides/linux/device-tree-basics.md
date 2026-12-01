# Device Tree Basics for Embedded Linux

```{eval-rst}
.. meta::
   :description: Learn how DTS, DTB, bindings and overlays fit together, and how to diagnose a missing peripheral on an embedded Linux board.
```

A Device Tree describes the hardware that Linux should expect on a board. It tells the kernel which devices exist and how they are wired, including addresses, interrupts, clocks, resets and power supplies. The same SoC can appear in several products, each with a different tree describing its board-level connections. A binding defines how a device or bus is represented. A compatible driver and a working electrical connection are also needed. [Devicetree Specification](https://devicetree-specification.readthedocs.io/en/stable/devicetree-basics.html) · [Linux and the Devicetree](https://docs.kernel.org/devicetree/usage-model.html)

```{figure} https://cdn.embedsbc.com/docs/knowledge/guides/linux/device-tree-basics/dts-to-live-tree.webp
:alt: Board DTS and SoC include files compile into a DTB. Boot firmware selects the DTB and may apply fixups or overlays. Linux uses the resulting tree to enumerate devices and match drivers.
:class: engineering-diagram
:target: https://cdn.embedsbc.com/docs/knowledge/guides/linux/device-tree-basics/dts-to-live-tree.webp

The path from source files to the live Linux tree. Check the deployed DTB and the live tree when a change appears to have no effect.
```

## What each file and property does

| Item | Purpose | Bring-up check |
| --- | --- | --- |
| DTS and DTSI | A board source file describes the design. Included files share common descriptions across boards or SoCs. | Confirm the board revision and follow the include chain before changing a shared node. |
| DTB | A compiled binary describing the board at boot. | Confirm which DTB the boot configuration actually selects. |
| DT overlay | A set of changes applied to a base tree. It can add a device or alter existing properties. | Confirm that the platform loads the overlay and that it targets the intended base tree. |
| `compatible` | Identifies the device using strings defined by a binding. Linux can use those strings when matching a driver. | Check the binding and verify that the matching driver is enabled in the shipping kernel. |
| `reg`, interrupts and resource references | Describe bus addresses or register ranges and resources such as interrupt lines, clocks and supplies. | Interpret the values using the parent bus and the device binding, then compare them with the schematic. |
| `status` | Indicates whether a node is available. The specification treats a missing property as `okay`. | Check the final node and any parent bus after includes and overlays have been resolved. |

Firmware may apply changes before passing the tree to Linux. Linux also supports in-kernel overlays on systems that implement that path. Consult the bootloader and BSP documentation for the supported mechanism. [Linux overlay notes](https://docs.kernel.org/devicetree/overlay-notes.html)

## Diagnose a peripheral that Linux does not enumerate

Suppose an I²C temperature sensor is fitted on a new carrier and the driver never appears. Start by confirming the running image identifies the expected board. Next, inspect the live node and check the parent bus, its pin configuration, the sensor address, compatible string and power supply. On I²C, check the schematic or component settings for the address straps. If Linux creates the device but the driver fails to bind, read the kernel log for probe errors or deferred dependencies and confirm the configured driver.

```sh
tr -d '\000' < /proc/device-tree/model; printf '\n'
tr '\000' '\n' < /proc/device-tree/compatible
dtc -I fs -O dts /sys/firmware/devicetree/base > running.dts
```

These are inspection commands for a devicetree-based Linux target. The last command requires `dtc` and an exported live tree. Its output describes the running configuration and does not restore source labels or the original include layout.

## Validate source and hardware separately

Run `make dtbs_check` from the configured kernel build environment for the target architecture. Run `make dt_binding_check` as well if you change a binding schema. Schema checks test the shape of the devicetree and its properties. A hardware test still needs to demonstrate that the target peripheral works through the application's normal interface. Keep the kernel revision, deployed DTB and test result together in the release record. [Linux binding schema tests](https://docs.kernel.org/devicetree/bindings/writing-schema.html#testing)

For the rest of the board release checklist, see {doc}`what-is-a-board-support-package`.
