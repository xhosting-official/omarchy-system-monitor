# Verification / Ellenőrzés

## English

Version **1.2.0**, verified on **7 December 2026**. Exact desktop and hardware versions are listed in [COMPATIBILITY.md](COMPATIBILITY.md).

| Check | Result and scope |
| --- | --- |
| Python regression suite | 55 passing tests: physical CPU topology/SMT, clock-source priority and Hz conversion, counter resets, RAPL conversion/wraparound, disk filesystem accounting, sleeping and mixed-state NVIDIA devices, Intel/generic DRM fixtures, translations, manifests and update/restart decisions |
| JavaScript checks | Passing formatter, frequency units, plain-text tooltip, stable per-GPU history, language normalization and English fallback checks |
| Complete visual matrix | 259 rendered cases: 41 languages × System/Light/Dark; plus loading, missing readings, sleeping GPU, offline network, stale readings and language-menu and update states in English, Hungarian, Arabic and Simplified Chinese; unsupported-language fallback and live automatic-language changes |
| Native integration | Root plugin manifest validated; Omarchy bar preview rendered; native panel summon/hide; saved Hungarian/System preferences; shared collector across the three-monitor desktop |
| Git-managed installation/update | Native Git clone and manifest validation completed; Hungarian/System settings preserved; installed worktree clean; native updater's up-to-date path passed; app-specific post-update hook installed |
| Real telemetry | 8 physical cores / 16 threads; driver clock bounds about 419 MHz–5.14 GHz; eight live core clocks; RAPL package/core watts; NVIDIA and AMD metrics; NVMe/USB HDD and additional kernel temperatures |
| Screenshots | Actual compact-bar crop and four complete panel images from the installed component with real two-minute histories, English/Hungarian and light/dark |
| Publication checks | Source files and PNG metadata scanned for private paths, credentials, personal email addresses and IP addresses; fresh-history release export checked separately for Git author metadata |

A live screenshot exposed a limitation of plugin-only reloading: source files and the Python collector were current while nested QML still used the old compiled component. A complete native `omarchy restart shell` corrected the real panel, and the 1.1.1 updater now performs that restart after a changed commit. The physical screen was checked before and after the restart.

The visual matrix was repeated while developing the panel. Its final run must report `complete: true`, `rendered: 259` and an empty `errors` list. Synthetic fixtures exercise unavailable and alternative-driver states; they do not prove physical compatibility with every hardware model. Automated rendering also does not replace a native-speaker review of every translation. Hungarian and English screenshots are individually inspected; representative RTL, CJK and longer-label cases are also inspected.

Reproduce the checks from the repository root:

```bash
python3 -m unittest discover -s tests -p 'test_*.py' -v
node tests/test_format.js
node tests/test_language.js
node tests/test_preferences.js
python3 tests/visual_matrix.py --output /tmp/omarchy-system-monitor-visual
python3 tests/service_state.py
python3 tests/privacy_audit.py
omarchy plugin validate .
omarchy agent look plugin .
```

The visual tool writes a report and images to the chosen directory and uses an isolated runtime directory. It does not change the active desktop language or theme. `--quick` runs 148 cases using four representative languages. Live NVIDIA checks need access to the actual desktop's GPU devices; a restricted execution environment can produce misleading driver errors.

For a clean public-release export, additionally run `python3 tests/privacy_audit.py --git-history` there. The original private development history is intentionally excluded from that export.

The app's own Git-managed install/update and post-update hook are checked against this repository only. A complete operating-system upgrade is not run as an application test. Privileged reader files remain root-owned copies and are not overwritten by user-level Git updates.

After the final documentation commit is pushed, invoke only `~/.config/omarchy/hooks/post-update.d/80-omarchy-system-monitor-update` and compare the installed plugin's `git rev-parse HEAD` with the source checkout. This exercises an actual fast-forward update without invoking other desktop hooks.

## Magyar

**1.2.0** verzió, ellenőrizve **2026. december 7-én**. A pontos asztali és hardverkörnyezetet a [COMPATIBILITY.md](COMPATIBILITY.md) tartalmazza.

