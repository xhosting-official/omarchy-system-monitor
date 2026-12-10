# Függőségek

[English](DEPENDENCIES.md)

Az 1.3.0 új választható összetevői:

| Összetevő | Feladat |
| --- | --- |
| `libnotify`, `/usr/bin/notify-send` | Helyi értesítések; kezdetben kikapcsolva |
| `power-profiles-daemon`, `/usr/bin/powerprofilesctl` | Az aktív energiaprofil kiolvasása |
| `polkit`, `/usr/bin/pkexec` | Rendszergazdai jóváhagyás a hőfokvezérléshez |
| Root tulajdonú `/usr/bin/ryzenadj` | Támogatott AMD hőfokcélok, működő `--info` kiolvasással; ellenőrizve a 0.19.0 verzióval |
| Kompatibilis `ryzen_smu` kernelmodul és a kernelhez illő fejlécfájlok | A mérési tábla elérése, ha a szigorú memóriavédelem a másik háttéreszközt tiltja; külön telepíthető, nem kötelező a rendszerfigyelőhöz |

A hőfoktelepítő saját elővizsgálata a `./check-dependencies.sh --component thermal`. Python, systemd, polkit és telepítőeszközök kellenek; a RyzenAdj választható, mert az Intel-ág nem használja. Egy program jelenléte még nem bizonyítja a firmware-tábla elérhetőségét. A [hőfokszabályzás leírása](THERMAL.hu.md) tartalmazza a támogatás felderítését és ellenőrzését. A külső csomagokra a saját licencük vonatkozik.

A támogatott asztal az Omarchy Linux Hyprland/Quickshell bővítménykörnyezete. A telepítő és a frissítő **telepítési fájlmódosítás előtt** csak olvasó előzetes ellenőrzést futtat. Kötelező összetevő hibájánál nem nulla kilépési kóddal, csomagjavaslattal leáll. Választható összetevő hiányában az alkalmazás használható, az érintett lehetőség marad elérhetetlen. Az ellenőrző magától nem telepít csomagot vagy illesztőprogramot.

Az alábbi táblázat az ellenőrzött minimumokat tartalmazza: Python 3.10, Omarchy 4.6, Git 2.0, util-linux/lsblk 2.37, Quickshell 0.3.0, Qt Base/Declarative 6.8. Szükségesek az Omarchy indítói, a hyprctl, a jq és a felsorolt coreutils-parancsok is. A btop, a smartctl, az NVIDIA hivatalos illesztőprogramjához való nvidia-smi és a HTTPS-verziókeresés tanúsítványai külön, választható összetevők. AMD/Intel/nouveau használatához nem követel NVIDIA-eszközöket.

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

A Qt-verziót a Qt saját parancsa, szükség esetén az Arch csomagadatbázisa, valamint a declarative csomag adja. Ez kiegészíti a manifestellenőrzést; nem bizonyítja minden hardvermodell vagy illesztőprogram minden érzékelőjének működését. A kernel szenzorainak olvasásához nincs szükség `lm-sensors` Python-csomagra. A CPU-fogyasztás feltétele olvasható RAPL-számláló vagy a dokumentált, támogatott tartalék adatforrás.

Az alábbi parancsok telepítés nélkül is futtathatók. A diagnosztikai jelentés magyarul és angolul érhető el, a munkamenet nyelve vagy a `--language` kapcsoló alapján. A grafikus felület továbbra is 41 saját nyelvi változatot tartalmaz. A csomagjavaslat átnézhető, kézzel futtatható parancs, nem automatikus telepítés.

```bash
./check-dependencies.sh
./check-dependencies.sh --language en
./check-dependencies.sh --language hu
./check-dependencies.sh --json
```

A SMART-telepítő először a Python/Omarchy/systemd meglétét ellenőrzi, külön telepíti a smartmontools csomagot, majd az adatolvasó felrakása előtt ellenőrzi a smartctl verzióját. A fogyasztásolvasó telepítője a Python/coreutils/systemd összetevőket vizsgálja; nem követel GPU-eszközt vagy asztali parancsokat. A tényleges hardvertámogatás és olvasási jogosultság futás közben derül ki. Az előzetes vizsgálat nem olvas SMART-adatot és nem ébreszt fel alvó GPU-t.

A külön olvasók követelményei telepítés nélkül is ellenőrizhetők:

```bash
./check-dependencies.sh --component smart
./check-dependencies.sh --component smart --require-smartctl
./check-dependencies.sh --component power
```
