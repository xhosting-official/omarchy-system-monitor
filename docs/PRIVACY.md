# Privacy and publication / Adatvédelem és publikálás

## English

The repository contains only this application, its translations, documentation, tests, installation/update scripts and reviewed panel-only screenshots. It does not contain desktop configuration backups, account credentials, browser profiles, process lists, private notifications, IP addresses, drive serial numbers or raw diagnostic logs.

The four local-machine screenshots show only the System Monitor component. Visible CPU/GPU/drive models, resource-use measurements, generic mount points and PCI bus locations are deliberate parts of the hardware-monitoring UI. They contain no desktop background, other application windows, account names or notification areas. PNG text/EXIF metadata is checked before inclusion.

The public-release export uses a fresh Git history and the owner's GitHub no-reply author identity. Older private development commits are not included because they may carry personal author metadata. The existing private development repository retains that older history: do not make it public by simply changing its visibility. Publish the fresh-history export as a new repository instead. Publishing this application must not change any other repository's visibility.

The local collector makes no external network requests. GitHub is contacted only for installation and requested updates, including the app-specific Omarchy post-update hook. The privileged helper caches contain only measured watts or device-name/temperature pairs and are not committed.

Installation and updates currently use the canonical `xhosting-official/omarchy-system-monitor` URL. A future publication must keep that URL for the clean repository, or update the installer, hook and documentation together if a different repository name is chosen. Keep any archive of the original development history private.

## Magyar

A tároló csak ezt az alkalmazást, a fordításait, dokumentációját, tesztjeit, telepítő- és frissítőfájljait, valamint az ellenőrzött panelképeket tartalmazza. Asztali beállításmentés, belépési adat, böngészőprofil, folyamatlista, privát értesítés, IP-cím, lemezsorozatszám vagy nyers diagnosztikai napló nincs benne.

A négy, helyi gépen készült kép kizárólag a rendszerfigyelő komponensét mutatja. A látható CPU-/GPU-/lemeztípusok, kihasználtsági értékek, általános csatolási pontok és PCI-helyek a rendszerfigyelő szándékosan megjelenített adatai. Háttérkép, más alkalmazásablak, fióknév vagy értesítési terület nem látható. A PNG szöveges és EXIF-metaadatait feltöltés előtt ellenőrizzük.

A nyilvános kiadási export tiszta Git-előzményt és a tulajdonos GitHub no-reply szerzői azonosítóját használja. A régebbi privát fejlesztői commitok nem részei, mert személyes szerzői adatokat tartalmazhatnak. A jelenlegi privát fejlesztői tároló őrzi a régi előzményt: a láthatóság egyszerű átállításával ne tedd nyilvánossá. Helyette a tiszta előzményű exportot publikáld új tárolóként. Ennek az alkalmazásnak a publikálása más tároló láthatóságát nem módosíthatja.

A helyi adatgyűjtő nem küld külső hálózati kéréseket. A GitHubot csak telepítéskor és kért frissítéskor éri el, beleértve az alkalmazáshoz tartozó Omarchy post-update hookot. A rendszerszintű segédek gyorsítótára csak mért wattértékeket vagy eszköznév–hőfok párokat tárol; ezek nem kerülnek Gitbe.

A telepítés és a frissítés jelenleg az `xhosting-official/omarchy-system-monitor` címet használja. Későbbi publikáláskor ezt a címet a tiszta tárolóhoz kell megtartani; eltérő név választásakor a telepítő, a hook és a dokumentáció címeit együtt kell átírni. Az eredeti fejlesztői előzmény archívuma maradjon privát.