| Ellenőrzés | Eredmény és hatókör |
| --- | --- |
| Python regressziós tesztek | 55 sikeres teszt: fizikai CPU-topológia/SMT, órajelforrások sorrendje és Hz-re váltása, számlálók nullázódása, RAPL-számítás és átfordulás, fájlrendszerek foglaltsága, alvó és vegyes állapotú NVIDIA-eszközök, Intel/általános DRM-tesztadatok, fordítások, manifestek és frissítési/újraindítási döntések |
| JavaScript-ellenőrzések | Sikeres formázási, órajelegység-, szöveges buboréksúgó-, GPU-előzmény-, nyelvfelismerési és angol tartaléknyelvi ellenőrzések |
| Teljes vizuális mátrix | 259 kirajzolt eset: 41 nyelv × rendszer/világos/sötét téma; továbbá betöltés, hiányzó mérés, alvó GPU, offline hálózat, elavult adat és nyelvmenü, valamint frissítési állapotok angolul, magyarul, arabul és egyszerűsített kínaiul; ismeretlen nyelv és élő automatikus nyelvváltás |
| Natív integráció | Gyökérmanifest ellenőrzése; Omarchy-sávelőnézet; natív panel megnyitása/becsukása; mentett magyar nyelv és rendszertéma; közös adatgyűjtő a hárommonitoros asztalon |
| Git-alapú telepítés/frissítés | Natív Git-klónozás és manifestellenőrzés sikeres; a magyar nyelv/rendszertéma megmaradt; a telepített munkapéldány tiszta; a natív frissítő naprakész állapotot kezelő ága sikeres; a saját post-update hook telepítve |
| Valós mérések | 8 fizikai mag / 16 szál; kb. 419 MHz–5,14 GHz jelentett hardverhatár; nyolc mag aktuális órajele; RAPL-csomag- és magfogyasztás; NVIDIA-/AMD-adatok; NVMe, USB HDD és további kernelhőmérők |
| Képek | Valódi tömör sávkivágás és négy teljes panelkép a telepített komponensről, valós kétperces előzményekkel, magyar/angol nyelven, világos/sötét témával |
| Publikálási ellenőrzés | Forrásfájlok és PNG-metaadatok vizsgálata privát elérési út, belépési adat, személyes e-mail-cím és IP-cím után; a tiszta kiadási export Git-szerzői adatainak külön ellenőrzése |

A valódi panelképen kiderült, hogy a bővítmény-újratöltés mellett a forrásfájlok és a Python-adatgyűjtő már frissek voltak, a beágyazott QML-nézet mégis a régi lefordított komponensből futott. A teljes, natív `omarchy restart shell` helyreállította a tényleges panelt; az 1.1.1 frissítő módosult commit után ezt automatikusan elvégzi. A képernyőn látható panelt előtte és utána is ellenőriztük.

A vizuális mátrix a fejlesztés közben többször lefutott. A végső jelentésben `complete: true`, `rendered: 259` és üres `errors` lista szükséges. A mesterséges tesztadatok a hiányzó és eltérő illesztőprogramú állapotokat vizsgálják; nem helyettesítik minden hardvermodell fizikai kipróbálását. Az automatikus kirajzolás az összes fordítás anyanyelvi ellenőrzését sem pótolja. A magyar és angol képeket egyenként, a jobbról balra írt, kínai és hosszabb feliratú változatokat reprezentatív mintákon ellenőrizzük.

Az ellenőrzések a fenti parancsokkal ismételhetők meg. A vizuális eszköz a választott könyvtárba menti a jelentést és a képeket, elkülönített futási könyvtárat használva; az asztal nyelvét és témáját nem módosítja. A `--quick` kapcsoló négy jellemző nyelvvel 100 esetet futtat. A valós NVIDIA-méréshez a gép GPU-eszközeihez is hozzá kell férni; korlátozott futtatási környezetben félrevezető illesztőprogram-hiba jelenhet meg.

