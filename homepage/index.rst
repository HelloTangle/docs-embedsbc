:html_theme.sidebar_secondary.remove:

EmbedSBC Docs
=============

.. meta::
   :description: Explore embedded processor specifications, Linux and edge AI engineering guides, and platform comparisons for your next design.

.. raw:: html

   <section class="docs-home-hero" aria-labelledby="home-intro">
     <div class="docs-home-hero-copy">
       <h2 id="home-intro">Embedded systems engineering.</h2>
       <p>Explore processor specifications, understand edge AI, and compare platforms for your next design.</p>
       <form class="docs-home-search" action="search.html" method="get" role="search" aria-label="Search the knowledge base">
         <label class="visually-hidden" for="docs-home-query">Search the knowledge base</label>
         <input id="docs-home-query" type="search" name="q" placeholder="Search RK3588, i.MX 95, CAN FD, CSI-2…" required>
         <button type="submit">Search</button>
       </form>
       <a class="docs-home-link" href="#explore-the-knowledge-base">Explore the knowledge base <span aria-hidden="true">↓</span></a>
       <ul class="docs-home-metrics" aria-label="Knowledge base coverage">
         <li><strong>57</strong><span>SoC Profiles</span></li>
         <li><strong>65</strong><span>Comparisons</span></li>
         <li><strong>69</strong><span>Linux Guides</span></li>
         <li><strong>11</strong><span>Calculators</span></li>
       </ul>
     </div>
   </section>

Explore the knowledge base
--------------------------

.. raw:: html

   <div class="docs-home-categories">
     <a class="docs-home-category" href="processors/index.html">
       <span class="docs-home-cat-icon" aria-hidden="true"><span class="fa-solid fa-microchip"></span></span>
       <h3>Processors</h3>
       <p>Find SoC specifications, software support, and board-level constraints.</p>
       <span class="docs-home-link">Browse processors <span aria-hidden="true">→</span></span>
     </a>
     <a class="docs-home-category" href="guides/index.html">
       <span class="docs-home-cat-icon" aria-hidden="true"><span class="fa-solid fa-book-open"></span></span>
       <h3>Engineering Guides</h3>
       <p>Understand the concepts behind embedded hardware and edge AI.</p>
       <span class="docs-home-link">Read guides <span aria-hidden="true">→</span></span>
     </a>
     <a class="docs-home-category" href="compare/index.html">
       <span class="docs-home-cat-icon" aria-hidden="true"><span class="fa-solid fa-code-compare"></span></span>
       <h3>Platform Comparisons</h3>
       <p>Compare silicon capabilities, connectivity, and software trade-offs.</p>
       <span class="docs-home-link">Compare platforms <span aria-hidden="true">→</span></span>
     </a>
   </div>

Featured SoCs
-------------

.. recent-socs::

.. raw:: html

   <p class="docs-home-compare-link"><a href="compare/index.html">View platform comparisons <span aria-hidden="true">→</span></a></p>

Engineering calculators
-----------------------

