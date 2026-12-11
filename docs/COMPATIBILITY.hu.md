# Kompatibilitás

[English](COMPATIBILITY.md) · [Dokumentáció](README.hu.md) · [Főoldal](../README.hu.md)

## Célkörnyezet

Közösségi bővítmény az **Omarchy Linux Quickshell-alapú sávjához**. A [hivatalos Omarchy-asztal](https://omarchy.org/manual/) **Hyprlandot** használ. A natív működést **Omarchy 4.6.0-1, Hyprland 0.57.2, Quickshell 0.3.2.r7.g2b4501a-15 és Qt 6.12.1** környezetben ellenőriztük. A Sway, Niri, KDE és GNOME önmagában nem biztosítja ezt az Omarchy-bővítménykörnyezetet; ezekre nem állítunk natív kompatibilitást. Az önálló adatgyűjtő ablakkezelőtől független.

## Hardveres adatforrások

További tesztverziók: **Linux 7.3.6-11-omarchy · Python 3.14.10 · smartmontools 7.5**. A tesztgép három kijelzőt használ.

| Hardver | Adatforrás | Ellenőrzés |
| --- | --- | --- |
| CPU-terhelés, fizikai magok, SMT | Linux `/proc/stat` és CPU-topológia | AMD Ryzen 7 7840HS, 8 mag / 16 szál; több processzorcsomagot és menet közben megjelenő CPU-t vizsgáló tesztadatok |
| CPU-órajel | cpufreq hardverhatárok és aktuális órajel; `/proc/cpuinfo` tartalék | Valós, 419 MHz–5,14 GHz jelentett határ és 8 fizikai mag órajele; adatforrási sorrendtesztek |
| CPU-hőfok | `k10temp`, `coretemp`, `zenpower` hwmon | `k10temp` a tesztgépen |
| CPU-fogyasztás | RAPL-csomag- és magenergia különbsége; jelölt AMD APU PPT tartalék | Valós csomag- és magmérések; számláló-átfordulási tesztek |
| NVIDIA hivatalos vagy nyílt kernelillesztőprogram | `nvidia-smi`: terhelés, hőfok, órajelek, memória, fogyasztás | GeForce RTX 4060 Laptop GPU, NVIDIA felhasználói összetevők 620.73.04 |
| AMD Radeon | hwmon és DRM sysfs | Radeon 780M / Phoenix integrált GPU, Mesa 26.3.1 |
| Intel GPU | DRM sysfs és szabványos DRM-kliens-fdinfo | Mesterséges Intel-sysfs- és i915-fdinfo-tesztadatok; fizikai Intel GPU nem állt rendelkezésre |
| Más DRM-eszközök, köztük nouveau | Illesztőprogram által biztosított sysfs és szabványos fdinfo | Általános és hiányzó adatú tesztesetek; az elérhető mezők illesztőprogramonként eltérnek |
| NVMe SSD | Kernel-hwmon és blokkeszköz-statisztika | Samsung MZAL81T0HFLB és WD_BLACK SN850X |
| SATA-/USB-HDD | Blokkeszköz-statisztika; külön telepíthető SMART-hőfokolvasó | USB-n csatlakozó WD 20 TB HDD, SMART-továbbítás |
| RAM, lapozóterület, hálózat | Szabványos Linux `/proc`-/sysfs-számlálók | Valós helyi mérések, kapcsolat nélküli és számláló-nullázási tesztek |

A DRM-fdinfo olvasás a [kernel szabványos felületét](https://docs.kernel.org/gpu/drm-usage-stats.html) követi. Az osztott klienseket egyszer számolja, és figyelembe veszi a motorok kapacitását. Csak az aktuális felhasználó számára olvasható klienseket látja, ezért a `DRM clients` jelölés részleges motorhasználati mérés, nem feltétlenül a teljes gép GPU-terhelése. A hiányzó adat helyén `—` marad. Legfeljebb 16 GPU előzményeit kezeli, eszközönként külön azonosítóval és grafikonnal.

Ha a hardver vagy a Linux-illesztőprogram nem szolgáltat hőfokot, órajelet vagy fogyasztást, a program sem tud valós értéket megjeleníteni. A támogatott adatforrás nem jelenti minden CPU-/GPU-modell fizikai kipróbálását. A tényleges ellenőrzéseket a [ellenőrzési leírás](TESTING.hu.md) sorolja fel.

## Az 1.3.0 kiegészítései

Az energiaprofil csak olvasó `powerprofilesctl` lekérdezésből származik, egyértelmű ismeretlen tartalékállapottal. Friss CPU-hőkorlátozási esemény csak ott érhető el, ahol a Linux közli a `core_throttle_count` számlálót. A Ryzen tesztgép ezt nem adja meg, ezért következtetett hőkorlátozás helyett nem elérhető jelzés látszik. Az értesítéseket és hosszabb előzményt a közös QML-szolgáltatás kezeli.

A felsorolt 7840HS gépen az opcionális Ryzen-vezérlő valódi próbája RyzenAdj 0.19.0 és `ryzen_smu-dkms-git` 191.d298366-1 mellett sikerült: a hőfokcél 100 → 95 → 100 °C-ra változott, visszaellenőrizve. A Phoenix eszközhöz illő automatikus PCI-modulbetöltési azonosítót is ellenőriztük. Intel hőfokírás csak ismert, elérhető TCC-eltolási interfésszel és kiolvasható `coretemp` kritikus határral működhet; ez az ág csak tesztadatokkal lett ellenőrizve. Igazolt plafon nélküli más modelleken az írás tiltott, a szokásos mérés továbbra is működik. Részletek a [hőfokvezérlés támogatásáról és telepítéséről](THERMAL.hu.md).

## Az 1.4.0 ellenőrzése

Ugyanezen a Ryzen gépen a mentett 95 °C-os célt a valódi indulási szolgáltatás is alkalmazta, majd a próba visszaállította a korábbi 100 °C-os célt és mentési állapotot. A teljes gép újraindítása nem része ennek a próbának. Az új rendszerindítást és a csökkent gyári vagy firmware-plafont külön tesztadatok ellenőrzik.

## Az 1.5.0 telepítője

A varázsló a támogatott Omarchy-környezet hiányzó csomagjait pótolja jóváhagyás után. A RAPL-extra csak a saját olvasó által ismert energiafelületnél választható; a hőfokextra felismert AMD-/Intel-interfészt és gyári plafont igényel. A virtuális gépes hőfoktiltás megmarad. A GPU-drivert és a profilkezelőt nem cseréli. Az összetevő jelenléte és a tényleges szenzortámogatás külön feltétel; hiányzó mérés továbbra is hiányzó marad.
