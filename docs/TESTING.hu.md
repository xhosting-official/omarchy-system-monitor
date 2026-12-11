# Ellenőrzés

[English](TESTING.md) · [Dokumentáció](README.hu.md) · [Főoldal](../README.hu.md)

**1.5.0** verzió, ellenőrizve **2026. december 11-én**. A korábbi asztali és képi ellenőrzések időpontját külön jelöljük. A pontos asztali és hardverkörnyezetet a [kompatibilitási leírás](COMPATIBILITY.hu.md) tartalmazza.

| Ellenőrzés | Eredmény és hatókör |
| --- | --- |
| Python regressziós tesztek | 129 teszt: fizikai CPU-topológia/SMT, az összterhelés és a magonkénti CPU-idő összevetése, órajelforrások sorrendje és Hz-re váltása, számlálók nullázódása, RAPL-számítás és átfordulás, fájlrendszerek foglaltsága, alvó és vegyes állapotú NVIDIA-eszközök, Intel/általános DRM-tesztadatok, fordítások, manifestek, frissítési/újraindítási döntések és a dokumentációellenőrző tesztjei |
| JavaScript-ellenőrzések | Sikeres formázási, órajelegység-, szöveges buboréksúgó-, GPU-előzmény-, nyelvfelismerési és angol tartaléknyelvi ellenőrzések |
| Teljes vizuális mátrix | 550 kirajzolt eset: 41 nyelv × főnézet/általános beállítások × rendszer/világos/sötét téma; a többi beállítás, hőfokvezérlés és hiányzó extra 168 további állapota; továbbá betöltés, hiányzó mérés, alvó GPU, offline hálózat, elavult adat és nyelvmenü, valamint frissítési állapotok angolul, magyarul, arabul és egyszerűsített kínaiul; ismeretlen nyelv és élő automatikus nyelvváltás |
| Natív integráció | Gyökérmanifest ellenőrzése; Omarchy-sávelőnézet; natív panel megnyitása/becsukása; meglévő nyelv- és témabeállítások; közös adatgyűjtő a hárommonitoros asztalon |
| Git-alapú telepítés/frissítés | Natív Git-klónozás és manifestellenőrzés sikeres; a meglévő nyelv- és témabeállítások megmaradtak; a telepített munkapéldány tiszta; a natív frissítő naprakész állapotot kezelő ága sikeres; a saját post-update hook telepítve |
| Valós mérések | 8 fizikai mag / 16 szál; kb. 419 MHz–5,14 GHz jelentett hardverhatár; nyolc mag aktuális órajele; RAPL-csomag- és magfogyasztás; NVIDIA-/AMD-adatok; NVMe, USB HDD és további kernelhőmérők |
| Képek | Tizenhét kép: tömör widgetelőnézet és tizenhat főnézet, általános, hőfok- és frissítési beállítás valós kétperces mérésekkel, magyar/angol nyelven, világos/sötét témával; képernyőn kívüli kirajzolás, dokumentált módszerrel |
| Publikálási ellenőrzés | Forrásfájlok és PNG-metaadatok vizsgálata privát elérési út, belépési adat, személyes e-mail-cím és IP-cím után; a tiszta kiadási export Git-szerzői adatainak külön ellenőrzése |

A CPU-terhelés számítását **2026. december 8-án** ismét ellenőriztük a telepített adatgyűjtővel, amelynek forrása megegyezett ezzel a munkapéldánnyal. Három élő, kétmásodperces mintában összevetettük az összesített CPU-idő százalékát a nyolc fizikai mag / tizenhat szál átlagával; a legnagyobb eltérés fél százalékpont alatt maradt. A gépen `amd-pstate-epp` működött, `performance` órajel-szabályzóval és energiapreferenciával. Két további regressziós teszt vizsgálja az azonos és eltérő SMT-szálszámot. A számítás és az energiabeállítások változatlanok maradtak; a hőfokkorlát állítását későbbre halasztottuk.

A valódi panelképen kiderült, hogy a bővítmény-újratöltés mellett a forrásfájlok és a Python-adatgyűjtő már frissek voltak, a beágyazott QML-nézet mégis a régi lefordított komponensből futott. A teljes, natív `omarchy restart shell` helyreállította a tényleges panelt; az 1.1.1 frissítő módosult commit után ezt automatikusan elvégzi. A képernyőn látható panelt előtte és utána is ellenőriztük.

A vizuális mátrix a fejlesztés közben többször lefutott. A végső jelentésben `complete: true`, `rendered: 550` és üres `errors` lista szükséges. A mesterséges tesztadatok a hiányzó és eltérő illesztőprogramú állapotokat vizsgálják; nem helyettesítik minden hardvermodell fizikai kipróbálását. Az automatikus kirajzolás az összes fordítás anyanyelvi ellenőrzését sem pótolja. A magyar és angol képeket egyenként, a jobbról balra írt, kínai és hosszabb feliratú változatokat reprezentatív mintákon ellenőrizzük.

