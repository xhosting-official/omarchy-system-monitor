# Omarchy rendszerfigyelő

**Közösségi bővítmény Omarchy Linuxhoz. Tesztelve: Omarchy 4.6.0 · Hyprland 0.57.2 · Quickshell 0.3.2 · Qt 6.12.1.**

**ChatGPT és OpenAI Codex közreműködésével készült, MI-vel készített kódot, fordításokat és dokumentációt tartalmaz. MIT licenc.** [Eredet és MI-jelölés](AI_DISCLOSURE.hu.md) · [Kompatibilitás](docs/COMPATIBILITY.hu.md) · [Tesztelés](docs/TESTING.hu.md) · [Képek](docs/SCREENSHOTS.hu.md) · [Változások](CHANGELOG.hu.md) · [Biztonság](SECURITY.hu.md)

[English](README.md)

Tömör rendszerfigyelő az Omarchy meglévő felső sávjában. A hardveradatok és grafikonok kattintásra megnyíló panelen jelennek meg. A panel a mellékattintásra, az Escape billentyűre vagy a bezárógombra eltűnik.

## Képek

A tesztgép valós mérései a valódi QML-panelről rögzítve. A [képek leírása és mind a négy nyelvi/témaváltozat](docs/SCREENSHOTS.hu.md) külön oldalon található.

A widget előnézete valós mérésekkel, kétszeres nagyításban:

![A widget előnézete valós mérésekkel](docs/screenshots/bar-system.png)

| Magyar · Sötét | Magyar · Világos |
| --- | --- |
| ![Magyar sötét panel](docs/screenshots/hu-dark.png) | ![Magyar világos panel](docs/screenshots/hu-light.png) |

## Megjelenített adatok

| Hely | Tartalom |
| --- | --- |
| Felső sáv | CPU-terhelés és -hőfok; az elsődleges GPU terhelése és hőfoka; RAM-használat; le- és feltöltési sebesség |
| Processzor | Típus, fizikai magok és szálak száma, hardveres órajelhatárok, magonkénti aktuális órajel és terhelés, összesített grafikon, hőfok, mért csomag- és magfogyasztás |
| Videokártyák | NVIDIA és AMD eszközök, GPU-nként külön terhelési grafikon, hőfok, grafikus órajel, memóriahasználat és jelentett fogyasztás |
| Memória | Foglalt, teljes és elérhető RAM; swap használata |
| Tárhelyek | HDD-k és SSD-k típusa, fizikai kapacitása, felcsatolt fájlrendszereik foglaltsága és szabad helye, olvasási/írási sebessége, elérhető hőfoka |
| Rendszerérzékelők | A kernel által szolgáltatott további hőmérsékletek, a chip és az érzékelő saját nevével |
| Hálózat | Aktív interfészek, aktuális le- és feltöltési sebesség, forgalmi grafikon |

Az **1.4.1** magyarázó súgókat, energiaprofil- és hőkorlátozási jelzést, testreszabható sávot, tartós feltételekre kapcsolható értesítéseket, választható 2/15/30/60 perces előzményt és külön rendszergazdai jóváhagyáshoz kötött CPU-hőfokcélt ad. Részletek a [beállítások és értesítések](docs/FEATURES.hu.md), illetve a [hőfokszabályzás telepítése és korlátai](docs/THERMAL.hu.md) leírásban.

A bal kattintás a részletes panelt, a jobb kattintás a **btop** rendszerfigyelőt nyitja meg. A panelen külön btop-gomb is található. Kisebb képernyőn a részletek görgethetők.

### Megjelenés

A panel tetején **Rendszertéma**, **Világos** és **Sötét** mód választható. A választás az Omarchy `shell.json` fájljában, a widget `themeMode` beállításaként mentődik, és minden monitoron érvényesül.

Az alapértelmezett **Rendszertéma** élőben követi az Omarchy színeit. A Világos és Sötét mód a részletes panelhez ad állandó, jól olvasható színpalettát. A sávban megjelenő értékek a sáv aktuális színeit használják. A betűméretet, térközöket, kereteket és animációkat az Omarchy stílusbeállításai adják.

