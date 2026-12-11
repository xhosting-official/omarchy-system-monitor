# Changelog

[Magyar](CHANGELOG.hu.md) · [Documentation](docs/README.md) · [Home](README.md)

Versions use **major.minor.patch**.

## 1.5.0

- Consent-driven English/Hungarian setup wizard with missing official-package installation, separate extra selection and a read-only dry run. AUR packages are disclosed; SMU setup needs a separate choice and verified running-kernel headers.
- Later extras from Preferences → General or --extras, preserving existing matching helpers and widget placement. GUI-launched terminals wait for Enter before closing.
- Runtime availability detection disables missing btop/notification/SMART/thermal/HTTPS controls and restores them after dependencies appear. Service actions also check prerequisites.
- Complete English/Hungarian documentation index, installation/troubleshooting guides and contributing guide; corrected menu locations and mandatory language navigation. Documentation checks now cover section anchors, paired structure and current versions.
- 128 Python tests, five JavaScript checks, three native QML checks and 550 rendered cases; refreshed real-data English/Hungarian images.

## 1.4.1

- Separate measurement and preferences views, with a clear Preferences/Back button at the top and only the version number at the bottom.
- Six settings groups: General, Bar, History, Notifications, CPU °C and Update. Language, theme, temperature targets and update controls are all grouped here.
- Consistent spacing, dividers and buttons, larger pickers and readable selection colors for the app's light/dark themes.
- Expanded native navigation checks and 490 rendered cases; updated English/Hungarian guides and real-data images.

## 1.4.0

- Save approved temperature targets in a root-owned policy and reapply them through the startup service, with fresh factory/firmware ceiling checks and readback. Restore deletes the saved request.
- Place the temperature selector directly in the CPU section and block persistence with an outdated privileged helper.
- Make Preferences visibly bordered and highlighted.
- Fix broken graph segments caused by small sampling delays; preserve actual pauses and missing readings.
- Add persistence, changed-boot/ceiling and graph-jitter regressions; verify 355 language/theme/state views and a real saved-target/startup-service exercise.

## 1.3.0

- Explanatory metric tooltips, read-only power-profile information and explicitly reported thermal-limit events.
- Configurable bar fields and explicit GPU, drive and network-interface selection; missing selected devices remain unavailable.
- Selectable 2/15/30/60-minute graphs with one hour of bounded, memory-only readings and averaged display buckets; lock clears the buffer, including late collector lines.
- Opt-in sustained-temperature, free-space and SMART warnings, with hysteresis and per-condition/device cooldowns; updated SATA/USB/NVMe health reader.
- Optional root-owned, administrator-authorized CPU temperature target: verified factory/captured firmware ceiling, 50 °C minimum and 5 °C steps, readback confirmation and restore. Supported RyzenAdj and exposed Intel TCC paths only; unsupported hardware stays disabled.
- All 41 own language catalogs cover the new interface. Added control/history/notification/security regressions and expanded the visual matrix to 343 cases. Real Ryzen 7840HS target changes passed 100 → 95 → 100 °C without disabling strict memory protection.
- Hungarian and English control, thermal, dependency, security, privacy and verification documentation updated.

## 1.2.0

- Hardened optional root readers with Unix-only sockets and restricted namespace creation; documented security boundaries.
- Read-only dependency preflight with required minimum versions, optional hardware tools, package hints and Hungarian/English/JSON reports. Installation and updates stop before changing files when required checks fail.
- Optional daily, cached GitHub release checks; manual checks, an available-version indicator in the bar and panel, and no automatic code installation by the checker.
- All 41 interface catalogs cover the new controls; regression tests cover missing/old dependencies, offline/error responses, numeric version ordering, caching and safe response handling.

## 1.1.1

- Fix stale panel code after a plugin update: installation and changed-commit updates now use a full native Omarchy shell restart.
- The Update button also recovers an already-updated but cached interface; `update.sh --reload` offers the same action from a terminal.
- Five regression checks cover changed/unchanged commits, explicit reload, failed updates and unexpected origins.

## 1.1.0

- Own catalogs for 41 language variants; explicit language selection or automatic system following; English fallback.
- Physical-core and thread counts, hardware minimum/maximum clocks and automatic MHz/GHz current clocks beside each physical core.
- Physical-core CPU load, measured package/core power, GPU clocks and a separate history for each GPU.
- Intel/generic DRM adapters with explicit unavailable readings and source labels.
- In-panel version number and update action; Git-managed Omarchy installation and a post-update hook for this repository.
- Expanded bilingual installation, compatibility, AI-provenance and privacy documentation.
- Multi-language, three-theme visual checks, including loading, missing data, sleeping GPUs, offline, stale data and language menus.

## 1.0.0

Initial bar widget with CPU/GPU temperatures, memory, disks, network, Hungarian/English labels and System/Light/Dark themes.
