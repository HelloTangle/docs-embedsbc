---
content_updated: "2026-12-15"
---

# How to Build a Peripheral Support Matrix for an Embedded Linux Release

~~~{eval-rst}
.. meta::
   :description: Create a board and image-specific Linux peripheral support matrix with reproducible checks and a downloadable CSV.
~~~

A useful peripheral support matrix identifies a physical path, the software image tested and the highest gate demonstrated. For a board with two apparently identical connectors, create separate rows if they reach different controllers or share different resources. Keep unsupported and untested states explicit.

~~~{figure} https://cdn.embedsbc.com/docs/knowledge/guides/linux/build-embedded-linux-peripheral-support-matrix/peripheral-support-evidence.webp
:alt: Four stages show device detection, function validation, concurrent use and retesting after an upgrade.
:class: engineering-diagram
~~~

## Define the gates

| Gate | What it establishes | Example evidence |
| --- | --- | --- |
| Detected | The expected device appears and binds to the intended driver. | Connector or bus address, resolved driver, and enumeration log. |
| Function passed | The required mode works end to end. | Negotiated format or link, successful transfer and stated pass limits. |
| Concurrent passed | The mode remains usable with shared resources under production load. | Simultaneous capture, recording and network results with a stated duration. |
| Upgrade retested | The required gates pass on a named candidate image. | New version set, comparison results, and rollback evidence if required. |

## Build one row you can reproduce

Record board revision, connector or endpoint, controller, feature and required mode. Pin image ID, kernel, device-tree artifact, relevant firmware and userspace. If the driver loads external firmware, record the version or hash used in the test. Save the command or test procedure and the resulting artifact. [Linux and the device tree](https://docs.kernel.org/devicetree/usage-model.html) · [Linux firmware-loading API](https://docs.kernel.org/driver-api/firmware/request_firmware.html)

For a generic PCIe storage path, enumeration is the detection gate, writing and reading under the required negotiated link is the function gate, and sustained writes during camera capture form the concurrent gate. The evidence might show full writes at idle and a queue that grows during capture. Record the function gate as passed and the concurrent gate as failed. Retest both on the next image.

Download the {download}`peripheral support matrix CSV <templates/peripheral-support-matrix.csv>`. Add a separate row for each gate, exact mode and image. If an upgrade changes a shared dependency, repeat the affected concurrent tests even when all devices still enumerate. Use the {doc}`mainline and vendor BSP comparison </compare/mainline-linux-vs-vendor-bsp>` for stack selection and the {doc}`BSP upgrade regression guide <validate-embedded-linux-kernel-bsp-upgrade>` for rollout and rollback evidence.

## Split cold boot and resume into separate rows

For an illustrative serial port, record the same peer, message and line settings in both rows. A cold-boot pass can conceal a resume failure if both tests share one status.

| Test condition | Example observation | Matrix decision |
| --- | --- | --- |
| Cold boot, first transfer | All 64 bytes arrive in order. | Pass for this condition only. |
| Resume, first transfer | Device still enumerates but the peer receives zero bytes. | Detection passes. Function fails. Attach the {doc}`pin ownership comparison <debug-linux-pinmux-pinctrl>`. |
| Revised image | Cold boot passes again. Resume has yet to run. | Keep resume pending and leave upgrade acceptance open. |