### Nyelv

A felület minden szövegét a bővítmény **41 saját fordítási fájlja** tartalmazza. Linux- és Omarchy-fordítási szótárakat nem használ. A **Nyelv** menüben **Rendszer követése** vagy egy konkrét nyelv választható. A választás mentődik, és minden monitoron érvényesül. Új telepítésnél a rendszer követése az alapértelmezés.

Az automatikus mód először az Omarchy nyelvválasztását olvassa, ennek hiányában az asztali munkamenet nyelvét (`LC_ALL`, `LC_MESSAGES`, `LANG`). Régiós változatnál először a pontos, majd az alapnyelvi fájlt keresi. Nem támogatott nyelvnél és hiányzó feliratnál a bővítmény saját angol szövegére esik vissza. A kínai írásrendszer és régió alapján egyszerűsített vagy hagyományos kínai változatot választ. Automatikus módban az Omarchy nyelvváltását élőben követi.

A számformázás és az írásirány a kiválasztott nyelvhez igazodik a Qt területi beállításain keresztül. Az arab, perzsa és urdu felület a rendszer nyelvétől függetlenül jobbról balra rendeződik. [Teljes nyelvlista és visszaesési szabályok](docs/LANGUAGES.hu.md).

## Követelmények

A telepítő **fájlmódosítás előtt** ellenőrzi a kötelező parancsokat és minimumverziókat, a választható eszközöket külön jelzi. A `./check-dependencies.sh` csak olvasó jelentést ad (`--language hu`, `--language en` vagy `--json`). A hiányzó alapcsomagokat nem telepíti csendben. [Részletes függőségtáblázat](docs/DEPENDENCIES.hu.md).

- Quickshell-alapú Omarchy a hozzá tartozó bővítménykezelővel. Ellenőrizve: **Omarchy 4.6.0**.
- Python 3 és `lsblk`; ezek általában az Omarchy részei.
- NVIDIA-adatokhoz működő NVIDIA-illesztőprogram és `nvidia-smi`.
- AMD- és egyéb hőmérsékletekhez megfelelő kernelillesztőprogram és `/sys`-adatok.
- Opcionális HDD-/ATA-hőfokhoz `smartmontools` és a mellékelt rendszersegéd.

## Telepítés

A Git-alapú bővítmény telepítése:

```bash
git clone https://github.com/xhosting-official/omarchy-system-monitor.git
cd omarchy-system-monitor
./install.sh
```

A tároló nyilvános. A klónozáshoz és a telepítéshez nem szükséges GitHub-fiók.

A telepítő ellenőrzi a gyökérkönyvtári manifestet, elmenti a meglévő kézi telepítést és a `shell.json` fájlt, majd az `omarchy plugin add` paranccsal Git-munkapéldányt telepít a `~/.config/omarchy/plugins/xhosting.system-monitor/` könyvtárba. A beállításokat megőrzi. A widgetet a sáv jobb oldali részének elejére helyezi, felteszi ennek az alkalmazásnak a rendszerfrissítés utáni hookját, majd röviden újraindítja az Omarchy felületét, hogy a friss QML-komponensek töltődjenek be. A többi widgetet és tárolót nem módosítja.

Közvetlen telepítés Omarchy-parancsokkal:

```bash
omarchy plugin add https://github.com/xhosting-official/omarchy-system-monitor.git --enable --yes
~/.config/omarchy/plugins/xhosting.system-monitor/install-update-hook.sh
```

A mentések a `${XDG_STATE_HOME:-$HOME/.local/state}/omarchy-system-monitor/backups/` könyvtárba kerülnek. A Git-alapú telepítés az Omarchy szokásos `~/.config` könyvtárát használja. A `--local` kapcsoló fejlesztési példányok telepítésére szolgál a Git-alapú éles telepítés előtt.

### HDD-k és SATA-meghajtók hőfoka

