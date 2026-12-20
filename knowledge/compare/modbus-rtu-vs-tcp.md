---
content_updated: "2026-12-20"
---

# Modbus RTU vs. Modbus TCP: Polling Time and Gateways

~~~{eval-rst}
.. meta::
   :description: Compare Modbus RTU and TCP framing, calculate a register scan with a timeout, and diagnose delays when Ethernet clients share a serial gateway.
~~~

Choose **Modbus RTU** for a serial segment whose poll schedule fits the update deadline. Choose **native Modbus TCP** when the devices support Ethernet and the application needs independent network connections. If a TCP gateway forwards requests to one RS-485 trunk, the serial schedule still limits how quickly it can collect fresh values.

~~~{raw} html
<figure class="bus-trace">
  <div><strong>RTU bus</strong><div><span class="trace-send" style="flex:3">Request</span><span class="trace-wait" style="flex:2">Gap</span><span class="trace-reply" style="flex:4">Reply</span><span class="trace-wait" style="flex:2">Gap</span></div></div>
  <div><strong>Gateway</strong><div><span class="trace-send" style="flex:2">TCP in</span><span class="trace-late" style="flex:3">Queue</span><span class="trace-reply" style="flex:4">RTU cycle</span><span class="trace-send" style="flex:2">TCP out</span></div></div>
  <figcaption>A forwarding gateway adds a queue in front of the serial exchange. A caching gateway can answer earlier with an older sample. Blocks show sequence only.</figcaption>
</figure>
~~~

## What changes between RTU and TCP?

| Item | Modbus RTU | Modbus TCP |
| --- | --- | --- |
| Typical transport | Serial frames on a two-wire RS-485 bus | TCP byte stream, normally port 502 |
| Message boundary | Timed silence between frames | Length field in the seven-byte MBAP header |
| Request matching | One outstanding request on a serial segment, checked against address and function | Transaction identifier matched to a pending request on the same connection |
| Addressing | Serial device address | IP endpoint and Unit Identifier, particularly important at a gateway |
| Integrity | RTU frame CRC | Standard Modbus TCP omits the RTU CRC. Validate response fields and length. |

A read of four holding registers still uses function `03`. A typical RTU request is eight bytes including address and CRC. A normal response is 13 bytes: address, function, byte count, eight data bytes and CRC. The corresponding Modbus TCP messages occupy 12 and 17 bytes at the application layer, excluding network headers. A TCP receiver must handle a partial message or several messages in one read.

### Is register 40001 sent as 40001?

If the device manual labels the first holding register **40001**, its protocol offset is usually zero. Under that convention, reading four registers starting at 40011 uses offset 10. The common request payload on either transport is `03 00 0A 00 04`. The two bytes after the function specify the starting offset and the last two specify the quantity.

Check whether the client accepts a reference number or a raw offset. Some manuals already list zero-based offsets. If a valid `83 02` exception comes back, check that the entire range exists. A device implementing 40011 through 40013 may reject a read that extends to 40014. A silent line calls for a different test, starting with the address and the {doc}`RS-485 turnaround trace </guides/linux/troubleshoot-rs485>`.

(modbus-scan)=
## Modbus RTU polling time calculator

Model one unicast function 03 read per device, equal register counts, 11 bits per character and no retries. **Extra delay** is the measured wait beyond the minimum request-to-reply silence. **Timeout** starts at the last request bit and ends when the client can start the next request after a missing reply. Include any recovery guard in that value.

