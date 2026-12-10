# Omarchy System Monitor

**Community plugin for Omarchy Linux. Tested: Omarchy 4.6.0 · Hyprland 0.57.2 · Quickshell 0.3.2 · Qt 6.12.1.**

**Created with ChatGPT and OpenAI Codex. Contains AI-generated/AI-assisted code, translations and documentation. MIT licensed.** [AI provenance](AI_DISCLOSURE.md) · [Compatibility](docs/COMPATIBILITY.md) · [Testing](docs/TESTING.md) · [Screenshots](docs/SCREENSHOTS.md) · [Changelog](CHANGELOG.md) · [Security](SECURITY.md)


[Magyar dokumentáció](README.hu.md)

A compact monitor in the existing Omarchy bar, with hardware details and graphs available on click. The panel closes when you click outside it, press Escape, or use its close button.

## Screenshots

Real measurements from the test machine, captured from the real QML panel component. See the [capture notes and all four language/theme views](docs/SCREENSHOTS.md).

The compact widget preview, rendered with real measurements at 2× scale:

![Compact widget preview](docs/screenshots/bar-system.png)

| English · Dark | English · Light |
| --- | --- |
| ![English dark panel](docs/screenshots/en-dark.png) | ![English light panel](docs/screenshots/en-light.png) |

## What it shows

| Location | Information |
| --- | --- |
| Bar | CPU load and temperature; primary GPU load and temperature; RAM use; download and upload rates |
| CPU | Model, physical core/thread counts, hardware clock range, current clock and load per core, total load history, temperature, measured package/core power |
| GPU | NVIDIA and AMD devices, separate load history for each device, temperature, graphics clock, memory use and reported power |
| Memory | Used, total and available RAM; swap use |
| Storage | HDD and SSD models, physical capacity, mounted filesystem usage, free space, read/write rates, available temperatures |
| System sensors | Additional kernel temperature sensors, identified by their chip and sensor labels |
| Network | Active interface names, current download/upload rates and history |

Version **1.4.1** includes explanatory tooltips, power-profile and reported thermal-limit indicators, a configurable bar, optional sustained-condition notifications, selectable 2/15/30/60-minute history, and an optional administrator-authorized CPU temperature target. See [controls and notifications](docs/FEATURES.md) and [temperature-control setup and limits](docs/THERMAL.md).

Left-click opens the panel. Right-click opens **btop**. The panel also includes a btop button. Smaller screens can scroll through the details.

### Appearance

Choose **System**, **Light**, or **Dark** at the top of the panel. The selection is saved in the widget's `themeMode` setting in Omarchy's `shell.json` and shared across monitors.

**System** is the default and follows the current Omarchy palette live. Light and Dark provide a fixed, readable panel palette. The bar label uses the bar's current colors. Fonts, spacing, borders and motion use Omarchy's style definitions.

### Language

All interface phrases come from the plugin's **41 bundled translation catalogs**. Linux and Omarchy translation catalogs are not used. The **Language** menu offers **Follow system** or an explicit language; the selection is saved and shared across monitors. New installations default to Follow system.

Automatic selection reads Omarchy's language choice when present, then the desktop locale (`LC_ALL`, `LC_MESSAGES`, `LANG`). Regional variants use an exact catalog, then their base language; unsupported languages and missing strings fall back to the plugin's own English catalog. Chinese script/region variants select Simplified or Traditional Chinese. Changes to Omarchy's language choice are followed live in automatic mode.

Number formatting and text direction follow the selected language using Qt's locale support. Arabic, Persian and Urdu mirror the panel independently of the desktop language. [Complete language list and fallback rules](docs/LANGUAGES.md).

## Requirements

The installer checks required commands and minimum versions **before changing any files**, and reports optional tools separately. Run `./check-dependencies.sh` for a read-only report (`--language en`, `--language hu`, or `--json`). No missing core packages are installed silently. See the [complete dependency table](docs/DEPENDENCIES.md).


- Omarchy with its Quickshell-based shell and plugin API. Verified on **Omarchy 4.6.0**.
- Python 3 and `lsblk`, normally included with Omarchy.
- NVIDIA metrics: a working NVIDIA driver and `nvidia-smi`.
- AMD and other temperature sensors: matching kernel drivers exposing `/sys` data.
- Optional HDD/ATA temperature support: `smartmontools` and the supplied system helper.