Az NVMe-hőmérsékleteket közvetlenül a kernel érzékelőiből olvassa. Támogatott ATA-meghajtóknál az UDisks meglévő hőmérsékletadatai is használhatók. USB-s házaknál közvetlen SMART-hozzáférésre lehet szükség; ehhez telepíthető a külön olvasó:

```bash
sudo ./install-smart.sh
```

Ez szükség esetén telepíti a `smartmontools` csomagot, és egy root tulajdonú olvasót helyez el a `/usr/local/lib/omarchy-system-monitor/` könyvtárban. Egy systemd-időzítő percenként kiolvassa a SMART-hőfokokat, és csak az eszközneveket, illetve hőmérsékleteket teszi elérhetővé a `/run/omarchy-system-monitor/smart.json` fájlban.

A segéd a `smartctl -n standby,0` kapcsolóval kér készenléti állapotot figyelembe vevő olvasást, korlátozott várakozási idővel. Nem csatol fel lemezeket, és nem módosítja a SMART- vagy energiabeállításokat. A hozzáférés és az alvó állapot felismerése a háztól és az illesztőprogramtól függ. Nem támogatott vagy alvó lemeznél hiányozhat a hőfok, a kapacitás ilyenkor is látható. A tárolt SMART-adatok három perc után elévülnek.

### Mért CPU-fogyasztás

Ha a RAPL-energiaszámlálókhoz rendszergazdai hozzáférés szükséges, bekapcsolható a külön olvasó:

```bash
sudo ./install-power.sh
```

Ez egy root tulajdonú, csak olvasó szolgáltatást telepít. Az energiaszámlálók két másodpercenkénti különbségéből számít wattban kifejezett fogyasztást, és a `/run/omarchy-system-monitor/power.json` fájlban teszi közzé. Nincs eszközhozzáférése vagy további Linux-jogosultsága. A CPU-sor a mért csomagfogyasztást mutatja; ha a hardver külön méri, a CPU-magok fogyasztása is megjelenik. A teljes csomagfogyasztás az integrált GPU-t és más lapkán belüli részeket is tartalmazhatja.

Olvasható RAPL-adat hiányában támogatott Ryzen APU-nál az AMD driver közös `PPT · APU` értéke jelenhet meg. A nem támogatott érték hiányzó marad. A mérés forrását a panel jelzi; a terhelésből nem becsül fogyasztást.

A hőfokcél a **Beállítások → CPU °C** csoportban állítható. A nyelv és a téma a **Beállítások → Általános**, a frissítési lehetőségek a **Beállítások → Frissítés** alatt találhatók. A főnézetben mérések vannak, legalul csak a verziószám marad. A **Mentés és alkalmazás** gomb a következő rendszerindításokra is menti a jóváhagyott értéket; az aktuális gyári/firmware-határok minden induláskor újra érvényesülnek. A régi védett vezérlőt külön frissítsd: `sudo ./install-thermal.sh`.

## Frissítés és eltávolítás

A részletes nézet **Frissítés** gombja a mellékelt frissítőt indítja, amely az Omarchy natív bővítményfrissítőjét használja, és alkalmazás előtt meg tudja mutatni a változásokat. Ezután röviden újraindítja az Omarchy felületét, így a korábban lefordított QML-komponensek miatt nem marad látható a régi nézet. A gomb mellett látható az aktuális, háromtagú verziószám.

```bash
~/.config/omarchy/plugins/xhosting.system-monitor/update.sh
```

A telepített `post-update` hook az `omarchy update` után ennek az alkalmazásnak a frissítését is lefuttatja, kizárólag az `xhosting-official/omarchy-system-monitor` tárolóból. Gyors előretekerést és az Omarchy manifestellenőrzését használja. Git-letöltés csak kért telepítéskor/frissítéskor történik. A külön, kikapcsolható verzióellenőrzést az alábbi rész ismerteti. Ütköző helyi Git-módosítás esetén nem írja felül a munkát.

