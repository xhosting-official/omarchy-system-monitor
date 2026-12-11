# Biztonság

[English](SECURITY.md) · [Dokumentáció](docs/README.hu.md) · [Főoldal](README.hu.md)

## Választható hőfokvezérlő

Az 1.3.0 hőfokvezérlője külön telepíthető, jogosultságot igénylő író komponens. A védett indító elkülönített módban futtatja a rendszer Pythonját, és root tulajdonú telepített másolatot tölt be; nem a felhasználó által írható bővítménykönyvtárból importál. A grafikus műveletek rögzített `pkexec` programmal és argumentumlistával, aktív rendszergazdai jóváhagyást kérő polkit-szabállyal indulnak. Nincs jelszó nélküli sudo-szabály, állandó parancskiszolgáló vagy hálózati vezérlővégpont.

A vezérlő csak az `init`, `status`, `set EGÉSZ_SZÁM` és `reset` műveleteket fogadja, felhasználói elérési út nélkül. Ellenőrzi a gyári plafont, az adott rendszerindításhoz rögzíti az eredeti célt, sorba rendezi a műveleteket, és a felülettől függetlenül ismét ellenőrzi a határokat. Csak 50 °C-tól, ötfokos lépésekben, a plafonon belüli cél engedélyezett; a rögzített eredeti pontosan visszaállítható. Ismeretlen vagy többértelmű hardver, virtuális gép, nem megbízható állapot, hibás cél és sikertelen visszaolvasás esetén nem ad sikerjelzést. A sikerhez második hardveres lekérdezés szükséges. A hibás visszaolvasás önmagában nem igazolja, hogy nem történt változás; ilyenkor külön ellenőrzés és visszaállítás kell.

Az induláskori kiolvasó szolgáltatás hálózata, fájlrendszere, névterei és Linux-jogosultságai korlátozottak. A grafikus `pkexec` műveletek rövid életű root folyamatok, nem a szigorúan korlátozott, csak olvasó fogyasztásmérő szolgáltatásban futnak: a kernel, Python, RyzenAdj/kernelmodul vagy Intel kernelinterfész továbbra is kiemelt bizalmi függőség. Az SMU-modult külön, rendszergazda telepíti. Az alkalmazás nem lazítja a memóriavédelmet, Secure Bootot vagy modulaláírást, és nem állít órajelet, feszültséget, ventilátort vagy fogyasztási keretet. A root más eszközöket ettől függetlenül használhat. Részletek a [telepítésről, támogatásról és eltávolításról](docs/THERMAL.hu.md).

Az értesítések külön bekapcsolhatók, és korlátozott hosszúságú egyszerű szöveget adnak át a helyi `notify-send` programnak. A küszöb, fennállási idő, hiszterézis és eszközönkénti/feltételenkénti ismétlési idő korlátozza a jelzéseket. Eszközből származó szöveg nem fut le parancsként. Az előzmény legfeljebb egy óra adata, csak memóriában; zároláskor törlődik, késve érkező sor sem tölti vissza. Egyik funkció sem küld mérési adatokat hálózatra.

Ez a leírás a jelenlegi felépítést és ellenőrzéseket ismerteti; nem teljes kockázatmentességi ígéret vagy független behatolási tanúsítvány.

