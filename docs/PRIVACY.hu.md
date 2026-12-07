# Adatvédelem és publikálás

[English](PRIVACY.md)

A tároló csak ezt az alkalmazást, a fordításait, dokumentációját, tesztjeit, telepítő- és frissítőfájljait, valamint az ellenőrzött panelképeket tartalmazza. Asztali beállításmentés, belépési adat, böngészőprofil, folyamatlista, privát értesítés, IP-cím, lemezsorozatszám vagy nyers diagnosztikai napló nincs benne.

A négy panelkép és a felső sáv kivágása kizárólag a rendszerfigyelő komponensét mutatja. A látható CPU-/GPU-/lemeztípusok, kihasználtsági értékek, általános csatolási pontok és PCI-helyek a rendszerfigyelő szándékosan megjelenített adatai. Háttérkép, más alkalmazásablak, fióknév vagy értesítési terület nem látható. A PNG szöveges és EXIF-metaadatait feltöltés előtt ellenőrizzük.

A nyilvános tároló tiszta Git-előzményt és a tulajdonos GitHub no-reply szerzői azonosítóját használja. A régebbi fejlesztői commitok kimaradnak, mert személyes szerzői adatokat tartalmazhatnak; azokat külön privát archívum őrzi. Kizárólag ez az alkalmazás kerül nyilvánosságra. Más tároló láthatósága nem változik.

A helyi adatgyűjtő nem küld külső hálózati kéréseket. A külön verziókereső alapértelmezésben 24 óránként éri el a GitHub rögzített kiadási végpontját; ez a panelen kikapcsolható. Kézi keresés is használható, legalább 60 másodperces hálózati szünettel. Csak az alkalmazás verzióját tartalmazó User-Agentet és a szokásos HTTPS-kérés adatait küldi, hitelesítési adat és hardvermérés nélkül. A helyi gyorsítótár csak verziószámot, időbélyeget és eredményállapotot tárol. Git-kódletöltés telepítéskor és kért frissítéskor történik, beleértve az alkalmazáshoz tartozó Omarchy post-update hookot. A rendszerszintű segédek gyorsítótára csak mért wattértékeket vagy eszköznév–hőfok párokat tárol; ezek nem kerülnek Gitbe.

A telepítés és a frissítés a nyilvános `xhosting-official/omarchy-system-monitor` tárolót használja. A tiszta előzmény az eredeti címet kapja, így a telepítési leírás és a frissítési hook ugyanoda mutat. Az eredeti fejlesztői előzmény archívuma maradjon privát.