Parancssori frissítéskor a felület akkor indul újra, ha változott a telepített Git-commit. Már naprakész fájlok mellett beragadt felülethez a munkapéldányban futtatott `./update.sh --reload` vagy a **Frissítés** gomb használható. A natív `omarchy restart shell` tiszteletben tartja a képernyőzárat; ha emiatt megtagadja az újraindítást, feloldás után ismételd meg a `./update.sh --reload` parancsot. A nyelv és a téma megmarad, a memóriában tárolt grafikonok újra gyűlnek.

### Elérhető frissítés jelzése

A napi verziókeresés **alapértelmezetten be van kapcsolva**; a panel **Napi keresés** gombjával kikapcsolható. A **Keresés** kézzel is ellenőrzi a kiadásokat, kikapcsolt napi keresés mellett is. Újabb stabil kiadásnál a sávban **↑ vX.Y.Z**, a részletes nézetben pedig az új verzió száma jelenik meg. A frissítést az Omarchy segítségével a **Frissítés** gomb alkalmazza.

A kereső kizárólag a GitHub rögzített, legújabb kiadást lekérő HTTPS-végpontját éri el, bejelentkezés nélkül, alapesetben 24 óránként egyszer. Az eredményt és a sikertelen próbát újraindítások között is tárolja; kézi kérésnél legalább 60 másodperc telik el két hálózati próbálkozás között. Elérhetetlen API, lekérdezési korlát vagy hibás válasz esetén ellenőrzési hibát jelez, nem állítja, hogy biztosan naprakész. A korábban megtalált újabb verzió jelzése egy későbbi hálózati hibánál is megmarad. A kereső nem tölt le és nem telepít kódot, nem küld hardveradatokat, és zárolt munkamenetben szünetel. A `~/.cache/omarchy-system-monitor/updates.json` fájl csak verziószámokat, időbélyegeket és ellenőrzési állapotot tárol.

Az automatikus választás az `automaticUpdates` beállításban mentődik. Parancssorból: `omarchy bar set xhosting.system-monitor automaticUpdates false` (visszakapcsolás: `true`).

A SMART- és fogyasztásolvasó root tulajdonú másolatként települ. Ha ezek kódja változik, az érintett példányt friss munkapéldányból a `sudo ./install-smart.sh` vagy `sudo ./install-power.sh` paranccsal lehet megújítani. A felhasználói Git-frissítés nem cserél csendben rendszergazdai kódot.

A widget eltávolítása:

```bash
./uninstall.sh
```

Ez kikapcsolja a bővítményt, a fájljait pedig archiválja. A külön rendszerolvasó eltávolítása:

```bash
sudo ./remove-smart.sh
sudo ./remove-power.sh
```

A `smartmontools` csomag megmarad, mert más program is használhatja.

## Az adatok értelmezése

