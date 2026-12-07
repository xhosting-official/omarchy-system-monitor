# Dependencies / Függőségek

## English

The supported desktop is Omarchy Linux with its Hyprland/Quickshell plugin host. The installer and updater run a read-only preflight **before making installation changes**. Required failures stop the operation with a nonzero exit code and package hints. Optional failures allow the monitor to run with the corresponding feature unavailable. The checker never installs drivers or packages by itself.

| Component | Enforced requirement | Purpose |
| --- | --- | --- |
| Python | `/usr/bin/python3` ≥ 3.10 | Collectors and preflight; standard library only, no pip dependencies |
| Omarchy | ≥ 4.6 | Supported plugin, bar, hook and restart APIs |
| Git | ≥ 2.0 | Git-managed installation/update |
| util-linux | `lsblk` ≥ 2.37 | JSON block-device discovery including MOUNTPOINTS |
| Quickshell | ≥ 0.3.0 | Panel and shared service host |
| Qt | Base and declarative ≥ 6.8 | Qt Quick and in-window ComboBox popup |
| Omarchy tools | `omarchy-shell`, `hyprctl`, `jq`, terminal/TUI launchers | Native integration |
| GNU coreutils | install, mkdir, cp, mv, date, dirname | Installation and backups |
| Optional btop | command available | Detailed activity view |
| Optional smartmontools | `smartctl` ≥ 7.0 | ATA/USB SMART temperature JSON |
| Optional NVIDIA tools | `nvidia-smi` with the matching NVIDIA driver | Official-driver GPU metrics; not required for AMD/Intel/nouveau |
| Optional HTTPS trust | Working Python SSL CA store | GitHub version checks |

Qt versions are obtained from Qt's own version tool, with an Arch package fallback, and the declarative package. These checks complement manifest validation; they do not prove every hardware model or driver exposes every sensor. Kernel sysfs sensors need no `lm-sensors` Python package. CPU power needs readable RAPL counters or the documented supported fallback.

```bash
./check-dependencies.sh
./check-dependencies.sh --language en
./check-dependencies.sh --language hu
./check-dependencies.sh --json
```

The diagnostic report is available in Hungarian/English, chosen from the session locale or explicitly; the graphical interface still has 41 own language catalogs. A package hint is a command to review and run, not an automatic installation.

The SMART installer checks Python/Omarchy/systemd first, explicitly installs smartmontools, then verifies smartctl before installing its reader. The power-reader installer checks Python/coreutils/systemd, without requiring an active GPU or desktop tools. Hardware support and permissions remain runtime conditions. Preflight does not query SMART or wake sleeping GPUs.

To inspect an optional helper's requirements without installing anything:

```bash
./check-dependencies.sh --component smart
./check-dependencies.sh --component smart --require-smartctl
./check-dependencies.sh --component power
```

## Magyar

A támogatott asztal az Omarchy Linux Hyprland/Quickshell bővítménykörnyezete. A telepítő és a frissítő **telepítési fájlmódosítás előtt** csak olvasó előzetes ellenőrzést futtat. Kötelező összetevő hibájánál nem nulla kilépési kóddal, csomagjavaslattal leáll. Választható összetevő hiányában az alkalmazás használható, az érintett lehetőség marad elérhetetlen. Az ellenőrző magától nem telepít csomagot vagy illesztőprogramot.

A fenti táblázat az ellenőrzött minimumokat tartalmazza: Python 3.10, Omarchy 4.6, Git 2.0, util-linux/lsblk 2.37, Quickshell 0.3.0, Qt Base/Declarative 6.8. Szükségesek az Omarchy indítói, a hyprctl, a jq és a felsorolt coreutils-parancsok is. A btop, a smartctl, az NVIDIA hivatalos illesztőprogramjához való nvidia-smi és a HTTPS-verziókeresés tanúsítványai külön, választható összetevők. AMD/Intel/nouveau használatához nem követel NVIDIA-eszközöket.

A Qt-verziót a Qt saját parancsa, szükség esetén az Arch csomagadatbázisa, valamint a declarative csomag adja. Ez kiegészíti a manifestellenőrzést; nem bizonyítja minden hardvermodell vagy illesztőprogram minden érzékelőjének működését. A kernel szenzorainak olvasásához nincs szükség `lm-sensors` Python-csomagra. A CPU-fogyasztás feltétele olvasható RAPL-számláló vagy a dokumentált, támogatott tartalék adatforrás.

A fenti parancsok telepítés nélkül is futtathatók. A diagnosztikai jelentés magyarul és angolul érhető el, a munkamenet nyelve vagy a `--language` kapcsoló alapján. A grafikus felület továbbra is 41 saját nyelvi változatot tartalmaz. A csomagjavaslat átnézhető, kézzel futtatható parancs, nem automatikus telepítés.

A SMART-telepítő először a Python/Omarchy/systemd meglétét ellenőrzi, külön telepíti a smartmontools csomagot, majd az adatolvasó felrakása előtt ellenőrzi a smartctl verzióját. A fogyasztásolvasó telepítője a Python/coreutils/systemd összetevőket vizsgálja; nem követel GPU-eszközt vagy asztali parancsokat. A tényleges hardvertámogatás és olvasási jogosultság futás közben derül ki. Az előzetes vizsgálat nem olvas SMART-adatot és nem ébreszt fel alvó GPU-t.
