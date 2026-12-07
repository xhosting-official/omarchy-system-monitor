# Privacy and publication

[Magyar](PRIVACY.hu.md)

The repository contains only this application, its translations, documentation, tests, installation/update scripts and reviewed panel-only screenshots. It does not contain desktop configuration backups, account credentials, browser profiles, process lists, private notifications, IP addresses, drive serial numbers or raw diagnostic logs.

The four panel screenshots and the bar crop show only the System Monitor component. Visible CPU/GPU/drive models, resource-use measurements, generic mount points and PCI bus locations are deliberate parts of the hardware-monitoring UI. They contain no desktop background, other application windows, account names or notification areas. PNG text/EXIF metadata is checked before inclusion.

The public repository uses a fresh Git history and the owner's GitHub no-reply author identity. Older development commits are excluded because they may carry personal author metadata; that history is retained in a separate private archive. Only this application is published. No other repository's visibility is changed.

The local collector makes no external network requests. The separate version checker contacts the fixed GitHub latest-release API once per 24 hours by default; this can be disabled in the panel. Manual checks are also available, with a 60-second minimum interval. It sends an app-version User-Agent and normal HTTPS request metadata, without credentials or hardware samples. Its local cache stores only version numbers, timestamps and result state. Git code downloads occur for installation and requested updates, including the app-specific Omarchy post-update hook. The privileged helper caches contain only measured watts or device-name/temperature pairs and are not committed.

Installation and updates use the public `xhosting-official/omarchy-system-monitor` repository. The canonical URL is retained for the clean history, so installation instructions and update hooks use the same address. Keep the original development-history archive private.
