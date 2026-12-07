# Changelog

[Magyar](CHANGELOG.hu.md)

Versions use **major.minor.patch**.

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
