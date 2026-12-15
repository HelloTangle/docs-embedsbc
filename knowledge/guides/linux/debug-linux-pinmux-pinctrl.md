---
content_updated: "2026-12-15"
---

# How to Debug Linux Pinmux and Pinctrl Conflicts

~~~{eval-rst}
.. meta::
   :description: Trace a silent UART from the live device tree to Linux pinctrl debugfs, identify the mux owner and check the signal again after suspend and resume.
~~~

When a serial device exists but the connector stays silent, follow **one transmit signal** from the running device tree to its pin controller, then to the physical connector. A Linux device node tells you which software interface exists. The pin controller determines which peripheral function reaches a pad.

**Pinmux** selects a function such as UART transmit or GPIO. **Pin configuration** covers electrical settings such as bias and drive strength where supported. Linux groups these settings into states that can change during operation. See the [kernel pin control documentation](https://docs.kernel.org/driver-api/pin-control.html).

~~~{figure} https://cdn.embedsbc.com/docs/knowledge/guides/linux/device-tree-basics/dts-to-live-tree.webp
:alt: Board sources become a DTB that firmware may modify before Linux uses the live device tree.
:class: engineering-diagram

Start from the tree Linux received. A source change can be absent from the booted image.
~~~

## Identify the controller and pad

Suppose a carrier routes a UART through a module connector to a serial transceiver. Write down the connector pin, module pin, SoC pad name and desired function from the schematics. Keep the controller-local pin number separate from the connector number and GPIO line offset.

On a device-tree system with the device tree compiler installed, replace `ttyS2` with the target port. These commands inspect the configuration without changing pin ownership.

~~~sh
port=/sys/class/tty/ttyS2/device
readlink -f "$port"
if [ -L "$port/of_node" ]; then
    readlink -f "$port/of_node"
fi
dtc -I fs -O dts /sys/firmware/devicetree/base > running.dts
~~~

If the device lacks an `of_node` link, walk up the resolved device path to the parent controller. In `running.dts` locate that controller, inspect `pinctrl-names` and match each state to the corresponding numbered property. For example, when `default` is the first entry, follow the phandles in `pinctrl-0` to the referenced groups. Check the SoC binding for how the pad and function are encoded.

## Read the mux owner on the running system

Use an authorized development image with debugfs available. The files vary by kernel configuration and controller driver. Missing files leave ownership unknown. The [debugfs documentation](https://docs.kernel.org/filesystems/debugfs.html) explains why these interfaces can change across releases.

~~~sh
base=/sys/kernel/debug/pinctrl
if [ -r "$base/pinctrl-handles" ]; then
    cat "$base/pinctrl-handles"
fi
for file in "$base"/*/pinmux-pins; do
    [ -r "$file" ] || continue
    printf '\n%s\n' "$file"
    cat "$file"
done
~~~

Find the controller directory and pad in the output. Use its `pins` file to map numbers to names and `pinconf-pins` for available configuration details. A GPIO owner and a mux owner are distinct fields. Some hardware allows GPIO observation while a peripheral drives the pin.

| Observation | Interpretation | Next check |
| --- | --- | --- |
| The expected group is missing from the live tree | Boot selection or an overlay may have changed the configuration. | Compare the selected DTB with the {doc}`board source <device-tree-basics>`. |
| A different peripheral owns the mux | Two enabled functions may request the same pad. | Compare both groups with the schematic and inspect probe messages for a rejected request. |
| No mux owner appears | The driver may be idle, the state may be missing or firmware may have configured the pad. | Repeat while the intended peripheral is active and inspect the consumer handle. |
| UART owns the expected pad | Linux reports the expected routing. | Confirm transmission on the selected port and compare the signal before and after the transceiver. |

## Worked fault: the port fails only after resume

Consider an illustrative lab trace on a dedicated test UART. The same test message reaches the peer after cold boot. After resume the device node remains present, but the peer receives nothing.

1. Capture the handle, mux owner and available pad settings during an active transfer after cold boot. Save the transmitted and received byte counts.
2. Repeat after resume with the same baud rate, peer and message. If the pad stays in a sleep configuration, inspect the driver's resume path and state selection. If the pad toggles correctly, check transceiver enable and power before editing the mux.
3. After the fix, repeat cold boot and multiple suspend cycles while the neighboring peripheral is active. Require the peer to receive the exact message each time and check that the other interface still works.

Record the image, board revision, cycle count and first failing observation in the {doc}`peripheral support matrix <build-embedded-linux-peripheral-support-matrix>`. Avoid forcing a live pin into another mode during diagnosis. That can disturb a second consumer and hide the original conflict.
