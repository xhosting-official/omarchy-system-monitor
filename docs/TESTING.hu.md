# Ellenőrzés

[English](TESTING.md)

**1.2.0** verzió, ellenőrizve **2026. december 7-én**. A pontos asztali és hardverkörnyezetet a [kompatibilitási leírás](COMPATIBILITY.hu.md) tartalmazza.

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

Az ellenőrzések az alábbi parancsokkal ismételhetők meg:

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

A vizuális eszköz a választott könyvtárba menti a jelentést és a képeket, elkülönített futási könyvtárat használva; az asztal nyelvét és témáját nem módosítja. A `--quick` kapcsoló négy jellemző nyelvvel 148 esetet futtat. A valós NVIDIA-méréshez a gép GPU-eszközeihez is hozzá kell férni; korlátozott futtatási környezetben félrevezető illesztőprogram-hiba jelenhet meg.

A tiszta nyilvános kiadási exportban a `python3 tests/privacy_audit.py --git-history` parancsot is futtasd le. Az eredeti privát fejlesztői Git-előzmény szándékosan kimarad az exportból.

A Git-alapú telepítést/frissítést és a post-update hookot kizárólag ennek az alkalmazásnak a tárolójával ellenőrizzük. A teszt nem futtat teljes rendszerfrissítést. A jogosultságot igénylő adatolvasók root tulajdonú másolatok maradnak; a felhasználói Git-frissítés ezeket nem írja felül.

A végső dokumentációs commit feltöltése után kizárólag a `~/.config/omarchy/hooks/post-update.d/80-omarchy-system-monitor-update` hookot futtasd, majd hasonlítsd össze a telepített plugin és a forráspéldány `git rev-parse HEAD` eredményét. Ez tényleges előretekeréses frissítést ellenőriz más asztali hookok futtatása nélkül.

### Függőségek és verziókeresés ellenőrzése

A függőségtesztek kötelező és választható eszközök hiányát, régi verziókat és hiányzó/régi QML-könyvtárat vizsgálnak. Ellenőrzik, hogy hibás elővizsgálat mellett nem jönnek létre telepítési könyvtárak, és a frissítő sem indul tovább. A verziókereső tesztjei a számszerű verziósorrendet, a napi/kézi gyorsítótárazást, az offline/lekérdezési hibát, a megtalált új verzió megőrzését, a hibás/jövőbeli gyorsítótárat, idegen átirányítást és korlátozott választ vizsgálják. A valódi QML-szolgáltatást kikapcsolt/bekapcsolt automatikával, zárolt gazdakörnyezettel és valós GitHub-válasszal is kipróbáltuk. A telepített szolgáltatás kézi keresése kikapcsolt napi keresés mellett is lefutott; az eredeti választás vissza lett állítva.

A natív napi kapcsoló ellenőrzése kimutatta, hogy az Omarchy parancsa szöveges logikai értéket ment: a `"false"` ugyanúgy tiltja a keresést, mint a grafikus felület logikai `false` értéke. A szolgáltatás közvetlenül figyeli a mentett választást; a panel és a szolgáltatás egyaránt normalizálja a két alakot. A `tests/service_state.py` elkülönített beállításfájl módosításával és hálózat nélkül vizsgálja a kapcsolást/zárolást. A `node tests/test_preferences.js` a hibás értékek biztonságos letiltását is ellenőrzi.

### Biztonsági átnézés

A biztonsági átnézés kiterjedt a kiadási kérés rögzített HTTPS-címére, korlátozott olvasására és hitelesítési/cookie fejlécek hiányára is. A telepített rendszerszintű fájlok/könyvtárak root tulajdonúak, normál felhasználó által nem írhatók. A két meglévő olvasón alkalmaztuk a szigorúbb Unix-címtér-/névtérprofilt, és ismét ellenőriztük a valódi érzékelőadatokat.
