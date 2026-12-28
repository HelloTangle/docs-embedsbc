---
content_updated: "2026-12-28"
---

# How to Check USB 3.0 Speed on Linux

~~~{eval-rst}
.. meta::
   :description: Read lsusb -t and sysfs to check USB speed on Linux. Trace a 480M fallback, identify a shared hub and test whether three USB cameras fit one uplink.
~~~

Run `lsusb -t` and read the speed on **the line for your device**. A value of `480M` means it connected at USB 2.0 High Speed. A value of `5000M` means a 5 Gbit/s SuperSpeed connection. The root hub can advertise a faster link than the device actually uses.

## Find the right device in lsusb

~~~sh
lsusb
lsusb -t
~~~

Match the bus and device numbers in the first listing to the tree. In this shortened example, the camera is bus 001, device 005. The two interface rows with that address belong to one physical device.

~~~text
/:  Bus 001.Port 001: Dev 001, Class=root_hub, 480M
    |__ Port 003: Dev 005, If 0, Class=Video, 480M
    |__ Port 003: Dev 005, If 1, Class=Video, 480M
/:  Bus 002.Port 001: Dev 001, Class=root_hub, 5000M
~~~

The empty 5000M tree does not tell you which physical socket carries those signals. One receptacle can have separate [High Speed and SuperSpeed peer ports](https://docs.kernel.org/driver-api/usb/power-management.html). A USB 3 camera can still appear in the 480M tree if only the USB 2 path connects.

| Device row | Reported link rate | What to check next |
| --- | ---: | --- |
| `12M` | 12 Mbit/s | Confirm the device supports a faster mode before investigating the port. |
| `480M` | 480 Mbit/s | For a SuperSpeed device, check the cable, intervening hub and routed SuperSpeed pairs. |
| `5000M` | 5 Gbit/s | Check which peripherals share the upstream path. |
| `10000M` or `20000M` | 10 or 20 Gbit/s | Check the device and hub links separately, then measure useful data transfer. |

The `M` values describe signaling rates in megabits per second. To measure delivered MB/s, divide completed payload bytes by elapsed seconds and by one million. See the [Linux USB speed attribute](https://github.com/torvalds/linux/blob/master/drivers/usb/core/sysfs.c) and [usbutils tree output](https://github.com/gregkh/usbutils/blob/master/lsusb-t.c).

## Check USB speed without lsusb

On a minimal embedded image with sysfs mounted, this read-only loop prints one line per USB device, including hubs. The first field is the kernel path name. The next two fields correspond to the bus and device numbers above.

~~~sh
for d in /sys/bus/usb/devices/*; do
    [ -r "$d/speed" ] && [ -r "$d/devnum" ] || continue
    printf '%s  bus=%s dev=%s  %s:%s  %s Mbit/s\n' \
        "${d##*/}" "$(cat "$d/busnum")" "$(cat "$d/devnum")" \
        "$(cat "$d/idVendor")" "$(cat "$d/idProduct")" "$(cat "$d/speed")"
done
~~~

For example, `1-3.2` identifies bus 1, root port 3 and downstream hub port 2. A path ending in `:1.0` identifies an interface. Read the speed from its parent USB device. After reconnecting, match the physical device again. Its device number can change, and moving to the SuperSpeed peer can change its bus number. For identical cameras, use a unique serial number if available or connect one at a time during setup.

## Why is a USB 3 device running at 480M?

First establish that the same device supports SuperSpeed on a known working path. Use a spare test peripheral for connection changes if the target is active storage. Save a tree for each test and change one variable at a time.

~~~{raw} html
<figure class="selection-map">
  <div><span>Same camera and port</span><strong>Swap cable only</strong><span>5000M returns → inspect cable</span></div>
  <div><span>Same camera and cable</span><strong>Bypass the hub</strong><span>5000M returns → trace hub uplink</span></div>
  <div><span>Direct connection</span><strong>Compare host ports</strong><span>One stays at 480M → check routing</span></div>
  <figcaption>Each test narrows the suspect path. Repeat a passing and failing configuration before assigning a cause.</figcaption>
</figure>
~~~

If speed changes only when a display is attached, check the connector's DisplayPort lane assignment and USB host configuration. If all devices remain at 5000M but streaming fails, inspect the shared uplink and application queues before replacing more cables. The {doc}`I/O planning guide <embedded-soc-io-planning>` shows how to check the carrier wiring.

## Can three 5000M cameras share one 5 Gbit/s hub?

Consider three cameras each sending uncompressed 1920 × 1080 YUYV at 60 fps through the same hub. Assume two bytes per pixel, no padding and all streams flowing toward the host. This is a calculation for a proposed design.

| Traffic toward the host | Payload | Interpretation |
| --- | ---: | --- |
| One camera | 248.832 MB/s | 1920 × 1080 × 2 × 60 bytes/s |
| Two cameras | 497.664 MB/s | Only 2.336 MB/s remains after line encoding, even before USB protocol overhead. |
| Three cameras | 746.496 MB/s | Exceeds even the raw 5 Gbit/s ÷ 8 ceiling of 625 MB/s. |

Why is even the two-camera case a problem? The [USB specification](https://www.usb.org/document-library/usb-32-revision-11-june-2022) uses 8b/10b encoding for the 5 Gbit/s link. That leaves 5000 × 8/10 ÷ 8 = **500 MB/s** before packets and flow control. Two streams would require more than 99.5% of that ceiling for image data alone.

All three cameras could enumerate at 5000M. They still cannot sustain this mode on that uplink. Reducing the frame rate to 30 fps halves the aggregate payload to 373.248 MB/s. That clears only the encoding-rate check. Confirm the selected format, transfer mode and delivered frames under load.

Test one stream, then add the others one by one. Keep the requested and negotiated formats, delivered frame counts, USB topology and any resets from the same interval. If moving one camera to a different connector helps, verify in the tree that its upstream path actually changed. For the next step, {doc}`locate the first missing frame <diagnose-camera-dropped-frames>` or compare {doc}`USB, CSI-2 and GigE camera interfaces </compare/mipi-csi-2-vs-usb-vs-gige-cameras>`.
