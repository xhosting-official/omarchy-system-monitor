# Beállítások és értesítések

[English](FEATURES.md) · [Dokumentáció](README.hu.md) · [Főoldal](../README.hu.md)

Az **1.5.0** aktuális beállításai. A rendszerfigyelő tetején kattints a **Beállítások** gombra. A külön nézetben egyszerre egy beállítási csoport látható; a **Vissza** gomb a mérésekhez vezet. A főnézet legalján csak a verziószám szerepel. A választásokat az alkalmazás a saját bejegyzésében menti az Omarchy `shell.json` fájljába; a közös adatgyűjtő élőben követi őket. A nyelv és a téma továbbra is külön választható.

## Beállítási csoportok

| Csoport | Tartalma |
| --- | --- |
| Általános | Nyelv, rendszerkövetés, világos és sötét téma, extratelepítő |
| Sáv | Látható mezők, GPU, meghajtó és hálózati interfész |
| Előzmények | Grafikonok időablaka, tárolási tájékoztató, btop megnyitása |
| Értesítések | Bekapcsolás, küszöbök, késleltetés, ismétlés és SMART |
| CPU °C | Hőfokcél mentése, alkalmazása, ellenőrzése és visszaállítása |
| Frissítés | Állapot, kézi keresés, frissítés és napi keresés |

## Az értékek értelmezése

