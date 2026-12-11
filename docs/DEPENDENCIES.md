# Dependencies

[Magyar](DEPENDENCIES.hu.md) · [Documentation](README.md) · [Home](../README.md)

The **1.5.0** wizard installs missing, known official packages after approval. `./check-dependencies.sh` remains a read-only diagnostic; the normal updater does not silently install packages either. [Complete installation guide](INSTALL.md).

## Required foundation

A supported Omarchy Quickshell environment is required. Missing packages can be installed after approving the plan; too-old system components or missing Omarchy interfaces require an Omarchy update/repair first. Setup does not install an entire desktop or try to repair an old system by upgrading individual core components. Known package names come from a fixed allowlist.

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

## Optional features

| Extra | Requirement | Setup behavior |
| --- | --- | --- |
| Drive temperature/SMART | smartmontools ≥ 7.0 and this app's reader | Separate choice; official package and system helper |
| CPU power | Exposed RAPL interface and this app's reader where needed | Read-only system helper; a supported APU fallback can work without it |
| CPU temperature target | polkit, this app's controller and supported hardware interface | Separate choice and administrator authorization |
| AMD temperature control | RyzenAdj; some machines also need ryzen_smu and running-kernel headers | RyzenAdj is a disclosed AUR package where needed; missing base-devel/yay build support is planned from the official repositories; the SMU module needs separate approval |
| Detailed process monitor | btop | Separately selectable official package |
| Notifications | libnotify / notify-send | Separate choice; also enables the saved notification preference |
| HTTPS release checking | Python SSL and a trusted certificate store | Missing ca-certificates is included in the plan for approval |
| Power-profile display | Existing powerprofilesctl | Read-only lookup; no automatic replacement of another profile manager |
| Official NVIDIA-driver metrics | nvidia-smi matching the existing driver | No automatic GPU-driver installation; not required for AMD/Intel/nouveau |

A package's presence does not establish hardware readback or sensor support. CPU-target control also requires fresh protected-helper readback and a factory ceiling. After installing headers, SMU setup verifies that they match the running kernel; it does not load a module without that match. [Thermal setup and limits](THERMAL.md).

## Availability in the interface

The collector rechecks programs, installed protected helpers and HTTPS trust about every ten seconds. Missing notification/btop/SMART/thermal/HTTPS prerequisites prevent their controls from launching unusable actions. A measured-power field cannot be newly enabled without a reading; a previously enabled field can still be hidden. Later-installed components are detected without a restart. The service independently blocks notification and temperature actions whose prerequisites are missing.

Later: **Preferences → General → Install extras**, or `./install.sh --extras`. The extras launcher is available in normal Git-managed installations. [Adding extras later](INSTALL.md#adding-extras-later).

## Read-only checks

```bash
./check-dependencies.sh --language en
./check-dependencies.sh --language hu
./check-dependencies.sh --json
./check-dependencies.sh --component smart --require-smartctl
./check-dependencies.sh --component power
./check-dependencies.sh --component thermal
./install.sh --dry-run --features smart,power --language en
```

Reports are English or Hungarian, using the wizard's own language text. The graphical app still includes 41 bundled language variants. There are no pip/npm dependencies. Hardware sources and physically tested machines are listed in [Compatibility](COMPATIBILITY.md). External packages retain their own licenses and trust requirements.
