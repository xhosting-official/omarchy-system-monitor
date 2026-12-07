# Languages / Nyelvek

## English

The plugin owns 41 complete JSON translation catalogs. They cover all [24 official EU languages](https://european-union.europa.eu/principles-countries-history/languages_en), Luxembourgish, Russian, Simplified and Traditional Chinese, and additional widely used languages. Every interface phrase comes from these files; neither Linux nor Omarchy supplies the translations.

The Language menu offers **Follow system** or an explicit language. Automatic mode reads the Omarchy language-choice file, then `LC_ALL`, `LC_MESSAGES` and `LANG`. It uses the exact regional catalog, then the base language, then English. For example, `hu_HU.UTF-8` resolves to `hu`, `de-AT` to `de`, and `pt-BR` to its own catalog. `zh-Hant`, Taiwan, Hong Kong and Macao select Traditional Chinese; other Chinese defaults select Simplified Chinese. Missing, empty or invalid translated strings fall back to the bundled English string.

Number formatting and text direction follow the chosen language. CPU/GPU names, device identifiers, SI/binary units and technical abbreviations remain unchanged. The preference is stored in the widget's `language` setting; `system` is the installation default.

```bash
omarchy bar set xhosting.system-monitor language hu
omarchy bar set xhosting.system-monitor language system
```

To add a language, create a complete `plugin/i18n/<code>.json` and add its native name, English name, number locale and optional `rtl` direction to `plugin/locales.json`. Preserve `%1`, `%2`, `%3` placeholders. Run the catalog and language tests and render the interface before committing.

## Magyar

A bővítmény 41 teljes, saját JSON-fordítási fájlt tartalmaz. Lefedi az [EU mind a 24 hivatalos nyelvét](https://european-union.europa.eu/principles-countries-history/languages_en), továbbá a luxemburgit, az oroszt, az egyszerűsített és hagyományos kínait, valamint további elterjedt nyelveket. A feliratokat kizárólag ezekből a fájlokból tölti be; Linux- és Omarchy-fordításokat nem használ.

A Nyelv menüben **Rendszer követése** vagy konkrét nyelv választható. Automatikus módban először az Omarchy nyelvválasztási fájlját, majd a `LC_ALL`, `LC_MESSAGES` és `LANG` értékeit veszi figyelembe. Először a pontos régiós változatot keresi, utána az alapnyelvet, végül az angolt. Például a `hu_HU.UTF-8` magyarra, a `de-AT` németre, a `pt-BR` a külön brazil portugál fájlra mutat. A `zh-Hant`, Tajvan, Hongkong és Makaó hagyományos kínait, a többi kínai alapbeállítás egyszerűsített kínait választ. A hiányzó, üres vagy hibás felirat helyén a saját angol szöveg jelenik meg.

A számformázás és az írásirány a kiválasztott nyelvet követi. A CPU-/GPU-nevek, eszközazonosítók, mértékegységek és műszaki rövidítések változatlanok. A választás a widget `language` beállításában mentődik; új telepítésnél a `system` az alapérték.

Új nyelvhez teljes `plugin/i18n/<kód>.json` fájl és a saját `plugin/locales.json` nyelvjegyzékének bővítése szükséges. A `%1`, `%2`, `%3` helyőrzőket meg kell őrizni. Mentés előtt futtasd a fordítási teszteket és a megjelenítési ellenőrzést.

## Language list / Nyelvlista

| Code / Kód | Native name / Saját név | English | Magyar | EU |
| --- | --- | --- | --- | --- |
| `ar` | العربية | Arabic | arab |  |
| `bn` | বাংলা | Bengali | bengáli |  |
| `bg` | Български | Bulgarian | bolgár | ✓ |
| `zh-CN` | 简体中文 | Chinese (Simplified) | kínai, egyszerűsített |  |
| `zh-TW` | 繁體中文 | Chinese (Traditional) | kínai, hagyományos |  |
| `hr` | Hrvatski | Croatian | horvát | ✓ |
| `cs` | Čeština | Czech | cseh | ✓ |
| `da` | Dansk | Danish | dán | ✓ |
| `nl` | Nederlands | Dutch | holland | ✓ |
| `en` | English | English | angol | ✓ |
| `et` | Eesti | Estonian | észt | ✓ |
| `fi` | Suomi | Finnish | finn | ✓ |
| `fr` | Français | French | francia | ✓ |
| `de` | Deutsch | German | német | ✓ |
| `el` | Ελληνικά | Greek | görög | ✓ |
| `hi` | हिन्दी | Hindi | hindi |  |
| `hu` | Magyar | Hungarian | magyar | ✓ |
| `id` | Bahasa Indonesia | Indonesian | indonéz |  |
| `ga` | Gaeilge | Irish | ír | ✓ |
| `it` | Italiano | Italian | olasz | ✓ |
| `ja` | 日本語 | Japanese | japán |  |
| `ko` | 한국어 | Korean | koreai |  |
| `lv` | Latviešu | Latvian | lett | ✓ |
| `lt` | Lietuvių | Lithuanian | litván | ✓ |
| `lb` | Lëtzebuergesch | Luxembourgish | luxemburgi |  |
| `mt` | Malti | Maltese | máltai | ✓ |
| `fa` | فارسی | Persian | perzsa |  |
| `pl` | Polski | Polish | lengyel | ✓ |
| `pt` | Português | Portuguese | portugál | ✓ |
| `pt-BR` | Português (Brasil) | Portuguese (Brazil) | brazil portugál |  |
| `ro` | Română | Romanian | román | ✓ |
| `ru` | Русский | Russian | orosz |  |
| `sk` | Slovenčina | Slovak | szlovák | ✓ |
| `sl` | Slovenščina | Slovenian | szlovén | ✓ |
| `es` | Español | Spanish | spanyol | ✓ |
| `sw` | Kiswahili | Swahili | szuahéli |  |
| `sv` | Svenska | Swedish | svéd | ✓ |
| `tr` | Türkçe | Turkish | török |  |
| `uk` | Українська | Ukrainian | ukrán |  |
| `ur` | اردو | Urdu | urdu |  |
| `vi` | Tiếng Việt | Vietnamese | vietnámi |  |
