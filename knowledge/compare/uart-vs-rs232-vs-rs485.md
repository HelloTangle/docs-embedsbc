---
content_updated: "2026-12-20"
---

# UART vs. RS-232 vs. RS-485 for Embedded Systems

~~~{eval-rst}
.. meta::
   :description: Identify logic UART, RS-232 and RS-485 ports. Compare wiring, termination, direction control and a worked half-duplex polling budget.
~~~

A **UART** frames bytes. **RS-232 and RS-485** define electrical interfaces that can carry those bytes. Start with the voltage and wiring at the connector. Two devices set to 115200 baud and 8N1 can still be electrically incompatible.

~~~{raw} html
<figure class="selection-map">
  <div><span>UART TX and RX</span><strong>Logic levels</strong><span>Short local connection with common reference</span></div>
  <div><span>UART + RS-232 driver</span><strong>Single-ended</strong><span>One peer with compatible pinout</span></div>
  <div><span>UART + RS-485 transceiver</span><strong>Differential pair</strong><span>Shared bus with controlled transmit turns</span></div>
  <figcaption>Follow the signal from the UART to the cable. The transceiver determines what appears on the external pins.</figcaption>
</figure>
~~~

## Which interface belongs on the connector?

| Check | Logic-level UART | RS-232 | RS-485 |
| --- | --- | --- | --- |
| Electrical match | Verify I/O voltage, input thresholds and tolerance | Bipolar signaling through a compatible line driver and receiver | Differential receiver with a specified common-mode range |
| Typical wiring | TX, RX and reference | TX, RX, signal ground and optional handshake lines | Two-wire half-duplex or separate transmit and receive pairs |
| Topology | Local point-to-point | Point-to-point, usually full-duplex | Multipoint trunk with short stubs |
| First failure to exclude | A 1.8 V input exposed to an incompatible output | Incorrect DTE/DCE pinout or handshake requirement | Reversed polarity, driver contention or a floating idle bus |

Do not connect an RS-232 output directly to a logic UART input. Check the connector schematic for a transceiver before adding another one. Neither a DB-style connector nor a terminal block identifies the signaling standard.

## How far can the cable run?

There is no single distance for a baud rate alone. Cable capacitance and noise affect single-ended links. For differential links, include edge rate, cable loss, propagation time, receiver loading and stub length. Qualify the longest installed cable at the fastest required rate with every node connected.

For a conventional two-wire RS-485 trunk that requires parallel termination, match the cable impedance at its two physical ends. Two 120 Ω terminators on a 120 Ω cable present about 60 Ω in parallel. Additional bias resistors and devices affect the measured value. Check resistance only on a de-energized bus. Inspect existing termination and fail-safe bias before adding components.

Differential signaling still requires a common-mode plan. Check the expected ground offset and isolation requirements. Use the transceiver truth tables to match polarity across vendors because A and B labels can differ.

## Can eight devices respond within 100 ms?

For a fixed polling schedule, compare the time between fresh readings with the event deadline. If several nodes need to start their own transmissions, review {doc}`CAN arbitration vs. RS-485 polling <can-vs-rs485>` before settling on the bus.

Assume one master polls eight nodes sequentially over two-wire RS-485. Each exchange uses an 8-byte request, a 24-byte reply and a combined 2 ms allowance for processing, turnaround and gaps. With 8N1, each byte consumes ten bit periods.

| Baud rate | Wire time for 320 bits | Eight exchanges including allowances |
| ---: | ---: | ---: |
| 9600 | 33.33 ms | 282.67 ms |
| 38400 | 8.33 ms | 82.67 ms |
| 115200 | 2.78 ms | 38.22 ms |

At 38400 baud, only **17.33 ms** remains. A single additional 20 ms timeout breaks the target even before a retry. Replace the assumed gaps with the actual protocol rules. RS-485 alone defines neither addressing nor retry behavior.

## Why does the first reply byte disappear?

For a timed protocol, start with the {ref}`Modbus RTU scan calculator <modbus-scan>`. Its 11-bit characters and two frame gaps give a different result from the generic 8N1 example above. If the reply is already visible on the pair, use the {doc}`RS-485 turnaround trace </guides/linux/troubleshoot-rs485>` to determine where the first byte disappears.

Capture TX, driver enable and the bus on a common timebase. If the final request byte is clipped, check whether transmit enable falls before the final stop bit leaves the shift register. If the reply starts while the master still drives the pair, check release delay and the peer's minimum response time.

On Linux, inspect support for `TIOCSRS485` and read back with `TIOCGRS485`. Drivers can clear unsupported flags. Verify direction polarity on the actual hardware and check {doc}`pin multiplexing </guides/linux/debug-linux-pinmux-pinctrl>` if the enable pin never changes.

## Sources

- [TI application note on RS-232 and RS-485 conversion](https://e2e.ti.com/cfs-file/__key/communityserver-discussions-components-files/142/7532.RS_2D00_232-to-RS_2D00_485-Converter.pdf)
- [TI RS-485 design guide, termination and stub length](https://www.ti.com/lit/an/slla272d/slla272d.pdf)
- [Linux serial RS-485 API and supported flags](https://docs.kernel.org/driver-api/serial/serial-rs485.html)