A CPU, GPU, RAM, meghajtó és hálózat neve melletti **ⓘ** jelre mutatva rövid magyarázat jelenik meg. A CPU-kihasználtság a munkával töltött időt, az órajel a frekvenciát, a watt pedig a fogyasztást fejezi ki. A magas órajel önmagában nem jelent nagy kihasználtságot. Részletek a [CPU-magyarázatban](../README.hu.md#cpu-terhelés-és-órajel).

A CPU-rész mutatja az aktív energiaprofilt, ha a `powerprofilesctl` le tudja kérdezni. Az illesztőprogram, az órajel-szabályzó és az energiapreferencia azonosítói a CPU súgójában olvashatók. Ezeket a rendszerfigyelő csak kiolvassa, az energiaprofilt nem módosítja.

Ha a gép biztosítja a Linux `core_throttle_count` számlálóit, növekedésük tíz másodpercig friss hőkorlátozási eseményt jelez. A változatlan számláló csak azt jelenti, hogy nem érkezett új esemény. Ilyen adatforrás nélkül az állapot kifejezetten nem elérhető marad. Az alacsony órajel vagy magas hőmérséklet önmagában nem bizonyít korlátozást. A jelzés nem fed le minden fogyasztási, áramfelvételi, firmware- vagy GPU-korlátot.

## Sáv

Külön kapcsolható a CPU-terhelés, GPU-terhelés, RAM, hálózati sebesség, tárhelyfoglaltság, hőmérséklet, CPU-órajel és mért CPU-fogyasztás. Kezdetben a korábbi verzió mezői jelennek meg; a tárhely, órajel és fogyasztás külön bekapcsolható. Ha minden mezőt kikapcsolsz, egy kis semleges jel megőrzi a panel megnyitásának lehetőségét.

A GPU-választó a PCI-azonosítót, a hálózatválasztó az interfész nevét, a meghajtóválasztó pedig a Linux blokkeszköznevét menti. **Automatikus** módban az első GPU, az alapértelmezett útvonalhoz/aktív kapcsolatokhoz tartozó összesítés és az első felcsatolt meghajtó adata látható. Ha egy konkrétan kiválasztott eszköz eltűnik, hiányzó adat jelenik meg; nem vált át észrevétlenül egy másikra. Az interfész- és meghajtónevek hardver- vagy rendszerátállítás után változhatnak, ilyenkor válaszd ki újra az eszközt. Az azonos típusú GPU-kat a menüben a PCI-azonosító különbözteti meg.

A tárhelyszázalék a felcsatolt fájlrendszerek foglaltsága, nem a nyers lemezkapacitás aránya. A hálózati sebesség bájt/másodpercben értendő. Amit a hardver nem közöl, az hiányzó adat marad.

## Előzmények

**2, 15, 30 vagy 60 perces** időablak választható. A CPU, a GPU-k és a hálózat grafikonjai ugyanazt az időablakot használják. A mérés továbbra is körülbelül kétmásodpercenként történik; a kijelzés 60 időszakaszra átlagolja az elérhető adatokat, szakaszonként 2, 15, 30 vagy 60 másodperccel. Hosszabb ablakban a rövid csúcsok elsimulhatnak.

Legfeljebb egy óra korlátozott méretű mérési adata marad memóriában akkor is, ha rövidebb időablakot nézel. A hosszabb nézetben kezdetben csak az addig összegyűlt adatok látszanak. A rövid üres időszakaszokat a rajzolás áthidalja, ha a tényleges mérések között legfeljebb nyolc másodperc telt el. A hosszabb szünetek és a kifejezetten hiányzó mérések megszakítják a görbét. Zároláskor, a shell/bővítmény újraindításakor vagy az óra visszaállításakor a puffer törlődik. A grafikonelőzmények nem kerülnek lemezre vagy hálózatra. Több monitor esetén is egy közös szolgáltatás és puffer működik.

## Értesítések

Az értesítések **külön választás nélkül kikapcsoltak**. Az értesítési extra telepítőbeli kijelölése a bekapcsolás jóváhagyását is jelenti. Hiányzó libnotify esetén a vezérlők letiltottak; az **Extrák telepítése** pótolhatja. Ezután az alábbiak állíthatók:

- CPU- és GPU-hőmérséklet: kezdetben egyaránt **90 °C**, 50–110 °C között választható.
- Rendelkezésre álló fájlrendszerterület: kezdetben **10%**, 1–50% között választható.
- Fennállási idő: kezdetben **30 másodperc**, 10–120 másodperc között állítható.
- Ismétlési idő: kezdetben **10 perc**, 5–60 perc között állítható.
- SMART-figyelmeztetések: az értesítéseken belül bekapcsolva indulnak, de csak kiolvasható állapotjelzéssel működnek.

A feltételnek a választott ideig friss mérésekben folyamatosan fenn kell állnia. Az ötfokos hőmérsékleti és két százalékpontos tárhelytartalék megakadályozza a gyors törlés/újrajelzés váltakozását. Minden feltételnek és eszköznek saját ismétlési ideje van. Hiányzó adat, alvó GPU vagy hosszú mérési szünet nem számít tartós hibának. Zároláskor és az értesítések kikapcsolásakor a várakozó jelzések törlődnek. A kézbesítést a `libnotify` csomag helyi `notify-send` programja végzi; a rendszer értesítési beállításai elnémíthatják.

A SMART-állapothoz a frissített választható olvasó kell: a projektből futtasd a `sudo ./install-smart.sh` parancsot. SATA/USB és NVMe állapotot olvas, önellenőrző teszt indítása és a meghajtók módosítása nélkül. A nem támogatott, alvó vagy elavult mérés ismeretlen marad; a figyelmeztetés hiánya nem igazolja a lemez hibátlanságát. A rendszeres biztonsági mentés továbbra is szükséges.

A CPU-hőfokcél külön, a [hőfokszabályzás leírásában](THERMAL.hu.md) szerepel.

A CPU-hőfokcél minden vezérlője a **Beállítások → CPU °C** alatt található. A frissítési állapot, kézi keresés, frissítés és napi keresés kapcsolója a **Frissítés** csoportba került. Az új kiadás jelzése a tömör sávon továbbra is látható. Az Escape a beállításokból a mérésekhez lép vissza; a főnézeten bezárja a panelt.

## Extrák utólag és elérhetőség

Az **Általános → Extrák telepítése** terminálban indítja a jóváhagyást kérő varázslót. A végén a terminál Enterre zárul, így az eredmény és az esetleges hiba elolvasható. A nem kiválasztott extrák megmaradnak. A függőségek felismerése körülbelül tíz másodpercenként frissül. A btop, értesítés, SMART, hőfok és HTTPS vezérlői a szükséges összetevő nélkül letiltottak; telepítés után újra használhatók, ha a hardveres feltétel is teljesül. A szolgáltatás a hiányzó előfeltételű értesítést és hőfokműveletet a felülettől függetlenül is tiltja. [Utólagos telepítés](INSTALL.hu.md#extrák-hozzáadása-később).
