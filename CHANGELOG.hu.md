# Változások

[English](CHANGELOG.md)

A verziószám felosztása: **főverzió.újfunkció.javítás**.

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
