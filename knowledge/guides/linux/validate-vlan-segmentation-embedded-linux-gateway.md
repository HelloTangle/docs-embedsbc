---
content_updated: "2026-12-09"
---

# How to Validate VLAN Segmentation on an Embedded Linux Gateway

~~~{eval-rst}
.. meta::
   :description: Verify intended VLAN membership, management reachability and persistence with a two-sided traffic matrix on an embedded Linux gateway.
~~~

Validate a gateway VLAN design with both permitted and prohibited paths on an isolated bench. A successful management connection proves reachability for that path. To prove isolation, verify that a known frame sent on one segment does not appear on an unintended destination path, and test separately for traffic that is intentionally routed between segments.

~~~{figure} https://cdn.embedsbc.com/docs/knowledge/guides/linux/validate-vlan-segmentation-embedded-linux-gateway/gateway-vlan-validation.webp
:alt: A topology shows management, control and collection segments feeding a gateway with a tagged uplink.
:class: engineering-diagram
~~~

## Draw the ports before testing traffic

For an illustrative gateway, map an untagged management port to VLAN 10, an untagged control port to VLAN 20, and an untagged collection port to VLAN 30. A tagged uplink carries the VLANs permitted by the design. Document the expected ingress classification, egress tagging, host interfaces and allowed routing between segments. Reserve a local console or separate management path during configuration checks.

| Test path | Expected result | Evidence to save |
| --- | --- | --- |
| Management station to gateway management service | Allowed on the intended management path. | Request and reply, physical port, VLAN and service binding. |
| Control input to a peer on its VLAN | Allowed across members configured for that VLAN. | Tagged or untagged output as specified, peer receipt and counters. |
| Control input to collection peer at Layer 2 | Blocked in both directions. | Confirm transmission and working peer capture using a permitted control run. |
| Tagged uplink traffic for an unlisted VLAN | Blocked according to the configured membership. | Ingress frame observed at the sender side and no egress at the monitored peer. |
| Planned routing exception | Only the permitted service is reachable. | Endpoint result and policy counters on the routed path. |

## Verify Linux state and actual forwarding

Inspect `bridge vlan show` and the port membership with `bridge link show` where Linux manages the bridge. Confirm whether each media-facing port belongs to the expected VLAN, whether the PVID classifies untagged ingress as intended, and where frames lose tags on egress. A hardware-offloaded flow may bypass capture on the host. Observe the actual peer ports or a qualified mirror rather than relying solely on a host capture. [Linux switchdev VLAN filtering](https://docs.kernel.org/networking/switchdev.html) · [Linux DSA VLAN configuration](https://docs.kernel.org/networking/dsa/configuration.html)

Repeat the matrix after an uplink reconnect and after reboot. Record the interval before the required policy is restored and check whether any blocked path becomes available during startup. Use the {doc}`gateway switch topology comparison </compare/integrated-vs-external-ethernet-switch>` to identify where forwarding occurs and the {doc}`network outage recovery test <network-outage-recovery-test>` for service recovery.
