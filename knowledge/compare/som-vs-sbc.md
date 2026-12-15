---
content_updated: "2026-12-15"
---

# SoM vs. SBC for Embedded Linux Systems

~~~{eval-rst}
.. meta::
   :description: Compare a system on module with a single-board computer using connector constraints, Linux support, carrier costs and an interactive break-even calculator.
~~~

A **system on module (SoM)** brings the processor, memory and supporting circuitry together on a module. A **single-board computer (SBC)** typically puts those functions and ready-to-use ports on one board. The key question is where the connections for your application belong.

Choose an **SBC** when the existing ports, mounting points and Linux support meet your requirements. Choose a **SoM** when you need more control over connector placement or interface circuitry and the module exposes the signals you need.

## Why Does a SoM Need a Carrier Board?

A module interface can carry a signal without providing a usable external port. For example, a SoM may expose UART transmit and receive signals. An isolated serial port can also require a transceiver, isolation circuitry and a field connector. A carrier board can supply those parts and route power to the module.

~~~{raw} html
<figure id="board-layout">
  <style>
    #board-layout {margin:1.4rem 0}
    #board-layout .layouts {display:grid;grid-template-columns:repeat(auto-fit,minmax(min(100%,16rem),1fr));gap:1rem;text-align:center}
    #board-layout .stack {display:grid;grid-template-rows:1fr auto 1fr}
    #board-layout .pcb {border:2px solid #30978e;border-radius:10px;background:#29998f0c;padding:.85rem;display:grid;align-content:center;gap:.45rem}
    #board-layout .module {border-color:#d68230;background:#dc84320d}
    #board-layout .single {grid-row:1/4;align-content:stretch;grid-template-rows:auto 1fr auto 1fr;align-items:center}
    #board-layout .block {padding:.6rem;border:1px solid #8296a980;border-radius:5px;font-size:.92rem}
    #board-layout .link {font-size:.84rem;padding:.4rem 0}
  </style>
  <div class="layouts">
    <div class="stack">
      <div class="pcb single">
        <strong>SBC</strong>
        <div class="block">Processor (SoC) + memory</div>
        <div class="link">↕ &nbsp; On-board traces</div>
        <div class="block">Interface circuits + ports</div>
      </div>
    </div>
    <div class="stack">
      <div class="pcb module">
        <strong>SoM</strong>
        <div class="block">Processor (SoC) + memory</div>
      </div>
      <div class="link">↕ &nbsp; Module interface</div>
      <div class="pcb">
        <strong>Carrier board</strong>
        <div class="block">Interface circuits + ports</div>
      </div>
    </div>
  </div>
  <figcaption>Each outline represents a board. In this example, the SBC integrates the ports and the SoM relies on a separate carrier for them.</figcaption>
</figure>
~~~

A carrier can be a standard board, a development board or the application's own PCB. Some modules can run independently. Check the power input, boot storage and accessible I/O before deciding whether a separate board is necessary. The [PICMG modular architecture overview](https://www.picmg.org/openstandards/com-express/) describes one family that supports both standalone and carrier-based use.

## Which design fits the enclosure?

| Decision | SBC | SoM |
| --- | --- | --- |
| Connector position | Model plug depth, cable bends and access to service ports on the existing board. | Check whether a standard carrier fits or a custom layout is needed. |
| Electrical interface | Verify the level and function at the connector. A logic-level serial header may still need a transceiver. | Check pin voltage, reset state and mux options before specifying the transceiver. |
| Linux image | Run the application on the intended board revision with every peripheral active. | Identify who maintains carrier-specific device tree, firmware configuration and recovery images. |
| Replacement | Compare mounting holes, connector positions and software behavior after a board revision. | Compare the module pinout, power sequence, cooling and boot configuration before fitting a substitute. |

~~~{figure} https://cdn.embedsbc.com/docs/knowledge/guides/linux/embedded-soc-io-planning/gateway-io-budget.webp
:alt: Gateway port traced from controller through lane assignment and carrier wiring to a Linux test.
:class: engineering-diagram

For an SBC, trace the route to the fitted port. For a SoM, check the module connector between the processor and carrier as well.
~~~