A tiszta nyilvános kiadási exportban a `python3 tests/privacy_audit.py --git-history` parancsot is futtasd le. Az eredeti privát fejlesztői Git-előzmény szándékosan kimarad az exportból.

A Git-alapú telepítést/frissítést és a post-update hookot kizárólag ennek az alkalmazásnak a tárolójával ellenőrizzük. A teszt nem futtat teljes rendszerfrissítést. A jogosultságot igénylő adatolvasók root tulajdonú másolatok maradnak; a felhasználói Git-frissítés ezeket nem írja felül.

A végső dokumentációs commit feltöltése után kizárólag a `~/.config/omarchy/hooks/post-update.d/80-omarchy-system-monitor-update` hookot futtasd, majd hasonlítsd össze a telepített plugin és a forráspéldány `git rev-parse HEAD` eredményét. Ez tényleges előretekeréses frissítést ellenőriz más asztali hookok futtatása nélkül.

## 1.2.0 preflight and release-check verification / Új ellenőrzések

The dependency tests simulate missing required tools, optional tools, old versions and missing/old QML libraries. They also verify that a failed preflight leaves installation directories untouched and blocks the updater. Release-check tests cover numeric version ordering, daily/manual cache intervals, offline/rate-error behavior, retained known updates, corrupt/future cache timestamps, untrusted redirects and bounded responses. The real QML service was checked with automatic checks off/on, a locked host, and a real GitHub response. The installed service's manual check also completed with daily checks disabled; the previous setting was restored.

A függőségtesztek kötelező és választható eszközök hiányát, régi verziókat és hiányzó/régi QML-könyvtárat vizsgálnak. Ellenőrzik, hogy hibás elővizsgálat mellett nem jönnek létre telepítési könyvtárak, és a frissítő sem indul tovább. A verziókereső tesztjei a számszerű verziósorrendet, a napi/kézi gyorsítótárazást, az offline/lekérdezési hibát, a megtalált új verzió megőrzését, a hibás/jövőbeli gyorsítótárat, idegen átirányítást és korlátozott választ vizsgálják. A valódi QML-szolgáltatást kikapcsolt/bekapcsolt automatikával, zárolt gazdakörnyezettel és valós GitHub-válasszal is kipróbáltuk. A telepített szolgáltatás kézi keresése kikapcsolt napi keresés mellett is lefutott; az eredeti választás vissza lett állítva.

The native daily-toggle check caught string booleans saved by the Omarchy CLI: `"false"` must disable checking just like the GUI's boolean `false`. The service watches its saved preference directly, and both the panel and service normalize these representations. `tests/service_state.py` changes an isolated settings file and verifies the lock guard without networking. `node tests/test_preferences.js` also covers malformed values, which fail closed.

A natív napi kapcsoló ellenőrzése kimutatta, hogy az Omarchy parancsa szöveges logikai értéket ment: a `"false"` ugyanúgy tiltja a keresést, mint a grafikus felület logikai `false` értéke. A szolgáltatás közvetlenül figyeli a mentett választást; a panel és a szolgáltatás egyaránt normalizálja a két alakot. A `tests/service_state.py` elkülönített beállításfájl módosításával és hálózat nélkül vizsgálja a kapcsolást/zárolást. A `node tests/test_preferences.js` a hibás értékek biztonságos letiltását is ellenőrzi.

Security review / Biztonsági átnézés: see [SECURITY.md](../SECURITY.md). The release request is checked for its fixed HTTPS address, bounded read and lack of credential/cookie headers. Installed helper files and directories were confirmed root-owned and not writable by ordinary users. The stricter Unix-address-family/namespace profiles were applied to the two existing helpers and their real sensor output checked again.

A biztonsági átnézés kiterjedt a kiadási kérés rögzített HTTPS-címére, korlátozott olvasására és hitelesítési/cookie fejlécek hiányára is. A telepített rendszerszintű fájlok/könyvtárak root tulajdonúak, normál felhasználó által nem írhatók. A két meglévő olvasón alkalmaztuk a szigorúbb Unix-címtér-/névtérprofilt, és ismét ellenőriztük a valódi érzékelőadatokat.
