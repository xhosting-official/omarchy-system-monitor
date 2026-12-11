# Változások

[English](CHANGELOG.md) · [Dokumentáció](docs/README.hu.md) · [Főoldal](README.hu.md)

A verziószám felosztása: **főverzió.újfunkció.javítás**.

## 1.5.0

- Jóváhagyást kérő magyar/angol telepítővarázsló, hiányzó hivatalos csomagok pótlásával, külön extraválasztással és csak olvasó próbaüzemmel. Az AUR-csomagok jelzettek, az SMU-modul külön választás és futókernel-fejlécellenőrzés mögött marad.
- Utólagos extratelepítés a Beállítások → Általános csoportból vagy --extras kapcsolóval; meglévő segédek és sávelemhely megőrzése. A grafikus indítás terminálja Enterre zárul.
- Elérhetőség-felismerés és letiltott hiányzó btop-/értesítési/SMART-/hőfok-/HTTPS-vezérlők, működés közbeni feloldással a függőségek hozzáadása után. A szolgáltatás is ellenőrzi az előfeltételeket.
- Teljes magyar/angol dokumentációs áttekintő, telepítési és hibaelhárítási útmutató, közreműködési leírás; javított menühelyek és kötelező nyelvi átjárás. A dokumentációellenőrző szakaszazonosítót, oldalszerkezetet és verziót is vizsgál.
- 128 Python-teszt, öt JavaScript-próba, három natív QML-próba és 550 kirajzolt eset; friss, valós adatos magyar/angol képek.

## 1.4.1

- A mérések és a beállítások külön nézetbe kerültek. Felül jól látható Beállítások/Vissza gomb, legalul kizárólag verziószám.
- Hat beállítási csoport: Általános, Sáv, Előzmények, Értesítések, CPU °C és Frissítés. A nyelv, téma, hőfokcél és frissítési vezérlők mind itt találhatók.
- Egységes térközök, elválasztók, gombok és nagyobb választómezők; a saját világos/sötét téma színeivel olvasható kijelölés.
- Kibővített natív navigációs próba és 490 képi eset, friss magyar/angol útmutatók és valós adatos képek.

## 1.4.0

- A jóváhagyott hőfokcél root tulajdonú fájlba mentődik, az indulási szolgáltatás új gyári/firmware-határellenőrzés és visszaolvasás mellett alkalmazza. A visszaállítás törli a mentett kérést.
- A hőfokválasztó közvetlenül a CPU-részbe került; régi védett segédprogrammal a tartós mentés tiltott.
- A Beállítások gomb keretet és kiemelt hátteret kapott.
- A kis mérési késések miatt megszakadó grafikonok javítva; a valódi szünetek és hiányzó adatok továbbra is hézagok.
- Új mentési, indulási, plafonváltozási és grafikonidőzítési tesztek; 355 nyelvi/téma/állapotnézet és valódi mentési/indulásiszolgáltatás-próba ellenőrizve.

## 1.3.0

- Magyarázó súgók, csak olvasott energiaprofil-adatok és kifejezetten jelentett hőkorlátozási események.
- Választható sávmezők, konkrét GPU, meghajtó és hálózati interfész; eltűnt kiválasztott eszköznél hiányzó adat marad.
- 2/15/30/60 perces grafikonok, legfeljebb egy óra korlátozott méretű adattal, csak memóriában és időszakaszonként átlagolt kijelzéssel. Zároláskor a puffer törlődik, későn érkező mérés sem tölti vissza.
- Külön bekapcsolható tartós hőmérsékleti, szabadhely- és SMART-jelzések, hiszterézissel és eszközönkénti/feltételenkénti ismétlési idővel; frissített SATA/USB/NVMe állapotolvasó.
- Külön root tulajdonú, rendszergazdai jóváhagyáshoz kötött CPU-hőfokcél: ellenőrzött gyári/rögzített firmware-plafon, legalább 50 °C, 5 °C-os lépések, visszaellenőrzés és visszaállítás. Csak támogatott RyzenAdj vagy kiolvasható Intel TCC interfésszel; ismeretlen hardveren tiltva marad.
- Mind a 41 saját nyelvi fájl tartalmazza az új felületet. Új vezérlési, előzmény-, értesítési és biztonsági tesztek; 343 esetes képi mátrix. Ryzen 7840HS gépen a valódi 100 → 95 → 100 °C próba sikerült, a szigorú memóriavédelem kikapcsolása nélkül.
- Friss magyar és angol beállítási, hőfokvezérlési, függőségi, biztonsági, adatvédelmi és ellenőrzési dokumentáció.

## 1.2.0

- A külön rendszergazdai olvasók csak Unix-socketet használhatnak, névtér-létrehozásuk korlátozott; a biztonsági határok dokumentálva.
- Csak olvasó függőségellenőrzés minimumverziókkal, választható hardveres eszközökkel, csomagjavaslatokkal és magyar/angol/JSON-jelentéssel. Kötelező összetevő hibájánál fájlmódosítás előtt leáll a telepítés/frissítés.
- Kikapcsolható napi, gyorsítótárazott GitHub-verziókeresés; kézi keresés és újverzió-jelzés a sávban és a panelen. A kereső nem telepít automatikusan.
- Az új kezelőszervek mind a 41 nyelven elérhetők; regressziós ellenőrzés készült a hiányzó/régi összetevőkre, offline/hibás válaszokra, számszerű verziósorrendre, gyorsítótárra és korlátozott válaszkezelésre.

## 1.1.1

- Javítva a frissítés után memóriában maradó régi panel: a telepítés és a módosult commitot alkalmazó frissítés teljes, natív Omarchy-felületújraindítást használ.
- A Frissítés gomb a már naprakész, de beragadt nézetet is helyreállítja; parancssorból ugyanerre az `update.sh --reload` szolgál.
- Öt regressziós ellenőrzés vizsgálja a változott/változatlan commitot, a kért újratöltést, a hibás frissítést és az idegen adatforrás elutasítását.

## 1.1.0

- 41 saját nyelvi változat; kézi nyelvválasztás vagy rendszerkövetés, angol tartaléknyelvvel.
- Fizikai mag- és szálszám, hardveres minimum-/maximumórajel és magonkénti aktuális órajel automatikus MHz/GHz-egységgel.
- Fizikai magonkénti CPU-terhelés, mért csomag- és magfogyasztás, GPU-órajelek és GPU-nként külön grafikon.
- Intel- és általános DRM-adatforrások, egyértelműen jelölt hiányzó értékekkel.
- Verziószám és frissítési lehetőség a panelen; Git-alapú Omarchy-telepítés és a saját tárolót frissítő rendszerfrissítési hook.
- Részletes magyar és angol telepítési, kompatibilitási, MI-eredetre és adatvédelemre vonatkozó dokumentáció.
- Többnyelvű, háromtémás vizuális ellenőrzés a betöltési, hiányzó, alvó GPU-s, offline, elavult adatú és nyelvmenüs nézetekkel.

## 1.0.0

Első kiadás CPU-/GPU-hőfokkal, memóriával, lemezekkel, hálózattal, magyar/angol feliratozással és rendszer/világos/sötét témával.
