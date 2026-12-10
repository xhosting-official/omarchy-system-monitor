# Választható CPU-hőfokcél

[English](THERMAL.md)

Az **1.3.0** verzió rendszergazdai jóváhagyáshoz kötött, választható hőfokcélt ad. A szokásos rendszerfigyelő e segédprogram nélkül is működik. A grafikus vezérlés a **Beállítások → CPU °C** részen található.

## Támogatás és határok

- **AMD Ryzen:** a root tulajdonú `/usr/bin/ryzenadj` programnak egyértelmű `THM LIMIT CORE` értéket kell visszaadnia. Emellett szükséges gyári felső határ a CPU `k10temp` kritikus értékeiből vagy egy pontos, beépített típusbejegyzésből. Jelenleg a Ryzen 7 7840HS rendelkezik ilyen külön bejegyzéssel; az [AMD adatlapja](https://www.amd.com/en/products/processors/laptop/ryzen/7000-series/amd-ryzen-7-7840hs.html) **100 °C Tjmax** értéket ad meg. Ismeretlen típus kiolvasható gyári határ nélkül tiltva marad.
- **Intel:** csak akkor támogatott, ha egyetlen ismert processzorhőmérséklet-kezelő PCI-illesztőprogram biztosítja a `tcc_offset_degree_celsius` fájlt, és a `coretemp` közli a kritikus hőmérsékletet. A vezérlő ezt a kernel által biztosított eltolást állítja, nem a kritikus hőmérséklet regiszterét. Az interfésznek el kell érnie az 50 °C-ot a támogatott 0–63 °C-os eltolással. Más Intel gépen a funkció nem elérhető; közvetlen MSR-írásra nincs tartalék megoldás.
- A hypervisor-jelzőt közlő virtuális gépeken a hőfokírás tiltott.

A megengedett felső cél a **hitelesített gyári plafon és az adott rendszerindításkor először sikeresen kiolvasott firmware-cél közül az alacsonyabb**. Az értékek 50 °C-tól, 5 °C-os lépésekben választhatók. Ha az eredeti firmware-cél nem osztható öttel, a **Firmware-cél visszaállítása** azt a pontos eredeti értéket is vissza tudja állítani; a szokásos választás továbbra is az ötfokos lépcsőket követi.

A segédprogram nem állít órajelet, feszültséget, fogyasztási keretet, ventilátort, kernelvédelmet vagy vészleállítási határt. Túlhúzási módot nem engedélyez. Egy rendszergazda ettől függetlenül más programot is használhat; azt ez az alkalmazás nem tudja korlátozni.

## Telepítés Omarchy alatt

Először végezd el a [szokásos telepítést](../README.hu.md#telepítés). Ezután a projekt könyvtárából:

```bash
# Csak AMD-n:
omarchy pkg aur add ryzenadj

# Támogatott AMD és Intel rendszeren egyaránt:
sudo ./install-thermal.sh
```

A telepítő a vezérlőt és indítóját root tulajdonú rendszerkönyvtárba másolja, aktív rendszergazdai jóváhagyást kérő polkit-szabályt telepít, és engedélyez egy induláskori szolgáltatást. Ez a szolgáltatás **csak kiolvassa és rögzíti az aktuális célt**; a telepítés nem állít új hőfokcélt. A felhasználói frissítő ezeket a fájlokat nem írja felül: változásuk után a telepítőt külön kell újrafuttatni.

Ha a RyzenAdj nem tudja elérni a mérési táblát, emiatt ne kapcsold ki a memóriavédelmet. A [RyzenAdj](https://github.com/FlyGoat/RyzenAdj#linux) támogatja a külön karbantartott [ryzen_smu illesztőprogramot](https://github.com/amkillam/ryzen_smu). Kompatibilis Arch/Omarchy rendszeren, a futó kernelhez illő fejlécfájlokkal:

```bash
omarchy pkg aur add ryzen_smu-dkms-git
sudo modprobe ryzen_smu
sudo systemctl restart omarchy-system-monitor-thermal.service
```

Ez további kernelmodult telepít, saját karbantartási és bizalmi követelményekkel. A rendszerfigyelő nem tölti le vagy tölti be észrevétlenül. A Secure Boot aláírása és a kernelkompatibilitás rendszerfüggő. A modul a megfelelő PCI-eszközökhöz automatikus betöltési azonosítókat ad; újraindítás után ellenőrizd az elérhetőségét. Működő háttéreszköz nélkül a grafikus vezérlés tiltva marad. A projekt nem állít `iomem=relaxed` paramétert, nem kapcsolja ki a Secure Bootot, és nem kerül meg modulaláírási védelmet.

## Alkalmazás, ellenőrzés és visszaállítás

Válassz támogatott célt, majd nyomd meg az **Alkalmaz** gombot. A védett segédprogram a felülettől függetlenül is ellenőrzi az értéket és a felső határt. Minden művelethez jóváhagyás szükséges. A sikerjelzés előtt egy második hardveres kiolvasásnak igazolnia kell az új célt. A **Keresés** frissíti az utoljára ellenőrzött értéket, a **Firmware-cél visszaállítása** pedig visszaállítja az induláskor rögzített értéket.

A felirat szándékosan **Utoljára ellenőrzött cél**: a firmware, az alvásból visszatérés vagy más program később módosíthatja. A segédprogram nem írja folyamatosan felül a firmware döntéseit, nem alkalmazza újra a célt ébredés után, és nem menti át a választást a következő rendszerindításra. A cél a hőkorlátozás kérése, nem garancia arra, hogy a tényleges hőmérséklet soha nem lépi túl. A ventilátor, a környezet és a hőtehetetlenség is számít.

A rendszergazdai parancsok rögzítettek, felhasználó által megadott elérési út nélkül:

```bash
sudo /usr/local/bin/omarchy-system-monitor-thermal status
sudo /usr/local/bin/omarchy-system-monitor-thermal set 75
sudo /usr/local/bin/omarchy-system-monitor-thermal reset
```

A futásidejű állapot root tulajdonú fájlban, a `/run/omarchy-system-monitor` könyvtárban található. Zárolás mellett, teljes fájlcserével frissül. Hibás vagy nem megbízható állapotfájl, ismeretlen hardver, többértelmű mérési táblázat, határon kívüli kérés vagy sikertelen visszaellenőrzés esetén nincs sikerjelzés. Előfordulhat, hogy a hardver már átvette az értéket, mielőtt a visszaolvasás hibát adott; ilyenkor külön ellenőrizd, és szükség esetén állítsd vissza.

## Ellenőrzés és eltávolítás

A kézi hardverpróba szándékosan nem része a GitHub-teszteknek. Átmenetileg alacsonyabb célt állít be, majd ellenőrzi az előző aktív érték visszaállítását; hibánál is megkísérli a visszaállítást:

```bash
sudo python3 -I tests/thermal_hardware.py --exercise
```

**2026. december 10-én** Ryzen 7 7840HS processzoron, **0.19.0** RyzenAdj, **191.d298366-1** `ryzen_smu` csomag és **7.3.6-11-omarchy** kernel mellett sikerült a valódi **100 → 95 → 100 °C** célállítás és visszaellenőrzés. A kernel mindkét szigorú memóriavédelmi kapcsolója bekapcsolva maradt. Az Intel-ág mesterséges tesztadatokkal lett ellenőrizve; fizikai Intel processzor nem állt rendelkezésre.

Eltávolítás:

```bash
sudo ./remove-thermal.sh
```

Az eltávolító előbb visszaállítja az érvényes rögzített firmware-célt, és csak utána törli a segédprogramot. Ha a visszaállítás hibás, az eltávolítás leáll. A közös mérési gyorsítótárak és a külön SMART-/fogyasztásolvasó megmaradnak. A RyzenAdj és az SMU-modul is megmarad, mert más program is használhatja őket. E csomagok törlése külön rendszergazdai döntés.
