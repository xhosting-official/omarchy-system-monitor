# Compatibility

[Magyar](COMPATIBILITY.hu.md) · [Documentation](README.md) · [Home](../README.md)

## Target desktop

This is a community plugin for **Omarchy Linux's Quickshell bar**. The [official Omarchy desktop](https://omarchy.org/manual/) uses **Hyprland**. The native integration was tested with **Omarchy 4.6.0-1, Hyprland 0.57.2, Quickshell 0.3.2.r7.g2b4501a-15 and Qt 6.12.1**. Other compositor environments such as Sway, Niri, KDE or GNOME do not provide this Omarchy plugin host; native compatibility with them is not claimed. The standalone metrics collector itself does not depend on a window manager.

## Hardware adapters

Additional test versions: **Linux 7.3.6-11-omarchy · Python 3.14.10 · smartmontools 7.5**. The test machine has three displays.

| Hardware | Data source | Verification |
| --- | --- | --- |
| CPU scheduling, physical cores, SMT | Linux `/proc/stat` and CPU topology | AMD Ryzen 7 7840HS, 8 cores / 16 threads; multi-package and hotplug fixtures |
| CPU clocks | cpufreq hardware bounds/current frequency; `/proc/cpuinfo` fallback | Live 419 MHz–5.14 GHz driver bounds and 8 physical-core clocks; source-priority fixtures |
| CPU temperatures | `k10temp`, `coretemp`, `zenpower` hwmon | `k10temp` on the test machine |
| CPU power | RAPL package/core energy deltas; labelled AMD APU PPT fallback | Live package and core-domain readings; wraparound fixtures |
| NVIDIA official/open kernel driver | `nvidia-smi`: load, temperature, clocks, memory, power | GeForce RTX 4060 Laptop GPU, NVIDIA userspace 620.73.04 |
| AMD Radeon | hwmon and DRM sysfs | Radeon 780M / Phoenix integrated GPU, Mesa 26.3.1 |
| Intel GPU | DRM sysfs and standardized DRM client fdinfo | Synthetic Intel sysfs and i915 fdinfo fixtures; no physical Intel GPU available for this test |
| Other DRM adapters, including nouveau | Driver-provided sysfs and standardized fdinfo | Generic/unsupported-adapter fixtures; available fields vary by driver |
| NVMe SSD | Kernel hwmon and block statistics | Samsung MZAL81T0HFLB and WD_BLACK SN850X |
| SATA/USB HDD | Block statistics; optional SMART temperature reader | WD 20 TB USB-attached HDD, SMART passthrough |
| RAM, swap, network | Standard Linux `/proc`/sysfs counters | Live local readings and offline/counter-reset fixtures |

DRM fdinfo follows the [kernel usage-statistics ABI](https://docs.kernel.org/gpu/drm-usage-stats.html), deduplicates shared clients and normalizes engine capacity. It sees accessible clients of the current user, so a `DRM clients` load is a best-effort client-engine reading, not a promise of system-wide GPU utilization. Missing data remains `—`. Device histories use stable identities and are kept separate for up to 16 GPUs.

No application can expose a temperature, clock or power reading that a device and its Linux driver do not provide. “Supported adapter” means it is handled without inventing readings; it does not mean every CPU/GPU model has been physically tested. See [TESTING.md](TESTING.md) for what was actually run.

## Version 1.3.0 additions

Power profiles use a read-only `powerprofilesctl` request with an explicit unknown fallback. Recent CPU thermal events are available only where Linux exports `core_throttle_count`; the Ryzen test machine does not export that interface, so it displays unavailable instead of inferred throttling. Notifications and longer history are handled in the shared QML service.

The optional Ryzen controller was physically checked on the listed 7840HS with RyzenAdj 0.19.0 and `ryzen_smu-dkms-git` 191.d298366-1: the target changed 100 → 95 → 100 °C with readback. The matching Phoenix PCI module alias was verified. Intel temperature writes are limited to an exposed, recognized TCC-offset interface and readable `coretemp` critical threshold; that path has fixture coverage only. Other models without verified ceilings remain unsupported for writes while ordinary monitoring continues. See [thermal compatibility and installation](THERMAL.md).

## Version 1.4.0 verification

On the same Ryzen machine, the real startup service also applied a saved 95 °C target, after which the exercise restored the previous 100 °C target and saved-policy state. This exercise did not reboot the whole computer. Separate fixtures check a new boot identity and lower factory or firmware ceilings.

## Version 1.5.0 setup

The wizard adds missing packages for a supported Omarchy environment after approval. The RAPL extra is offered only for energy interfaces understood by its reader; the thermal extra needs a recognized AMD/Intel interface and factory ceiling. The VM temperature-write guard remains. GPU drivers and profile managers are not replaced. Component presence and actual sensor support are separate requirements; unavailable readings remain unavailable.
