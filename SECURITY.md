# Security

[Magyar](SECURITY.hu.md)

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

Do not post credentials or private diagnostics in public issues. Report a suspected vulnerability through the repository's private **Security → Report a vulnerability** channel.
