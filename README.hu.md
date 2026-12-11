# Omarchy rendszerfigyelő

[English](README.md) · [Dokumentáció](docs/README.hu.md)

![Omarchy rendszerfigyelő — fekvő borítókép az angol felülettel](docs/promo/discord-cover-en.png)

*Az angol felület alapján, MI közreműködésével készült borítókép. [Képernyőképek az alkalmazásról](docs/SCREENSHOTS.hu.md).*

Kompakt hardverfigyelő az Omarchy sávján: kattintásra részletes CPU-, GPU-, memória-, tárhely-, érzékelő- és hálózati adatok. A mérések és a rendezett beállítások külön nézetben jelennek meg.

**1.5.0 verzió · Omarchy Linuxhoz készült közösségi bővítmény · MIT licenc.**

**ChatGPT és OpenAI Codex közreműködésével készült.** MI-vel készített és MI-vel támogatott kódot, fordításokat, dokumentációt és teszteket tartalmaz. [Az MI szerepe](AI_DISCLOSURE.hu.md). Független közösségi projekt, nem hivatalos Omarchy- vagy OpenAI-termék.

Tesztelve: **Omarchy 4.6.0 · Hyprland 0.57.2 · Quickshell 0.3.2 · Qt 6.12.1**. Részletek a [kompatibilitásról és hardveres korlátokról](docs/COMPATIBILITY.hu.md).

## Telepítés

Nyiss terminált a szokásos asztali felhasználódként:

```bash
git clone https://github.com/xhosting-official/omarchy-system-monitor.git
cd omarchy-system-monitor
./install.sh
```

A varázsló ellenőrzi a követelményeket, egyenként felkínálja az extrákat, megmutatja a tervet, majd jóváhagyást kér a hiányzó csomagok és a sávelem telepítéséhez. Csak a kiválasztott extrák kerülnek fel; a meglévő beállítások megmaradnak. Rendszergazdai jóváhagyás csak a csomagkezelőhöz és a kijelölt rendszerszintű segédekhez szükséges. A sávelem telepítése után az Omarchy sávja röviden újraindul. GitHub-fiók nem kell hozzá.