.. raw:: html

   <nav class="docs-home-tools" aria-label="Engineering calculators">
     <a class="docs-home-tool" href="guides/linux/mipi-csi-2-basics.html#camera-budget">
       <span class="docs-home-tool-icon" aria-hidden="true"><span class="fa-solid fa-camera"></span></span>
       <span class="docs-home-tool-text"><strong>CSI-2 lane rate</strong><span>D-PHY RAW bandwidth</span></span>
     </a>
     <a class="docs-home-tool" href="guides/linux/size-embedded-vision-buffers.html#frame-budget">
       <span class="docs-home-tool-icon" aria-hidden="true"><span class="fa-solid fa-layer-group"></span></span>
       <span class="docs-home-tool-text"><strong>Frame buffer size</strong><span>Capture &amp; ISP pool MiB</span></span>
     </a>
     <a class="docs-home-tool" href="guides/linux/ddr-bandwidth-embedded-vision.html#ddr-budget">
       <span class="docs-home-tool-icon" aria-hidden="true"><span class="fa-solid fa-memory"></span></span>
       <span class="docs-home-tool-text"><strong>DDR bandwidth</strong><span>Concurrent vision passes</span></span>
     </a>
     <a class="docs-home-tool" href="guides/linux/calculate-display-bandwidth.html#display-calculator">
       <span class="docs-home-tool-icon" aria-hidden="true"><span class="fa-solid fa-display"></span></span>
       <span class="docs-home-tool-text"><strong>Display bandwidth</strong><span>Pixel clock &amp; DSI line time</span></span>
     </a>
     <a class="docs-home-tool" href="guides/linux/pcie-bandwidth-embedded-ai.html#pcie-budget">
       <span class="docs-home-tool-icon" aria-hidden="true"><span class="fa-solid fa-plug"></span></span>
       <span class="docs-home-tool-text"><strong>PCIe bandwidth</strong><span>Gen1–Gen5 uplink ceiling</span></span>
     </a>
     <a class="docs-home-tool" href="compare/modbus-rtu-vs-tcp.html#modbus-scan">
       <span class="docs-home-tool-icon" aria-hidden="true"><span class="fa-solid fa-clock"></span></span>
       <span class="docs-home-tool-text"><strong>Modbus scan time</strong><span>RS-485 polling cycle</span></span>
     </a>
     <a class="docs-home-tool" href="guides/edge-ai/estimate-ram-edge-ai.html#edge-ai-ram-budget">
       <span class="docs-home-tool-icon" aria-hidden="true"><span class="fa-solid fa-brain"></span></span>
       <span class="docs-home-tool-text"><strong>Edge AI RAM budget</strong><span>Peak load &amp; OOM margin</span></span>
     </a>
     <a class="docs-home-tool" href="guides/storage/emmc-health-on-linux.html#storage-endurance-budget">
       <span class="docs-home-tool-icon" aria-hidden="true"><span class="fa-solid fa-hard-drive"></span></span>
       <span class="docs-home-tool-text"><strong>Storage endurance</strong><span>eMMC/NVMe WAF &amp; P/E life</span></span>
     </a>
     <a class="docs-home-tool" href="guides/linux/measure-embedded-device-power.html#power-thermal-budget">
       <span class="docs-home-tool-icon" aria-hidden="true"><span class="fa-solid fa-bolt"></span></span>
       <span class="docs-home-tool-text"><strong>Power &amp; thermal</strong><span>Battery hours &amp; enclosure °C</span></span>
     </a>
     <a class="docs-home-tool" href="guides/linux/can-fd-socketcan.html#can-fd-budget">
       <span class="docs-home-tool-icon" aria-hidden="true"><span class="fa-solid fa-network-wired"></span></span>
       <span class="docs-home-tool-text"><strong>CAN FD bus load</strong><span>ISO 11898-1 wire timing</span></span>
     </a>
     <a class="docs-home-tool" href="guides/linux/embedded-linux-offline-telemetry-queue.html#offline-buffer-budget">
       <span class="docs-home-tool-icon" aria-hidden="true"><span class="fa-solid fa-tower-broadcast"></span></span>
       <span class="docs-home-tool-text"><strong>5G outage buffer</strong><span>Local flash &amp; uplink drain</span></span>
     </a>
     <a class="docs-home-tool docs-home-tool--all" href="guides/calculators.html">
       <span class="docs-home-tool-icon" aria-hidden="true"><span class="fa-solid fa-sliders"></span></span>
       <span class="docs-home-tool-text"><strong>All 11 calculators →</strong><span>Browse the full hub</span></span>
     </a>
   </nav>

Latest Tech Insights
--------------------

.. raw:: html

   <p class="docs-home-section-intro">Hardware launches, platform updates, and engineering coverage from <a href="https://www.embedsbc.com/">EmbedSBC</a>.</p>
   <p id="home-news-status" role="status">Loading the latest articles…</p>
   <div class="news-grid-container" id="dynamic-news-container"></div>

   <template id="home-news-card">
     <article class="news-card">
       <div class="news-media">
         <img class="news-thumbnail" width="640" height="360" alt="" loading="lazy" decoding="async">
       </div>
       <div class="news-content">
         <time class="news-date"></time>
         <h3 class="news-title"><a class="news-link"></a></h3>
         <p class="news-excerpt"></p>
       </div>
     </article>
   </template>
   <script src="_static/home-news.js" defer></script>

About EmbedSBC
--------------

.. raw:: html

   <div class="docs-home-about-card">
     <p>Delivering engineering insights, cross-platform migration strategies, and technical documentation for the global embedded community.</p>
     <div class="docs-home-about-links">
       <a class="docs-home-btn-primary" href="https://www.embedsbc.com/">Visit EmbedSBC <span aria-hidden="true">→</span></a>
       <a class="docs-home-btn-secondary" href="mailto:jason@embedsbc.com">Contact us</a>
     </div>
   </div>
