---
content_updated: "2026-12-13"
---

# LPDDR4X vs. LPDDR5 vs. LPDDR5X for Embedded Systems

~~~{eval-rst}
.. meta::
   :description: Compare LPDDR4X, LPDDR5 and LPDDR5X bandwidth at 16-, 32- and 64-bit widths. Size a vision workload and measure latency and energy per frame.
~~~

Compare the **trained transfer rate and active bus width** first. A 16-bit LPDDR5X interface running at 8533 MT/s and a 32-bit LPDDR4X interface running at 4266 MT/s both peak near 17.1 GB/s. The faster data pins in the first design move half as many bits per transfer.

~~~{figure} https://cdn.embedsbc.com/docs/knowledge/compare/lpddr4x-vs-lpddr5-vs-lpddr5x/memory-width.webp
:alt: A 32-bit LPDDR4X interface and a 16-bit LPDDR5X interface have similar peak rates in these examples. The 32-bit LPDDR5 example reaches 25.6 GB/s.
:class: engineering-diagram
:target: https://cdn.embedsbc.com/docs/knowledge/compare/lpddr4x-vs-lpddr5-vs-lpddr5x/memory-width.webp

Illustrative controller configurations. The actual operating point depends on the processor, fitted memory, routing and firmware.
~~~

## How much bandwidth does each provide?

Calculate decimal GB/s as `MT/s × aggregate data width in bits ÷ 8000`. The transfer rate already includes both clock edges. Count each active channel once. Two independent 16-bit channels provide 32 data bits in aggregate.

| Example operating point | 16-bit | 32-bit | 64-bit |
| --- | ---: | ---: | ---: |
| LPDDR4X at 4266 MT/s | 8.53 GB/s | 17.06 GB/s | 34.13 GB/s |
| LPDDR5 at 6400 MT/s | 12.80 GB/s | 25.60 GB/s | 51.20 GB/s |
| LPDDR5X at 6400 MT/s | 12.80 GB/s | 25.60 GB/s | 51.20 GB/s |
| LPDDR5X at 8533 MT/s | 17.07 GB/s | 34.13 GB/s | 68.26 GB/s |

The two 6400 rows show why a memory substitution can leave peak bandwidth unchanged. Check the controller's supported speed table and boot logs before budgeting a higher rate. These examples cover selected operating points. Faster bins exist. [LPDDR clocking and speed tables](https://sipi.work/topics/interfaces/lpddr5x.html)

## What changes at the board level?

LPDDR4X uses a bidirectional data strobe. LPDDR5 introduces a separate data clock, WCK, alongside the command clock. LPDDR5X extends the LPDDR5 family to higher operating rates with additional timing and training considerations. A platform that supports several memory types may require different power rails, routing rules and initialization settings for each assembly.

| Decision | Evidence to request |
| --- | --- |
| Keep LPDDR4X | The existing image meets capacity, burst latency and power targets under the final concurrent workload. |
| Move to LPDDR5 | A supported wider or faster configuration removes a measured bandwidth bottleneck. Verify the trained rate after cold boot and resume. |
| Move to LPDDR5X | The controller and layout support the required operating point, or the available memory density solves a capacity constraint. Test temperature corners and low-power transitions. |

## Worked example with four 4K cameras

Assume four 3840 × 2160 streams at 60 fps, tightly packed 8-bit NV12. One full pass over all four streams moves **2.986 GB/s**. The following is an illustrative traffic model with no compression, padding or cache reuse.

| Operation | Full passes | Cumulative traffic |
| --- | ---: | ---: |
| Write captured images | 1 | 2.99 GB/s |
| Read every image for encoding | 1 | 5.97 GB/s |
| Read every image for scaling | 1 | 8.96 GB/s |
| Copy every image once, read plus write | 2 | 14.93 GB/s |

The five passes would consume about **87.5%** of a 32-bit 4266 MT/s interface's theoretical peak. This leaves little room for refresh, contention, CPU work or the scaler's output writes. Removing the copy saves 5.97 GB/s. Verify that the encoder and scaler can import the original surface and agree on layout and buffer lifetime.

If the system runs out of RAM during model loading, use the {doc}`peak allocation worksheet </guides/edge-ai/estimate-ram-edge-ai>`. If frame queues grow only while several engines run, compare the {doc}`memory traffic calculation </guides/linux/ddr-bandwidth-embedded-vision>` with measured controller counters.

## Which option uses less power?

Measure the same job at matched image quality, output cadence and thermal conditions. Record idle power, average active power, accepted frame count and p95 frame age. Report the measurement boundary, such as the DRAM rails or the entire board.

For example, a board drawing 6 W while delivering 120 accepted frames/s uses **50 mJ per accepted frame**. A second board drawing 7 W at 160 accepted frames/s uses **43.75 mJ per frame**. The second design consumes more power while running. If the application only needs 120 frames/s, cap both at that rate and measure again before choosing. Whole-board measurements include processor and regulator differences.

Repeat after thermal stabilization and check for missed deadlines during memory frequency transitions. See {doc}`device power measurement </guides/linux/measure-embedded-device-power>` and {doc}`sustained vision testing </guides/linux/validate-sustained-embedded-vision-performance>`.
