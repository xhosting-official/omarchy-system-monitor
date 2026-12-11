# Privacy and publication

[Magyar](PRIVACY.hu.md) · [Documentation](README.md) · [Home](../README.md)

The repository contains only this application, its translations, documentation, tests, installation/update scripts and reviewed panel-only screenshots. It does not contain desktop configuration backups, account credentials, browser profiles, process lists, private notifications, IP addresses, drive serial numbers or raw diagnostic logs.

The panel/settings screenshots and the bar preview show only the System Monitor component. Visible CPU/GPU/drive models, resource-use measurements, generic mount points and PCI bus locations are deliberate parts of the hardware-monitoring UI. They contain no desktop background, other application windows, account names or notification areas. PNG text/EXIF metadata is checked before inclusion.

The public repository uses a fresh Git history and the owner's GitHub no-reply author identity. Older development commits are excluded because they may carry personal author metadata; that history is retained in a separate private archive. Only this application is published. No other repository's visibility is changed.

The local collector makes no external network requests. The separate version checker contacts the fixed GitHub latest-release API once per 24 hours by default; this can be disabled in the panel. Manual checks are also available, with a 60-second minimum interval. It sends an app-version User-Agent and normal HTTPS request metadata, without credentials or hardware samples. Its local cache stores only version numbers, timestamps and result state. Git code downloads occur for installation and requested updates, including the app-specific Omarchy post-update hook. The SMART/power reader caches contain only measured watts, device-name/temperature pairs or health-warning flags and are not committed.

Installation and updates use the public `xhosting-official/omarchy-system-monitor` repository. The canonical URL is retained for the clean history, so installation instructions and update hooks use the same address. Keep the original development-history archive private.

## Additional local state in 1.3.0

The graph buffer contains up to one hour of bounded readings in memory; locking or restarting clears it. Notification decisions also stay in memory. Desktop notifications can reveal temperatures, block-device names or free-space conditions on screen and are opt-in. The notification daemon controls their own display/retention.

The updated SMART cache contains only timestamps, block-device temperatures and boolean health-warning flags. The optional temperature cache additionally holds a boot identity, CPU model identity, captured ceiling, last confirmed target and confirmation time in a root-owned runtime file. None is added to Git, sent to GitHub or embedded as screenshot metadata. Device selections and thresholds are stored with other local widget preferences.

The 1.4.0 persistent target file, `/etc/omarchy-system-monitor/thermal.json`, is readable/writable by root only. It retains the target, CPU model identity, backend and captured ceiling across boots. It is not committed or uploaded. The GUI reads only the target and persistence state from the protected runtime cache.

## Setup and capability detection

For the approved plan, setup uses configured Omarchy/Arch package sources and the public GitHub repository; selected AUR packages use community sources. Package managers and build recipes have their own network/trust behavior. The wizard does not upload hardware samples, store passwords or write diagnostic reports into the repository. Runtime capability detection inspects local commands, protected files and the certificate store; it is not itself a network request. Explicit notification enablement is stored in the existing local widget preference.
