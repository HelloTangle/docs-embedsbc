# Engineering Guides

```{eval-rst}
.. meta::
   :description: Find practical guides to embedded Linux bring-up, camera pipelines, edge AI, networking, updates, and storage.
```

Learn the engineering concepts that affect embedded platform selection and deployment.

## Engineering calculators

| Design question | Calculator | Check the result against |
| --- | --- | --- |
| Can the camera streams share one receiver? | {ref}`CSI-2 lane bandwidth <camera-budget>` | Sensor timing and available D-PHY lanes |
| How much RAM does the capture pool occupy? | {ref}`Frame buffer size <frame-budget>` | Negotiated stride and driver allocation |
| Can memory serve all the readers and writers? | {ref}`DDR bandwidth <ddr-budget>` | Controller counters under concurrent load |
| Can the panel finish a line on time? | {ref}`Display bandwidth <display-calculator>` | Panel timing and transmit rate |
| Can one PCIe uplink carry the traffic? | {ref}`PCIe bandwidth <pcie-budget>` | Negotiated generation, width and payload in each direction |
| Can every device be polled before the next scan? | {ref}`Modbus RTU scan time <modbus-scan>` | Serial settings, response delays and timeouts |
| Does the model fit during startup and steady run? | {ref}`Edge AI RAM budget <edge-ai-ram-budget>` | Actual `MemAvailable`, cgroup `memory.peak` and device heaps |
| Will flash storage outlast the deployment? | {ref}`Storage write endurance <storage-endurance-budget>` | Periodic `EXT_CSD` / SMART wear bands and host write volume |
| Does the power and cooling budget hold at peak load? | {ref}`Power, battery & thermal budget <power-thermal-budget>` | Measured input power, conversion efficiency and closed-box soak temps |
| Will CAN / CAN FD traffic saturate the bus? | {ref}`CAN FD bus load <can-fd-budget>` | Live `canbusload`, error counters and arbitration latency |
| Will local flash survive a cellular/WAN outage? | {ref}`Offline queue & 5G outage buffer <offline-buffer-budget>` | Partition headroom (`df -h`), sustained writes (`iostat`) and reconnect drain |

Follow the {doc}`dual 1080p60 example <linux/dual-camera-bandwidth>` to size one camera system from the sensor link to the display, or browse every tool in the {doc}`Engineering Calculators Hub <calculators>`.

```{toctree}
:hidden:
:maxdepth: 1

calculators
```

```{toctree}
:caption: Linux & Board Bring-up
:maxdepth: 1

linux/what-is-a-board-support-package
linux/som-carrier-board-compatibility
linux/device-tree-basics
linux/which-dtb-did-linux-boot
linux/debug-linux-pinmux-pinctrl
linux/troubleshoot-black-screen
linux/i2c-device-not-detected
linux/check-usb-3-speed-linux
linux/embedded-linux-boot-chain
linux/rk3588-mainline-linux-support
linux/build-embedded-linux-peripheral-support-matrix
```

```{toctree}
:caption: Camera & Video
:maxdepth: 1

linux/mipi-csi-2-basics
linux/dual-camera-bandwidth
linux/v4l2-media-graph
linux/csi2-virtual-channels
linux/calculate-multi-camera-isp-throughput
linux/v4l2-dmabuf-zero-copy
linux/camera-timestamp-skew
linux/hardware-trigger-vs-timestamp-matching
linux/validate-concurrent-camera-capture-encoding-inference
linux/verify-multi-camera-recording-after-reconnect
linux/validate-recording-integrity-after-power-loss
linux/validate-sustained-embedded-vision-performance
linux/verify-hardware-video-decoding
linux/diagnose-camera-dropped-frames
linux/size-embedded-vision-buffers
linux/ddr-bandwidth-embedded-vision
linux/embedded-vision-acceptance-checklist
```

```{toctree}
:caption: Edge AI
:maxdepth: 1

edge-ai/what-is-an-npu
edge-ai/understanding-tops
edge-ai/estimate-ram-edge-ai
edge-ai/benchmark-an-npu
edge-ai/measure-energy-per-inference
edge-ai/diagnose-cpu-fallback-edge-inference
edge-ai/int8-quantization-for-npus
```

```{toctree}
:caption: System Integration
:maxdepth: 1

linux/secure-boot-vs-verified-boot
linux/ab-ota-updates
linux/embedded-linux-read-only-root-filesystem
linux/validate-embedded-linux-kernel-bsp-upgrade
linux/staged-ota-rollouts-embedded-linux
linux/linux-hardware-watchdog
linux/sbc-thermal-throttling
linux/embedded-soc-io-planning
linux/calculate-display-bandwidth
linux/measure-touch-to-display-latency
linux/check-pcie-link-speed-width-linux
linux/pcie-bandwidth-embedded-ai
storage/nvme-not-detected-linux
storage/rock-5b-nvme-boot
storage/emmc-health-on-linux
storage/ufs-health-on-linux
storage/emmc-power-loss-recovery
```

```{toctree}
:caption: Networking & Fieldbuses
:maxdepth: 1

linux/tsn-embedded-linux
linux/linux-ptp-hardware-timestamping
linux/test-ptp-clock-loss-and-recovery
linux/validate-vlan-segmentation-embedded-linux-gateway
linux/troubleshoot-ethernet-link-flaps
linux/measure-packet-loss-and-latency
linux/network-outage-recovery-test
linux/can-fd-socketcan
linux/troubleshoot-rs485
```

```{toctree}
:caption: Production & Field Diagnostics
:maxdepth: 1

linux/measure-embedded-linux-boot-time
linux/persistent-logs-embedded-linux
linux/diagnose-embedded-linux-oom
linux/measure-embedded-device-power
linux/embedded-linux-production-acceptance
linux/embedded-linux-offline-telemetry-queue
linux/embedded-linux-offline-timekeeping
linux/measure-embedded-linux-scheduling-latency
```
