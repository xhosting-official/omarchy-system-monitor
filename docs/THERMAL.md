# Optional CPU temperature target

[Magyar](THERMAL.hu.md) · [Documentation](README.md) · [Home](../README.md)

Version **1.5.0** provides a saved, administrator-authorized temperature target. The normal monitor remains usable without this helper. Open **Preferences** at the top of the panel, then choose **CPU °C**. Choose a value and press **Apply and save**.

## Supported paths and limits

- **AMD Ryzen:** the root-owned `/usr/bin/ryzenadj` must return an unambiguous `THM LIMIT CORE` value. A factory ceiling must also be available from CPU `k10temp` critical thresholds or an exact bundled model entry. The current model-specific entry is Ryzen 7 7840HS, whose [AMD specification](https://www.amd.com/en/products/processors/laptop/ryzen/7000-series/amd-ryzen-7-7840hs.html) states **100 °C Tjmax**. An unknown model without a readable factory ceiling stays disabled.
- **Intel:** supported only when a single known processor-thermal PCI driver exposes `tcc_offset_degree_celsius`, and `coretemp` supplies the critical temperature. The setter adjusts that kernel offset, not the critical-temperature register. The interface must be able to reach 50 °C within its supported 0–63 °C offset range. Other Intel machines remain unsupported; no raw MSR fallback is used.
- Temperature writes are disabled in virtual machines reporting the hypervisor flag.

The allowed upper target is the **lower of the verified factory ceiling and the first successfully read firmware target in the current boot**. Settings are 50 °C upward in 5 °C steps. If the captured firmware target is not a multiple of five, **Restore firmware target** can restore that exact captured value; ordinary choices remain on the five-degree grid.

The helper changes no clocks, voltages, power limits, fans, kernel security settings or thermal emergency protections. It cannot grant an overclocking mode. An administrator can still use other tools independently; this application cannot restrict what root does elsewhere.

## Install on Omarchy

Use the guided extra installer: **Preferences → General → Install extras**, select the CPU target, or run `./install.sh --extras --features thermal`. It plans missing packages and requests approval. The separate SMU module is offered only after failed readback. The terminal stays open when launched from the GUI.

For manual maintenance, first complete the [normal installation](../README.md#install), then use the following commands from the checkout:

```bash
# AMD only:
omarchy pkg aur add ryzenadj

# Both supported AMD and Intel systems:
sudo ./install-thermal.sh
```

The installer copies the controller and launcher into root-owned system locations, installs a polkit action requiring an active administrator's authorization, and enables a boot-time service. The service captures the current boot/factory limits and automatically applies a valid saved target. Without a saved target, installation does not change it. The unit is enabled for every startup and allows a short, bounded retry period while hardware initialization finishes. The normal user updater does not replace these files: rerun this installer explicitly when their implementation changes.

If RyzenAdj reports that it cannot initialize its power-metric table, do not disable memory protection just to make monitoring work. [RyzenAdj](https://github.com/FlyGoat/RyzenAdj#linux) supports the separately maintained [ryzen_smu driver](https://github.com/amkillam/ryzen_smu). On compatible Arch/Omarchy systems, with headers matching the running kernel:

```bash
omarchy pkg aur add ryzen_smu-dkms-git
sudo modprobe ryzen_smu
sudo systemctl restart omarchy-system-monitor-thermal.service
```

This installs an additional kernel module with its own maintenance and trust requirements. It is not downloaded or loaded silently by the monitor. Secure Boot signing and kernel compatibility remain system-specific. The driver supplies PCI aliases for automatic loading on matching devices; verify it is available after a reboot. Without a usable backend, the GUI stays unavailable. No `iomem=relaxed`, Secure Boot disabling or unsigned-module workaround is performed by this project.

## Apply, confirm and restore

Choose a supported target and press **Apply and save**. The protected helper independently checks the target and ceiling even if the GUI is bypassed. Interactive operations require administrator authorization. The installed startup service applies the previously approved policy without an interactive password prompt. A second hardware read must confirm the new target before success is reported. **Check target** refreshes the last confirmed target; **Restore firmware target** restores the captured boot-time value and removes the saved startup target.

The readout deliberately says **Last confirmed target**: firmware, resume handling or another program can overwrite it later. The helper does not repeatedly fight firmware or reapply a target after suspend. The approved target is saved for subsequent system startups. A target is a throttling request, not a guarantee that actual temperature never overshoots it. Fan behavior, ambient conditions and thermal inertia remain relevant.

Administrative commands are fixed and have no user-supplied paths:

```bash
sudo /usr/local/bin/omarchy-system-monitor-thermal status
sudo /usr/local/bin/omarchy-system-monitor-thermal set 75
sudo /usr/local/bin/omarchy-system-monitor-thermal reset
```

The runtime cache is root-owned under `/run/omarchy-system-monitor`, serialized with a lock and replaced atomically. Invalid/untrusted cache files, unknown hardware, ambiguous table rows, out-of-range targets and failed readback do not produce a success state. A failed operation may have reached hardware before its readback failed; explicitly check and restore if necessary.

## Persistent storage and changed limits

The approved target is stored in `/etc/omarchy-system-monitor/thermal.json`, owned by root with mode `0600`. Saving happens only after successful hardware readback, using atomic replacement and disk synchronization. The unprivileged GUI cannot write this file. The policy is bound to the CPU identity and control backend.

Each startup rechecks the factory and current firmware ceilings. If a new ceiling is below the saved request, the controller applies the highest five-degree value within the new limit; it never forces the higher request. Invalid files, different hardware and unknown factory limits cannot trigger automatic writes. The original saved request remains visible; the last confirmed value shows what was applied. Restore also deletes the persistent request.

With the old 1.3.0 privileged helper, the GUI requests an update and does not promise persistence: explicitly rerun `sudo ./install-thermal.sh`.

## Verification and removal

The manual hardware exercise is deliberately outside CI. It temporarily selects a lower target and checks restoration of the previously active value; restoration is attempted even on failure:

```bash
sudo python3 -I tests/thermal_hardware.py --exercise --startup
```

On **10 December 2026**, Ryzen 7 7840HS with RyzenAdj **0.19.0**, `ryzen_smu` package **191.d298366-1** and Linux **7.3.6-11-omarchy** passed a real **100 → 95 → 100 °C** target/readback cycle. Both kernel strict-memory-protection options remained enabled. Intel behavior was checked with fixtures; no physical Intel CPU was available.

To remove the controller:

```bash
sudo ./remove-thermal.sh
```

Removal restores a valid captured firmware target before deleting the helper. If restoration fails, removal stops. Shared metric caches and the separate SMART/power helpers remain. RyzenAdj and the SMU module are retained because other tools may use them. Removing those packages is a separate system-administration decision.

The 1.4.0 manual exercise also verified saving 95 °C, reapplying it through the startup service, and restoring both the original 100 °C target and prior saved-policy state. Runtime state was reconstructed for this test; the whole computer was not rebooted. Fixtures separately exercise a new boot identity and changed factory/firmware ceilings.
