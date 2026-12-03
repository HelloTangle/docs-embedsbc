# Engineering Guides

```{eval-rst}
.. meta::
   :description: Find practical guides to embedded Linux bring-up, camera pipelines, edge AI, networking, updates, and storage.
```

Learn the engineering concepts that affect embedded platform selection and deployment.

```{toctree}
:caption: Linux & Board Bring-up
:maxdepth: 1

linux/what-is-a-board-support-package
linux/device-tree-basics
linux/rk3588-mainline-linux-support
```

```{toctree}
:caption: Camera & Video
:maxdepth: 1

linux/mipi-csi-2-basics
linux/v4l2-media-graph
linux/csi2-virtual-channels
linux/v4l2-dmabuf-zero-copy
linux/camera-timestamp-skew
```

```{toctree}
:caption: Edge AI
:maxdepth: 1

edge-ai/what-is-an-npu
edge-ai/understanding-tops
edge-ai/benchmark-an-npu
edge-ai/int8-quantization-for-npus
```

```{toctree}
:caption: System Integration
:maxdepth: 1

linux/tsn-embedded-linux
linux/linux-ptp-hardware-timestamping
linux/ab-ota-updates
linux/sbc-thermal-throttling
storage/rock-5b-nvme-boot
storage/emmc-health-on-linux
storage/emmc-power-loss-recovery
```
