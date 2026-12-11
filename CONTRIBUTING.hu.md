# Közreműködés

[English](CONTRIBUTING.md) · [Dokumentáció](docs/README.hu.md) · [Főoldal](README.hu.md)

Hibajelzést, hardveres visszajelzést és természetesebb fordítást is szívesen fogadunk. A projekt az Omarchy Quickshell-környezetéhez készült közösségi bővítmény; a [kompatibilitási leírás](docs/COMPATIBILITY.hu.md) segít elkülöníteni a bővítmény, az Omarchy és a driver problémáját.

## Hibajelzés

A tároló [hibajegyei](https://github.com/xhosting-official/omarchy-system-monitor/issues) használhatók. Add meg a verziókat, a hardver típusát, az érintett funkciót, a lépéseket, valamint a várt és tapasztalt működést. Rövid, átnézett, csak a panelt mutató kép vagy videó segíthet. Jelszót, fiókkulcsot, személyes útvonalat, IP-címet, teljes beállítást vagy nyers rendszernaplót ne adj meg. Biztonsági hibát a [biztonsági leírás](SECURITY.hu.md) szerint privát módon jelezz.

## Módosítási javaslat

A telepített Git-alapú bővítmény helyett külön fejlesztői munkapéldányt használj. Írd le a felhasználó által látható változást és az ellenőrzést. A szokásos adatgyűjtés maradjon csak olvasó; járulékos módosításként ne bővíts jogosultságot, ne adj háttérben történő adatküldést és ne lazíts hőfokplafont. A kiemelt jogosultságú segédek védett telepített másolatok maradnak, kifejezett rendszergazdai jóváhagyású frissítéssel.

GitHub no-reply szerzői e-mailt használj: a publikálási ellenőrzés elutasítja a személyes/nem no-reply szerzői adatot. A közreműködésre a projekt [MIT licence](LICENSE) vonatkozik. Az MI-vel támogatott munkát a [meglévő jelöléssel](AI_DISCLOSURE.hu.md) összhangban tüntesd fel.

## Fordítás és dokumentáció

A feliratok az alkalmazás saját nyelvi fájljaiba tartoznak. Őrizd meg a helyőrzőket, tartaléknyelvet és a jobbról balra írást. Új kulcs mindegyik nyelvi fájlba kerüljön, elrendezési próbával; az automatizált ellenőrzés nem pótolja az anyanyelvi átnézést.

Az aktuális útmutatóknak külön magyar és angol oldala van, jól látható nyelvváltással és a megfelelő nyelvű dokumentáció/főoldal hivatkozásával. Mindkét változatot együtt frissítsd. A kiadási leírás teljes Magyar és English részt tartalmazzon; a korábbi leírások az akkori verziót ismertetik. Nyilvános telepítési kapcsoló, funkcióelérhetőség vagy navigáció változásakor a teszteket is frissítsd.

## Ellenőrzések

Minden parancs az [ellenőrzési leírásban](docs/TESTING.hu.md) szerepel. Futtasd a Python-/JavaScript-teszteket, a dokumentáció és az adatvédelem vizsgálatát. Felületi változáshoz Omarchy alatt natív QML-/navigációs próba és képi mátrix is kell. A hardvert módosító próba külön, kézi művelet a CI-n kívül; a korábbi célt és mentési állapotot vissza kell állítania. Más gépén jóváhagyás nélkül ne futtasd.
