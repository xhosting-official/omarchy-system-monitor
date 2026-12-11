# Controls and notifications

[Magyar](FEATURES.hu.md) · [Documentation](README.md) · [Home](../README.md)

Current controls in version **1.5.0**. Open **Preferences** at the top of the monitor. This separate view displays one settings group at a time; **Back** returns to measurements. Only the version number remains at the bottom of the main view. Settings are saved in the monitor's own entry in Omarchy's `shell.json`; the shared collector reads them live. The normal language and theme choices continue to work independently.

## Settings groups

| Group | Contents |
| --- | --- |
| General | Language, system following, light and dark themes, extra-feature installer |
| Bar | Visible fields, GPU, drive and network interface |
| History | Graph window, storage explanation and btop launcher |
| Notifications | Enablement, thresholds, delay, repeats and SMART |
| CPU °C | Save, apply, check and restore the temperature target |
| Update | Status, manual checking, updating and daily checks |

## Reading the values

The **ⓘ** beside CPU, GPU, RAM, drive and network headings opens a short explanation when hovered. CPU utilization measures working time, clock speed measures frequency, and watts measure power. A high clock does not imply high utilization. See the [CPU explanation](../README.md#cpu-usage-and-clock-speed).

The CPU section shows the active power profile when `powerprofilesctl` can obtain it. Driver, governor and energy-preference identifiers are available in the CPU tooltip. The monitor only reads these values; it does not change the power profile.

On machines exposing Linux `core_throttle_count` counters, an increase produces a recent thermal-limit-event indication for ten seconds. An unchanged counter means only that no new event was reported. Without that interface, the status explicitly remains unavailable. Low clocks or high temperatures alone are not treated as proof of throttling, and this does not detect every power/current/firmware limit or GPU limit.

## Bar

Choose whether to show CPU utilization, GPU utilization, RAM, network rates, drive usage, temperatures, CPU clock and measured CPU power. The initial selection matches earlier versions; drive usage, clock and power are initially hidden. With every field hidden, a small neutral symbol keeps the panel accessible.

The GPU picker stores its PCI identity. Network selection stores an interface name; drive selection stores its Linux block-device name. **Automatic** uses the first GPU, the collector's default-route/active-interface aggregate, and the first mounted drive respectively. An explicitly selected missing device displays unavailable data instead of silently switching to another device. Network interface and drive names can change after hardware or system configuration changes; reselect them if needed. Identical GPU models can be distinguished by the PCI identity in the menu.

Drive percentage refers to mounted filesystems, not raw disk capacity. Network rates are bytes per second. Readouts that hardware cannot supply remain unavailable.

## History

Choose **2, 15, 30 or 60 minutes**. All CPU, per-GPU and network graphs use the same selected window. The collector continues sampling about every two seconds; the display averages available readings into 60 time buckets of 2, 15, 30 or 60 seconds. Longer windows can smooth short peaks.

Up to one hour of bounded readings is held in memory, even when the visible window is shorter. A longer window initially contains only the time already collected. The renderer bridges short empty buckets when the actual readings are at most eight seconds apart. Longer pauses and explicitly unavailable readings still break the curve. The buffer is cleared on session lock, shell/plugin restart or backward wall-clock adjustment. No graph history is written to disk or uploaded. All monitors share one service and one buffer.

## Notifications

Notifications are **off unless explicitly enabled**. Selecting the notification extra in setup also approves enabling them. Missing libnotify disables the controls; **Install extras** can add it. Then choose:

- CPU and GPU temperature thresholds: initially **90 °C** each; configurable from 50 to 110 °C.
- Available filesystem space: initially **10%**, configurable from 1 to 50%.
- Required duration: initially **30 seconds**, configurable from 10 to 120 seconds.
- Repeat interval: initially **10 minutes**, configurable from 5 to 60 minutes.
- SMART warnings: enabled within the notification feature, but effective only when readable health flags exist.

Conditions must persist across fresh readings for the chosen duration. A five-degree temperature margin and a two-percentage-point space margin prevent rapid clear/retrigger cycles. Cooldowns are per condition and device. Missing readings, sleeping GPUs and long collection gaps do not count as sustained warnings. Pending notifications are dropped on lock or when notifications are disabled. Delivery uses local `notify-send` from `libnotify`; notification-daemon settings can suppress delivery.

SMART health needs the updated optional reader: run `sudo ./install-smart.sh` from the checkout. It reads SATA/USB and NVMe health without starting self-tests or changing drives. Unsupported, standby or stale readings remain unknown; a missing warning is not a storage-health guarantee. Keep normal backups independently.

CPU temperature targets are described separately in [temperature control](THERMAL.md).

All temperature-target controls are under **Preferences → CPU °C**. Update status, manual checking, updating and the daily-check toggle are under **Update**. The compact bar still indicates a new release. Escape returns from preferences to measurements; from the main view it closes the panel.

## Later extras and availability

**General → Install extras** opens the consent-driven wizard in a terminal. The terminal waits for Enter at the end so its result or failure remains readable. Unselected extras are retained. Capability detection refreshes about every ten seconds. btop, notification, SMART, thermal and HTTPS controls are disabled when their prerequisites are missing; installing the components restores them when hardware requirements are also met. The service independently blocks notification and temperature actions with missing prerequisites. [Adding extras later](INSTALL.md#adding-extras-later).