- A CPU-, memória-, lemezforgalmi, hálózati és kernelhőmérséklet-adatokat egyetlen közös Python-folyamat gyűjti **2 másodpercenként**, több monitor esetén is.
- Az NVIDIA-adatok **4 másodpercenként** frissülnek. A futás közben felfüggesztett NVIDIA-eszközt a gyűjtő alvóként jelzi.
- A meghajtók felderítése és a SMART-gyorsítótár olvasása **30 másodpercenként**, a rendszerszintű SMART-olvasó **60 másodpercenként** fut.
- A mag- és szálszám az online Linux-topológiát mutatja. A minimum- és maximumórajel a `cpuinfo_min_freq` / `cpuinfo_max_freq` adatból származik: az illesztőprogram által jelentett hardverhatár, nem az aktuális energiaprofil korlátja vagy külön ellenőrzött gyártói boostígéret. Az aktuális órajel forrása sorrendben a `cpuinfo_cur_freq`, a `scaling_cur_freq`, majd a `/proc/cpuinfo`. Egy fizikai mag mellett az SMT-szálai közül a legmagasabb elérhető órajel látható; a fejléc ezek magonkénti átlaga. Az egység automatikusan MHz/GHz között vált.
- A fizikai mag terhelése a hozzá tartozó logikai SMT-szálak CPU-idő szerinti terhelésének átlaga. A topológia a külön processzorcsomagok magjait is megkülönbözteti. A GPU-k grafikonja az állandó PCI-eszközazonosítóhoz kötődik, így az eszközsorrend változása nem keveri össze a görbéket.
- A grafikonok **60 átlagolt időszakaszt** mutatnak, választható 2/15/30/60 perces ablakban. A memóriában legfeljebb egy óra korlátozott méretű mérési adata marad meg. Zároláskor az előzmény törlődik, és a felhasználói adatgyűjtő leáll. Az előzmény nem kerül lemezre.
- A hálózati számlálók az alapértelmezett útvonal interfészeit, ennek hiányában az aktív fizikai kapcsolatokat figyelik. Az értékek **bájt/másodpercben** értendők; a rövid K/M/G jelölések 1024-es váltást használnak.
- A fizikai lemezkapacitás tízes alapú GB/TB, a fájlrendszer- és memóriaadatok kettes alapú KiB/MiB/GiB/TiB egységben jelennek meg. A szabad hely a fájlrendszer által fenntartott tartalék miatt eltérhet a teljes és foglalt hely különbségétől.
- Egy btrfs-fájlrendszer több alkötetét nem számolja többször. A nem felcsatolt lemeznél a kapacitást mutatja, automatikus felcsatolás nélkül.
- AMD APU esetén a teljesítményadat **PPT** jelölést kap, mert a driver a teljes lapkacsomag fogyasztását is jelentheti.
- A további érzékelők megtartják a kernel szerinti nevüket, például `acpitz` vagy `mt7921_phy0`. Az ACPI-hőzóna nem kap automatikusan alaplapi chipset-megnevezést.

Az adatgyűjtés helyben történik. Az adatgyűjtő nem küld hálózati kéréseket vagy telemetriát, és nem ment mérési előzményeket lemezre. A hardvernevek hossza korlátozott, megjelenítésük egyszerű szövegként történik.

### CPU-terhelés és órajel

