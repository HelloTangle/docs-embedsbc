---
content_updated: "2026-12-29"
---

# CAN FD on Embedded Linux: SocketCAN Bring-Up & Bus Load Calculator

~~~{eval-rst}
.. meta::
   :description: Bring up CAN FD on Linux with SocketCAN, estimate frame time & bus load with our interactive calculator, configure dual bit rates and diagnose bus errors.
~~~

**Short answer:** SocketCAN exposes CAN controllers as standard Linux network interfaces (`can0`). **CAN FD** expands payload up to **64 bytes** and optionally switches to a higher data-phase bit rate (BRS). A reliable bring-up requires two active nodes, proper 120 Ω end termination, matching nominal/data bit rates, and enough bus-load headroom to avoid arbitration stalls.

[Bus Load Calculator](#can-fd-budget) · [Signal Path Checks](#check-the-signal-path-before-sending-frames) · [SocketCAN Commands](#configure-both-nodes-with-matching-rates) · [Error Diagnosis](#read-errors-as-symptoms) · {doc}`Classical CAN vs. CAN FD </compare/can-vs-can-fd>`

[Linux SocketCAN documentation](https://docs.kernel.org/networking/can.html)

~~~{figure} https://cdn.embedsbc.com/docs/knowledge/guides/linux/can-fd-socketcan/can-fd-bench-bus.webp
:alt: Two SocketCAN nodes each connect a controller to a transceiver. CAN_H and CAN_L join the transceivers and a 120-ohm resistor bridges the pair at each end.
:class: engineering-diagram

Two-node bench topology. Each end of the CAN pair is terminated. Provide the common reference or isolation arrangement specified for the transceivers.
~~~

(can-fd-budget)=
## CAN & CAN FD bus load calculator

Estimate per-frame wire time, aggregate bus utilization, and effective payload throughput before assigning node schedules. This ISO 11898-1 model accounts for arbitration vs. data-phase bit rates, 11-bit or 29-bit IDs, CAN FD CRC lengths (17-bit for ≤16 B, 21-bit for >16 B), and configurable bit-stuffing overhead (typically 10–12%, up to ~20% worst case).

~~~{raw} html
<form id="can-fd-busload" class="engineering-budget" hidden>
  <div class="db-head">
    <strong>CAN / CAN FD Bus Load</strong>
    <div>
      <button type="button" data-example="fd2m">CAN FD 500k/2M (64 B)</button>
      <button type="button" data-example="classic500k">Classical 500k (8 B)</button>
    </div>
  </div>
  <fieldset>
    <legend>Frame &amp; bit-rate profile</legend>
    <div class="db-grid">
      <label>Frame mode<select name="mode">
        <option value="fd-brs" selected>CAN FD (with BRS)</option>
        <option value="fd-nobrs">CAN FD (no BRS)</option>
        <option value="classical">Classical CAN</option>
      </select></label>
      <label>Identifier<select name="idType">
        <option value="11" selected>11-bit Standard</option>
        <option value="29">29-bit Extended</option>
      </select></label>
      <label>Arbitration rate (kbit/s)<input name="arbRate" type="number" min="10" max="1000" step="any" required value="500"></label>
      <label>Data rate (kbit/s)<input name="dataRate" type="number" min="10" max="8000" step="any" required value="2000"></label>
    </div>
  </fieldset>
  <fieldset>
    <legend>Traffic &amp; stuffing assumptions</legend>
    <div class="db-grid">
      <label>Payload (bytes)<select name="payload">
        <option value="8">8 B</option>
        <option value="12">12 B</option>
        <option value="16">16 B</option>
        <option value="24">24 B</option>
        <option value="32">32 B</option>
        <option value="48">48 B</option>
        <option value="64" selected>64 B</option>
      </select></label>
      <label>Aggregate rate (frames/s)<input name="fps" type="number" min="1" max="100000" step="1" required value="500"></label>
      <label>Bit stuffing (%)<input name="stuff" type="number" min="0" max="25" step="1" required value="12"></label>
    </div>
  </fieldset>
  <div class="db-results" aria-live="polite" aria-atomic="true">
    <dl class="db-grid">
      <div><dt>Frame wire time</dt><dd data-value="frametime"></dd></div>
      <div><dt>Bus load</dt><dd data-value="busload"></dd></div>
      <div><dt>Payload throughput</dt><dd data-value="throughput"></dd></div>
      <div><dt>Theoretical max rate</dt><dd data-value="maxfps"></dd></div>
    </dl>
    <p class="db-status"></p>
  </div>
</form>
~~~

On Linux with `can-utils` installed, compare the estimate against live bus utilization using `canbusload can0@500000` for Classical CAN or `canbusload can0@500000,2000000` for CAN FD dual bit rates (plus `ip -details -statistics link show can0` to track TX/RX drops and error states).

## Check the signal path before sending frames

Inventory every attached controller and diagnostic adapter first. Keep an unverified Classical CAN segment on Classical frames. Turning off bit rate switching still leaves an FD frame on the wire. See {doc}`Classical CAN vs. CAN FD </compare/can-vs-can-fd>` for the compatibility checks and payload length table.

Trace the connector back to its transceiver and controller. Check that the transceiver supports the intended data rate and that its standby or enable pin is set correctly. Verify pinmux, wiring polarity and termination. With power off, two conventional 120 Ω end resistors in parallel typically read about 60 Ω across CAN_H and CAN_L. Account for other circuit paths and the actual termination design when interpreting the reading.

A controller that shows an interface in Linux has passed one software checkpoint. The physical path still depends on the transceiver, cable, connectors and the peer configuration.

## Configure both nodes with matching rates

The following illustrative setup uses 500 kbit/s nominal and 2 Mbit/s data rates. Choose timings that both controllers, transceivers and the bench bus support. Replace `can0` with the correct interface. The send and receive tools come from `can-utils`.

~~~bash
# On both nodes
sudo ip link set can0 down
sudo ip link set can0 type can bitrate 500000 dbitrate 2000000 fd on
sudo ip link set can0 up
ip -details -statistics link show can0

# On the receiver. Run the same command on the transmitter when checking its errors.
candump -e -x 'can0,0:0,#1FFFFFFF'

# From a second physical node, send one frame at a time
cansend can0 123#01020304
cansend can0 123##00102030405060708090A0B0C
cansend can0 123##10102030405060708090A0B0C
~~~

The error mask subscribes to SocketCAN error frames, `-e` decodes them, and `-x` prints additional frame information such as BRS. Error reporting depends on the controller and driver. If supported, enable bus error reporting with `berr-reporting on` while the interface is down. Check `ip -details -statistics link show can0` on both nodes before and after each step. [SocketCAN link configuration](https://docs.kernel.org/networking/can.html) · [can-utils capture options](https://github.com/linux-can/can-utils/blob/master/candump.c)

| Test order | Expected at the receiving node | If this is the first failing step |
| --- | --- | --- |
| Classical CAN (`#`) | ID `123`, four bytes, and no new CAN errors during the test | Verify an active peer, nominal timing, wiring and termination. |
| CAN FD without switching (`##0`) | ID `123`, 12 bytes, with BRS clear | Check FD support, controller mode and driver configuration at both ends. |
| CAN FD with switching (`##1`) | The same 12 bytes with BRS set and no new CAN errors during the test | Compare data bit rate and sample points, then investigate transceiver limits and the harness. |

Advance when the peer sees the expected frame and neither node reports rising errors. Repeat from the opposite direction. The single hex digit after `##` specifies the flags and the remaining pairs encode the payload. Receipt on the second physical node verifies the bus path. [can-utils transmit syntax](https://github.com/linux-can/can-utils/blob/master/cansend.c)

## Read errors as symptoms

If urgent frames arrive late with clean error counters, measure from application enqueue to the start of transmission. Compare a quiet bus with one carrying the longest permitted frame. The {doc}`arbitration example </compare/can-vs-rs485>` explains which delay can persist even with the highest message priority.

| Observation | Check next |
| --- | --- |
| Interface is missing | Driver, board device tree and transceiver power or enable wiring. |
| Transmit error count rises and the peer receives nothing | Check for a second active node that can acknowledge, along with common nominal timing, wiring and termination. A listen-only peer does not acknowledge. |
| Classical CAN works but FD with bit-rate switching fails | Verify FD mode on the peer, then compare data-phase timing, transceiver limits and signal integrity. |
| Errors appear as cable length or traffic increases | Test the shipping harness, branch lengths, termination and electrical conditions under load. |
| Controller enters BUS-OFF | Capture the counters and error frames, fix the cause, then apply the appropriate manual or configured restart policy. |

Before qualification, record the board, driver, cable and sample-point configuration. Test the actual node count, payload lengths and message schedule. See {doc}`device-tree-basics` when tracing the controller and transceiver properties back to the board description.

### Compare the capture with the counters

| Illustrative peer capture | Transmitter observation | Interpretation |
| --- | --- | --- |
| Classical ID `0x123`, four bytes, no FD flags | No observed increase in error counters | The peer received the frame at nominal timing. |
| FD ID `0x123`, 12 bytes, BRS clear | No observed increase in error counters | Both nodes handled FD without switching the data rate. |
| FD ID `0x123`, 12 bytes, BRS set | No observed increase in error counters | The switched-rate frame reached the peer in this test. |
| Third test missing at the peer | An ACK or protocol error, or rising TX error count if reported | Recheck peer mode and compare data-phase timing and the physical path. |

These are expected observations for the preceding commands. Check counters before and immediately after each test on both nodes, and record which counters the driver actually exposes. A healthy counter in a later snapshot cannot rule out a transient error. For using this bus alongside a display and local inference, see the {doc}`industrial HMI acceptance checks </compare/industrial-hmi-platform-selection>`.
