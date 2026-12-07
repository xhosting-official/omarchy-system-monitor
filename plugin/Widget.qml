import QtQuick
import QtQuick.Controls as Controls
import qs.Commons
import qs.Commons as Commons
import qs.Ui
import "Format.js" as F
import "Preferences.js" as Preferences

BarWidget {
    id: root
    moduleName: "xhosting.system-monitor"
    implicitWidth: button.implicitWidth
    implicitHeight: button.implicitHeight

    readonly property var sharedService: bar && bar.shell && typeof bar.shell.serviceFor === "function"
        ? bar.shell.serviceFor("xhosting.system-monitor") : null
    readonly property var monitorService: sharedService || previewLoader.item
    property var snapshot: monitorService ? monitorService.snapshot : ({})
    property var history: monitorService ? monitorService.history : []
    property var updateStatus: monitorService ? monitorService.updateStatus || ({status: "unknown"}) : ({status: "unknown"})
    readonly property bool automaticUpdates: Preferences.automaticChecks(setting("automaticUpdates", true))
    property bool popupOpen: false
    readonly property bool opened: popupOpen
    property string selectedTheme: ""
    property string selectedLanguage: ""
    readonly property string themeMode: selectedTheme || String(setting("themeMode", "system"))
    readonly property string languageMode: selectedLanguage || String(setting("language", "system"))
    property double clock: Date.now()
    readonly property bool stale: !!monitorService && monitorService.lastUpdate > 0 && clock - monitorService.lastUpdate > 12000

    function close() { popupOpen = false }
    function open() { popupOpen = true }
    function chooseTheme(mode) {
        if (["system", "light", "dark"].indexOf(mode) === -1) return
        selectedTheme = mode
        if (root.bar && root.bar.shell) {
            var entry = Object.assign({}, root.settings, {themeMode: mode})
            root.bar.shell.updateEntryInline(root.moduleName, entry)
        }
    }
    function chooseLanguage(code) {
        if (code !== "system" && !strings.registry[code]) return
        selectedLanguage = code
        if (root.bar && root.bar.shell) {
            var entry = Object.assign({}, root.settings, {language: code})
            root.bar.shell.updateEntryInline(root.moduleName, entry)
        }
    }
    function chooseAutomaticUpdates(enabled) {
        if (root.bar && root.bar.shell)
            root.bar.shell.updateEntryInline(root.moduleName, Object.assign({}, root.settings, {automaticUpdates: enabled}))
    }
    onSettingsChanged: { selectedTheme = ""; selectedLanguage = "" }

    Labels { id: strings; preference: root.languageMode }
    Appearance { id: appearance; mode: root.themeMode }

    // The preview has no host. Installed widgets share one service across monitors.
    Loader { id: previewLoader; active: !root.bar; source: "Service.qml" }

    Timer {
        interval: 5000
        repeat: true
        running: !root.bar || !root.bar.sessionLocked
        onTriggered: root.clock = Date.now()
    }

    WidgetButton {
        id: button
        anchors.fill: parent
        bar: root.bar
        fontSize: Style.font.bodySmall
        text: root.vertical ? "CPU\n" + F.percent(root.snapshot.cpu ? root.snapshot.cpu.usage : null, strings.formatNumber)
            : (root.stale ? strings.t("unavailable") : F.barLabel(root.snapshot, strings.formatNumber))
                + (root.updateStatus.available ? "  ↑ v" + root.updateStatus.latest : "")
        tooltipText: F.safeTooltip(strings.t("tooltip") + (root.updateStatus.available ? "\n" + strings.t("updates.available").arg(root.updateStatus.latest) : ""))
        onPressed: function(mouseButton) {
            if (mouseButton === Qt.RightButton && root.bar) {
                root.close()
                root.bar.run("omarchy-launch-or-focus-tui btop")
            } else root.popupOpen = !root.popupOpen
        }
    }

    PopupCard {
        id: popup
        anchorItem: root
        bar: root.bar
        owner: root
        borderColor: appearance.border
        open: root.popupOpen
        contentWidth: popup.fittedContentWidth(Style.space(510))
        contentHeight: popup.fittedContentHeight(details.implicitHeight, Style.space(900))

        Rectangle {
            anchors.fill: parent
            anchors.margins: -popup.padding
            radius: Style.cornerRadius
            color: appearance.background
            visible: root.themeMode !== "system"
            z: -1
        }

        Flickable {
            anchors.fill: parent
            contentWidth: width
            contentHeight: details.implicitHeight
            boundsBehavior: Flickable.StopAtBounds
            clip: true
            focus: root.popupOpen
            LayoutMirroring.enabled: strings.rightToLeft
            LayoutMirroring.childrenInherit: true
            Keys.onEscapePressed: function(event) { root.close(); event.accepted = true }
            Controls.ScrollBar.vertical: Controls.ScrollBar {
                policy: Controls.ScrollBar.AsNeeded
                contentItem: Rectangle { implicitWidth: Style.space(3); radius: width / 2; color: appearance.foreground; opacity: 0.35 }
                background: null
            }

            PanelContent {
                id: details
                width: Math.max(0, parent.width - Style.space(10))
                snapshot: root.snapshot
                history: root.history
                stale: root.stale
                themeMode: root.themeMode
                languageMode: root.languageMode
                updateStatus: root.updateStatus
                automaticUpdates: root.automaticUpdates
                onAutomaticUpdatesRequested: function(enabled) { root.chooseAutomaticUpdates(enabled) }
                onCheckUpdatesRequested: if (root.monitorService) root.monitorService.checkUpdates(true)
                onLanguageRequested: function(code) { root.chooseLanguage(code) }
                onUpdateRequested: {
                    root.close()
                    if (root.bar) root.bar.run("omarchy-launch-terminal -- /usr/bin/bash \"$HOME/.config/omarchy/plugins/xhosting.system-monitor/update.sh\" --reload")
                }
                onThemeRequested: function(mode) { root.chooseTheme(mode) }
                onCloseRequested: root.close()
                onActivityRequested: {
                    root.close()
                    if (root.bar) root.bar.run("omarchy-launch-or-focus-tui btop")
                }
            }
        }
    }
}