Az ellenőrzések az alábbi parancsokkal ismételhetők meg:

```bash
python3 -m unittest discover -s tests -p 'test_*.py' -v
node tests/test_format.js
node tests/test_language.js
node tests/test_preferences.js
node tests/test_history.js
node tests/test_alerts.js
python3 tests/visual_matrix.py --output /tmp/omarchy-system-monitor-visual
python3 tests/service_state.py
python3 tests/controls_state.py
python3 tests/thermal_controls.py
python3 tests/privacy_audit.py
python3 tools/check_docs.py
omarchy plugin validate .
omarchy agent look plugin .
```

A vizuális eszköz a választott könyvtárba menti a jelentést és a képeket, elkülönített futási könyvtárat használva; az asztal nyelvét és témáját nem módosítja. A `--quick` kapcsoló négy jellemző nyelvvel 328 esetet futtat. A valós NVIDIA-méréshez a gép GPU-eszközeihez is hozzá kell férni; korlátozott futtatási környezetben félrevezető illesztőprogram-hiba jelenhet meg.

A tiszta nyilvános kiadási exportban a `python3 tests/privacy_audit.py --git-history` parancsot is futtasd le. Az eredeti privát fejlesztői Git-előzmény szándékosan kimarad az exportból.

A Git-alapú telepítést/frissítést és a post-update hookot kizárólag ennek az alkalmazásnak a tárolójával ellenőrizzük. A teszt nem futtat teljes rendszerfrissítést. A jogosultságot igénylő adatolvasók root tulajdonú másolatok maradnak; a felhasználói Git-frissítés ezeket nem írja felül.

A telepített alkalmazás frissítésének kipróbálásához kizárólag a `~/.config/omarchy/hooks/post-update.d/80-omarchy-system-monitor-update` hookot futtasd, majd hasonlítsd össze a telepített plugin és a forráspéldány `git rev-parse HEAD` eredményét. Ez tényleges előretekeréses frissítést ellenőriz más asztali hookok futtatása nélkül. Pusztán a dokumentáció és az ellenőrzési folyamat módosítása miatt nem kell újraindítani az asztalt.

### Automatikus projektellenőrzés

