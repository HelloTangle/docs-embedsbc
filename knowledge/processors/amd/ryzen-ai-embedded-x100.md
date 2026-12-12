---
content_updated: "2026-12-12"
soc_updated: "2026-12-12"
soc_summary: "Embedded x86 APUs with Zen 5 cores, integrated Radeon graphics and up to 50 NPU TOPS."
---

# AMD Ryzen AI Embedded X100 Series SoCs

~~~{eval-rst}
.. meta::
   :description: AMD Ryzen AI Embedded X100 specifications, X199 and X188 distinctions, Kria AI module boundaries, and Linux inference deployment checks.
~~~

AMD Ryzen AI Embedded X100 is an x86 SoC family for industrial and edge AI workloads. It combines Zen 5 CPU cores, integrated Radeon graphics and an NPU. AMD introduced the portfolio in January 2026 and launched X100 products in July 2026. Use the exact processor model and thermal grade when choosing a soldered design or a module. [AMD portfolio announcement](https://newsroom.amd.com/news/amd-introduces-ryzen-ai-embedded-processor-portfol/) · [AMD July launch](https://newsroom.amd.com/news/aai-2026-full-stack-compute-agentic-ai/)

~~~{figure} https://cdn.embedsbc.com/docs/knowledge/processors/amd/ryzen-ai-embedded-x100/x100-embedded-deployment.webp
:alt: Conceptual deployment flow for selecting an X100 SKU, confirming module and carrier I/O, pinning software, and measuring the complete workload.
:class: engineering-diagram

EmbedSBC selection diagram. Check device-specific routing and software on the intended board.
~~~

## Compare representative processor SKUs

| Processor | Cores and threads | Maximum CPU clock | Graphics compute units | Junction temperature |
| --- | --- | --- | --- | --- |
| X199 | 16 / 32 | 5.1 GHz | 40 | 0°C to 105°C |
| X199i | 16 / 32 | 5.1 GHz | 40 | −40°C to 105°C |
| X188 | 12 / 24 | 5.0 GHz | 32 | 0°C to 105°C |

AMD lists these parts at 55 W nominal TDP with a configurable range of 45–120 W, and up to 50 TOPS for the NPU. AMD's family page quotes a separate system figure of up to 126 TOPS. Keep the system and NPU ratings distinct. The X199 product page specifies 16 PCIe Gen 4 lanes, LPDDR5X-8533 with link ECC and hardware video encode/decode up to 4K60. Confirm codec profiles and connector routing for your workload. [AMD embedded processor specification selector](https://www.amd.com/en/products/specifications/embedded.html) · [X199 product page](https://www.amd.com/en/products/embedded/ryzen-ai/x100-series/ryzen-ai-embedded-x199.html) · [Family overview](https://www.amd.com/en/products/embedded/ryzen-ai.html)

## APU architecture

~~~{figure} https://cdn.embedsbc.com/docs/knowledge/processors/amd/ryzen-ai-embedded-x100/official-apu-architecture.webp
:alt: AMD X100 functional diagram showing CPU, GPU, NPU and multimedia blocks connected through Infinity Fabric to unified memory and a last-level cache.
:class: soc-architecture
:target: https://cdn.embedsbc.com/docs/knowledge/processors/amd/ryzen-ai-embedded-x100/official-apu-architecture.webp

AMD's functional overview shows the 16-core configuration. Use the SKU table above for model-specific CPU and graphics counts. [AMD X100 architecture infographic](https://www.amd.com/content/dam/amd/en/documents/products/embedded/ryzen/ryzen-ai-embedded-x86-physical-ai-infographic.pdf).
~~~

## Separate the processor, module and carrier

AMD lists 64 GB and 128 GB LPDDR5X options and COM-HPC Client form factors for its Kria AI SOM. These are module options. For a carrier with camera capture, accelerated inference and more than one network controller, map lanes, controllers and connector availability before budgeting throughput. Record the module's operating grade and the installed cooling conditions separately from the chip's junction limit. [AMD Kria AI SOM specifications](https://www.amd.com/en/products/system-on-modules/kria/ai/som.html)

## Interpret software and benchmark evidence

For Linux, pin BIOS, kernel, graphics stack and inference runtime. Validate the GPU and NPU paths independently with the input shapes and precision you will ship. Some AMD comparison footnotes describe measurements on a different processor configured to represent X199. Cite such test conditions if using the figures. Measure latency, accuracy, peak memory and energy on the target board. TDP is a configuration input for thermal design. Measure whole-system power separately. [AMD benchmark methodology and footnotes](https://www.amd.com/en/products/embedded/ryzen-ai/x100-advantage.html)

Use {doc}`the inference-backend comparison </compare/cpu-vs-gpu-vs-npu-embedded-inference>` and {doc}`the inference energy guide </guides/edge-ai/measure-energy-per-inference>` for repeatable results.
