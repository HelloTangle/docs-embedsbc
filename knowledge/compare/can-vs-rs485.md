---
content_updated: "2026-12-20"
---

# CAN vs. RS-485 for Industrial Control Networks

~~~{eval-rst}
.. meta::
   :description: Compare CAN arbitration with a polled RS-485 bus. Work through an alarm deadline, account for a slow node and choose the right controller and transceiver.
~~~

Choose **CAN** when several controllers must publish events independently and urgent messages need priority at the next bus opportunity. Choose **RS-485 with a defined protocol** when existing instruments expect serial requests and the polling schedule meets the freshness target. Check the protocol on the device label first. A CAN controller cannot exchange frames directly with an RS-485 transceiver.

## Who gets the bus when two devices need it?

CAN defines how nodes arbitrate and detect frame errors. RS-485 defines the electrical interface. A protocol such as Modbus RTU supplies framing and access rules for a serial network. Other protocols can schedule RS-485 differently.

~~~{raw} html
<figure class="bus-trace">
  <div><strong>CAN</strong><div><span class="trace-wait" style="flex:2">Busy</span><span class="trace-reply" style="flex:3">Alarm</span><span class="trace-send" style="flex:3">Status</span></div></div>
  <div><strong>Polled RTU</strong><div><span class="trace-send" style="flex:2">Poll A</span><span class="trace-send" style="flex:3">Poll B</span><span class="trace-reply" style="flex:3">Poll alarm</span></div></div>
  <figcaption>An alarm becomes ready during the first block. CAN can arbitrate at the next opportunity. In this fixed scan the alarm source waits for its turn. Blocks show order, not elapsed time.</figcaption>
</figure>
~~~

| Design question | High-speed CAN | Two-wire RS-485 with Modbus RTU |
| --- | --- | --- |
| What hardware is required? | CAN controller and a compatible bus transceiver | UART, differential transceiver and direction control |
| Who starts an exchange? | Any eligible transmitter when the bus becomes available | One client polls addressed devices in the selected schedule |
| How does a message reach its consumer? | Nodes filter broadcast frames by identifier. The application defines the meaning. | The request specifies a device address, function and data location. |
| What confirms delivery? | An ACK indicates at least one other node received a valid frame. Confirm application action separately. | Check the reply address, function, integrity and requested data. Broadcast writes have no reply. |
| What happens under load? | A low-priority message can wait through repeated higher-priority traffic. | A silent device can delay the rest of the scan until timeout. |

Both designs need a physical-layer review. Check cable impedance, end termination, stub lengths, reference potentials and isolation for the actual transceivers. A similar connector or resistance reading cannot establish protocol compatibility.

## CAN arbitration example with two identifiers

Assume two standard 11-bit data frames start together. Identifier `0x120` begins with binary `00` and `0x320` begins with `01`. At the second identifier bit, the transmitter of `0x320` sends a recessive bit and observes the dominant bit from `0x120`. It stops transmitting and listens. The winning frame continues without a collision retry.

This result applies to simultaneous contenders of the stated format. If the status frame started first, an alarm must wait for that frame to finish. A controller's local transmit queue can add delay before the alarm even enters arbitration. Check queue priority as well as identifier assignment.

## Can eight devices report an alarm within 20 ms?

Suppose a terminal polls eight instruments and each complete slot takes 4 ms, including turnaround and framing. An event just after its device was sampled can wait nearly **32 ms** for the next sample. The schedule misses a 20 ms requirement even with no communication errors.

| Change | Timing consequence |
| --- | --- |
| Poll the alarm source after every two other slots | The gap between its polls becomes 12 ms for equal slots. Check the new interval for the other instruments. |
| Replace one intervening 4 ms slot with a 30 ms timeout slot | The 12 ms gap can grow to 38 ms. A healthy scan is insufficient evidence. |
| Publish an event over CAN | Budget software release delay, the remainder of an active frame, higher-priority traffic, transmission and receiver processing. |

A deadline measured from the physical input also includes the sensor's sampling interval. A fast read of an old register value can still miss the event. Use the {ref}`Modbus scan calculator <modbus-scan>` for actual register counts and serial timings.

## How to qualify the choice

Use a bench input that changes at a known instant. Measure the interval to the consuming application's state change. Repeat with the event just after its poll, during a long CAN frame and during the intended peak load. Record the slowest observed event and every missed deadline alongside normal traffic throughput.

If CAN payload size is the constraint, compare {doc}`Classical CAN and CAN FD <can-vs-can-fd>`. For an installed serial trunk, check {doc}`RS-485 direction and termination </guides/linux/troubleshoot-rs485>` before replacing the interface.

## References

- [CAN in Automation, Classical CAN addressing and arbitration](https://www.can-cia.org/can-knowledge/can-cc)
- [CAN implementation guide, acknowledgment and error handling](https://www.analog.com/en/resources/app-notes/an-1123.html)
- [RS-485 electrical design guide](https://www.ti.com/lit/an/slla272d/slla272d.pdf)
- [Modbus serial line implementation guide V1.02](https://www.modbus.org/file/secure/modbusoverserial.pdf)
