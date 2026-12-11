# Hibaelhárítás

[English](TROUBLESHOOTING.md) · [Dokumentáció](README.hu.md) · [Főoldal](../README.hu.md)

## A telepítés el sem indul

Csak olvasó jelentés vagy előnézet:

```bash
./check-dependencies.sh --language hu
./install.sh --dry-run --language hu
```

A hiányzó hivatalos csomagok a varázsló újraindításával és a terv jóváhagyásával pótolhatók. Túl régi kötelező rendszerösszetevőnél előbb `omarchy update` kell. Sikertelen letöltésnél állítsd helyre a hálózatot vagy oldd meg a csomagkezelő által jelzett hibát, majd próbáld újra. Helyreállításként a telepítő nem dob el helyi Git-módosítást és nem távolít el automatikusan csomagokat. [Telepítés és helyreállítás](INSTALL.hu.md).

## Egy extra vezérlője letiltott

**Beállítások → Általános → Extrák telepítése**: válaszd ki a funkciót, majd hagyd jóvá a tervet. Terminálból ugyanez:

```bash
~/.config/omarchy/plugins/xhosting.system-monitor/install.sh --extras
```

Várj néhány másodpercet az elérhetőség felismerésére. Az értesítéshez libnotify, a btophoz a programja, a SMART-hoz smartmontools és a telepített olvasó, a CPU-hőfokcélhoz a védett segéd, a jóváhagyási eszköz és támogatott háttéreszköz kell. A HTTPS-verziókeresés érvényes Python-/rendszertanúsítványtárat igényel. Csomagtelepítés nem ad hozzá olyan érzékelőt, amelyet a hardver/illesztőprogram nem biztosít.

Ha maga az extratelepítő gombja sem használható, fejlesztői kézi másolat vagy hiányos munkapéldány lehet telepítve. Teljes, aktuális munkapéldányból futtasd a `./install.sh` parancsot. A szokásos Git-alapú telepítés tartalmazza az indítót.

## Hiányzó GPU- vagy CPU-adat

A `—` hiányzó adatot jelent, nem nullát. CPU-fogyasztáshoz olvasható RAPL-energiaszámláló vagy dokumentált, támogatott APU-tartalékforrás kell. A fogyasztásolvasó extrát csak biztosított RAPL-felületnél válaszd. NVIDIA-nál a meglévő illesztőprogramhoz való `nvidia-smi` működését ellenőrizd; ne telepíts véletlenszerű NVIDIA-csomagot a jelenlegi driver fölé. Az AMD-/Intel-/általános DRM-adatok driverenként eltérhetnek. [Kompatibilitás és tényleges teszthatárok](COMPATIBILITY.hu.md).

Az órajel és a kihasználtság mást mér: a CPU a mintavételi időszak kis részében magas órajelen is dolgozhat. [CPU-magyarázat](../README.hu.md#cpu-terhelés-és-órajel).

## Hiányzó meghajtóhőfok vagy SMART-állapot

```bash
systemctl status omarchy-system-monitor-smart.timer
```

A SMART extra kiválasztása telepíti/frissíti az olvasót. Az NVMe kernelhőfoka nélküle is működhet. Az ATA-/USB-továbbítás a meghajtótól és a háztól függ. Alvó, nem támogatott vagy elavult mérés ismeretlen marad; a rendszerfigyelő nem csatol fel lemezt és nem indít öntesztet. A figyelmeztetés hiánya nem jelent hibátlan meghajtót.

## A CPU-hőfokcél nem elérhető vagy ébredés után megváltozott

**Beállítások → CPU °C**. Hiányzó feltételnél az **Extrák telepítése** használható. Egy csomag önmagában nem igazolja a hardvertámogatást: a védett segédnek gyári plafon, támogatott felület és sikeres visszaolvasás kell. Kompatibilis AMD-n sikertelen kiolvasás után a varázsló külön felajánlhatja az SMU-modult. [Határok, jóváhagyás, induláskori mentés és visszaállítás](THERMAL.hu.md).

A jóváhagyott mentett cél rendszerindításkor, az aktuális határokon belül alkalmazódik. Később a firmware vagy más program felülírhatja. A rendszerfigyelő nem írja folyamatosan felül a firmware döntését, és nem alkalmazza újra automatikusan ébredéskor. Az ellenőrzőgomb újra kiolvassa a célt. A cél nem garantálja a hőmérsékleti túllendülés teljes hiányát.

## Sikertelen frissítés vagy láthatóan régi felület

**Beállítások → Frissítés → Frissítés**, vagy:

```bash
~/.config/omarchy/plugins/xhosting.system-monitor/update.sh --reload
```

Ha az Omarchy megtagadja a felület újraindítását, előbb oldd fel a képernyőzárat. A telepített Git-munkapéldány módosítása megakaszthatja az előretekeréses frissítést; fejlesztéshez külön munkapéldányt használj. A frissítő nem cserél root tulajdonú segédet: ezeket újra ki kell jelölni az extraválasztóban. Offline vagy korlátozott verziókeresés hibát jelez; egy korábban ismert új kiadás jelzése megmaradhat.

## A sávelem nem látható

```bash
omarchy plugin validate ~/.config/omarchy/plugins/xhosting.system-monitor
omarchy-shell shell reloadPlugins
omarchy bar put xhosting.system-monitor --section right --index 0
```

Az utolsó parancs kifejezetten a jobb oldali sávrész elejére helyezi a widgetet. Ha a sima bővítmény-újratöltés mellett régi lefordított komponens marad, az alkalmazás frissítőjének `--reload` kapcsolója használható.

## Hibajelzés

Add meg az alkalmazás verzióját, az Omarchy/Hyprland/Quickshell/Qt verzióját, a hardver típusát, az érintett funkciót és egy rövid reprodukciót. Megosztás előtt nézd át a képet és a diagnosztikai szöveget privát adatok után. Ne tölts fel teljes asztali beállítást, belépési adatot vagy nyers rendszernaplót. [Közreműködés](../CONTRIBUTING.hu.md) · [Adatvédelem](PRIVACY.hu.md) · [Privát sérülékenység-bejelentés](../SECURITY.hu.md).
