---
content_updated: "2026-12-20"
---

# CAN FD on Embedded Linux: A SocketCAN Bring-Up Guide

~~~{eval-rst}
.. meta::
   :description: Bring up CAN FD with SocketCAN, verify transceivers and termination, configure both bit rates, and diagnose errors with a two-node bench test.
~~~

SocketCAN exposes CAN controllers as Linux network interfaces. CAN FD carries up to 64 data bytes per frame and can switch to a faster bit rate for the data phase. A basic bring-up needs two compatible nodes, a correctly terminated physical link and matching settings for both phases. Start on an isolated bench bus with known-good hardware. [Linux SocketCAN documentation](https://docs.kernel.org/networking/can.html)

~~~{figure} https://cdn.embedsbc.com/docs/knowledge/guides/linux/can-fd-socketcan/can-fd-bench-bus.webp
:alt: Two SocketCAN nodes each connect a controller to a transceiver. CAN_H and CAN_L join the transceivers and a 120-ohm resistor bridges the pair at each end.
:class: engineering-diagram

Two-node bench topology. Each end of the CAN pair is terminated. Provide the common reference or isolation arrangement specified for the transceivers.
~~~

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