A [Project checks ellenőrzési folyamat](https://github.com/xhosting-official/omarchy-system-monitor/actions/workflows/checks.yml) minden feltöltésnél és módosítási javaslatnál lefut. Kézzel a GitHub Actions lapján a **Run workflow** gombbal indítható. Az először közreműködő külső fejlesztő javaslatának futtatásához a GitHub jóváhagyást kérhet. Az azonos ághoz vagy javaslathoz tartozó elavult futások megszakadnak; egy feladat legfeljebb tíz percig futhat.

- **Python 3.10 és 3.14:** a teljes egységtesztkészlet, benne mind a 41 fordítási fájl és a manifestek/verziószámok összhangja, majd a Python-fájlok szintaxisának ellenőrzése.
- **Node.js 24:** a formázás, nyelvválasztás és mentett beállítások tesztjei, npm-csomagok telepítése nélkül.
- **Parancsfájlok:** minden Gitben tárolt telepítő, eltávolító, frissítő és frissítési hook szintaxisának ellenőrzése; maguk a parancsfájlok nem indulnak el.
- **Dokumentáció:** helyi hivatkozások és képek, magyar/angol oldalpárok, a választott nyelven maradó navigáció, lezárt kódblokkok és elkülönített kiadási leírások. A kódblokkok példáit kihagyja. Külső webcímeket és oldalon belüli célpontokat nem ellenőriz, és a fordítások minőségét sem tudja megítélni.
- **Publikálási adatvédelem:** a meglévő forrás- és képvizsgálat, továbbá a teljes nyilvános Git-előzmény szerzői adatainak ellenőrzése. A minták alapján kereső vizsgálat további védelmet ad, de nem garantálja minden érzékeny adat felismerését.

Minden feladat a GitHub Ubuntu 24.04 gépein fut, csak olvasási jogosultsággal, a hivatalos összetevők teljes commitazonosítóhoz rögzített változatával. A letöltéshez használt hitelesítést nem őrzi meg. A folyamat nem használ tárolóban beállított titkokat, nem telepíti az alkalmazást vagy a rendszerszintű olvasókat, és nem tesz közzé kiadást, illetve nem frissíti a felhasználó asztalát. A telepítési és frissítési tesztek ideiglenes könyvtárakban dolgoznak. A későbbi automatikus futások nem fogyasztják a Codex üzenetkeretét; a GitHub saját futtatási korlátai érvényesek rájuk.

A 550 esetes QML-képi próba, a natív szolgáltatástesztek, az asztali működés és a valós hardveradatok külön, Omarchy gépen ellenőrizhetők. A sikeres GitHub-futás a felsorolt automatikus vizsgálatok eredményét igazolja az adott commitra; nem jelent minden hardverre szóló tanúsítást, független biztonsági auditot vagy kötelező összeolvasztási/kiadási feltételt. A kiadások digitális aláírása külön későbbi feladat marad.

### Függőségek és verziókeresés ellenőrzése

A függőségtesztek kötelező és választható eszközök hiányát, régi verziókat és hiányzó/régi QML-könyvtárat vizsgálnak. Ellenőrzik, hogy hibás elővizsgálat mellett nem jönnek létre telepítési könyvtárak, és a frissítő sem indul tovább. A verziókereső tesztjei a számszerű verziósorrendet, a napi/kézi gyorsítótárazást, az offline/lekérdezési hibát, a megtalált új verzió megőrzését, a hibás/jövőbeli gyorsítótárat, idegen átirányítást és korlátozott választ vizsgálják. A valódi QML-szolgáltatást kikapcsolt/bekapcsolt automatikával, zárolt gazdakörnyezettel és valós GitHub-válasszal is kipróbáltuk. A telepített szolgáltatás kézi keresése kikapcsolt napi keresés mellett is lefutott; az eredeti választás vissza lett állítva.

A natív napi kapcsoló ellenőrzése kimutatta, hogy az Omarchy parancsa szöveges logikai értéket ment: a `"false"` ugyanúgy tiltja a keresést, mint a grafikus felület logikai `false` értéke. A szolgáltatás közvetlenül figyeli a mentett választást; a panel és a szolgáltatás egyaránt normalizálja a két alakot. A `tests/service_state.py` elkülönített beállításfájl módosításával és hálózat nélkül vizsgálja a kapcsolást/zárolást. A `node tests/test_preferences.js` a hibás értékek biztonságos letiltását is ellenőrzi.

### Biztonsági átnézés

A biztonsági átnézés kiterjedt a kiadási kérés rögzített HTTPS-címére, korlátozott olvasására és hitelesítési/cookie fejlécek hiányára is. A telepített rendszerszintű fájlok/könyvtárak root tulajdonúak, normál felhasználó által nem írhatók. A két meglévő olvasón alkalmaztuk a szigorúbb Unix-címtér-/névtérprofilt, és ismét ellenőriztük a valódi érzékelőadatokat.

### Az 1.3.0 külön ellenőrzései

A JavaScript-próbák az értesítési időzítést, ismétlést, hiszterézist, hiányzó adatot, egyórás pufferhatárt, átlagolást, idővisszaállítást és konkrét sávbeli eszközválasztást vizsgálják. A Python-próbák kiterjednek a védett hőfokhatárokra, hibás parancsokra, sikertelen visszaolvasásra, Intel TCC-tesztadatokra, megbízható állapotfájlokra és SMART-jelzésekre.

A `python3 tests/controls_state.py` valódi QML-szolgáltatással ellenőrzi az új mentett beállítások élő követését, a hosszabb előzményt, a zárolás után késve érkező sor eldobását és a hőfokművelet tiltását zároláskor vagy hibás cél esetén. Nem módosít hardvert és nem indít internetes lekérdezést.

A képi mátrix 343 nézetet készített hibamentesen. A beállítások sáv-, értesítési, előzmény- és hőfoklapja, a hiányzó segédprogram, a jóváhagyásra váró és hibás állapot angolul, magyarul, arabul és egyszerűsített kínaiul, mindhárom témával szerepel. A hőfokcél valódi próbájának környezetét és sikeres 100 → 95 → 100 °C eredményét a [hőfokszabályzás](THERMAL.hu.md) tartalmazza. Az új segéd és a friss SMART-olvasó telepített root tulajdonát, jogosultságait és a forrással való egyezését is ellenőriztük.

Az 1.4.0 kilenc további egységtesztje a tartós állapotot, új rendszerindítást, alacsonyabb új plafont, sérült mentést, sikertelen visszaellenőrzést és visszaállítást fedi le. A JavaScript-próba kis mérési késésekkel reprodukálja a szaggatott görbéket, és ellenőrzi a folytonosságot, illetve a valódi hézagok megőrzését. A `python3 tests/thermal_controls.py` a főnézet és a beállítások elkülönítését, a hat csoportot, a nyelv-, téma-, frissítési és hőfokjelzések továbbítását, a visszalépést és a régi segédprogram tiltását ellenőrzi, jogosultsági művelet nélkül.

### Az 1.5.0 telepítési és elérhetőségi próbái

A varázsló próbái rögzített parancsfuttatóval és ideiglenes fájlokkal ellenőrzik a jóváhagyást, az elutasítást, a hiányzó és túl régi csomagokat, az AUR-/SMU-határt, az utólagos módot és a megőrzött beállításokat. A tesztek nem telepítenek csomagot vagy kernelmodult a CI gépére. A natív felületpróba hiányzó függőségekkel indul, majd ugyanabban a példányban visszakapja őket, és ellenőrzi a tiltás/feloldás működését. A valódi laptopon a meglévő segédek egyezését, az elutasított tervet, az alaptelepítés ismétlését és az utólagos módot is ellenőrizzük; a már telepített csomagok miatt itt nem állítunk külön friss rendszeres csomagtelepítési tesztet.
