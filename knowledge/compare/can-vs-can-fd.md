---
content_updated: "2026-12-20"
---

# Classical CAN vs. CAN FD: Payload, Timing and Compatibility

~~~{eval-rst}
.. meta::
   :description: Compare CAN and CAN FD payload sizes, DLC mapping and bit rate switching. Check mixed-node compatibility and estimate the blocking time of a 64-byte frame.
~~~

Keep **Classical CAN** when the installed nodes require it and the message schedule fits. Evaluate **CAN FD** when a coherent sample exceeds eight bytes or repeated frames consume too much bus time. First check whether every active node can coexist with FD traffic. Then decide whether the wiring can support a faster data phase.

~~~{raw} html
<figure class="bus-trace">
  <div><strong>Classical CAN</strong><div><span class="trace-send" style="flex:3">Arbitrate</span><span class="trace-send" style="flex:4">0–8 bytes</span><span class="trace-send" style="flex:2">End</span></div></div>
  <div><strong>FD, BRS off</strong><div><span class="trace-send" style="flex:3">Arbitrate</span><span class="trace-send" style="flex:4">0–64 bytes</span><span class="trace-send" style="flex:2">End</span></div></div>
  <div><strong>FD, BRS on</strong><div><span class="trace-send" style="flex:3">Arbitrate</span><span class="trace-reply" style="flex:4">Data rate</span><span class="trace-send" style="flex:2">End</span></div></div>
  <figcaption>Simplified rate phases. Arbitration and acknowledgment use nominal timing. With BRS set, the switch occurs at the BRS sample point and returns at the CRC delimiter. Widths are schematic.</figcaption>
</figure>
~~~

## What changes on the wire?

| Feature | Classical CAN | CAN FD |
| --- | --- | --- |
| Data bytes per frame | 0 through 8 | 0 through 8, then 12, 16, 20, 24, 32, 48 or 64 |
| Identifier | 11 or 29 bits | 11 or 29 bits |
| Bit timing | One nominal rate | Nominal rate plus optional data-phase switching |
| Remote request frame | Defined by the protocol | No FD remote frame |
| Integrity check | 15-bit CRC | 17-bit CRC through 16 data bytes, 21-bit CRC above 16 |
| Linux raw socket | Classical frames | Enable `CAN_RAW_FD_FRAMES` for FD traffic and handle both frame sizes |

**Does FD require a faster bit rate?** No. An FD data frame can carry more than eight bytes at nominal timing with bit rate switching (BRS) disabled. This is a useful diagnostic step because it tests frame-format compatibility separately from the higher data rate.

## Why does a nine-byte sample use twelve bytes?

The four-bit data length code (DLC) maps to discrete wire lengths. Codes 0 through 8 retain their byte counts. For FD frames the remaining codes map as follows.

| DLC | 9 | 10 | 11 | 12 | 13 | 14 | 15 |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| Data bytes | 12 | 16 | 20 | 24 | 32 | 48 | 64 |

A nine-byte record needs a 12-byte data field. Define the three spare bytes explicitly and check how the receiving application determines the valid length. On Linux, `canfd_frame.len` is a byte count. Passing DLC 9 where a byte count is expected would describe a different length.

For a 20-byte snapshot, Classical CAN needs at least three data frames before any transport headers. One FD frame can hold the entire record. Check whether grouping samples also delays the first value while the rest are collected.

## Can a longer FD frame delay an urgent message?

Consider a 500 kbit/s nominal bus with an optional 2 Mbit/s data phase. The following calculations count **payload bits only**. They exclude arbitration, control bits, stuffing, CRC, acknowledgment and intermission.

| Transmission | Payload calculation | Payload time |
| --- | --- | ---: |
| Eight bytes at nominal rate | 64 ÷ 500,000 s | 128 µs |
| 64 bytes with BRS off | 512 ÷ 500,000 s | 1,024 µs |
| 64 bytes with BRS on | 512 ÷ 2,000,000 s | 256 µs |

Suppose an urgent message must start within 500 µs of becoming ready. If it arrives just as a 64-byte unswitched payload begins, the remaining payload alone can break that deadline. With BRS enabled, 256 µs leaves room for further analysis. Measure the whole blocking interval and include arbitration losses and controller queueing. See the {doc}`CAN arbitration example <can-vs-rs485>`.

## Can Classical CAN and CAN FD nodes share a bus?

An FD-capable controller can normally exchange Classical CAN frames. A conventional Classical CAN node may signal an error when it sees an FD frame, even when its application ignores the identifier. **BRS off still sends an FD frame.** Verify explicit FD tolerance for every device that remains attached, including diagnostic equipment. Where compatibility is unknown, keep that segment Classical or separate the networks.

On an isolated test bus, run the {doc}`SocketCAN bring-up sequence </guides/linux/can-fd-socketcan>` in three steps. Confirm a Classical frame first, then a 12-byte FD frame without BRS, then the same frame with BRS. Compare peer payloads and error counter deltas. If only step three fails, inspect the data sample point, transceiver delay, wiring and termination before changing application framing.

## References

- [CAN in Automation, Classical CAN](https://www.can-cia.org/can-knowledge/can-cc)
- [CAN in Automation, CAN FD fields and timing](https://www.can-cia.org/can-knowledge/can-fd-the-basic-idea)
- [CAN FD data length code table](https://www.st.com/content/st_com/en/technical-documents/an5348-introduction-to-fdcan-peripherals-for-stm32-mcus-stmicroelectronics_asset/chunk-001-topic-an5348-can-fd-protocol-overview.html)
- [Linux SocketCAN frame lengths and raw sockets](https://docs.kernel.org/networking/can.html)
