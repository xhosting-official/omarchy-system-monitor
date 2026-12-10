# Dependencies

[Magyar](DEPENDENCIES.hu.md)

The supported desktop is Omarchy Linux with its Hyprland/Quickshell plugin host. The installer and updater run a read-only preflight **before making installation changes**. Required failures stop the operation with a nonzero exit code and package hints. Optional failures allow the monitor to run with the corresponding feature unavailable. The checker never installs drivers or packages by itself.

| Component | Enforced requirement | Purpose |
| --- | --- | --- |
| Python | `/usr/bin/python3` ≥ 3.10 | Collectors and preflight; standard library only, no pip dependencies |
| Omarchy | ≥ 4.6 | Supported plugin, bar, hook and restart APIs |
| Git | ≥ 2.0 | Git-managed installation/update |
| util-linux | `lsblk` ≥ 2.37 | JSON block-device discovery including MOUNTPOINTS |
| Quickshell | ≥ 0.3.0 | Panel and shared service host |
| Qt | Base and declarative ≥ 6.8 | Qt Quick and in-window ComboBox popup |
| Omarchy tools | `omarchy-shell`, `hyprctl`, `jq`, terminal/TUI launchers | Native integration |
| GNU coreutils | install, mkdir, cp, mv, date, dirname | Installation and backups |
| Optional btop | command available | Detailed activity view |
| Optional smartmontools | `smartctl` ≥ 7.0 | ATA/USB SMART temperature JSON |
| Optional NVIDIA tools | `nvidia-smi` with the matching NVIDIA driver | Official-driver GPU metrics; not required for AMD/Intel/nouveau |
| Optional HTTPS trust | Working Python SSL CA store | GitHub version checks |
| Optional libnotify | `/usr/bin/notify-send` | Local notifications; disabled by default |
| Optional power-profiles-daemon | `/usr/bin/powerprofilesctl` | Read-only active power profile |
| Optional polkit | `/usr/bin/pkexec` | Administrator authorization for temperature control |
| Optional RyzenAdj | Root-owned `/usr/bin/ryzenadj` with working `--info` | Supported AMD temperature targets; tested with 0.19.0 |
| Optional ryzen_smu | Compatible kernel module and matching kernel headers | RyzenAdj table access when strict memory protection blocks its other backend; explicitly installed, never a required monitor dependency |

The temperature installer has its own `./check-dependencies.sh --component thermal` preflight. It requires Python, systemd, polkit and installation tools; RyzenAdj is optional because the Intel path does not use it. Presence checks do not prove a readable firmware table. See [temperature setup](THERMAL.md) for backend detection and verification. External packages retain their own licenses.

Qt versions are obtained from Qt's own version tool, with an Arch package fallback, and the declarative package. These checks complement manifest validation; they do not prove every hardware model or driver exposes every sensor. Kernel sysfs sensors need no `lm-sensors` Python package. CPU power needs readable RAPL counters or the documented supported fallback.

```bash
./check-dependencies.sh
./check-dependencies.sh --language en
./check-dependencies.sh --language hu
./check-dependencies.sh --json
```

The diagnostic report is available in Hungarian/English, chosen from the session locale or explicitly; the graphical interface still has 41 own language catalogs. A package hint is a command to review and run, not an automatic installation.

The SMART installer checks Python/Omarchy/systemd first, explicitly installs smartmontools, then verifies smartctl before installing its reader. The power-reader installer checks Python/coreutils/systemd, without requiring an active GPU or desktop tools. Hardware support and permissions remain runtime conditions. Preflight does not query SMART or wake sleeping GPUs.

To inspect an optional helper's requirements without installing anything:

```bash
./check-dependencies.sh --component smart
./check-dependencies.sh --component smart --require-smartctl
./check-dependencies.sh --component power
```
