# NXP i.MX 94 vs. i.MX 95 for Industrial Gateways

~~~{eval-rst}
.. meta::
   :description: Compare the i.MX 94 integrated TSN switch and EtherCAT routing with i.MX 95 host interfaces for industrial gateways.
~~~

Start with what the gateway must do to each frame. A line or ring topology may require forwarding through an integrated switch. An edge computer may need a high-speed host uplink plus separate switching. The i.MX 94 has an integrated three-port TSN switch. The i.MX 95 family offers up to 10 GbE on an enabled 19 × 19 mm derivative. NXP lists the i.MX 94 family as preproduction and i.MX 95 as active. Verify the exact parts and supporting software. [NXP i.MX 94](https://www.nxp.com/products/i.MX94) · [NXP i.MX 95](https://www.nxp.com/products/i.MX95)

~~~{figure} https://cdn.embedsbc.com/docs/knowledge/compare/imx94-vs-imx95/gateway-port-topologies.webp
:alt: Two simplified gateway topologies, one forwarding through the i.MX 94 integrated switch and the other using an i.MX 95 high-speed host uplink with a separate switch where required.
:class: engineering-diagram
:target: https://cdn.embedsbc.com/docs/knowledge/compare/imx94-vs-imx95/gateway-port-topologies.webp

Illustrative system topologies. Package options, PHYs, external switching and software determine what a specific board can expose.
~~~

## Compare the functions behind the connector

| Decision | i.MX 94 | i.MX 95 |
| --- | --- | --- |
| Switched Ethernet path | Integrated three-port TSN switch, with up to 2.5 GbE on two ports | Size switching separately when the design requires a forwarding fabric |
| Host Ethernet | Family page lists 1 GbE endpoint MACs. Confirm simultaneous external options | Two Gigabit Ethernet interfaces, plus 10 GbE on applicable 19 × 19 mm configurations |
| EtherCAT | Two-port subdevice controller multiplexed with the switch | Evaluate the device role, implementation and any additional hardware separately |
| Application and real-time compute | Up to four Cortex-A55 cores, plus Cortex-M7 and Cortex-M33 domains | Up to six Cortex-A55 cores, plus Cortex-M7 and Cortex-M33 domains |
| Software decision | Verify the switch and fieldbus feature set for the selected preproduction release | Verify the exact BSP, silicon revision, endpoint settings and any external switch driver |

Use the ordering and package tables for specific pin assignments. [NXP i.MX 95 industrial connectivity summary](https://docs.nxp.com/bundle/IMX95IEC/page/topics/introduction.html)

## Work through a gateway port budget

For two switched uplinks, a management port and a two-port EtherCAT subdevice, label each connector by role. Map it to the controller, PHY, pin group and software feature. On i.MX 94, review the shared switch and EtherCAT resources before counting them as concurrently usable. On i.MX 95, an external switch may satisfy the two switched links. Qualify how its host link is wired and how management traffic and scheduled traffic are handled.

During validation, record forwarding latency with background traffic, clock synchronization error where relevant, and link recovery. If fieldbus and host traffic must operate together, run both concurrently and check that management remains reachable. These are engineering checks for the target system. See {doc}`/guides/linux/tsn-embedded-linux` for the measurement approach, and the {doc}`/processors/nxp/imx94` and {doc}`/processors/nxp/imx95` profiles for device-specific details.
