---
content_updated: "2026-12-20"
---

# Industrial Gateway Platform Migration: When to Upgrade

~~~{eval-rst}
.. meta::
   :description: Decide whether to migrate an industrial gateway by checking NVMe routing, CAN FD, recovery compatibility and sustained workload before changing platforms.
~~~

A proposed gateway upgrade earns its place by meeting a new requirement while preserving the functions already in service. Compare the current system and the candidate under the same workload. Start with hard requirements for wired interfaces, storage and recovery, then measure the benefits that motivated the migration.

~~~{figure} https://cdn.embedsbc.com/docs/knowledge/compare/industrial-gateway-platform-migration/gateway-migration-paths.webp
:alt: Two migration checks trace storage through the controller, board routing and drive, and CAN FD through the controller, transceiver and physical peer.
:class: engineering-diagram

Trace the storage and CAN FD signal paths on both carriers before comparing benchmark results.
~~~

If the migration changes where Ethernet frames are forwarded, compare the {doc}`integrated and external switch paths <integrated-vs-external-ethernet-switch>` before setting the port, timing and recovery gates.

## Compare the current and candidate designs

Consider a gateway that logs events to NVMe and is adding CAN FD acquisition. Its current carrier routes two PCIe lanes to storage. The candidate routes one lane and supports a CAN FD transceiver on the planned carrier. These are illustrative configurations. Record the actual routing and measured results for a production decision.

| Design gate | What to compare | Acceptance evidence |
| --- | --- | --- |
| Storage | Compare routed lanes, negotiated speed and width, and boot support. | Read the link status, measure sustained writes under CAN traffic, and record queue growth and lost events. |
| CAN FD | Check controller, transceiver, termination and BSP support on each carrier. | A separate peer sees the expected frames at the specified nominal and data rates. Check error counters under load. |
| Boot and recovery | Compare the boot path, image layout, device tree and A/B fallback behavior. | Cold boot, failed trial boot and recovery meet the product requirements. Record the selected slot and readiness time. |
| Maintenance | Compare the supported software releases and the cost of repeating production tests. | Record the kernel, firmware, drivers and peripherals that must be supported for the intended service life. |

## Can the new gateway preserve the field schedule?

| Change | Test on both platforms | Reject the migration if |
| --- | --- | --- |
| New serial controller or driver | Compare {doc}`driver release and first reply timing </guides/linux/troubleshoot-rs485>` at the shortest supported turnaround. | The first response byte disappears or the request ends early. |
| TCP clients added to an RTU segment | Measure {doc}`fresh register intervals <modbus-rtu-vs-tcp>` with one silent field device. | Other addresses miss the update deadline or cached data appears fresh. |
| Classical messages grouped into CAN FD frames | Check {doc}`node compatibility and maximum blocking <can-vs-can-fd>` before mixing traffic. | An existing node disrupts the bus or an urgent message misses its deadline. |

## Make the migration decision

| Decision | Condition |
| --- | --- |
| Proceed | The new interface or workload benefit is verified, and the candidate meets storage, data-loss and recovery budgets. |
| Keep the current design for now | It still meets requirements, or a blocker such as recovery support remains open. Record the evidence needed to revisit the decision. |
| Change the carrier or storage path | The candidate misses a hard requirement. If two physical PCIe lanes are required, a one-lane routing is disqualifying. If sustained write rate is the requirement, qualify it under concurrent load. |

Keep the current unit as a known-good reference and compare equivalent images, input rates and test durations. See {doc}`/guides/linux/embedded-soc-io-planning` and {doc}`/guides/linux/can-fd-socketcan` for the bench procedures.

## Record the decision with the acceptance results

Use the {download}`migration acceptance CSV <templates/gateway-migration-acceptance.csv>` to record a requirement, its limit and the observed result for each design. Attach the topology, board and image revisions and the test conditions to the run record. Enter thresholds before running the test.

| Illustrative requirement | Example limit to record | Evidence under the planned load |
| --- | --- | --- |
| Storage route | At least two physical PCIe lanes, if required by the design | Record both the schematic route and the negotiated link, along with controller and connector identifiers. |
| Event storage | At least the application's required sustained write rate | Run the same traffic and storage fill level. Record duration, completed writes, queue depth and lost events. |
| Network delivery | At most the approved packet loss at the stated offered load | Count sent and received packets using the same measurement window. |
| Recovery | Ready within the approved time after a failed trial | Record the selected slot, fault time and first successful service operation. |

Keep pass, fail and unmeasured results distinct. A migration decision should cite the specific gate that passed, failed or remains open.
