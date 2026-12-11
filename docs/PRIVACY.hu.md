# Adatvédelem és publikálás

[English](PRIVACY.md) · [Dokumentáció](README.hu.md) · [Főoldal](../README.hu.md)

A tároló csak ezt az alkalmazást, a fordításait, dokumentációját, tesztjeit, telepítő- és frissítőfájljait, valamint az ellenőrzött panelképeket tartalmazza. Asztali beállításmentés, belépési adat, böngészőprofil, folyamatlista, privát értesítés, IP-cím, lemezsorozatszám vagy nyers diagnosztikai napló nincs benne.

A panel-/beállításképek és a sáv előnézete kizárólag a rendszerfigyelő komponensét mutatja. A látható CPU-/GPU-/lemeztípusok, kihasználtsági értékek, általános csatolási pontok és PCI-helyek a rendszerfigyelő szándékosan megjelenített adatai. Háttérkép, más alkalmazásablak, fióknév vagy értesítési terület nem látható. A PNG szöveges és EXIF-metaadatait feltöltés előtt ellenőrizzük.

A nyilvános tároló tiszta Git-előzményt és a tulajdonos GitHub no-reply szerzői azonosítóját használja. A régebbi fejlesztői commitok kimaradnak, mert személyes szerzői adatokat tartalmazhatnak; azokat külön privát archívum őrzi. Kizárólag ez az alkalmazás kerül nyilvánosságra. Más tároló láthatósága nem változik.

A helyi adatgyűjtő nem küld külső hálózati kéréseket. A külön verziókereső alapértelmezésben 24 óránként éri el a GitHub rögzített kiadási végpontját; ez a panelen kikapcsolható. Kézi keresés is használható, legalább 60 másodperces hálózati szünettel. Csak az alkalmazás verzióját tartalmazó User-Agentet és a szokásos HTTPS-kérés adatait küldi, hitelesítési adat és hardvermérés nélkül. A helyi gyorsítótár csak verziószámot, időbélyeget és eredményállapotot tárol. Git-kódletöltés telepítéskor és kért frissítéskor történik, beleértve az alkalmazáshoz tartozó Omarchy post-update hookot. A SMART-/fogyasztásolvasó gyorsítótára csak mért wattértékeket, eszköznév–hőfok párokat és állapotjelzéseket tárol; ezek nem kerülnek Gitbe.

A telepítés és a frissítés a nyilvános `xhosting-official/omarchy-system-monitor` tárolót használja. A tiszta előzmény az eredeti címet kapja, így a telepítési leírás és a frissítési hook ugyanoda mutat. Az eredeti fejlesztői előzmény archívuma maradjon privát.

## Az 1.3.0 további helyi adatai

A grafikonpuffer legfeljebb egy óra korlátozott méretű mérési adata, csak memóriában; zároláskor és újraindításkor törlődik. Az értesítési döntések is memóriában maradnak. A külön bekapcsolható asztali értesítések hőfokot, blokkeszköznevet vagy szabadhelyhiányt jeleníthetnek meg a képernyőn. Saját megjelenítésüket és megőrzésüket az értesítési szolgáltatás kezeli.

A friss SMART-gyorsítótár csak időbélyeget, blokkeszköz-hőfokot és logikai figyelmeztető jelzést tartalmaz. A külön hőfokgyorsítótár egy root tulajdonú futásidejű fájlban az adott rendszerindítás azonosítóját, a CPU típusazonosítóját, a rögzített plafont, az utoljára ellenőrzött célt és időpontját is tárolja. Ezek nem kerülnek Gitbe, GitHubra vagy képmetaadatba. Az eszközválasztás és a küszöbértékek a widget többi helyi beállítása mellé mentődnek.

Az 1.4.0 tartós hőfokbeállítása a `/etc/omarchy-system-monitor/thermal.json` fájlban root számára írható és olvasható. A célértéket, CPU-típusazonosítót, háttéreszközt és a mentéskori plafont tartalmazza; a rendszerindítások között megmarad. Nem kerül Gitbe vagy hálózatra. A felület csak a védett futásidejű másolat célértékét és mentési állapotát olvassa.

## Telepítő és elérhetőség-felismerés

A varázsló a jóváhagyott tervhez az Omarchy/Arch csomagforrásait és a nyilvános GitHub-tárolót, kijelölt AUR-csomagnál a közösségi forrásokat használja. A csomagkezelők és összeállítási leírások saját hálózati/bizalmi viselkedéssel rendelkeznek. A varázsló nem küld hardvermintát, nem tárol jelszót és nem ment diagnosztikai jelentést a tárolóba. A futás közbeni elérhetőség-ellenőrzés helyi parancsokat, védett fájlokat és a tanúsítványtárat vizsgálja; önmagában nem hálózati lekérdezés. Az értesítés kifejezett választása a meglévő helyi widgetbeállításban mentődik.
