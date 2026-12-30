---
content_updated: "2026-12-30"
---

# Linux Device Tree Basics: DTS, DTSI, DTB and Live Debugging

```{eval-rst}
.. meta::
   :description: Linux Device Tree guide covering DTS, DTSI, DTB and overlays, with an I2C sensor example and dtc/sysfs commands to debug missing hardware nodes.
```

**Short answer:** A **Linux device tree** describes non-discoverable board hardware so the kernel can bind drivers without hardcoding board layouts. You edit board **DTS** and shared SoC **DTSI** sources, compile them into a binary **DTB** loaded by boot firmware, and inspect `/proc/device-tree` on the live target whenever a DTS edit appears to have no effect.

[DTS / DTSI / DTB Roles](#what-each-file-and-property-does) · [I²C Sensor DTS Example](#enable-an-i2c-sensor-in-the-board-dts) · [Inspect Live Tree Commands](#diagnose-a-peripheral-that-linux-does-not-enumerate) · [Troubleshooting Matrix](#compare-the-source-live-tree-and-driver-state)

If a change to the DTS has no effect, check {doc}`which DTB Linux booted <which-dtb-did-linux-boot>`. Firmware may select another board revision or apply an overlay before Linux sees the tree. The sensor example below follows one change from source to the driver. [Devicetree Specification](https://devicetree-specification.readthedocs.io/en/stable/devicetree-basics.html) · [Linux and the Devicetree](https://docs.kernel.org/devicetree/usage-model.html)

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

## Enable an I2C sensor in the board DTS

Assume the included DTSI already defines an I²C controller and a disabled temperature sensor at the seven-bit address `0x48`. Both nodes have labels. The excerpts show only the availability change. The existing bus configuration, sensor `compatible` and supply references are omitted.

**Before** — relevant lines in the included description

```dts
&i2c2 {
    status = "disabled";

    board_temp: temperature-sensor@48 {
        reg = <0x48>;
        status = "disabled";
    };
};
```

**After** — overrides in the board DTS after the include

```dts
&i2c2 {
    status = "okay";
};

&board_temp {
    status = "okay";
};
```

Enabling only the child leaves its parent bus disabled. If the bus already serves other devices, check its existing configuration before changing it. The label `i2c2` is a source reference and does not guarantee Linux bus number 2.

Find the exact `compatible` in the kernel's `Documentation/devicetree/bindings/` directory. Read that schema and its referenced schemas for required supplies, interrupts and other properties. If the child is absent from the include, define it once under the correct bus with those properties. A label override requires an existing label. [Linux I²C device declaration](https://docs.kernel.org/i2c/instantiating-devices.html)

## Diagnose a peripheral that Linux does not enumerate

First, inspect the **compiled DTB** from the build directory. Replace `path/to/board.dtb` with the file intended for this board. Use a fresh working directory for the output.

```sh
dtc -I dtb -O dts -o built.dts path/to/board.dtb
grep -n -A 8 'temperature-sensor@48 {' built.dts
```

Follow the enclosing bus node in `built.dts`. Multiple buses can have a device at `0x48`, and a source label such as `board_temp` may disappear during compilation. Record the full node path and the status of both the bus and the child.

Next, inspect the **live tree** on the target. Find the same path in `running.dts`. If the compiled node is disabled, check source overrides and the build target first. If it is enabled in the binary but disabled in the live tree, check the boot entry, deployed file and overlays before rebuilding the driver.

```sh
tr -d '\000' < /proc/device-tree/model; printf '\n'
tr '\000' '\n' < /proc/device-tree/compatible
dtc -I fs -O dts /proc/device-tree > running.dts
```

These are inspection commands for a devicetree-based Linux target. The last command requires `dtc` and an exported live tree. Its output describes the running configuration and does not restore source labels or the original include layout.

### Separate a missing node from an unbound driver

For a sensor at address `0x48` on logical I²C bus 2, inspect Linux's device entry and driver link. Replace the bus number and address with the values for your board. Linux assigns logical bus numbers, including buses behind an I²C multiplexer. The number can differ from the controller number on the schematic. [Linux I²C sysfs guide](https://docs.kernel.org/i2c/i2c-sysfs.html)

```sh
dev=/sys/bus/i2c/devices/2-0048
if [ ! -e "$dev" ]; then
    printf 'No I2C client at %s\n' "$dev"
elif [ -L "$dev/driver" ]; then
    readlink "$dev/driver"
else
    printf 'I2C client exists without a bound driver\n'
fi
```

If the client exists, run `readlink -f "$dev/of_node"` when that link is present. Compare the resolved path with the sensor in `running.dts` to rule out a different device at the same address behind a multiplexer.

## Validate source and hardware separately

Run `make dtbs_check` from the configured kernel build environment for the target architecture. Run `make dt_binding_check` as well if you change a binding schema. Schema checks test the shape of the devicetree and its properties. A hardware test still needs to demonstrate that the target peripheral works through the application's normal interface. Keep the kernel revision, deployed DTB and test result together in the release record. [Linux binding schema tests](https://docs.kernel.org/devicetree/bindings/writing-schema.html#testing)

For the rest of the board release checklist, see {doc}`what-is-a-board-support-package`.

## Compare the source, live tree and driver state

For the illustrative sensor above, the board source enables a node at `0x48`. These shortened observations lead to different fixes:

| Inspection | Example observation | Next step |
| --- | --- | --- |
| Sensor absent or disabled | The source enables both nodes but the live parent is disabled. | Trace the selected DTB and any overlay that changes the controller. |
| Live node enabled, client missing | The script prints `No I2C client at /sys/bus/i2c/devices/2-0048`. | Check adapter registration and the logical bus number, including any multiplexer. |
| Live tree differs from the intended source | The node in `running.dts` contains `reg = <0x49>`, while the intended source has `reg = <0x48>`. | Confirm the loaded DTB and active overlays. Recheck the live address after deploying the corrected image. |
| Linux instantiated the expected client | The earlier script prints `I2C client exists without a bound driver` for `2-0048`. | Read probe logs, confirm the matching driver is built or available as a module, and check supply or clock dependencies. |
| The driver is bound | The `driver` link resolves to a driver directory. | Compare the first sensor reading with a known input before accepting the change. |

See the {doc}`boot-chain guide <embedded-linux-boot-chain>` to trace DTB selection earlier in the startup path.

When two sensors share an address on separate mux channels, follow the {doc}`I2C bus and driver checks <i2c-device-not-detected>` to verify which physical sensor supplied a reading.

## What if the driver binds but the connector is silent?

A bound controller can still use the wrong pad group. Check the live controller's `pinctrl-names` and its matching state references. If the signal works at boot and fails after resume, inspect the active configuration at both points using the {doc}`Linux pinctrl diagnostic procedure <debug-linux-pinmux-pinctrl>`. Keep the logical bus number and the physical pad identifier in separate fields.
