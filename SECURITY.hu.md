# Biztonság

[English](SECURITY.md)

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