### Example decision for a two-port gateway

Suppose a gateway needs two Ethernet ports, local storage and an isolated serial connection. An SBC meets the network and storage requirements. A separate serial adapter works electrically, but its plug blocks the enclosure lid. Include a right-angle cable, bracket and assembly time in the SBC estimate if that arrangement passes a mechanical fit check.

A custom carrier can place the transceiver beside the field connector. Check whether the module exposes the serial controller and its direction-control signal while storage is active. If both require the same pins, resolve the conflict before comparing costs. Use the {doc}`gateway I/O worksheet </guides/linux/embedded-soc-io-planning>` to map each route.

## At what volume does a custom carrier pay for itself?

Compare **complete, tested assemblies** over the same support period. Use supplier quotes for the same order quantity and currency. Add engineering estimates separately so that you can distinguish labor changes from hardware price changes.

| Cost bucket | What to include | Where to get the input |
| --- | --- | --- |
| Fixed engineering | Schematic and PCB layout, prototype spins, BSP work and integration | Estimated hours by discipline multiplied by internal rates, plus prototype invoices |
| Fixed qualification and support | Fixtures, certification, retests and planned software maintenance | Lab quotes and a support plan for the same number of years |
| Hardware per shipped unit | SBC or module, carrier PCB, bill of materials, adapters and cables | Quantity-specific quotes with a revision and expiry date |
| Production per shipped unit | Assembly, programming, test, rework and scrap | Manufacturing quote and pilot yield records |

For the gateway above, count the SBC adapter and bracket on one side and the carrier transceiver on the other. If a carrier quote includes assembly and test, count those charges once. Only exclude an item when it costs the same on both sides.

### SoM vs. SBC cost calculator

Compare the cost of delivering the same working system with each architecture.

- **SBC-based System** includes the SBC, required adapters, cabling, mounting hardware and integration work.
- **SoM-based System** includes the module, any required carrier, its interface components and the engineering work to bring up the assembly.

Include production testing, qualification and support for both systems. Enter the expected number of shipped units and the two cost totals for each design. Use one currency and up to two decimal places. Enter zero only for a confirmed zero cost. All calculations run in this browser.

~~~{raw} html
<div id="som-cost"></div>
<script defer src="../_static/som-cost.js"></script>
~~~

Download the {download}`cost worksheet (CSV) <templates/som-vs-sbc-cost.csv>` to itemize both designs. Record the quote reference or estimate behind each line. Transfer the fixed and per-unit subtotals to the calculator.

### How to interpret the crossover

**Total cost = fixed cost + shipped units × cost per shipped unit.**

When the SoM-based system costs more to develop but less per unit, use the complete system totals from the worksheet. The crossover volume is **(SoM system fixed cost − SBC system fixed cost) ÷ (SBC system unit cost − SoM system unit cost)**. If the result falls between two whole units, the next whole unit is the first at which the SoM-based system costs less. At an exact whole-unit tie, savings start one unit later.

If both unit costs are equal, the fixed-cost difference stays constant. When one design has both lower fixed and lower unit costs, there is no positive crossover.

Treat the intersection as a planning estimate within a single price tier. If it falls outside the quoted quantity range, request another quote. Repeat the comparison with a carrier revision added to fixed costs and a longer production test added to unit costs. Check whether the decision still holds at the lowest credible shipment volume.

## What should pass before ordering?

If a second module is part of the sourcing plan, use the {doc}`carrier compatibility checklist </guides/linux/som-carrier-board-compatibility>` to compare strap states, interface assignments and recovery access on the same board revision.

1. Fit production cables and cooling hardware in the enclosure. Confirm access to recovery and service connections.
2. Run network traffic, serial transfers and storage writes together. Record errors, throughput and thermal behavior against the same limits on both candidates.
3. Boot a replacement assembly from the release image and repeat the test. Record any changed firmware, connector or pin assignment in the {doc}`peripheral support matrix </guides/linux/build-embedded-linux-peripheral-support-matrix>`.

If a module needs a custom image, assign responsibility for each {doc}`BSP component </guides/linux/what-is-a-board-support-package>` before including software support in the estimate.
