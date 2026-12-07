# Privacy and publication / Adatvédelem és publikálás

## English

The repository contains only this application, its translations, documentation, tests, installation/update scripts and reviewed panel-only screenshots. It does not contain desktop configuration backups, account credentials, browser profiles, process lists, private notifications, IP addresses, drive serial numbers or raw diagnostic logs.

The four panel screenshots and the bar crop show only the System Monitor component. Visible CPU/GPU/drive models, resource-use measurements, generic mount points and PCI bus locations are deliberate parts of the hardware-monitoring UI. They contain no desktop background, other application windows, account names or notification areas. PNG text/EXIF metadata is checked before inclusion.

The public repository uses a fresh Git history and the owner's GitHub no-reply author identity. Older development commits are excluded because they may carry personal author metadata; that history is retained in a separate private archive. Only this application is published. No other repository's visibility is changed.

The local collector makes no external network requests. The separate version checker contacts the fixed GitHub latest-release API once per 24 hours by default; this can be disabled in the panel. Manual checks are also available, with a 60-second minimum interval. It sends an app-version User-Agent and normal HTTPS request metadata, without credentials or hardware samples. Its local cache stores only version numbers, timestamps and result state. Git code downloads occur for installation and requested updates, including the app-specific Omarchy post-update hook. The privileged helper caches contain only measured watts or device-name/temperature pairs and are not committed.

Installation and updates use the public `xhosting-official/omarchy-system-monitor` repository. The canonical URL is retained for the clean history, so installation instructions and update hooks use the same address. Keep the original development-history archive private.

## Magyar

A tároló csak ezt az alkalmazást, a fordításait, dokumentációját, tesztjeit, telepítő- és frissítőfájljait, valamint az ellenőrzött panelképeket tartalmazza. Asztali beállításmentés, belépési adat, böngészőprofil, folyamatlista, privát értesítés, IP-cím, lemezsorozatszám vagy nyers diagnosztikai napló nincs benne.

A négy panelkép és a felső sáv kivágása kizárólag a rendszerfigyelő komponensét mutatja. A látható CPU-/GPU-/lemeztípusok, kihasználtsági értékek, általános csatolási pontok és PCI-helyek a rendszerfigyelő szándékosan megjelenített adatai. Háttérkép, más alkalmazásablak, fióknév vagy értesítési terület nem látható. A PNG szöveges és EXIF-metaadatait feltöltés előtt ellenőrizzük.

A nyilvános tároló tiszta Git-előzményt és a tulajdonos GitHub no-reply szerzői azonosítóját használja. A régebbi fejlesztői commitok kimaradnak, mert személyes szerzői adatokat tartalmazhatnak; azokat külön privát archívum őrzi. Kizárólag ez az alkalmazás kerül nyilvánosságra. Más tároló láthatósága nem változik.

A helyi adatgyűjtő nem küld külső hálózati kéréseket. A külön verziókereső alapértelmezésben 24 óránként éri el a GitHub rögzített kiadási végpontját; ez a panelen kikapcsolható. Kézi keresés is használható, legalább 60 másodperces hálózati szünettel. Csak az alkalmazás verzióját tartalmazó User-Agentet és a szokásos HTTPS-kérés adatait küldi, hitelesítési adat és hardvermérés nélkül. A helyi gyorsítótár csak verziószámot, időbélyeget és eredményállapotot tárol. Git-kódletöltés telepítéskor és kért frissítéskor történik, beleértve az alkalmazáshoz tartozó Omarchy post-update hookot. A rendszerszintű segédek gyorsítótára csak mért wattértékeket vagy eszköznév–hőfok párokat tárol; ezek nem kerülnek Gitbe.

A telepítés és a frissítés a nyilvános `xhosting-official/omarchy-system-monitor` tárolót használja. A tiszta előzmény az eredeti címet kapja, így a telepítési leírás és a frissítési hook ugyanoda mutat. Az eredeti fejlesztői előzmény archívuma maradjon privát.
