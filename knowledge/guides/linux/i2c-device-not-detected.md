---
content_updated: "2026-12-15"
---

# I2C Device Not Detected on Linux: Trace the Bus, Address and Driver

~~~{eval-rst}
.. meta::
   :description: Find a missing I2C sensor on Linux. Trace a mux channel in sysfs, interpret i2cdetect output and distinguish an absent client from a failed driver probe.
~~~

**Start with the logical bus, then check the client and the driver.** A sensor can be connected to the right pins while an application opens the wrong bus. Conversely, Linux can create a client from a device tree entry even when the sensor never acknowledges a transfer.

Linux needs a description of the devices attached to each I²C segment. The [kernel device instantiation guide](https://docs.kernel.org/i2c/instantiating-devices.html) explains how that description creates clients. The checks below assume a device-tree system with sysfs mounted and a sensor intended to use a kernel driver.

## Find the bus behind the multiplexer

Consider two sensors with the same seven-bit address, `0x48`, on separate channels of a multiplexer. The sensors are on different bus segments. A successful read at the right address on the wrong segment can return a believable measurement from the other sensor.

~~~{raw} html
<figure id="mux-path">
  <style>
    #mux-path {text-align:center;margin:1.5rem 0}
    #mux-path .node {border:1px solid #8797aa;border-radius:8px;padding:.65rem .3rem}
    #mux-path .branches {display:grid;grid-template-columns:repeat(2,minmax(0,1fr));gap:.6rem;font-size:.95rem}
    #mux-path .target {border:2px solid #26988d;background:#26988d10}
    #mux-path .branch {padding:.6rem 0}
  </style>
  <div class="node"><strong>Parent bus i2c-2</strong><br>Multiplexer at 0x70 &middot; 2-0070</div>
  <div class="branches">
    <div><div class="branch">↓ Channel 0</div><div class="node">i2c-10<br>Sensor A at 0x48<br><strong>10-0048</strong></div></div>
    <div><div class="branch">↓ Channel 1</div><div class="node target">i2c-11<br>Sensor B at 0x48<br><strong>11-0048</strong></div></div>
  </div>
  <figcaption>Illustrative topology. Sensor B is the target. Read the channel links on your system to find its current bus number.</figcaption>
</figure>
~~~

List the adapters with `i2cdetect -l` if i2c-tools is installed. This lists buses without probing addresses. To trace the example using only sysfs and shell utilities, replace `2-0070` with the parent bus number and four-digit hexadecimal mux address on your board.

~~~sh
root=/sys/bus/i2c/devices
mux="$root/2-0070"
for channel in "$mux"/channel-*; do
    [ -L "$channel" ] || continue
    printf '%s -> %s\n' "${channel##*/}" "$(readlink -f "$channel")"
done
~~~

For this example the path for `channel-1` ends in `i2c-11`. No channel links? Check the parent adapter, the mux client and its driver before debugging the downstream sensor. On a direct connection, use the parent adapter itself. See the [Linux I²C sysfs topology guide](https://docs.kernel.org/i2c/i2c-sysfs.html) for nested multiplexers and dynamically assigned numbers.

## Separate a missing adapter, client and driver

Set `bus` to the number you just resolved. The client name combines the decimal bus number and the hexadecimal address. The following check reads existing kernel state without sending a transaction to the sensor.

~~~sh
root=/sys/bus/i2c/devices
bus=11
addr=0x48
client=$(printf '%s/%d-%04x' "$root" "$bus" "$addr")
if [ ! -d "$root/i2c-$bus" ]; then
    echo "Adapter missing"
elif [ ! -d "$client" ]; then
    echo "Client missing"
elif [ ! -d "$client/driver" ]; then
    echo "Client present, no bound driver"
else
    printf 'Bound driver: %s\n' "$(readlink -f "$client/driver")"
fi
~~~

| Observation | What it establishes | Next step |
| --- | --- | --- |
| Adapter missing | Linux has no adapter with that number in sysfs. | Recheck the channel mapping and parent controller. Look for controller or mux probe errors. |
| Client missing | Linux has no registered client at that bus and address. | Compare the live device tree with the schematic. Check that the sensor is under the correct channel and that its address matches the straps. |
| Client present, no bound driver | Linux created a device but no driver is attached now. | Inspect the compatible string, kernel configuration and probe logs. A missing regulator or clock can defer probing. |
| Bound driver | The driver attached to this client. | Read a fresh sample through its normal interface and verify the physical source. |

If the client has an `of_node` link, resolve it with `readlink -f "$client/of_node"` and compare the parent path with the intended channel in the {doc}`live device tree <device-tree-basics>`. A missing `/dev/i2c-11` alone is inconclusive. The [userspace I²C interface](https://docs.kernel.org/i2c/dev-interface.html) also requires `i2c-dev` support.

## What do UU, -- and an address mean in i2cdetect?

If you already have scan output, interpret it in the context of the exact bus. The [i2cdetect manual](https://manpages.debian.org/bookworm/i2c-tools/i2cdetect.8.en.html) warns that probing can disrupt devices or cause data loss. Avoid blind scans on a populated production bus and never force access around an active driver.

| Existing scan result | Interpretation | Limit |
| --- | --- | --- |
| `UU` | The address was in use by a driver and the probe was skipped. | No fresh response was measured by that probe. |
| `48` | A device answered the probe at hexadecimal address 48. | The response alone cannot identify which sensor answered. |
| `--` | No device answered that probe at that position. | The target may be on another channel, held in reset or unable to respond to that probe type. |

When the adapter reports `ENXIO` for a transfer, the address phase received no acknowledgement. Check the selected segment, sensor power, reset timing and address straps. If the driver reports `ENODEV` during probe, inspect its identification check. A response may have arrived with an unexpected identity. Record where the error originated before interpreting it. [Linux I²C fault codes](https://docs.kernel.org/i2c/fault-codes.html)

## Prove that the application reads the right sensor

Suppose both drivers bind after an image change, but the application still assumes bus 10 means sensor B. In the illustrated topology, it now reads sensor A. Editing the address would leave the channel error intact.

1. Record each sensor's physical location, mux channel, current adapter, client path and driver. Compare the application's device selection with that mapping.
2. Apply a known, in-range stimulus to B alone while monitoring both streams. Account for the sensor update interval and any software caching. Confirm that the expected stream changes and the control stream stays within its baseline variation.
3. Repeat after a cold boot and resume. Resolve the physical path again, then verify the first fresh reading. Record the result in the {doc}`peripheral support matrix <build-embedded-linux-peripheral-support-matrix>`.

If both channels stop working together after resume, check their shared controller, mux supply and {doc}`pin state <debug-linux-pinmux-pinctrl>` before changing two sensor drivers.
