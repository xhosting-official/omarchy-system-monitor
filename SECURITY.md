# Security

[Magyar](SECURITY.hu.md) · [Documentation](docs/README.md) · [Home](README.md)

This document describes the current design and checks, not a guarantee of zero risk or an independent penetration-test certification.

- The monitor opens no TCP/UDP listener and provides no Internet-facing remote-control interface. Its optional diagnostic IPC uses the existing local Quickshell socket in the user's runtime directory.
- Metrics are read locally. Hardware names are bounded and rendered as plain text; shared tooltips neutralize markup. Commands use fixed argument arrays, without a shell for hardware/HTTP response data.
- The version checker requests only the fixed GitHub HTTPS release endpoint, with normal certificate verification. Cross-host/non-HTTPS redirects, oversized responses and invalid stable-version strings are rejected. Only numeric release versions and check state reach the UI; remote content is never executed. Daily checks can be disabled. GUI booleans and the native CLI's string values are both accepted; malformed supplied preferences disable automatic checking.
- Checking never installs code. Requested Git updates validate the expected repository origin and use Omarchy's fast-forward updater/manifest validation. The app-specific post-update hook also updates after a user-requested Omarchy system update.
- The graphical plugin runs **with the logged-in user's privileges inside the Omarchy shell**; it is not a security sandbox. Updated code has those same privileges. The current updater does not cryptographically verify signed releases. Trust in the repository and its maintainers remains part of the update trust model.
- Optional SMART/power helpers run as separate root-owned installed copies. A user-level Git update cannot replace that privileged code. They read SMART attributes or energy counters and atomically publish a small temperature/power cache; they do not mount, format or modify storage, change clocks/fans, or start SMART self-tests.
- Root helpers have private networking, only Unix address families, restricted namespace creation, protected system/home/kernel paths, and no new privileges. The power reader has no extra capabilities or device access. SMART requires device access and RAWIO/ADMIN capabilities, so it remains a privileged component. Standby-safe requests and timeouts reduce drive disturbance, but enclosure/firmware behavior cannot be guaranteed for every model.
- Runtime caches, private paths, credentials and old personal Git metadata are excluded from public history. Published screenshots contain deliberately visible metrics/model names, not serial numbers, IP addresses, other windows or notifications.

Regression coverage includes malformed release data, unsafe redirects, oversized responses, failure/cache behavior, CLI boolean settings and text-shaped markup. Native service preferences and installed helper permissions/profile settings are checked on the test machine. This does not prove every hardware/driver combination is defect-free.

After updating helper unit files, refresh the installed copies with `sudo ./install-smart.sh` and/or `sudo ./install-power.sh`; these changes are deliberately not applied silently by the unprivileged updater.

## Optional temperature controller

The 1.3.0 temperature controller is a separate, optional privileged writer. Its protected launcher starts system Python in isolated mode and loads a root-owned installed copy, never a module from the user-writable plugin checkout. GUI operations use a fixed `pkexec` program/argument array and an active-administrator polkit action; no passwordless sudo rule, persistent command server or network control endpoint is installed.

The controller accepts only `init`, `status`, `set INTEGER` and `reset`, with no caller-supplied paths. It verifies the factory ceiling, captures a boot-specific original target, serializes operations and validates the temperature again independently of the GUI. Only 50 °C upward in five-degree steps within that ceiling is accepted. The captured original can be restored exactly. Unknown/ambiguous hardware, virtual machines, untrusted state, invalid targets and unconfirmed readback fail closed. Success is reported only after a second hardware query. A failed readback cannot establish that no change occurred; check and restore explicitly.

The boot-time capture unit has restricted networking, filesystem access, namespaces and capabilities. Interactive `pkexec` operations are short-lived root processes, not the hardened read-only power-reader unit: the kernel, Python runtime, RyzenAdj/kernel driver or Intel kernel interface remain privileged trust dependencies. The optional SMU module is installed explicitly by an administrator. The application does not weaken memory protection, Secure Boot or module-signing enforcement, and does not change clock, voltage, fan or power controls. Root can independently use other tools. See [setup, backend limits and removal](docs/THERMAL.md).

Notifications are opt-in and use bounded plain-text arguments to local `notify-send`; thresholds, sustained duration, hysteresis and per-condition/device cooldowns limit noise. They do not execute device-provided text as code. The history buffer is bounded to one hour in memory and cleared on lock, including late collector output. Neither feature uploads readings.

Do not post credentials or private diagnostics in public issues. Report a suspected vulnerability through the repository's private **Security → Report a vulnerability** channel.

Version 1.4.0 stores an approved target in root-owned `/etc/omarchy-system-monitor/thermal.json` with mode `0600`. The startup unit only reads that policy; an authorized interactive operation writes it after successful hardware readback, using atomic replacement and disk synchronization. Each boot revalidates hardware identity and factory/current firmware ceilings. A lower new limit wins; invalid or mismatched policies cannot trigger automatic writes. Restore also deletes the saved request.

## Setup and later extras

The 1.5.0 wizard shows a plan and asks for approval first. Official package names, feature names and AUR packages are allowlisted. The running-kernel header name comes from the local pkgbase file with strict name validation; version matching is checked after installation. SMU setup is a separate choice. GPU drivers, profile managers and full OS upgrades are not launched automatically. --yes approves required setup and explicitly named extras, rather than selecting all extras.

Setup runs fixed helper-install scripts from the trusted checkout under sudo after explicit feature selection. This is a one-time administrator trust decision in that source and any selected AUR recipe; a confirmation prompt does not itself make code trustworthy. Background updates cannot replace protected helpers, and no passwordless rule is added. Failed steps are reported; packages already added are not automatically removed.

Runtime availability indicators are usability controls. Independent ceiling and administrator-authorization checks remain the protected helper's responsibility; a disabled GUI is not a security boundary.
