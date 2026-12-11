# Nyelvek

[English](LANGUAGES.md) · [Dokumentáció](README.hu.md) · [Főoldal](../README.hu.md)

A bővítmény 41 teljes, saját JSON-fordítási fájlt tartalmaz. Lefedi az [EU mind a 24 hivatalos nyelvét](https://european-union.europa.eu/principles-countries-history/languages_en), továbbá a luxemburgit, az oroszt, az egyszerűsített és hagyományos kínait, valamint további elterjedt nyelveket. A feliratokat kizárólag ezekből a fájlokból tölti be; Linux- és Omarchy-fordításokat nem használ.

A Nyelv menüben **Rendszer követése** vagy konkrét nyelv választható. Automatikus módban először az Omarchy nyelvválasztási fájlját, majd a `LC_ALL`, `LC_MESSAGES` és `LANG` értékeit veszi figyelembe. Először a pontos régiós változatot keresi, utána az alapnyelvet, végül az angolt. Például a `hu_HU.UTF-8` magyarra, a `de-AT` németre, a `pt-BR` a külön brazil portugál fájlra mutat. A `zh-Hant`, Tajvan, Hongkong és Makaó hagyományos kínait, a többi kínai alapbeállítás egyszerűsített kínait választ. A hiányzó, üres vagy hibás felirat helyén a saját angol szöveg jelenik meg.

A számformázás és az írásirány a kiválasztott nyelvet követi. A CPU-/GPU-nevek, eszközazonosítók, mértékegységek és műszaki rövidítések változatlanok. A választás a widget `language` beállításában mentődik; új telepítésnél a `system` az alapérték.

Új nyelvhez teljes `plugin/i18n/<kód>.json` fájl és a saját `plugin/locales.json` nyelvjegyzékének bővítése szükséges. A `%1`, `%2`, `%3` helyőrzőket meg kell őrizni. Mentés előtt futtasd a fordítási teszteket és a megjelenítési ellenőrzést.

A választás parancssorból is módosítható:

```bash
omarchy bar set xhosting.system-monitor language hu
omarchy bar set xhosting.system-monitor language system
```
## Nyelvlista

| Kód | Saját név | Nyelv | EU |
| --- | --- | --- | --- |
| `ar` | العربية | arab |  |
| `bn` | বাংলা | bengáli |  |
| `bg` | Български | bolgár | ✓ |
| `zh-CN` | 简体中文 | kínai, egyszerűsített |  |
| `zh-TW` | 繁體中文 | kínai, hagyományos |  |
| `hr` | Hrvatski | horvát | ✓ |
| `cs` | Čeština | cseh | ✓ |
| `da` | Dansk | dán | ✓ |
| `nl` | Nederlands | holland | ✓ |
| `en` | English | angol | ✓ |
| `et` | Eesti | észt | ✓ |
| `fi` | Suomi | finn | ✓ |
| `fr` | Français | francia | ✓ |
| `de` | Deutsch | német | ✓ |
| `el` | Ελληνικά | görög | ✓ |
| `hi` | हिन्दी | hindi |  |
| `hu` | Magyar | magyar | ✓ |
| `id` | Bahasa Indonesia | indonéz |  |
| `ga` | Gaeilge | ír | ✓ |
| `it` | Italiano | olasz | ✓ |
| `ja` | 日本語 | japán |  |
| `ko` | 한국어 | koreai |  |
| `lv` | Latviešu | lett | ✓ |
| `lt` | Lietuvių | litván | ✓ |
| `lb` | Lëtzebuergesch | luxemburgi |  |
| `mt` | Malti | máltai | ✓ |
| `fa` | فارسی | perzsa |  |
| `pl` | Polski | lengyel | ✓ |
| `pt` | Português | portugál | ✓ |
| `pt-BR` | Português (Brasil) | brazil portugál |  |
| `ro` | Română | román | ✓ |
| `ru` | Русский | orosz |  |
| `sk` | Slovenčina | szlovák | ✓ |
| `sl` | Slovenščina | szlovén | ✓ |
| `es` | Español | spanyol | ✓ |
| `sw` | Kiswahili | szuahéli |  |
| `sv` | Svenska | svéd | ✓ |
| `tr` | Türkçe | török |  |
| `uk` | Українська | ukrán |  |
| `ur` | اردو | urdu |  |
| `vi` | Tiếng Việt | vietnámi |  |

A telepítővarázslónak és a függőségi jelentésnek saját magyar/angol szövege van. A grafikus extratelepítő magyar felületnél magyarul, egyébként angolul indul. Ettől a grafikus alkalmazás választott nyelve nem változik.