## Install

Install the Git-managed plugin using the provided installer:

```bash
git clone https://github.com/xhosting-official/omarchy-system-monitor.git
cd omarchy-system-monitor
./install.sh
```

This repository is public. Cloning and installing it do not require a GitHub account.

The installer validates the root manifest, backs up an existing manual installation and `shell.json`, and uses `omarchy plugin add` to install a Git checkout under `~/.config/omarchy/plugins/xhosting.system-monitor/`. Existing settings are preserved. It adds the widget at the beginning of the bar's right section, installs this app's `post-update` hook, and briefly restarts the Omarchy shell to load fresh QML components. Other widgets and repositories are unaffected.

For direct Omarchy installation:

```bash
omarchy plugin add https://github.com/xhosting-official/omarchy-system-monitor.git --enable --yes
~/.config/omarchy/plugins/xhosting.system-monitor/install-update-hook.sh
```

Backups are stored under `${XDG_STATE_HOME:-$HOME/.local/state}/omarchy-system-monitor/backups/`. The Git-managed installation uses Omarchy's standard `~/.config` plugin location. The `--local` installer option is intended for development copies before Git-managed installation.

### HDD and SATA temperatures

NVMe temperatures are read directly from kernel sensors. Supported ATA drives can also use UDisks' existing cached temperature data. USB enclosures may require direct SMART access; for these, install the optional reader:

```bash
sudo ./install-smart.sh
```

This installs `smartmontools` if needed and a root-owned reader under `/usr/local/lib/omarchy-system-monitor/`. A systemd timer reads SMART temperatures once a minute and publishes only a device-name/temperature map in `/run/omarchy-system-monitor/smart.json`.

The helper requests standby-safe reads with `smartctl -n standby,0` and uses bounded timeouts. It does not mount drives or change their SMART/power settings. Access and standby reporting depend on the enclosure and driver. Unsupported or sleeping drives can show no temperature; their capacity remains visible. Cached SMART readings expire after three minutes.

### Measured CPU power

On systems where RAPL energy counters require root access, enable the optional reader:

```bash
sudo ./install-power.sh
```

This installs a root-owned, read-only service that publishes energy-counter differences as watts every two seconds in `/run/omarchy-system-monitor/power.json`. It has no device access or additional Linux capabilities. The CPU row shows measured package watts and, where provided by the hardware, a separate CPU-core domain reading. Package power can include the integrated GPU and other on-package components.

Without a readable RAPL source, a compatible Ryzen APU can show the combined `PPT · APU` reading from the AMD driver. Unsupported readings remain unavailable. Measurement sources are identified in the panel; values are not estimated from utilization.

Open **Preferences → CPU °C** for the temperature target. Language and theme are under **Preferences → General**; update controls are under **Preferences → Update**. The main view contains measurements, with only the version number at the bottom. **Apply and save** also stores the approved value for future startups; current factory/firmware limits are revalidated on each boot. Explicitly update the old privileged controller with `sudo ./install-thermal.sh`.

## Update and remove

The **Update** button runs the supplied updater, which uses Omarchy's native plugin updater and can show changes before applying them. It then briefly restarts the Omarchy shell so already-compiled QML components cannot leave the old interface visible. The current three-part version is displayed beside the button.

```bash
~/.config/omarchy/plugins/xhosting.system-monitor/update.sh
```

The installed `post-update` hook also runs this app's update after `omarchy update`, fetching only `xhosting-official/omarchy-system-monitor`. It uses fast-forward updates and Omarchy's manifest validation. Git downloads occur only for requested installation/update actions. The separate optional version check is described below. Local Git changes are preserved by refusing conflicting updates.

A command-line update restarts the shell when the installed Git commit changes. To reload an interface whose files are already up to date, use `./update.sh --reload` from a checkout, or click **Update**. The native `omarchy restart shell` command respects the session lock; if it refuses a restart, unlock the desktop and repeat `./update.sh --reload`. Restarting preserves the language/theme settings; the in-memory graphs start collecting again.

### Available-update indicator

