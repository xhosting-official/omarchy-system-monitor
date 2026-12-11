# Languages

[Magyar](LANGUAGES.hu.md) · [Documentation](README.md) · [Home](../README.md)

The plugin owns 41 complete JSON translation catalogs. They cover all [24 official EU languages](https://european-union.europa.eu/principles-countries-history/languages_en), Luxembourgish, Russian, Simplified and Traditional Chinese, and additional widely used languages. Every interface phrase comes from these files; neither Linux nor Omarchy supplies the translations.

The **Preferences → General → Language** menu offers **Follow system** or an explicit language. Automatic mode reads the Omarchy language-choice file, then `LC_ALL`, `LC_MESSAGES` and `LANG`. It uses the exact regional catalog, then the base language, then English. For example, `hu_HU.UTF-8` resolves to `hu`, `de-AT` to `de`, and `pt-BR` to its own catalog. `zh-Hant`, Taiwan, Hong Kong and Macao select Traditional Chinese; other Chinese defaults select Simplified Chinese. Missing, empty or invalid translated strings fall back to the bundled English string.

Number formatting and text direction follow the chosen language. CPU/GPU names, device identifiers, SI/binary units and technical abbreviations remain unchanged. The preference is stored in the widget's `language` setting; `system` is the installation default.

```bash
omarchy bar set xhosting.system-monitor language hu
omarchy bar set xhosting.system-monitor language system
```

To add a language, create a complete `plugin/i18n/<code>.json` and add its native name, English name, number locale and optional `rtl` direction to `plugin/locales.json`. Preserve `%1`, `%2`, `%3` placeholders. Run the catalog and language tests and render the interface before committing.


## Language list

| Code | Native name | Language | EU |
| --- | --- | --- | --- |
| `ar` | العربية | Arabic |  |
| `bn` | বাংলা | Bengali |  |
| `bg` | Български | Bulgarian | ✓ |
| `zh-CN` | 简体中文 | Chinese (Simplified) |  |
| `zh-TW` | 繁體中文 | Chinese (Traditional) |  |
| `hr` | Hrvatski | Croatian | ✓ |
| `cs` | Čeština | Czech | ✓ |
| `da` | Dansk | Danish | ✓ |
| `nl` | Nederlands | Dutch | ✓ |
| `en` | English | English | ✓ |
| `et` | Eesti | Estonian | ✓ |
| `fi` | Suomi | Finnish | ✓ |
| `fr` | Français | French | ✓ |
| `de` | Deutsch | German | ✓ |
| `el` | Ελληνικά | Greek | ✓ |
| `hi` | हिन्दी | Hindi |  |
| `hu` | Magyar | Hungarian | ✓ |
| `id` | Bahasa Indonesia | Indonesian |  |
| `ga` | Gaeilge | Irish | ✓ |
| `it` | Italiano | Italian | ✓ |
| `ja` | 日本語 | Japanese |  |
| `ko` | 한국어 | Korean |  |
| `lv` | Latviešu | Latvian | ✓ |
| `lt` | Lietuvių | Lithuanian | ✓ |
| `lb` | Lëtzebuergesch | Luxembourgish |  |
| `mt` | Malti | Maltese | ✓ |
| `fa` | فارسی | Persian |  |
| `pl` | Polski | Polish | ✓ |
| `pt` | Português | Portuguese | ✓ |
| `pt-BR` | Português (Brasil) | Portuguese (Brazil) |  |
| `ro` | Română | Romanian | ✓ |
| `ru` | Русский | Russian |  |
| `sk` | Slovenčina | Slovak | ✓ |
| `sl` | Slovenščina | Slovenian | ✓ |
| `es` | Español | Spanish | ✓ |
| `sw` | Kiswahili | Swahili |  |
| `sv` | Svenska | Swedish | ✓ |
| `tr` | Türkçe | Turkish |  |
| `uk` | Українська | Ukrainian |  |
| `ur` | اردو | Urdu |  |
| `vi` | Tiếng Việt | Vietnamese |  |

The setup wizard and dependency reports have their own English/Hungarian text. The GUI extra-feature launcher uses Hungarian for a Hungarian interface and English otherwise. This does not change the graphical interface's selected language.
