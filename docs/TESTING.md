# Verification

[Magyar](TESTING.hu.md) · [Documentation](README.md) · [Home](../README.md)

Version **1.5.0**, verified on **11 December 2026**. Earlier desktop and screenshot checks are dated separately. Exact desktop and hardware versions are listed in [COMPATIBILITY.md](COMPATIBILITY.md).

| Check | Result and scope |
| --- | --- |
| Python regression suite | 128 tests: physical CPU topology/SMT, aggregate versus per-core CPU-time usage, clock-source priority and Hz conversion, counter resets, RAPL conversion/wraparound, disk filesystem accounting, sleeping and mixed-state NVIDIA devices, Intel/generic DRM fixtures, translations, manifests, update/restart decisions and documentation-checker regressions |
| JavaScript checks | Passing formatter, frequency units, plain-text tooltip, stable per-GPU history, language normalization and English fallback checks |
| Complete visual matrix | 550 rendered cases: 41 languages × overview/general preferences × System/Light/Dark; 168 additional settings/temperature-control/missing-extra states; plus loading, missing readings, sleeping GPU, offline network, stale readings and language-menu and update states in English, Hungarian, Arabic and Simplified Chinese; unsupported-language fallback and live automatic-language changes |
| Native integration | Root plugin manifest validated; Omarchy bar preview rendered; native panel summon/hide; existing language/theme preferences; shared collector across the three-monitor desktop |
| Git-managed installation/update | Native Git clone and manifest validation completed; existing language/theme settings preserved; installed worktree clean; native updater's up-to-date path passed; app-specific post-update hook installed |
| Real telemetry | 8 physical cores / 16 threads; driver clock bounds about 419 MHz–5.14 GHz; eight live core clocks; RAPL package/core watts; NVIDIA and AMD metrics; NVMe/USB HDD and additional kernel temperatures |
| Screenshots | Seventeen images: compact widget preview and sixteen overview/general/temperature/update views with real two-minute readings, Hungarian/English, light/dark; rendered offscreen with capture method documented |
| Publication checks | Source files and PNG metadata scanned for private paths, credentials, personal email addresses and IP addresses; fresh-history release export checked separately for Git author metadata |

CPU accounting was checked again on **8 December 2026** against the installed collector, whose source matched this checkout. Three live two-second samples compared the aggregate CPU-time percentage with the average of eight physical cores / sixteen threads; the largest difference was under half a percentage point. The machine used `amd-pstate-epp` with the `performance` governor and energy preference. Two additional regression tests cover equal and unequal SMT thread counts. The calculation and power settings were left unchanged; temperature-limit control was deferred.

A live screenshot exposed a limitation of plugin-only reloading: source files and the Python collector were current while nested QML still used the old compiled component. A complete native `omarchy restart shell` corrected the real panel, and the 1.1.1 updater now performs that restart after a changed commit. The physical screen was checked before and after the restart.

The visual matrix was repeated while developing the panel. Its final run must report `complete: true`, `rendered: 550` and an empty `errors` list. Synthetic fixtures exercise unavailable and alternative-driver states; they do not prove physical compatibility with every hardware model. Automated rendering also does not replace a native-speaker review of every translation. Hungarian and English screenshots are individually inspected; representative RTL, CJK and longer-label cases are also inspected.

Reproduce the checks from the repository root:

```bash
python3 -m unittest discover -s tests -p 'test_*.py' -v
node tests/test_format.js
node tests/test_language.js
node tests/test_preferences.js
node tests/test_history.js
node tests/test_alerts.js
python3 tests/visual_matrix.py --output /tmp/omarchy-system-monitor-visual
python3 tests/service_state.py
python3 tests/controls_state.py
python3 tests/thermal_controls.py
python3 tests/privacy_audit.py
python3 tools/check_docs.py
omarchy plugin validate .
omarchy agent look plugin .
```

The visual tool writes a report and images to the chosen directory and uses an isolated runtime directory. It does not change the active desktop language or theme. `--quick` runs 328 cases using four representative languages. Live NVIDIA checks need access to the actual desktop's GPU devices; a restricted execution environment can produce misleading driver errors.

For a clean public-release export, additionally run `python3 tests/privacy_audit.py --git-history` there. The original private development history is intentionally excluded from that export.

The app's own Git-managed install/update and post-update hook are checked against this repository only. A complete operating-system upgrade is not run as an application test. Privileged reader files remain root-owned copies and are not overwritten by user-level Git updates.

When testing an installed application update, invoke only `~/.config/omarchy/hooks/post-update.d/80-omarchy-system-monitor-update` and compare the installed plugin's `git rev-parse HEAD` with the source checkout. This exercises an actual fast-forward update without invoking other desktop hooks. Documentation and workflow changes alone do not require restarting the desktop.

### Automatic project checks

