---
content_updated: "2026-12-20"
---

# How to Troubleshoot RS-485 Communication on Linux

~~~{eval-rst}
.. meta::
   :description: Diagnose RS-485 timeouts, missing reply bytes and CRC errors. Check wiring, termination, driver enable timing and Linux serial settings on a two-wire bus.
~~~

For a **two-wire, half-duplex RS-485** fault, follow one known request from the UART to the remote receiver and back. Find the first place the bytes change or disappear. If the remote end transmits a complete reply but the application misses its first byte, check the handoff between transmit and receive before changing the timeout.

## Start with the symptom

| Symptom | First comparison | What it separates |
| --- | --- | --- |
| No reply from any device | Local TX versus the differential signal at the connector | Serial configuration and driver enable versus downstream wiring |
| Only one device fails | Request at that receiver versus its documented address and format | A branch fault, duplicate address or unsupported request |
| First reply byte disappears | End of request, driver release and first reply start bit | Late bus release versus late local receiver enable |
| Errors grow with cable length or added nodes | Waveforms at both ends with identical traffic | Stub reflections, loading, termination or reference problems |
| Bytes agree but the value is wrong | Full request and response against the register map | Address offset, scaling, word order or stale application data |

Use a test fixture with a known-good peer and a documented read operation. Save the original baud, parity, stop bits, cable arrangement, device addresses and termination settings. Change one variable at a time. For a live installation, start with passive observations and move wiring changes to an isolated, de-energized setup.

## 1. Confirm the electrical path

Identify whether the port is two-wire or four-wire and whether direction is automatic, driven by the UART or controlled by a GPIO. Follow the transceiver truth tables when matching polarity. A/B names can differ across equipment. Check the {doc}`serial interface comparison </compare/uart-vs-rs232-vs-rs485>` if the connector type is the only information available.

On an isolated, unpowered conventional trunk, two 120 Ω end resistors in parallel give about **60 Ω** across the pair. One gives about 120 Ω and three give about 40 Ω. These are ideal resistor calculations. Bias networks, protection components and connected receivers can alter the reading. A correct DC value cannot establish where the resistors are located.

Trace the main cable and every stub. Check for switchable termination on intermediate devices. If errors occur only when all drivers release the pair, inspect the idle differential voltage against the receiver's fail-safe specification. Check the common-mode range at the receiver as well. Use differential measurement equipment rated for the circuit and its reference potentials.

## 2. Capture the turnaround on one timebase

Record the controller TX signal, its driver-enable signal (DE), the differential pair and local RX. Trigger on the last request byte. Use the end of the final stop bit as time zero. Measure the actual bus release delay, including any transceiver disable delay after DE changes.

~~~{raw} html
<figure class="bus-trace">
  <div><strong>Request TX</strong><div><span class="trace-send" style="flex:4">Last byte</span><span class="trace-wait" style="flex:6">Idle</span></div></div>
  <div><strong>Local DE</strong><div><span class="trace-send" style="flex:4">Driving</span><span class="trace-late" style="flex:3">Late</span><span class="trace-wait" style="flex:3">Off</span></div></div>
  <div><strong>Remote TX</strong><div><span class="trace-wait" style="flex:6">Waiting</span><span class="trace-reply" style="flex:4">Reply begins</span></div></div>
  <figcaption>Illustrative late release. The remote reply starts while the local driver remains enabled. The last part of the striped interval overlaps the reply.</figcaption>
</figure>
~~~

### Worked trace: a missing address byte

Suppose a custom 115200 baud protocol uses 8E1 framing. A character spans 11 bits, about **95.5 µs**. The peer begins replying 160 µs after the request ends. The local driver releases at 210 µs. That creates **50 µs of overlap**, enough to interfere with the start bit and several data bits. This example uses a custom protocol. Modbus RTU requires a longer frame gap at this rate.

| Trace evidence | Next action |
| --- | --- |
| TX has a complete request but the final bits vanish on the pair | Check early DE deassertion and whether the driver waits for the shift register to empty. |
| The pair is distorted as the reply starts | Compare both DE signals. Check for a second responding address as well as late release. |
| The pair shows a valid reply but RX starts late | Inspect receiver enable timing, local echo handling and the transceiver-to-UART route. |
| RX contains all bytes but the program reports a short reply | Review read boundaries, buffer limits, parser state and when the timeout starts. |

## 3. Check what Linux actually applied

On a bench port, substitute the correct device path. Opening a serial port can change control lines. If another process already owns it, collect settings from that application first.

~~~sh
stty -F /dev/ttyS1 -a
dmesg | grep -Ei 'tty|uart|rs485|overrun'
~~~

Compare baud, character size, parity, stop bits and flow control with the peer. `stty` alone does not establish RS-485 direction mode. Have the owning application read back `TIOCGRS485` after configuring `TIOCSRS485`. Compare supported enable and RTS polarity flags, delay before send and delay after send. The Linux serial RS-485 API expresses both delays in **milliseconds**. A value of 1 after transmission can exceed the entire turnaround in the example above.

Adapters with hardware-managed direction can work without exposing that ioctl. If the driver lacks readback, verify the timing on the wire and check the {doc}`pin controller configuration <debug-linux-pinmux-pinctrl>` for native UART pins.

## 4. Separate Modbus exceptions from damaged frames

A valid exception response to a function `03` request uses function `0x83` and an exception code. For example, code `0x02` indicates an illegal data address. Check the starting address and complete requested range using the {doc}`holding register example </compare/modbus-rtu-vs-tcp>`. Replacing termination cannot correct that register request.

For a timeout, compare the last request bit with the first reply bit and the application's deadline. Use the {ref}`Modbus RTU polling calculator <modbus-scan>` to estimate how a missing peer affects the other addresses.

## 5. Confirm the repair

Repeat the failing transaction with one peer and then the full trunk. Record request count, valid replies, exceptions, CRC failures, missing responses and worst turnaround per address. Keep the same baud rate, harness and test duration for the before-and-after runs. Save one annotated trace and the final settings so the result can be reproduced after a cold boot.

## References

- [RS-485 design guide, termination, stubs and fail-safe biasing](https://www.ti.com/lit/an/slla272d/slla272d.pdf)
- [Linux serial RS-485 configuration and readback](https://docs.kernel.org/driver-api/serial/serial-rs485.html)
- [Differential measurement and probe selection](https://www.tek.com/en/datasheet/floating-measurements-selection-guide)
- [Modbus application protocol, exception responses](https://www.modbus.org/file/secure/modbusprotocolspecification.pdf)
