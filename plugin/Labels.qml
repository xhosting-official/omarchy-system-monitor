import QtQuick
import Quickshell
import qs.Commons as Commons
import "Language.js" as Language

QtObject {
    id: root
    property string preference: "system"
    readonly property string configHome: Quickshell.env("XDG_CONFIG_HOME") || Quickshell.env("HOME") + "/.config"
    // Only the language choice is inherited. Every phrase belongs to this plugin.
    readonly property string systemLanguage: systemFile.text.trim() || Quickshell.env("LC_ALL")
        || Quickshell.env("LC_MESSAGES") || Quickshell.env("LANG") || Qt.locale().name
    readonly property var registry: Language.parseCatalog(registryFile.text)
    readonly property string language: Language.resolve(preference === "system" ? systemLanguage : preference, registry)
    readonly property var languageInfo: registry[language] || ({formatLocale: "en-US"})
    readonly property bool rightToLeft: languageInfo.direction === "rtl"
    readonly property var numberLocale: Qt.locale(languageInfo.formatLocale || "en-US")
    readonly property var english: Language.parseCatalog(englishFile.text)
    readonly property var selected: language === "en" ? english : Language.parseCatalog(selectedFile.text)
    readonly property var choices: {
        var rows = [{code: "system", name: root.t("language.system")}]
        var codes = Object.keys(root.registry).sort(function(a, b) {
            return (a === "en" ? "" : root.registry[a].englishName).localeCompare(b === "en" ? "" : root.registry[b].englishName)
        })
        for (var i = 0; i < codes.length; i++) rows.push({code: codes[i], name: root.registry[codes[i]].name})
        return rows
    }

    function t(key) { return Language.translate(key, root.selected, root.english) }
    function formatNumber(value, decimals) {
        if (typeof value !== "number" || !isFinite(value)) return "—"
        var formatted = Number(value).toLocaleString(root.numberLocale, "f", decimals === undefined ? 0 : decimals)
        return formatted.split(root.numberLocale.groupSeparator).join("")
    }

    property Commons.WatchedFile systemFile: Commons.WatchedFile {
        path: Quickshell.env("OMARCHY_LANGUAGE_FILE") || root.configHome + "/omarchy/language"
    }
    property Commons.WatchedFile registryFile: Commons.WatchedFile { path: decodeURIComponent(Qt.resolvedUrl("locales.json").toString().replace(/^file:\/\//, "")) }
    property Commons.WatchedFile englishFile: Commons.WatchedFile { path: decodeURIComponent(Qt.resolvedUrl("i18n/en.json").toString().replace(/^file:\/\//, "")) }
    property Commons.WatchedFile selectedFile: Commons.WatchedFile {
        path: root.language === "en" ? "" : decodeURIComponent(Qt.resolvedUrl("i18n/" + root.language + ".json").toString().replace(/^file:\/\//, ""))
    }
}
