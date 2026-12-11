# Installation and optional features

[Magyar](INSTALL.hu.md) · [Documentation](README.md) · [Home](../README.md)

For **1.5.0** on supported **Omarchy 4.6 or newer**, with the Quickshell plugin host. Start setup as the logged-in desktop user, without putting `sudo` before the whole installer. The wizard has its own English and Hungarian text; it follows Omarchy's language choice/locale and falls back to English.

## First installation

```bash
git clone https://github.com/xhosting-official/omarchy-system-monitor.git
cd omarchy-system-monitor
./install.sh
```

Alternatively, download the source ZIP from [Releases](https://github.com/xhosting-official/omarchy-system-monitor/releases), extract it and run `bash install.sh` in its directory. No GitHub account is needed. The installed widget remains a Git-managed checkout so it can update normally.

1. Setup checks the required programs and minimum versions. Missing official packages are added to the plan. Too-old system components or missing Omarchy interfaces require `omarchy update` first; the wizard does not perform an operating-system upgrade or install an entire desktop.
2. Choose the extras individually. Declining an extra keeps existing installations/settings rather than removing them.
3. Review the packages, AUR community packages if needed, helpers and shell restart in the plan. Approve it to proceed. Without approval, the plan is cancelled.
4. Selected packages are installed through Omarchy, requirements are checked again, then the widget and selected extras are configured. The bar briefly restarts. Required checks failing after package installation prevent the widget-installation step.

If Python itself is missing, a separate initial confirmation offers the official `python` package so the wizard can start. `--dry-run` never installs it. For package installation, Omarchy may ask for the administrator password in the terminal. The wizard uses `sudo` only for explicitly selected system helpers; passwords are never collected by this application.

## Choosing extras

| Feature name | Effect |
| --- | --- |
| `smart` | Installs smartmontools and the root-owned, standby-aware SMART temperature/health reader |
| `power` | Installs the root-owned read-only energy-counter service where a RAPL interface exists |
| `thermal` | Installs the protected CPU-target controller on a recognized supported interface; AMD may require RyzenAdj from the AUR; missing base-devel/yay build support is included |
| `btop` | Installs the detailed process monitor if absent |
| `notifications` | Installs libnotify if absent and explicitly enables this monitor's notifications |

Unsupported hardware is reported and skipped. GPU drivers and power-profile managers are not automatically installed or replaced. Existing drivers/sensors are used where available. Fresh hardware readback, not a package's presence alone, determines whether CPU-target control is ready.

For AMD, the separate `ryzen_smu` module is offered only if target readback still fails. Its AUR build, matching running-kernel headers and module loading require a separate choice, or the explicit `--with-smu` option. Secure Boot signing and kernel compatibility may need administrator work. No memory-protection or Secure Boot setting is weakened. See [thermal installation and limits](THERMAL.md).

## Adding extras later

Open **Preferences → General → Install extras**. A terminal opens the same wizard in extras-only mode. Alternatively:

```bash
~/.config/omarchy/plugins/xhosting.system-monitor/install.sh --extras
```

Choose one or several extras and approve the plan. This mode does not reinstall the widget or move it on the bar. A helper whose installed protected files match the checkout and whose service is enabled/active is kept; selecting an outdated helper explicitly updates it with administrator authorization. Unselected helpers and preferences stay as they are.

The GUI rechecks availability about every ten seconds. Missing notification support, btop, SMART prerequisites, thermal prerequisites or HTTPS trust disables the affected controls, with a missing-component explanation where relevant. After installation, they become usable when the dependencies and required hardware state are ready. Installing notifications is the one choice that explicitly enables the saved notification preference; notifications otherwise remain opt-in.

## Command-line options

| Option | Meaning |
| --- | --- |
| `--language hu` / `--language en` | Choose setup language |
| `--extras` | Configure extras on an existing installation |
| `--features smart,power` | Select named extras without the selection questions |
| `--features none` | Request no new extras |
| `--yes` | Approve required setup and only explicitly selected extras; it does not select all extras |
| `--with-smu` | Explicitly approve the optional AMD SMU module/headers, with thermal setup |
| `--dry-run` | Display the plan without changing packages, files, services or preferences |
| `--local` | Developer-only manual copy; the normal Git updater/GUI extras launcher is intended for Git-managed installations |

Examples:

```bash
./install.sh --dry-run --features smart,power --language en
./install.sh --yes --features none
./install.sh --extras --features smart,btop
./install.sh --extras --features thermal --with-smu
```

Without a terminal, setup requires explicit `--yes`; extras must still be named. Administrator authorization may still require an interactive terminal. Do not pipe an unreviewed download directly into a shell.

## Backups and recovery

The widget installation backs up Omarchy's `shell.json` and any replaced manual plugin to `${XDG_STATE_HOME:-$HOME/.local/state}/omarchy-system-monitor/backups/`. The native Omarchy plugin installer/updater validates the manifest and repository origin. Existing Git changes are not silently discarded. The Git-managed host currently uses `~/.config/omarchy`.

If an optional step fails, the summary names it and setup exits with an error; successfully installed packages/steps and the existing widget remain. Packages are not automatically removed because other applications may use them. Fix the reported package, network, authorization or hardware issue, then rerun the wizard for the affected extra. Kernel signing/reboot requirements remain system-specific. [Troubleshooting](TROUBLESHOOTING.md).

## Updates

The normal updater checks dependencies read-only; it does not silently install packages or replace protected helpers. Use **Preferences → Update** for app updates, and rerun the extras wizard for selected helper updates or missing dependencies. The post-update hook follows a user-requested Omarchy update and targets only this repository.

Direct `omarchy plugin add` is an advanced alternative that bypasses this wizard and does not install its selected extras or this app's update hook. To complete that setup, run the installed `install.sh`, or at least `install-update-hook.sh` for the hook. The recommended path is the wizard above.

## Removal

From the checkout:

```bash
./uninstall.sh
sudo ./remove-smart.sh
sudo ./remove-power.sh
sudo ./remove-thermal.sh
```

The first command disables/archives the widget and its app-specific update hook. Run only the matching helper removers for extras you wish to remove. Removing thermal control first restores the captured firmware target and clears the saved request; it stops if restoration fails. Shared runtime data for other helpers is retained. Packages, including RyzenAdj and any SMU module, are retained because other tools may use them. Their removal is a separate system-administration decision.
