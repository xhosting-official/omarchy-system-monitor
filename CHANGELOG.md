# Changelog / Változások

Versions use **major.minor.patch / főverzió.újfunkció.javítás**.

## 1.2.0

- Hardened optional root readers with Unix-only sockets and restricted namespace creation; documented security boundaries.
- A külön rendszergazdai olvasók csak Unix-socketet használhatnak, névtér-létrehozásuk korlátozott; a biztonsági határok dokumentálva.

- Read-only dependency preflight with required minimum versions, optional hardware tools, package hints and Hungarian/English/JSON reports. Installation and updates stop before changing files when required checks fail.
- Optional daily, cached GitHub release checks; manual checks, an available-version indicator in the bar and panel, and no automatic code installation by the checker.
- All 41 interface catalogs cover the new controls; regression tests cover missing/old dependencies, offline/error responses, numeric version ordering, caching and safe response handling.

- Csak olvasó függőségellenőrzés minimumverziókkal, választható hardveres eszközökkel, csomagjavaslatokkal és magyar/angol/JSON-jelentéssel. Kötelező összetevő hibájánál fájlmódosítás előtt leáll a telepítés/frissítés.
- Kikapcsolható napi, gyorsítótárazott GitHub-verziókeresés; kézi keresés és újverzió-jelzés a sávban és a panelen. A kereső nem telepít automatikusan.
- Az új kezelőszervek mind a 41 nyelven elérhetők; regressziós ellenőrzés készült a hiányzó/régi összetevőkre, offline/hibás válaszokra, számszerű verziósorrendre, gyorsítótárra és korlátozott válaszkezelésre.

## 1.1.1

- Fix stale panel code after a plugin update: installation and changed-commit updates now use a full native Omarchy shell restart.
- The Update button also recovers an already-updated but cached interface; `update.sh --reload` offers the same action from a terminal.
- Five regression checks cover changed/unchanged commits, explicit reload, failed updates and unexpected origins.

- Javítva a frissítés után memóriában maradó régi panel: a telepítés és a módosult commitot alkalmazó frissítés teljes, natív Omarchy-felületújraindítást használ.
- A Frissítés gomb a már naprakész, de beragadt nézetet is helyreállítja; parancssorból ugyanerre az `update.sh --reload` szolgál.
- Öt regressziós ellenőrzés vizsgálja a változott/változatlan commitot, a kért újratöltést, a hibás frissítést és az idegen adatforrás elutasítását.

## 1.1.0

- Own catalogs for 41 language variants; explicit language selection or automatic system following; English fallback.
- Physical-core and thread counts, hardware minimum/maximum clocks and automatic MHz/GHz current clocks beside each physical core.
- Physical-core CPU load, measured package/core power, GPU clocks and a separate history for each GPU.
- Intel/generic DRM adapters with explicit unavailable readings and source labels.
- In-panel version number and update action; Git-managed Omarchy installation and a post-update hook for this repository.
- Expanded bilingual installation, compatibility, AI-provenance and privacy documentation.
- Multi-language, three-theme visual checks, including loading, missing data, sleeping GPUs, offline, stale data and language menus.

- 41 saját nyelvi változat; kézi nyelvválasztás vagy rendszerkövetés, angol tartaléknyelvvel.
- Fizikai mag- és szálszám, hardveres minimum-/maximumórajel és magonkénti aktuális órajel automatikus MHz/GHz-egységgel.
- Fizikai magonkénti CPU-terhelés, mért csomag- és magfogyasztás, GPU-órajelek és GPU-nként külön grafikon.
- Intel- és általános DRM-adatforrások, egyértelműen jelölt hiányzó értékekkel.
- Verziószám és frissítési lehetőség a panelen; Git-alapú Omarchy-telepítés és a saját tárolót frissítő rendszerfrissítési hook.
- Részletes magyar és angol telepítési, kompatibilitási, MI-eredetre és adatvédelemre vonatkozó dokumentáció.
- Többnyelvű, háromtémás vizuális ellenőrzés a betöltési, hiányzó, alvó GPU-s, offline, elavult adatú és nyelvmenüs nézetekkel.

## 1.0.0

Initial bar widget with CPU/GPU temperatures, memory, disks, network, Hungarian/English labels and System/Light/Dark themes.

Első kiadás CPU-/GPU-hőfokkal, memóriával, lemezekkel, hálózattal, magyar/angol feliratozással és rendszer/világos/sötét témával.