- A rendszerfigyelő nem nyit TCP-/UDP-figyelőportot, és nincs internet felől elérhető távoli vezérlési felülete. A diagnosztikai IPC a Quickshell meglévő, felhasználói futási könyvtárban lévő helyi socketjét használja.
- A méréseket helyben olvassa. A hardvernevek hossza korlátozott, egyszerű szövegként jelennek meg; a közös buboréksúgók sem értelmeznek kapott jelölőnyelvet. Hardveres/HTTP-válaszból nem készít shellparancsot; a parancsok rögzített argumentumlistát kapnak.
- A verziókereső kizárólag a GitHub rögzített HTTPS-kiadási végpontját kéri le, tanúsítvány-ellenőrzéssel. Más gépre vagy HTTP-re irányítást, túl nagy választ és hibás stabil verziószámot elutasít. A felületre csak számszerű verzió és ellenőrzési állapot jut; a kapott tartalmat nem futtatja. A napi keresés kikapcsolható. A grafikus felület logikai és az Omarchy parancsának szöveges értékeit is kezeli; hibás megadott választásnál kikapcsolja az automatikus keresést.
- A kereső nem telepít kódot. Kért Git-frissítéskor ellenőrzi a várt tárolócímet, és az Omarchy előretekeréses frissítőjét/manifestellenőrzését használja. A saját post-update hook a felhasználó által indított Omarchy-rendszerfrissítés után is frissíti az alkalmazást.
- A grafikus bővítmény **a bejelentkezett felhasználó jogaival, az Omarchy felületében fut**, nem biztonsági elkülönítésben. A friss kód ugyanezeket a jogokat kapja. A jelenlegi frissítő nem végez aláírt kiadásokra vonatkozó kriptográfiai ellenőrzést. A tároló és karbantartói megbízhatósága továbbra is a frissítési bizalom része.
- A külön kérhető SMART-/fogyasztásolvasó root tulajdonú telepített másolat. A felhasználói Git-frissítés nem cserélheti a rendszergazdai kódot. SMART-attribútumokat vagy energiaszámlálókat olvasnak, és kis hőfok-/fogyasztási gyorsítótárat írnak atomikusan. Nem csatolnak fel, nem formáznak és nem módosítanak tárhelyet, órajelet vagy ventilátort, és nem indítanak SMART-öntesztet.
- A rendszerszintű olvasóknak elkülönített hálózata van; csak Unix-címtér használható, új névterek létrehozása korlátozott, a rendszer-, home- és kernelútvonalak védettek, további jogosultság nem szerezhető. A fogyasztásolvasó nem kap extra capabilityt vagy eszközhozzáférést. A SMART eszközhozzáférést és RAWIO/ADMIN jogot igényel, tehát továbbra is emelt jogosultságú komponens. A készenléti állapotot figyelembe vevő kérés és az időkorlát csökkenti a meghajtó zavarását, de minden ház/firmware működése nem garantálható.
- A futási gyorsítótárak, privát utak, belépési adatok és régi személyes Git-metaadatok nem részei a nyilvános előzménynek. A képeken szándékosan láthatók a mérések és hardvertípusok; sorozatszám, IP-cím, más ablak és értesítés nincs rajtuk.

A regressziós ellenőrzés hibás kiadási adatot, tiltott átirányítást, túl nagy választ, hiba-/gyorsítótár-kezelést, parancssori logikai beállítást és szövegként kezelt jelölőnyelvet is vizsgál. A natív beállításokat, telepített olvasók jogosultságait és szolgáltatáskorlátait a tesztgépen ellenőrizzük. Ez nem bizonyítja minden hardver-/illesztőprogram-kombináció hibamentességét.

A segédszolgáltatások unitfájljainak változása után a telepített másolatokat a `sudo ./install-smart.sh`, illetve `sudo ./install-power.sh` paranccsal kell frissíteni; a felhasználói frissítő ezt szándékosan nem végzi el csendben.

Belépési adatot és privát diagnosztikát ne tegyél nyilvános hibajegybe. Feltételezett sérülékenységet a tároló [privát sérülékenység-bejelentő felületén](https://github.com/xhosting-official/omarchy-system-monitor/security/advisories/new) jelezz.

Az 1.4.0 a jóváhagyott célt root tulajdonú, `0600` jogosultságú `/etc/omarchy-system-monitor/thermal.json` fájlban tartja. Az indulási szolgáltatás ezt csak olvassa; írni a jóváhagyott interaktív művelet tud, sikeres hardveres visszaolvasás után, teljes fájlcserével és szinkronizálással. Új indulásnál a hardverazonosság, a gyári és aktuális firmware-plafon újraellenőrzött. Az alacsonyabb új határ nyer; hibás vagy más hardverhez tartozó beállítás nem okoz automatikus írást. A visszaállítás a mentett kérést is törli.

## Telepítő és utólagos extrák

Az 1.5.0 varázsló előbb tervet és jóváhagyást kér. A hivatalos csomagnevek rögzített listából származnak; az extrák neve és az AUR-csomagok is rögzítettek. A futó kernel fejlécneve a helyi pkgbase fájlból, szigorú névellenőrzéssel származik, a verzióilleszkedés telepítés után ellenőrzött. Az SMU külön választás; GPU-drivert, profilkezelőt vagy teljes rendszerfrissítést nem indít automatikusan. A --yes az alaptelepítés és a név szerint kijelölt extrák jóváhagyása, nem általános extrakijelölés.

A telepítő a megbízhatónak választott munkapéldány rögzített segédtelepítőit indítja sudo alatt, kifejezett extraválasztás után. Ez egyszeri rendszergazdai bizalmi döntés a forráskód és az esetleges AUR-összeállítás iránt; nem teszi a Git-kódot megbízhatóvá pusztán a jóváhagyó kérdés. Háttérben nem cserél védett segédet, és nem telepít jelszó nélküli szabályt. A hibás lépéseket jelzi; már hozzáadott csomagokat nem távolít el automatikusan.

A futás közbeni elérhetőség-jelzések a felület használhatóságát segítik. A hőfokhatár és rendszergazdai jóváhagyás ellenőrzése továbbra is a védett segéd saját feladata; egy grafikus tiltás nem biztonsági határ.
