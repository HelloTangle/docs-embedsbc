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
         <input id="docs-home-query" type="search" name="q" placeholder="Search the docs" required>
         <button type="submit">Search</button>
       </form>
       <a class="docs-home-link" href="#explore-the-knowledge-base">Explore the knowledge base <span aria-hidden="true">↓</span></a>
     </div>
   </section>

Explore the knowledge base
--------------------------

.. raw:: html

   <div class="docs-home-categories">
     <a class="docs-home-category" href="processors/index.html">
       <span class="fa-solid fa-microchip" aria-hidden="true"></span>
       <h3>Processors</h3>
       <p>Find SoC specifications, software support, and board-level constraints.</p>
       <span class="docs-home-link">Browse processors <span aria-hidden="true">→</span></span>
     </a>
     <a class="docs-home-category" href="guides/index.html">
       <span class="fa-solid fa-book-open" aria-hidden="true"></span>
       <h3>Engineering Guides</h3>
       <p>Understand the concepts behind embedded hardware and edge AI.</p>
       <span class="docs-home-link">Read guides <span aria-hidden="true">→</span></span>
     </a>
     <a class="docs-home-category" href="compare/index.html">
       <span class="fa-solid fa-code-compare" aria-hidden="true"></span>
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
     <a href="guides/linux/mipi-csi-2-basics.html#camera-budget">CSI-2 lane rate</a>
     <a href="guides/linux/size-embedded-vision-buffers.html#frame-budget">Frame buffer size</a>
     <a href="guides/linux/ddr-bandwidth-embedded-vision.html#ddr-budget">DDR bandwidth</a>
     <a href="guides/linux/calculate-display-bandwidth.html#display-calculator">Display bandwidth</a>
     <a href="guides/linux/pcie-bandwidth-embedded-ai.html#pcie-budget">PCIe bandwidth</a>
     <a href="compare/modbus-rtu-vs-tcp.html#modbus-scan">Modbus scan time</a>
     <a href="guides/edge-ai/estimate-ram-edge-ai.html#edge-ai-ram-budget">Edge AI RAM budget</a>
     <a href="guides/storage/emmc-health-on-linux.html#storage-endurance-budget">Storage endurance</a>
     <a href="guides/linux/measure-embedded-device-power.html#power-thermal-budget">Power &amp; thermal</a>
     <a href="guides/linux/can-fd-socketcan.html#can-fd-budget">CAN FD bus load</a>
     <a href="guides/linux/embedded-linux-offline-telemetry-queue.html#offline-buffer-budget">5G outage buffer</a>
   </nav>
   <p class="docs-home-compare-link"><a href="guides/calculators.html">Open all 11 engineering calculators <span aria-hidden="true">→</span></a></p>

Latest Tech Insights
--------------------

.. raw:: html

   <p class="docs-home-section-intro">Hardware launches, platform updates, and engineering coverage from <a href="https://www.embedsbc.com/">EmbedSBC</a>.</p>
   <p id="home-news-status" role="status">Loading the latest articles…</p>
   <div class="news-grid-container" id="dynamic-news-container"></div>

   <template id="home-news-card">
     <article class="news-card">
       <img class="news-thumbnail" width="640" height="360" alt="" loading="lazy" decoding="async">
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

Delivering engineering insights, cross-platform migration strategies, and technical documentation for the global embedded community.

.. raw:: html

   <p class="docs-home-about-links">
     <a href="https://www.embedsbc.com/">Visit EmbedSBC</a>
     <a href="mailto:jason@embedsbc.com">Contact us</a>
   </p>
