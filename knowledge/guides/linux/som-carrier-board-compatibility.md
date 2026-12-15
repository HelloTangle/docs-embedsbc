---
content_updated: "2026-12-15"
---

# SoM Carrier Board Compatibility Checklist

~~~{eval-rst}
.. meta::
   :description: Check whether a replacement SoM can reuse a carrier board. Compare pin assignments, power sequencing, boot states and Linux support with a downloadable worksheet.
~~~

**Can two systems on module (SoMs) use the same carrier board?** Yes, if both modules satisfy the carrier's electrical, mechanical and interface requirements in every required operating state. Check software separately. A board that accepts both modules may still need a different boot image for each.

Start with the exact assembly revisions. Obtain both module pinout tables, the carrier schematic and population options, the connector drawing and the boot configuration for each module. If you are still choosing the board architecture, start with {doc}`SoM vs. SBC </compare/som-vs-sbc>`.

## What does pin-compatible actually cover?

A matching connector tells you where two contacts meet. To find out what happens when they meet, read across the same connector position in both module manuals, then follow that contact through the carrier schematic. Include pins marked reserved or unused. Their permitted connections can change between revisions.

For example, [PICMG's carrier design guidance](https://www.picmg.org/hands-on-with-com-hpc-carrier-design-guide-rev-2-3/) describes previously reserved pins acquiring functions and high-speed coupling components moving between module and carrier designs. Use the guide for the specific module standard and revision in your design.

~~~{raw} html
<figure id="route-review">
  <style>
    #route-review {margin:1.5rem 0;text-align:center}
    #route-review .routes {display:grid;grid-template-columns:repeat(2,minmax(0,1fr));gap:.6rem;font-size:.94rem}
    #route-review .routes div {padding:.8rem .35rem;border:1px solid #26988d;border-radius:8px;background:#26988d0d}
    #route-review .routes .both {grid-column:1/-1}
    #route-review .routes .hold {border-color:#d68230;background:#d6823010}
    #route-review .routes small {display:block;letter-spacing:.04em;margin-bottom:.3rem}
  </style>
  <div class="routes">
    <div><small>ORIGINAL MODULE</small><strong>Enable output</strong><br>Low at reset</div>
    <div class="hold"><small>REPLACEMENT</small><strong>Boot strap input</strong><br>High required at reset</div>
    <div class="both"><strong>Same connector contact</strong><br>Carrier pull-down holds the net low during reset</div>
    <div class="both hold"><strong>Hold the substitution</strong><br>The replacement would sample the wrong boot state.</div>
  </div>
  <figcaption>Illustrative reset conflict. The two modules are alternatives fitted one at a time.</figcaption>
</figure>
~~~

### Why a working Linux pin configuration can still fail at boot

In the example, assume the carrier pull-down keeps the signal below the replacement's low-input threshold throughout strap sampling. The replacement needs a high level to select the required boot source. Even if both modules can drive the same enable output later, the boot choice has already been made by the time Linux configures the pad.

Check the sampling window, internal pulls, external loading and the state required by the attached peripheral. Removing the pull-down might let the peripheral turn on too early with the original module. If the two requirements conflict, record a carrier change or a distinct assembly option. Test both configurations from power-off, including the recovery boot path.

## Review the carrier before fitting the replacement

| Review item | Compare against the actual carrier | Hold the change when |
| --- | --- | --- |
| Mechanical fit | Connector height, keying, keep-outs, mounting holes and thermal contact | The module seats but the heat spreader misses the intended contact area. |
| Power and reset | Rail ranges, startup current, sequencing, power-good timing and reset release | A carrier output can drive an unpowered module input outside its documented limits. |
| Pin states | Direction, voltage domain, bias and alternate functions during reset, runtime and sleep | Two outputs can drive the same net or a strap can sample the wrong level. |
| High-speed paths | Lane assignment, reference clock, coupling components and any shared PHY | The selected interface requires a lane already assigned to another mandatory function. |
| Boot and recovery | Boot media, firmware, device tree and physical access to recovery controls | Recovery depends on a port the carrier does not route. |

Download the {download}`SoM carrier compatibility worksheet <templates/som-carrier-compatibility.csv>`. Use one row per contact and state. Attach a page or schematic reference for each limit. Keep missing evidence marked **Open**. A blank pin description gives no permission to connect it.

## Test the combinations you intend to ship

After the electrical and mechanical review passes, compare a known-good assembly and the candidate on the same carrier revision. Use the documented image for each. Record the module code, carrier population, image ID, connected loads and test conditions with every run.

1. **Cold start.** Compare rail and reset timing with each module's limits. Confirm the selected boot medium. A warm restart can skip the condition that exposed the strap conflict.
2. **Concurrent operation.** Exercise the required interfaces together. For a gateway, sustain storage writes while forwarding traffic and exchanging serial messages. Record link modes, loss and response time against the project's acceptance limits.
3. **Resume and recovery.** Check the first transaction after wake-up and verify the documented recovery procedure on a test assembly. For a missing signal, trace the {doc}`Linux pin owner <debug-linux-pinmux-pinctrl>`. For a missing sensor, follow the {doc}`I2C bus path <i2c-device-not-detected>`.

| Result | Release decision |
| --- | --- |
| Same assembly and image pass all required tests | Document the two approved module revisions and the tested image. |
| Same assembly passes with module-specific firmware or DTB | Reuse the carrier with separate image selection and recovery instructions. |
| A resistor option or routing change is required | Track a separate assembly revision and qualify it before substitution. |
| An electrical limit is unknown or a mandatory mode fails | Keep the substitution on hold and name the unresolved requirement. |

For a shared production image, repeat the tests using that exact image on both modules. Keep results separate in the {doc}`peripheral support matrix <build-embedded-linux-peripheral-support-matrix>` so an upgrade cannot silently drop one configuration.
