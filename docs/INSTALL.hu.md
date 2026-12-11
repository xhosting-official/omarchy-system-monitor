# Telepítés és extra funkciók

[English](INSTALL.md) · [Dokumentáció](README.hu.md) · [Főoldal](../README.hu.md)

Az **1.5.0** verzióhoz, támogatott **Omarchy 4.6 vagy újabb** rendszerre, Quickshell-bővítménykörnyezettel. A telepítőt a bejelentkezett asztali felhasználódként indítsd, ne az egész parancs elé tett `sudo` használatával. A varázslónak saját magyar és angol szövege van; az Omarchy nyelvválasztását/nyelvi beállítását követi, egyébként angolra vált.

## Első telepítés

```bash
git clone https://github.com/xhosting-official/omarchy-system-monitor.git
cd omarchy-system-monitor
./install.sh
```

Másik lehetőség: a [kiadások](https://github.com/xhosting-official/omarchy-system-monitor/releases) ZIP-fájlját csomagold ki, majd a könyvtárában futtasd a `bash install.sh` parancsot. GitHub-fiók nem szükséges. A telepített sávelem továbbra is Git-alapú munkapéldány lesz, így a szokásos módon frissíthető.

1. A telepítő ellenőrzi a szükséges programokat és minimumverziókat. A hiányzó hivatalos csomagokat felveszi a tervbe. Túl régi rendszerösszetevő vagy hiányzó Omarchy-felület esetén előbb `omarchy update` szükséges; a varázsló nem végez rendszerfrissítést és nem telepít teljes asztali környezetet.
2. Egyenként választhatsz az extrákból. Egy extra elutasítása nem távolítja el a meglévő példányt vagy beállítást.
3. Nézd át a csomagokat, az esetleges AUR közösségi csomagokat, a segédeket és a sáv újraindítását. Jóváhagyásra indul a végrehajtás. Elutasításkor a terv megszakad.
4. A kijelölt csomagok az Omarchy csomagkezelőjével települnek. Újabb követelményellenőrzés után a sávelem és a kijelölt extrák következnek. A sáv röviden újraindul. Ha a kötelező ellenőrzés a csomagtelepítés után is hibát talál, a sávelem telepítése nem indul el.

Ha maga a Python hiányzik, külön kezdeti jóváhagyás ajánlja fel a hivatalos `python` csomagot a varázsló elindításához. A `--dry-run` ezt sem telepíti. A csomagtelepítéshez az Omarchy rendszergazdai jelszót kérhet a terminálban. A varázsló csak a kifejezetten választott rendszerszintű segédekhez használ `sudo` parancsot; az alkalmazás nem gyűjt jelszót.

## Az extrák kiválasztása

| Funkciónév | Hatása |
| --- | --- |
| `smart` | Telepíti a smartmontools csomagot és a root tulajdonú, készenléti állapotot figyelembe vevő SMART-hőfok-/állapotolvasót |
| `power` | Elérhető RAPL-felületnél telepíti a root tulajdonú, csak olvasó energiaszámláló-szolgáltatást |
| `thermal` | Felismert, támogatott felületnél telepíti a védett CPU-hőfokvezérlőt; AMD-n AUR-ból származó RyzenAdj is kellhet, a hiányzó base-devel/yay támogatással |
| `btop` | Hiány esetén telepíti a részletes folyamatfigyelőt |
| `notifications` | Hiány esetén telepíti a libnotify csomagot, és kifejezetten bekapcsolja a rendszerfigyelő értesítéseit |

A nem támogatott hardvert jelzi és kihagyja. GPU-illesztőprogramot és energiaprofil-kezelőt nem telepít vagy cserél automatikusan. A meglévő illesztőprogramok és érzékelők elérhető adatait használja. A CPU-hőfokvezérlés készenlétét friss hardveres visszaolvasás dönti el, nem egy csomag puszta jelenléte.

AMD-n a külön `ryzen_smu` modul csak sikertelen célkiolvasás után kerül felkínálásra. AUR-ból való összeállítása, a futó kernelhez illő fejléc és a modul betöltése külön választást, illetve a kifejezett `--with-smu` kapcsolót igényli. A Secure Boot-aláírás és a kernelkompatibilitás rendszergazdai teendőt is jelenthet. Sem a memóriavédelem, sem a Secure Boot nem lazul. Részletek a [hőfokvezérlés telepítésénél és korlátainál](THERMAL.hu.md).

## Extrák hozzáadása később

**Beállítások → Általános → Extrák telepítése**. Terminálban megnyílik ugyanez a varázsló, csak az extrákhoz. Parancssorból:

```bash
~/.config/omarchy/plugins/xhosting.system-monitor/install.sh --extras
```

Válassz egy vagy több extrát, majd hagyd jóvá a tervet. Ez a mód nem telepíti újra és nem rendezi át a sávelemet. A munkapéldánnyal megegyező, védett fájlokkal és bekapcsolt/aktív szolgáltatással rendelkező segéd megmarad; az elavult segéd kijelölése kifejezett, rendszergazdai frissítést jelent. A nem választott segédek és beállítások változatlanok.

A felület körülbelül tíz másodpercenként újra ellenőrzi az elérhetőséget. Hiányzó értesítési támogatás, btop, SMART-feltétel, hőfokvezérlési feltétel vagy HTTPS-bizalom esetén az érintett vezérlő letiltott, szükség szerint megnevezett hiánnyal. Telepítés után a függőségek és a szükséges hardverállapot rendelkezésre állásakor használhatóvá válik. Az értesítések telepítésének választása külön bekapcsolja a mentett értesítési beállítást; máskülönben az értesítés továbbra is külön engedélyezendő.

## Parancssori kapcsolók

| Kapcsoló | Jelentése |
| --- | --- |
| `--language hu` / `--language en` | A telepítő nyelve |
| `--extras` | Extrák beállítása meglévő telepítéshez |
| `--features smart,power` | Név szerinti extraválasztás a választókérdések nélkül |
| `--features none` | Nem kérsz új extrát |
| `--yes` | Jóváhagyja az alaptelepítést és csak a név szerint választott extrákat; nem jelöli ki az összes extrát |
| `--with-smu` | A külön AMD SMU-modul/fejléc kifejezett jóváhagyása hőfoktelepítéshez |
| `--dry-run` | Terv megjelenítése csomag-, fájl-, szolgáltatás- vagy beállításmódosítás nélkül |
| `--local` | Csak fejlesztői kézi másolat; a szokásos Git-frissítő és grafikus extratelepítő Git-alapú telepítéshez készült |

Példák:

```bash
./install.sh --dry-run --features smart,power --language hu
./install.sh --yes --features none
./install.sh --extras --features smart,btop
./install.sh --extras --features thermal --with-smu
```

Terminál nélkül kifejezett `--yes` szükséges; az extrákat ekkor is név szerint kell megadni. A rendszergazdai jóváhagyáshoz továbbra is kellhet interaktív terminál. Ellenőrizetlen letöltést ne irányíts közvetlenül shellbe.

## Mentések és helyreállítás

A sávelem telepítése az Omarchy `shell.json` fájlját és a lecserélt kézi bővítményt a `${XDG_STATE_HOME:-$HOME/.local/state}/omarchy-system-monitor/backups/` alá menti. A natív Omarchy-telepítő/frissítő manifestet és tárolócímet ellenőriz. Meglévő Git-módosítást nem dob el csendben. A Git-alapú környezet jelenleg a `~/.config/omarchy` helyet használja.

Sikertelen extra esetén az összegzés megnevezi a problémás lépést, a telepítő hibakóddal lép ki; a már sikeres csomagok/lépések és a meglévő sávelem megmaradnak. Csomagokat nem távolít el automatikusan, mert más alkalmazás is használhatja őket. Javítsd a jelzett csomag-, hálózati, jogosultsági vagy hardverhibát, majd futtasd újra a varázslót az érintett extrára. A kernelaláírás és újraindítás szükségessége rendszerfüggő. [Hibaelhárítás](TROUBLESHOOTING.hu.md).

## Frissítések

A szokásos frissítő csak olvasva ellenőrzi a függőségeket; nem telepít csendben csomagot és nem cserél védett segédet. Alkalmazásfrissítéshez a **Beállítások → Frissítés**, segédfrissítéshez vagy hiányzó függőséghez az extraválasztó használható. A post-update hook a felhasználó által indított Omarchy-frissítés után fut, és kizárólag erre a tárolóra mutat.

A közvetlen `omarchy plugin add` haladó lehetőség: megkerüli a varázslót, ezért nem telepíti a kiválasztott extrákat és az alkalmazás saját frissítési hookját. A teljes beállításhoz utána futtasd a telepített `install.sh` fájlt; csak a hookhoz az `install-update-hook.sh` használható. Az ajánlott út a fenti varázsló.

## Eltávolítás

A munkapéldányból:

```bash
./uninstall.sh
sudo ./remove-smart.sh
sudo ./remove-power.sh
sudo ./remove-thermal.sh
```

Az első parancs kikapcsolja/archiválja a sávelemet és saját frissítési hookját. A segédek közül csak az eltávolítani kívánt extrák parancsát futtasd. A hőfokvezérlés eltávolítása előbb visszaállítja a rögzített firmware-célt és törli a mentett kérést; sikertelen visszaállításkor leáll. Más segédek közös futási adatai megmaradnak. A csomagok, köztük a RyzenAdj és az SMU-modul is megmaradnak, mert más eszköz is használhatja őket. Eltávolításuk külön rendszergazdai döntés.