Ha nincs Git, töltsd le és csomagold ki a [kiadások](https://github.com/xhosting-official/omarchy-system-monitor/releases) ZIP-fájlját, nyiss terminált a könyvtárában, majd futtasd a `./install.sh` parancsot.

[Részletes telepítési leírás, kapcsolók és helyreállítás](docs/INSTALL.hu.md).

## Extra funkciók — most vagy később

| Választás | Mit ad hozzá? |
| --- | --- |
| Meghajtóhőfokok és SMART | Telepíti a smartmontools csomagot és a külön, rendszergazdai olvasót |
| CPU-fogyasztás | Támogatott hardveren telepíti a csak olvasó RAPL-segédet |
| CPU-hőfokcél | Telepíti a külön vezérlőt; támogatott AMD-n RyzenAdj és külön jóváhagyott SMU-modul is kellhet |
| Részletes folyamatfigyelő | Szükség esetén telepíti a btop programot |
| Értesítések | Szükség esetén telepíti a libnotify csomagot, és bekapcsolja a rendszerfigyelő értesítéseit |

Utólag: **Beállítások → Általános → Extrák telepítése**, vagy:

```bash
~/.config/omarchy/plugins/xhosting.system-monitor/install.sh --extras
```

A nem használható vezérlők letiltva jelennek meg, a hiányzó összetevő megnevezésével. Az adatgyűjtő körülbelül tíz másodpercenként újra ellenőrzi az elérhetőséget; az utólag telepített extrák vezérlői elérhetővé válnak, a többi választás módosítása nélkül. Az érzékelőadat továbbra is a hardvertől és az illesztőprogramtól függ; a telepítő nem telepít GPU-illesztőprogramot, és nem talál ki hiányzó mérést.

## Használat

- Bal kattintásra a mérések nyílnak meg; jobb kattintásra az elérhető btop indul.
- **Beállítások → Általános:** nyelv, rendszertéma/világos/sötét megjelenés és az extrák telepítője.
- **Sáv:** látható mezők és eszközök. **Előzmények:** 2/15/30/60 perces grafikonok és btop. **Értesítések:** küszöbök és időzítés.
- **CPU °C:** támogatott CPU-hőfokcél mentése/alkalmazása, ellenőrzése és visszaállítása. A mentett cél induláskor újra érvényesített gyári/firmware-határokon belül alkalmazódik.
- **Frissítés:** kiadáskeresés, napi keresés és frissítő. A láblécben kizárólag verziószám szerepel.
- A **Vissza**, illetve a Beállításokban az Escape a mérésekhez vezet. A főnézeten az Escape, a bezárógomb vagy a panelen kívüli kattintás bezárja a panelt.

A felület **41 saját nyelvi fájlt** használ. Alapértelmezetten az Omarchy nyelvválasztását, majd az asztali nyelvi beállítást követi; nem támogatott nyelvnél a saját angol szövegekre vált. Az Általános csoportban konkrét nyelv is választható. A feliratok nem Linux-/Omarchy-szótárból származnak. A téma és a nyelv mentődik, több monitoron is közös. [Nyelvek és tartaléknyelv](docs/LANGUAGES.hu.md) · [Minden beállítás részletesen](docs/FEATURES.hu.md).

## Képek

A tényleges alkalmazáskomponensből, valós mérésekkel kirajzolt képek. [Minden nézet, készítési mód és adatvédelmi tudnivalók](docs/SCREENSHOTS.hu.md).

![A tömör sáv előnézete](docs/screenshots/bar-system.png)

| Mérések | Beállítások |
| --- | --- |
| ![Magyar sötét mérések](docs/screenshots/hu-dark.png) | ![Magyar sötét beállítások](docs/screenshots/hu-dark-general.png) |

## Frissítés és eltávolítás

**Beállítások → Frissítés → Frissítés**, vagy:

```bash
~/.config/omarchy/plugins/xhosting.system-monitor/update.sh
```

Az alkalmazás saját post-update hookja a felhasználó által indított `omarchy update` után is frissíti, kizárólag ebből a tárolóból. A frissítés az Omarchy Git-/manifestellenőrzését használja; ütköző helyi módosításnál leáll, nem írja felül a munkát. Módosult commit után újraindul a felület; beragadt lefordított QML-nézethez külön a `./update.sh --reload` használható. A telepített sávelem helye `~/.config/omarchy/plugins/xhosting.system-monitor/`.

A napi kiadáskeresés alapértelmezetten bekapcsolt, a Frissítés csoportban kikapcsolható. A GitHub rögzített kiadási végpontját használja, gyorsítótárral és korlátozott kézi ismétléssel. A keresés nem telepít kódot és nem küld hardveradatokat. Új kiadás a sávon és a Frissítés csoportban jelenik meg. [Függőségek](docs/DEPENDENCIES.hu.md) · [Biztonság](SECURITY.hu.md).

A védett segédek hozzáadásához/frissítéséhez indítsd újra az extraválasztót, és jelöld ki őket. A felhasználói Git-frissítés nem cserél root tulajdonú másolatot. A munkapéldánnyal és a bekapcsolt szolgáltatással megegyező segéd megmarad.

A munkapéldányban futtatott `./uninstall.sh` kikapcsolja és archiválja a sávelemet és frissítési hookját. A rendszerszintű segédek külön távolíthatók el: `sudo ./remove-smart.sh`, `sudo ./remove-power.sh`, `sudo ./remove-thermal.sh`. A hőfokvezérlő eltávolítása előbb visszaállítja a rögzített célt és törli a mentett kérést. A közösen használt csomagok megmaradnak. [Részletes eltávolítás és mentések](docs/INSTALL.hu.md#eltávolítás).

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

## Segítség, fejlesztés és licenc

[Dokumentációs áttekintő](docs/README.hu.md) · [Hibaelhárítás](docs/TROUBLESHOOTING.hu.md) · [Ellenőrzés](docs/TESTING.hu.md) · [Közreműködés](CONTRIBUTING.hu.md) · [Változások](CHANGELOG.hu.md) · [Adatvédelem](docs/PRIVACY.hu.md).

Az adatgyűjtés helyben történik; az előzmény memóriában marad, zároláskor törlődik. A hiányzó mérés hiányzó marad. Emelt jogosultságú vezérlés előtt olvasd el a hardveres és hőfokkorlátokat. [Biztonság és bizalmi határok](SECURITY.hu.md).

MIT. Részletek: [LICENSE](LICENSE). ChatGPT és OpenAI Codex közreműködésével készült; [az MI szerepe](AI_DISCLOSURE.hu.md).
