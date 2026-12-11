# Omarchy System Monitor

[Magyar](README.hu.md) · [Documentation](docs/README.md)

![Omarchy System Monitor — landscape cover with the English interface](docs/promo/discord-cover-en.png)

*AI-assisted promotional cover based on the English interface. [Actual screenshots](docs/SCREENSHOTS.md).*

A compact hardware monitor in the Omarchy bar, with detailed CPU, GPU, memory, storage, sensor and network readings on click. Measurements and preferences have separate, organized views.

**Version 1.5.0 · Community plugin for Omarchy Linux · MIT licensed.**

**Created with ChatGPT and OpenAI Codex.** Contains AI-generated/AI-assisted code, translations, documentation and tests. [AI provenance](AI_DISCLOSURE.md). This is an independent community project, not an official Omarchy/OpenAI product.

Tested: **Omarchy 4.6.0 · Hyprland 0.57.2 · Quickshell 0.3.2 · Qt 6.12.1**. See [compatibility and hardware limits](docs/COMPATIBILITY.md).

## Install

Open a terminal as your normal desktop user:

```bash
git clone https://github.com/xhosting-official/omarchy-system-monitor.git
cd omarchy-system-monitor
./install.sh
```

The wizard checks requirements, offers the optional features individually, shows a plan and asks for approval before installing missing packages or configuring the widget. Only selected extras are added; existing settings are preserved. Administrator authorization is requested only for the package manager and selected system helpers. The Omarchy bar briefly restarts after the widget is installed. No GitHub account is required.

