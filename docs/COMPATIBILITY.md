# Compatibility / Kompatibilitás

## Target desktop / Célkörnyezet

This is a community plugin for **Omarchy Linux's Quickshell bar**. The [official Omarchy desktop](https://omarchy.org/manual/) uses **Hyprland**. The native integration was tested with **Omarchy 4.6.0-1, Hyprland 0.57.2, Quickshell 0.3.2.r7.g2b4501a-15 and Qt 6.12.1**. Other compositor environments such as Sway, Niri, KDE or GNOME do not provide this Omarchy plugin host; native compatibility with them is not claimed. The standalone metrics collector itself does not depend on a window manager.

Közösségi bővítmény az **Omarchy Linux Quickshell-alapú sávjához**. A [hivatalos Omarchy-asztal](https://omarchy.org/manual/) **Hyprlandot** használ. A natív működést **Omarchy 4.6.0-1, Hyprland 0.57.2, Quickshell 0.3.2.r7.g2b4501a-15 és Qt 6.12.1** környezetben ellenőriztük. A Sway, Niri, KDE és GNOME önmagában nem biztosítja ezt az Omarchy-bővítménykörnyezetet; ezekre nem állítunk natív kompatibilitást. Az önálló adatgyűjtő ablakkezelőtől független.

## Hardware adapters / Hardveres adatforrások

Additional test versions / További tesztverziók: **Linux 7.3.6-11-omarchy · Python 3.14.10 · smartmontools 7.5**. The test machine has three displays / A tesztgép három kijelzőt használ.

| Hardware / Hardver | Data source / Adatforrás | Verification / Ellenőrzés |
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

A DRM-fdinfo olvasás a [kernel szabványos felületét](https://docs.kernel.org/gpu/drm-usage-stats.html) követi. Az osztott klienseket egyszer számolja, és figyelembe veszi a motorok kapacitását. Csak az aktuális felhasználó számára olvasható klienseket látja, ezért a `DRM clients` jelölés részleges motorhasználati mérés, nem feltétlenül a teljes gép GPU-terhelése. A hiányzó adat helyén `—` marad. Legfeljebb 16 GPU előzményeit kezeli, eszközönként külön azonosítóval és grafikonnal.

No application can expose a temperature, clock or power reading that a device and its Linux driver do not provide. “Supported adapter” means it is handled without inventing readings; it does not mean every CPU/GPU model has been physically tested. See [TESTING.md](TESTING.md) for what was actually run.

Ha a hardver vagy a Linux-illesztőprogram nem szolgáltat hőfokot, órajelet vagy fogyasztást, a program sem tud valós értéket megjeleníteni. A támogatott adatforrás nem jelenti minden CPU-/GPU-modell fizikai kipróbálását. A tényleges ellenőrzéseket a [TESTING.md](TESTING.md) sorolja fel.