The [Project checks workflow](https://github.com/xhosting-official/omarchy-system-monitor/actions/workflows/checks.yml) runs on every push and pull request, and supports **Run workflow** in GitHub's Actions tab. GitHub may require approval before running a first-time external contributor's pull request. Superseded runs on the same branch or pull request are cancelled; each job has a ten-minute limit.

- **Python 3.10 and 3.14:** the complete unit-test suite, including all 41 translation catalogs and manifest/version consistency, followed by Python syntax checks.
- **Node.js 24:** formatter, language-selection and saved-preference tests, without installing npm packages.
- **Shell scripts:** syntax checks for every tracked installer, remover, updater and update hook; the scripts are not executed.
- **Documentation:** local inline links and images, paired Hungarian/English pages, language-specific navigation, closed code fences and separate release-note sections. Fenced examples are excluded. Local section anchors and this repository's GitHub document links are checked offline, together with prominent language switches, paired heading structure and current guide versions. Other external URLs are not fetched; translation quality is not certified.
- **Publication privacy:** the existing source/image scan and a complete public Git-author-history check. This pattern-based scan is an additional safeguard, not a guarantee that every sensitive value will be detected.

All jobs use GitHub-hosted Ubuntu 24.04 machines, read-only repository permissions and official actions pinned to full commit hashes. Checkout credentials are not retained. The workflow uses no repository secrets, does not install the application or privileged readers, and does not publish releases or update a user's desktop. Tests simulate installation and update behavior in temporary directories. Future automatic runs do not consume Codex message allowance; GitHub's own Actions limits apply.

The 550-case QML visual matrix, native service tests, desktop interaction and real hardware readings remain separate checks on an Omarchy machine. A successful GitHub run proves only that the automated checks above passed for that commit; it is not a hardware-compatibility certification, independent security audit or mandatory merge/release gate. Release signing remains outside this workflow.


### Dependency and release-check verification

The dependency tests simulate missing required tools, optional tools, old versions and missing/old QML libraries. They also verify that a failed preflight leaves installation directories untouched and blocks the updater. Release-check tests cover numeric version ordering, daily/manual cache intervals, offline/rate-error behavior, retained known updates, corrupt/future cache timestamps, untrusted redirects and bounded responses. The real QML service was checked with automatic checks off/on, a locked host, and a real GitHub response. The installed service's manual check also completed with daily checks disabled; the previous setting was restored.

The native daily-toggle check caught string booleans saved by the Omarchy CLI: `"false"` must disable checking just like the GUI's boolean `false`. The service watches its saved preference directly, and both the panel and service normalize these representations. `tests/service_state.py` changes an isolated settings file and verifies the lock guard without networking. `node tests/test_preferences.js` also covers malformed values, which fail closed.

### Security review

See [SECURITY.md](../SECURITY.md). The release request is checked for its fixed HTTPS address, bounded read and lack of credential/cookie headers. Installed helper files and directories were confirmed root-owned and not writable by ordinary users. The stricter Unix-address-family/namespace profiles were applied to the two existing helpers and their real sensor output checked again.

### Additional 1.3.0 checks

JavaScript checks cover notification timing, cooldown, hysteresis, missing data, one-hour retention bounds, averaging, clock rollback and explicit bar-device selection. Python checks cover protected temperature ceilings, invalid commands, failed readback, Intel TCC fixtures, trusted caches and SMART warnings.

`python3 tests/controls_state.py` runs the real QML service to verify live saved preferences, longer history, rejection of late collector lines after locking, and temperature-operation guards for locked/out-of-range requests. It changes no hardware and starts no Internet requests.

The visual matrix rendered 343 cases without errors. Bar, notification, history and temperature settings, missing-helper, waiting-for-authorization and failed states are included in English, Hungarian, Arabic and Simplified Chinese with all three themes. The real target test environment and successful 100 → 95 → 100 °C result are recorded in [temperature control](THERMAL.md). Root ownership, permissions and source equality of the installed controller and updated SMART reader were also checked.

Nine additional 1.4.0 unit tests cover persistent state, a new boot, lower new ceilings, invalid policies, failed readback and restore. The JavaScript suite reproduces jitter-induced gaps and checks continuity while preserving real interruptions. `python3 tests/thermal_controls.py` checks overview/settings separation, all six groups, language/theme/update/thermal signals, back navigation and the old-helper guard without privileged operations.

### Version 1.5.0 setup and availability checks

Wizard checks use a recorded command runner and temporary files for approval, cancellation, missing/old packages, AUR/SMU boundaries, extras-only mode and preserved settings. They do not install packages or kernel modules on CI hosts. Native UI checks start with missing dependencies, restore them in the same instance and verify disabled/enabled controls. On the real laptop, existing helper equality, a declined plan, repeat core installation and extras-only mode are also checked; existing packages mean this is not claimed as a separate clean-machine package-install test.