A CPU-terhelés azt mutatja, hogy a logikai processzorok a mérési időszak mekkora részében dolgoztak. Ezt a Linux `/proc/stat` számlálóinak változásából számítjuk; az üresjáratot és az I/O-várakozást kihagyjuk. Ha egy mag a két másodperces időszakból 0,4 másodpercet dolgozik, az körülbelül **20% terhelés**, akkor is, ha közben 5 GHz-en fut. Az órajel a leolvasáskor jelentett frekvencia, ezért magas órajel mellett is sok idő telhet pihenéssel. Az aktuális és maximális órajel aránya más adatot mutatna, nem a kihasználtságot. Részletek a kernel [CPU-időmérésről](https://docs.kernel.org/filesystems/proc.html#miscellaneous-kernel-statistics-in-proc-stat) és [órajel-szabályzásról](https://docs.kernel.org/admin-guide/pm/cpufreq.html) szóló leírásában.

Az összterhelést a kernel összesített CPU-időszámlálói adják. A fizikai mag mellett az SMT-szálai átlagos terhelése jelenik meg. Ha minden maghoz ugyanannyi szál tartozik, a magok kijelzett átlaga közel azonos az összterheléssel; a rövid mérési időszak, a számlálók felbontása és a kerekítés kisebb eltérést okozhat. Eltérő szálszám esetén a magokat a hozzájuk tartozó szálak számával kell súlyozni. Az SMT-százalék processzoridőt fejez ki, nem a fizikai mag elméleti számítási teljesítményének arányát. A minimum- és maximumórajel a külön megjelenített órajel értelmezését segíti.

## Fejlesztés és ellenőrzés

A [GitHub Actions](https://github.com/xhosting-official/omarchy-system-monitor/actions/workflows/checks.yml) minden feltöltésnél és módosítási javaslatnál lefuttatja a regressziós teszteket Python 3.10 és 3.14 alatt, valamint a JavaScript-, parancsfájl-, dokumentációs és publikálási adatvédelmi ellenőrzéseket. Kézzel is elindítható. A részleteket és a helyben futtatható parancsokat az [ellenőrzési leírás](docs/TESTING.hu.md#automatikus-projektellenőrzés) tartalmazza.

```bash
python3 -m unittest discover -s tests -p 'test_*.py' -v
node tests/test_format.js
node tests/test_language.js
node tests/test_preferences.js
node tests/test_history.js
node tests/test_alerts.js
python3 tools/check_docs.py
python3 tests/visual_matrix.py
python3 tests/privacy_audit.py
omarchy plugin validate .
omarchy agent look plugin .
```

A Python-tesztek a CPU-/SMT-idő számítását, az órajelforrások sorrendjét és mértékegységváltását, az energiaszámláló átfordulását, a fordítások teljességét, a számlálók nullázódását, a fájlrendszerek egyszeri beszámítását, a hiányzó adatokat, az alvó GPU kezelését és a szenzornevek korlátozását ellenőrzik. A JavaScript-tesztek a nyelvválasztást, az angolra visszaesést, a GPU-nként külön tárolt előzményeket, a formázást és a jelölőnyelvre emlékeztető buboréksúgó-szövegek kezelését vizsgálják. Az `omarchy agent look plugin` az aktuális asztali témával készít előnézetet.

A QML-szolgáltatás egyetlen adatgyűjtőt tart fenn. A `Widget.qml` a sávelem és a panel vezérlője, a `PanelContent.qml` a részletes nézet, az `Appearance.qml` a három paletta, a `Labels.qml` és a `Language.js` pedig a saját fordítási fájlok és az angol tartalék kiválasztását végzi. A nyelvek leírását a saját `locales.json` tartalmazza. A telepített bővítmény az Omarchy által kezelt Git-munkapéldány. Fejlesztéshez külön munkakönyvtárat használj; a mentett kiadások a natív frissítővel kerülnek a felületre.

A dokumentáció külön angol (`*.md`) és magyar (`*.hu.md`) oldalakból áll. A kiadási leírás teljes magyar és angol részt tartalmaz; a biztonsági megjegyzések, frissítési útmutatók és licenc-/MI-jelölések mindig a saját nyelvük részébe kerülnek.

## Hibaelhárítás

**Hiányzó GPU-adat:** ellenőrizd a `nvidia-smi` működését, illetve az AMD `/sys/class/drm` adatait. A nem elérhető érték helyén `—` jelenik meg.

**Hiányzó HDD-hőfok:** ellenőrizd a `systemctl status omarchy-system-monitor-smart.timer` kimenetét és a `/run/omarchy-system-monitor/smart.json` fájlt. A lemeznek és a háznak támogatnia kell a SMART-továbbítást. A hőfok nem felcsatolt lemeznél is olvasható lehet.

**Hiányzó chipset-érzékelő:** csak a kernel által biztosított szenzorok jelenhetnek meg. Az elérhető chipneveket a `sensors` paranccsal lehet megnézni.

**Nem jelenik meg a widget:** futtasd az `omarchy plugin validate ~/.config/omarchy/plugins/xhosting.system-monitor`, majd az `omarchy-shell shell reloadPlugins` és az `omarchy bar put xhosting.system-monitor --section right --index 0` parancsokat.

**Témaválasztás parancssorból:** az `omarchy bar set xhosting.system-monitor themeMode system` utolsó értéke `system`, `light` vagy `dark` lehet.

## Adatvédelem és publikálás

A [adatvédelmi leírás](docs/PRIVACY.hu.md) leírja, mi kerülhet a képekre és a kiadási csomagba. Futásidejű minták, helyi mentések, abszolút munkaállomás-útvonalak és diagnosztikai naplók nem kerülnek a tárolóba.

## Licenc

MIT. Részletek: [LICENSE](LICENSE).