Daily version checks are **enabled by default** and can be disabled with **Daily checks** in the panel. **Check now** performs a manual check, even when daily checks are off. When a newer stable release exists, the bar gains **↑ vX.Y.Z** and the details panel displays its version. The **Update** button applies the update through Omarchy.

Checks contact only the fixed GitHub latest-release API over HTTPS, without authentication, normally once per 24 hours. Results and failed attempts are cached across restarts; manual requests have a 60-second minimum interval. An unreachable API, rate limit or invalid response is shown as a check failure, never as proof that the app is up to date. A previously discovered newer version remains indicated if a later request fails. No code is downloaded or installed by the checker, no hardware readings are sent, and checking pauses while the session is locked. The cache contains only release versions, timestamps and check state under `~/.cache/omarchy-system-monitor/updates.json`.

The automatic setting is saved as `automaticUpdates`; command-line control: `omarchy bar set xhosting.system-monitor automaticUpdates false` (or `true`).

The privileged SMART and power readers are installed as root-owned copies. If their code changes, refresh the relevant copy with `sudo ./install-smart.sh` or `sudo ./install-power.sh` from an updated checkout. User-level Git updates do not silently replace privileged code.

To remove the widget:

```bash
./uninstall.sh
```

This disables the plugin and archives its files. The optional system reader is removed separately:

```bash
sudo ./remove-smart.sh
sudo ./remove-power.sh
```

`smartmontools` is retained because other tools may use it.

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

## Development and verification

[GitHub Actions](https://github.com/xhosting-official/omarchy-system-monitor/actions/workflows/checks.yml) runs the regression suite on Python 3.10 and 3.14, plus JavaScript, shell syntax, documentation and publication-privacy checks on every push and pull request. Checks can also be started manually. See [verification](docs/TESTING.md#automatic-project-checks) for the scope and local commands.

```bash
python3 -m unittest discover -s tests -p 'test_*.py' -v
node tests/test_format.js
node tests/test_language.js
node tests/test_preferences.js
node tests/test_history.js
node tests/test_alerts.js
python3 tools/check_docs.py
python3 tests/visual_matrix.py
python3 tests/privacy_audit.py
omarchy plugin validate .
omarchy agent look plugin .
```

Python tests cover CPU/SMT accounting, clock-source priority and frequency-unit conversion, energy-counter wraparound, catalog completeness, counter resets, filesystem deduplication, unavailable readings, standby handling and bounded sensor names. JavaScript tests cover language resolution, English fallback, per-device GPU histories, formatting and markup-shaped tooltip inputs. `omarchy agent look plugin` renders a preview using the current desktop theme.

The QML service owns the single collector. `Widget.qml` is the bar entry and popup controller; `PanelContent.qml` renders the details; `Appearance.qml` supplies the three palettes; `Labels.qml` and `Language.js` select the plugin's own translation files and English fallbacks; `locales.json` owns the language metadata. The installed plugin is a Git checkout managed by Omarchy. Use a separate working checkout for development; committed updates are applied through the native updater.

Documentation uses separate English (`*.md`) and Hungarian (`*.hu.md`) pages. Release notes contain complete Hungarian and English sections; security notes, upgrade instructions and license/AI disclosures belong inside their matching language section.

## Troubleshooting

**No GPU reading:** confirm `nvidia-smi` works or the AMD driver exposes the relevant `/sys/class/drm` files. An unavailable value is displayed as `—`.

**No HDD temperature:** check `systemctl status omarchy-system-monitor-smart.timer` and `/run/omarchy-system-monitor/smart.json`. The drive/enclosure must support SMART passthrough. An unmounted drive can still report temperature.

**No additional chipset sensor:** only sensors provided by the kernel can appear. Check `sensors` for the available chip names.

**Plugin does not appear:** run `omarchy plugin validate ~/.config/omarchy/plugins/xhosting.system-monitor`, then `omarchy-shell shell reloadPlugins` and `omarchy bar put xhosting.system-monitor --section right --index 0`.

**Theme setting from the command line:** `omarchy bar set xhosting.system-monitor themeMode system` accepts `system`, `light` and `dark`.

## Privacy and publication

See [PRIVACY.md](docs/PRIVACY.md) for what is included in screenshots and release exports. Runtime samples, local backups, absolute workstation paths and diagnostic logs are excluded from the repository.

## License

MIT. See [LICENSE](LICENSE).
