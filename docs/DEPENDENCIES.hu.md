# Függőségek

[English](DEPENDENCIES.md) · [Dokumentáció](README.hu.md) · [Főoldal](../README.hu.md)

Az **1.5.0** telepítője jóváhagyás után pótolja a hiányzó, ismert hivatalos csomagokat. A `./check-dependencies.sh` továbbra is csak olvasó diagnosztika; a normál frissítő sem telepít csendben csomagot. [Teljes telepítési útmutató](INSTALL.hu.md).

## Kötelező alapok

Támogatott Omarchy Quickshell-környezet szükséges. A hiányzó csomag telepíthető a terv jóváhagyásával; túl régi rendszerösszetevő vagy hiányzó Omarchy-felület esetén előbb az Omarchy frissítése/javítása kell. A telepítő nem telepít teljes asztali környezetet és nem próbál régi rendszert az alapösszetevők egyenkénti frissítésével javítani. Az ismert csomagnevek rögzített listából származnak.

| Összetevő | Ellenőrzött követelmény | Szerepe |
| --- | --- | --- |
| Python | `/usr/bin/python3` ≥ 3.10 | Adatgyűjtők és előzetes ellenőrzés; csak a szabványos könyvtárat használja, nincs pip-függőség |
| Omarchy | ≥ 4.6 | Támogatott bővítmény-, sáv-, hook- és újraindítási felületek |
| Git | ≥ 2.0 | Git-alapú telepítés és frissítés |
| util-linux | `lsblk` ≥ 2.37 | Blokkeszközök felderítése JSON-formátumban, MOUNTPOINTS-adatokkal |
| Quickshell | ≥ 0.3.0 | A panel és a közös szolgáltatás futtatása |
| Qt | Base és declarative ≥ 6.8 | Qt Quick és ablakon belüli legördülő menü |
| Omarchy-parancsok | `omarchy-shell`, `hyprctl`, `jq`, terminál- és TUI-indítók | Natív integráció |
| GNU coreutils | install, mkdir, cp, mv, date, dirname | Telepítés és mentés |
| Választható btop | Elérhető parancs | Részletes folyamatfigyelő |
| Választható smartmontools | `smartctl` ≥ 7.0 | ATA-/USB-meghajtók SMART-hőfoka JSON-formátumban |
| Választható NVIDIA-eszközök | Az illesztőprogramhoz való `nvidia-smi` | Hivatalos NVIDIA-illesztőprogram mérései; AMD/Intel/nouveau esetén nem szükséges |
| Választható HTTPS-tanúsítványok | Működő Python SSL-tanúsítványtár | GitHub-verziókeresés |

## Választható funkciók

| Extra | Szükséges összetevő | Telepítőbeli kezelés |
| --- | --- | --- |
| Meghajtóhőfok/SMART | smartmontools ≥ 7.0 és a saját olvasó | Külön választás; hivatalos csomag és rendszerszintű segéd |
| CPU-fogyasztás | Elérhető RAPL-felület és szükség esetén a saját olvasó | Csak olvasó rendszerszintű segéd; a támogatott APU-tartalékforrás nélküle is működhet |
| CPU-hőfokcél | polkit, saját vezérlő és támogatott hardveres felület | Külön választás és rendszergazdai jóváhagyás |
| AMD-hőfokvezérlés | RyzenAdj; bizonyos gépeken ryzen_smu és a futó kernelhez illő fejléc | A RyzenAdj szükség esetén jelzett AUR-csomag; a hiányzó base-devel/yay összeállítási támogatás hivatalos csomagként kerül a tervbe; az SMU-modul külön jóváhagyást igényel |
| Részletes folyamatfigyelő | btop | Külön választható hivatalos csomag |
| Értesítések | libnotify / notify-send | Külön választás; telepítés után az értesítési beállítás is bekapcsol |
| HTTPS-verziókeresés | Python SSL és megbízható tanúsítványtár | A hiányzó ca-certificates csomag a jóváhagyandó terv része |
| Energiaprofil kijelzése | Már elérhető powerprofilesctl | Csak kiolvasás; más profilkezelőt nem cserél automatikusan |
| Hivatalos NVIDIA-driver adatai | A meglévő driverhez illő nvidia-smi | Nem telepít automatikusan GPU-illesztőprogramot; AMD/Intel/nouveau esetén nem követeli meg |

A csomag jelenléte nem bizonyít hardveres visszaolvasást vagy szenzortámogatást. A CPU-hőfokcélhoz a védett vezérlő friss visszaolvasása és gyári plafon is szükséges. Az SMU-telepítés a fejléc telepítése után ellenőrzi a futó kernelhez való illeszkedést, és nem tölt be modult hiányzó illeszkedésnél. [Hőfokvezérlés és korlátok](THERMAL.hu.md).

## Elérhetőség a felületen

A gyűjtő körülbelül tíz másodpercenként ellenőrzi a programokat, a védett segéd meglétét és a szükséges HTTPS-bizalmat. A hiányzó értesítési/btop-/SMART-/hőfok-/HTTPS-feltételhez tartozó vezérlő nem indít működésképtelen műveletet. A nem használható mért fogyasztás mezője nem kapcsolható be; egy korábban bekapcsolt mező továbbra is elrejthető. A később telepített összetevőket újraindítás nélkül felismeri. A szolgáltatás a grafikus felülettől függetlenül is tiltja a hiányzó előfeltételű értesítést és hőfokműveletet.

Utólag: **Beállítások → Általános → Extrák telepítése**, illetve `./install.sh --extras`. A saját extraválasztó a normál Git-alapú telepítésben érhető el. [Hozzáadás később](INSTALL.hu.md#extrák-hozzáadása-később).

## Csak olvasó ellenőrzés

```bash
./check-dependencies.sh --language hu
./check-dependencies.sh --language en
./check-dependencies.sh --json
./check-dependencies.sh --component smart --require-smartctl
./check-dependencies.sh --component power
./check-dependencies.sh --component thermal
./install.sh --dry-run --features smart,power --language hu
```

A jelentés magyar vagy angol, a varázsló saját nyelvi szövegeket használ. A grafikus alkalmazás továbbra is 41 saját nyelvi változatot tartalmaz. Nincs pip-/npm-függőség. A hardverforrások és a ténylegesen ellenőrzött gépek a [kompatibilitási leírásban](COMPATIBILITY.hu.md) szerepelnek. A külső csomagokra saját licencük és bizalmi feltételeik vonatkoznak.
