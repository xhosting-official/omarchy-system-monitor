# Troubleshooting

[Magyar](TROUBLESHOOTING.hu.md) · [Documentation](README.md) · [Home](../README.md)

## Setup stops before installation

Run a read-only report or preview:

```bash
./check-dependencies.sh --language en
./install.sh --dry-run --language en
```

Missing official packages can be added by rerunning the wizard and approving its plan. For too-old required system components, run `omarchy update` first. If package downloads fail, restore the network or resolve the package manager's reported issue, then retry. Setup does not discard local Git edits or remove packages to recover automatically. See [installation and recovery](INSTALL.md).

## An optional control is disabled

Open **Preferences → General → Install extras**, select the feature and approve its plan. The same choice is available from the terminal:

```bash
~/.config/omarchy/plugins/xhosting.system-monitor/install.sh --extras
```

Wait a few moments for capability detection. Notification support needs libnotify; btop needs its executable; SMART needs smartmontools and the installed reader; CPU-target control needs its protected helper, authorization tool and supported backend. HTTPS release checking needs a valid Python/system certificate store. Installing a package cannot add a sensor that the hardware/driver does not expose.

If the extras launcher itself is unavailable, the installation may be a developer-only manual copy or an incomplete checkout. Run `./install.sh` from a complete current checkout. The normal Git-managed installation includes the launcher.

## GPU or CPU readings are missing

`—` means the data is unavailable, not zero. CPU power needs readable RAPL energy counters or a documented supported APU fallback. Install the power extra only on an exposed RAPL interface. For NVIDIA, check the existing driver's matching `nvidia-smi`; do not install an arbitrary NVIDIA package over an existing driver. AMD/Intel/generic DRM fields vary by driver. [Compatibility and actual test scope](COMPATIBILITY.md).

Frequency and utilization measure different things: a CPU can run at a high clock for a small portion of the sampling interval. [CPU explanation](../README.md#cpu-usage-and-clock-speed).

## Drive temperature or SMART health is missing

```bash
systemctl status omarchy-system-monitor-smart.timer
```

Choose the SMART extra to install/update the reader. NVMe kernel temperatures can work without it. ATA/USB passthrough depends on the drive and enclosure. Sleeping, unsupported or stale readings remain unknown; the monitor does not mount drives or start self-tests. Never interpret a missing warning as a clean bill of health.

## The CPU target is unavailable or changed after suspend

Choose **Preferences → CPU °C**. Use **Install extras** if prerequisites are missing. A package alone does not establish hardware support; the protected helper needs a factory ceiling, supported interface and successful readback. On compatible AMD systems, the wizard can separately offer the SMU module after failed readback. [Backend limits, authorization, startup persistence and restore](THERMAL.md).

The approved saved target is applied at system startup within current limits. Firmware or another program can overwrite it later. The monitor does not repeatedly fight firmware or automatically reapply after suspend. **Check target** reads the target again. The target is not a guarantee of zero temperature overshoot.

## An update fails or the old interface remains visible

Use **Preferences → Update → Update**, or:

```bash
~/.config/omarchy/plugins/xhosting.system-monitor/update.sh --reload
```

Unlock the desktop first if Omarchy refuses the shell restart. Changes to the app's Git checkout can block a fast-forward update; keep development in a separate checkout. The updater does not replace root-owned helpers: select those again in the extras wizard. An offline/rate-limited release check reports failure; a previously known update can stay visible.

## The widget is missing from the bar

```bash
omarchy plugin validate ~/.config/omarchy/plugins/xhosting.system-monitor
omarchy-shell shell reloadPlugins
omarchy bar put xhosting.system-monitor --section right --index 0
```

The last command explicitly places the widget at the beginning of the right bar section. If a normal plugin reload still leaves compiled older components, use the app updater's `--reload` option.

## Reporting a problem

Include the app version, Omarchy/Hyprland/Quickshell/Qt versions, hardware type, affected feature and a minimal reproduction. Review any screenshot or diagnostic text for private information before sharing. Do not upload complete desktop configurations, credentials or raw system logs. [Contributing](../CONTRIBUTING.md) · [Privacy](PRIVACY.md) · [Private vulnerability reports](../SECURITY.md).