If Git is unavailable, download and extract the ZIP from [Releases](https://github.com/xhosting-official/omarchy-system-monitor/releases), open a terminal in its directory and run `bash install.sh`.

[Complete installation guide, command-line options and recovery](docs/INSTALL.md).

## Optional features — now or later

| Choice | What it adds |
| --- | --- |
| Drive temperatures and SMART | Installs smartmontools and the optional privileged drive reader |
| CPU power | Installs the read-only RAPL reader on supported hardware |
| CPU temperature target | Installs the optional controller; supported AMD systems may also need RyzenAdj and a separately approved SMU module |
| Detailed process monitor | Installs btop if missing |
| Notifications | Installs libnotify if missing and enables the monitor's notifications |

Later, open **Preferences → General → Install extras**, or run:

```bash
~/.config/omarchy/plugins/xhosting.system-monitor/install.sh --extras
```

Unavailable controls are disabled and their missing components are identified. The collector rechecks availability about every ten seconds; installing an extra later makes its controls available without changing unrelated preferences. Sensor data still depends on the hardware/driver; the installer does not install GPU drivers or fabricate unsupported readings.

## Using the monitor

- Left-click the bar widget for measurements; right-click opens btop when available.
- **Preferences → General:** language and System/Light/Dark theme, plus the extra-feature installer.
- **Bar:** visible fields and device selection. **History:** 2/15/30/60-minute graphs and btop. **Notifications:** thresholds and timing.
- **CPU °C:** save/apply, check and restore a supported CPU target. The saved target is reapplied at startup within freshly checked factory/firmware ceilings.
- **Update:** release checking, daily-check preference and the updater. Only the version number is shown in the footer.
- **Back**, or Escape in preferences, returns to measurements. Escape in the main view, the close button or an outside click closes the panel.

The interface uses **41 bundled language catalogs**. Its default follows Omarchy's language choice, then the desktop locale; unsupported languages fall back to the app's own English. Choose an explicit language under General. Translated phrases do not come from Linux/Omarchy dictionaries. Themes and language choices are saved and shared across monitors. [Languages and fallback](docs/LANGUAGES.md) · [Full controls guide](docs/FEATURES.md).

## Screenshots

Real measurements rendered from the actual application component; see [all views and capture/privacy notes](docs/SCREENSHOTS.md).

![Compact bar preview](docs/screenshots/bar-system.png)

| Measurements | Preferences |
| --- | --- |
| ![English dark measurements](docs/screenshots/en-dark.png) | ![English dark preferences](docs/screenshots/en-dark-general.png) |

## Update and remove

Use **Preferences → Update → Update**, or:

```bash
~/.config/omarchy/plugins/xhosting.system-monitor/update.sh
```

The app's own post-update hook also updates it after a user-requested `omarchy update`, from this repository only. Updates use Omarchy's Git/manifest checks and preserve conflicting local edits by refusing the update. A changed commit triggers a shell restart; an explicit `./update.sh --reload` can recover stale compiled QML. The installed widget is under `~/.config/omarchy/plugins/xhosting.system-monitor/`.

Daily release checking is enabled by default and can be disabled under Update. It uses the fixed GitHub latest-release API, with cached results and bounded manual retry intervals. Checking does not install code or upload hardware readings. A new release is indicated on the bar and in Update preferences. [Dependencies](docs/DEPENDENCIES.md) · [Security](SECURITY.md).

To add or update protected helpers, rerun the extra-feature wizard and select them. A user-level Git update does not replace root-owned copies. A helper already matching the checkout and enabled service is kept.

Run `./uninstall.sh` from the checkout to disable/archive the widget and its update hook. System helpers are removed separately with `sudo ./remove-smart.sh`, `sudo ./remove-power.sh` and `sudo ./remove-thermal.sh`. Temperature-controller removal restores its captured target and deletes the saved request before removal. Shared packages are retained. [Detailed removal and backup instructions](docs/INSTALL.md#removal).

## How the readings work

- One shared Python process collects CPU, memory, disk I/O, network and kernel temperatures every **2 seconds**, including on multi-monitor desktops.
- NVIDIA metrics refresh every **4 seconds**. A runtime-suspended NVIDIA device is left asleep and marked as sleeping.
- Drive discovery and SMART-cache reads refresh every **30 seconds**. The privileged helper refreshes its cache every **60 seconds**.
- CPU core/thread counts reflect the online Linux topology. Minimum and maximum clocks come from `cpuinfo_min_freq` / `cpuinfo_max_freq`: driver-reported hardware bounds, not the current power-policy limits or a separately verified marketing boost specification. Current clocks prefer `cpuinfo_cur_freq`, then `scaling_cur_freq`, then `/proc/cpuinfo`. Each physical core shows the highest available sibling-thread reading; the headline averages those core readings. Units switch automatically between MHz and GHz.
- Physical-core load is the average CPU-time usage of the core's logical SMT threads; the topology distinguishes cores across CPU packages. Each GPU graph is keyed by its stable PCI device identity, so reordering devices does not mix histories.
- Graphs show **60 averaged time buckets** across a selectable 2/15/30/60-minute window, backed by up to one hour of bounded readings in memory. History is cleared and the user collector stops while the session is locked. No history is saved to disk.
- Network counters use the default-route interface(s), falling back to active physical interfaces. Rates are **bytes per second**. Compact K/M/G indicators use powers of 1024.
- Physical drive capacity uses decimal GB/TB. Filesystem and memory figures use binary KiB/MiB/GiB/TiB. Available space can differ from total minus used because filesystems reserve space.
- Multiple btrfs subvolume mounts are counted once per filesystem. Unmounted drives show capacity without being mounted automatically.
- AMD APU power is identified as **PPT** because the driver can report the package's power rather than isolated GPU power.
- Additional sensors retain their kernel chip names, for example `acpitz` or `mt7921_phy0`. An ACPI thermal zone is not automatically identified as a motherboard chipset.

All collection is local. Metric collection has no network requests or external telemetry and does not retain history on disk. Hardware strings are bounded and rendered as plain text.

### CPU usage and clock speed

CPU usage measures how much of the sampling interval the logical processors spent working, using differences in Linux's `/proc/stat` counters. Idle time and I/O-wait time are excluded. For example, working for 0.4 seconds during a 2-second interval means about **20% usage**, even if the core runs at 5 GHz while active. The clock reading describes frequency when sampled; a high frequency can coexist with substantial idle time. Dividing the current clock by the maximum would measure a frequency ratio, which is not CPU usage. See the [kernel's CPU-time documentation](https://docs.kernel.org/filesystems/proc.html#miscellaneous-kernel-statistics-in-proc-stat) and [frequency-scaling documentation](https://docs.kernel.org/admin-guide/pm/cpufreq.html).

The total comes from the kernel's aggregate CPU-time counters. Each physical-core percentage averages its SMT threads. With the same number of threads per core, the displayed core average should closely match the total; short sampling intervals, counter granularity and rounding can cause small differences. With unequal SMT counts, cores must be weighted by their thread count. SMT usage percentages describe scheduled CPU time, not a proportional share of the core's maximum instruction throughput. The minimum/maximum clock range helps interpret the separate clock reading.

## Help, development and licensing

[Documentation index](docs/README.md) · [Troubleshooting](docs/TROUBLESHOOTING.md) · [Testing](docs/TESTING.md) · [Contributing](CONTRIBUTING.md) · [Changelog](CHANGELOG.md) · [Privacy](docs/PRIVACY.md).

The collector reads local data; history stays in memory and is cleared on lock. Missing values remain unavailable. Read the hardware and thermal limits before enabling privileged control. [Security and trust boundaries](SECURITY.md).

MIT. See [LICENSE](LICENSE). Created with ChatGPT and OpenAI Codex; [AI disclosure](AI_DISCLOSURE.md).
