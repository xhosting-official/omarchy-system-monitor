# Security / Biztonság

## English

This document describes the current design and checks, not a guarantee of zero risk or an independent penetration-test certification.

- The monitor opens no TCP/UDP listener and provides no Internet-facing remote-control interface. Its optional diagnostic IPC uses the existing local Quickshell socket in the user's runtime directory.
- Metrics are read locally. Hardware names are bounded and rendered as plain text; shared tooltips neutralize markup. Commands use fixed argument arrays, without a shell for hardware/HTTP response data.
- The version checker requests only the fixed GitHub HTTPS release endpoint, with normal certificate verification. Cross-host/non-HTTPS redirects, oversized responses and invalid stable-version strings are rejected. Only numeric release versions and check state reach the UI; remote content is never executed. Daily checks can be disabled. GUI booleans and the native CLI's string values are both accepted; malformed supplied preferences disable automatic checking.
- Checking never installs code. Requested Git updates validate the expected repository origin and use Omarchy's fast-forward updater/manifest validation. The app-specific post-update hook also updates after a user-requested Omarchy system update.
- The graphical plugin runs **with the logged-in user's privileges inside the Omarchy shell**; it is not a security sandbox. Updated code has those same privileges. The current updater does not cryptographically verify signed releases. Trust in the repository and its maintainers remains part of the update trust model.
- Optional SMART/power helpers run as separate root-owned installed copies. A user-level Git update cannot replace that privileged code. They read SMART attributes or energy counters and atomically publish a small temperature/power cache; they do not mount, format or modify storage, change clocks/fans, or start SMART self-tests.
- Root helpers have private networking, only Unix address families, restricted namespace creation, protected system/home/kernel paths, and no new privileges. The power reader has no extra capabilities or device access. SMART requires device access and RAWIO/ADMIN capabilities, so it remains a privileged component. Standby-safe requests and timeouts reduce drive disturbance, but enclosure/firmware behavior cannot be guaranteed for every model.
- Runtime caches, private paths, credentials and old personal Git metadata are excluded from public history. Published screenshots contain deliberately visible metrics/model names, not serial numbers, IP addresses, other windows or notifications.

Regression coverage includes malformed release data, unsafe redirects, oversized responses, failure/cache behavior, CLI boolean settings and text-shaped markup. Native service preferences and installed helper permissions/profile settings are checked on the test machine. This does not prove every hardware/driver combination is defect-free.

After updating helper unit files, refresh the installed copies with `sudo ./install-smart.sh` and/or `sudo ./install-power.sh`; these changes are deliberately not applied silently by the unprivileged updater.

Do not post credentials or private diagnostics in public issues. Report a suspected vulnerability through the repository's private **Security → Report a vulnerability** channel.

## Magyar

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

Belépési adatot és privát diagnosztikát ne tegyél nyilvános hibajegybe. Feltételezett sérülékenységet a tároló privát **Security → Report a vulnerability** csatornáján jelezz.