~~~{raw} html
<form class="engineering-budget" id="rtu-budget" hidden>
  <div class="db-head">
    <strong>Function 03 · 11 bits per character</strong>
    <div><button type="button" data-fast>115200 baud</button><button type="reset">Reset</button></div>
  </div>
  <fieldset>
    <legend>Serial polling schedule</legend>
    <div class="db-grid">
      <label>Baud rate<input type="number" name="baud" min="1" max="10000000" step="1" required value="38400"></label>
      <label>Devices<input type="number" name="nodes" min="1" max="247" step="1" required value="8"></label>
      <label>Registers per read<input type="number" name="registers" min="1" max="125" step="1" required value="4"></label>
      <label>Extra delay (ms)<input type="number" name="extra" min="0" max="60000" step="any" required value="0"></label>
      <label>Timeout (ms)<input type="number" name="timeout" min="0.001" max="600000" step="any" required value="50"></label>
      <label>Scan target (ms)<input type="number" name="target" min="0.001" max="10000000" step="any" required value="100"></label>
    </div>
  </fieldset>
  <div class="db-results" aria-live="polite" aria-atomic="true">
    <dl class="db-grid">
      <div><dt>Request + reply</dt><dd data-value="wire" data-unit="ms"></dd></div>
      <div><dt>One frame gap</dt><dd data-value="gap" data-unit="ms"></dd></div>
      <div><dt>Normal slot</dt><dd data-value="slot" data-unit="ms"></dd></div>
      <div><dt>Healthy scan</dt><dd data-value="normal" data-unit="ms"></dd></div>
      <div><dt>One silent device</dt><dd data-value="silent" data-unit="ms"></dd></div>
      <div><dt>Fault-case margin</dt><dd data-value="margin" data-unit="ms"></dd></div>
    </dl>
    <p class="db-status"></p>
  </div>
</form>
~~~

The calculator includes the gap after the final response, so a scan measures start to start. One silent device replaces one normal slot with request wire time plus the timeout. A completed fault-case scan leaves that device's reading stale. The scan target applies to the remaining schedule.

## Can eight devices refresh every 100 ms?

At 19,200 baud or below, allow at least 3.5 character times between RTU frames. Above that rate the serial guide recommends a fixed 1.75 ms inter-frame interval. This example uses those values with no additional processing delay.

| Baud | Wire time per exchange | Healthy scan | One 50 ms timeout |
| ---: | ---: | ---: | ---: |
| 9,600 | 24.063 ms | 256.67 ms | 283.75 ms |
| 19,200 | 12.031 ms | 128.33 ms | 166.88 ms |
| 38,400 | 6.016 ms | 76.13 ms | 118.90 ms |
| 115,200 | 2.005 ms | 44.04 ms | 89.30 ms |

For 38,400 baud, one slot costs **21 × 11 ÷ 38,400 seconds + two 1.75 ms gaps**. The resulting 9.516 ms per slot leaves less than 3 ms of extra delay per device for a healthy 100 ms scan. Enter 3 ms in the calculator and the cycle reaches **100.125 ms**.

Before increasing baud, verify the {doc}`RS-485 signal path </guides/linux/troubleshoot-rs485>`. For devices with adjacent registers, compare one contiguous read with several smaller reads. Check the register map for unsupported gaps and the device's maximum request size.

## Why is the TCP response fast but the measurement old?

Suppose a gateway polls each device once a second and answers a TCP read from cache in 5 ms. A client reading just before the next refresh can receive a sample almost one second old. Log the field acquisition time or a changing source counter alongside the TCP round trip. A responsive gateway can continue to serve cached data after the downstream device stops replying.

| Observation | Next check |
| --- | --- |
| A second TCP client slows the first | Record serial queue depth and requests per scan. Check whether both clients read the same registers. |
| A reply arrives but the value is wrong | Verify Unit Identifier, function, zero-based protocol address and the documented word order for multi-register values. |
| A missing serial device stalls every client | Measure timeout, retries and scheduling of healthy addresses. Test the gateway's error and freshness indicators. |

## Migration acceptance test

Read a known changing register over the original path and the replacement. Compare raw words before scaling. On an isolated bench, leave one device silent for several cycles. Record the longest interval between fresh samples for healthy addresses, the first stale indication and the first verified new sample after recovery. Keep the {doc}`network outage test </guides/linux/network-outage-recovery-test>` with the register map.

## References

- [Modbus application protocol V1.1b3, section 6.3](https://www.modbus.org/file/secure/modbusprotocolspecification.pdf)
- [Modbus over serial line V1.02, section 2.5.1](https://www.modbus.org/file/secure/modbusoverserial.pdf)
- [Modbus TCP messaging guide, MBAP header and transaction management](https://www.modbus.org/file/secure/messagingimplementationguide.pdf)
