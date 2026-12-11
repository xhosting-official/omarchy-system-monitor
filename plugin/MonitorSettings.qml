import QtQuick
import QtQuick.Controls as Controls
import qs.Commons
import qs.Ui
import "Format.js" as F

Column {
    id: root
    property var preferences: ({})
    property var snapshot: ({})
    property string languageMode: "system"
    property color foreground
    property color backgroundColor
    property color accent
    property string section: "general"
    property string themeMode: "system"
    property var updateStatus: ({status: "unknown"})
    property bool automaticUpdates: true
    property bool thermalBusy: false
    property string thermalResult: ""
    signal themeRequested(string mode)
    signal languageRequested(string code)
    signal thermalRequested(string action, int target)
    signal updateRequested()
    signal checkUpdatesRequested()
    signal automaticUpdatesRequested(bool enabled)
    signal activityRequested()
    signal extrasRequested()
    readonly property var capabilities: snapshot.platform ? snapshot.platform.capabilities || {} : {}
    signal preferenceRequested(string key, var value)
    spacing: Style.space(16)
    Labels { id: strings; preference: root.languageMode }

    component Label: PlainText {
        width: parent.width
        color: root.foreground
        wrapMode: Text.Wrap
    }
    component Action: PanelButton {
        foreground: root.foreground
        accent: root.accent
    }
    component Choice: Controls.ComboBox {
        id: choice
        property var options: []
        property var selected: "auto"
        signal chosen(var value)
        width: parent.width
        implicitHeight: Style.space(32)
        model: options
        textRole: "label"
        valueRole: "value"
        currentIndex: {
            for (var i = 0; i < options.length; i++) if (String(options[i].value) === String(selected)) return i
            return -1
        }
        onActivated: function(index) { chosen(options[index].value) }
        font.family: Style.font.family
        font.pixelSize: Style.font.body
        palette.text: root.foreground
        palette.buttonText: root.foreground
        palette.base: root.backgroundColor
        palette.button: root.backgroundColor
        palette.highlight: root.accent
        palette.highlightedText: root.backgroundColor
        contentItem: PlainText {
            text: choice.displayText; color: root.foreground
            verticalAlignment: Text.AlignVCenter
            leftPadding: Style.space(8); rightPadding: Style.space(25)
        }
        delegate: Controls.ItemDelegate {
            id: delegate
            required property var modelData
            required property int index
            width: choice.width
            highlighted: choice.highlightedIndex === index
            contentItem: PlainText { text: modelData.label; color: delegate.highlighted ? root.backgroundColor : root.foreground }
        }
        background: Rectangle { color: root.backgroundColor; border.color: Qt.rgba(root.foreground.r,root.foreground.g,root.foreground.b,0.3); radius: Style.cornerRadius }
        popup: Controls.Popup {
            y: choice.height; width: choice.width; padding: Style.space(4)
            popupType: Controls.Popup.Item
            implicitHeight: Math.min(Style.space(260), contentItem.implicitHeight + padding * 2)
            background: Rectangle { color: root.backgroundColor; border.color: root.accent; radius: Style.cornerRadius }
            contentItem: ListView {
                clip: true; implicitHeight: contentHeight
                model: choice.popup.visible ? choice.delegateModel : null
                currentIndex: choice.highlightedIndex
                Controls.ScrollIndicator.vertical: Controls.ScrollIndicator {}
            }
        }
    }
    component NumberSetting: Row {
        property string label: ""
        property string preferenceKey: ""
        property int low: 0
        property int high: 100
        property int step: 5
        opacity: enabled ? 1 : 0.45
        width: parent.width
        spacing: Style.space(8)
        Label { width: parent.width - spin.width - parent.spacing; anchors.verticalCenter: parent.verticalCenter; text: parent.label }
        Controls.SpinBox {
            id: spin
            width: Style.space(120)
            from: parent.low; to: parent.high; stepSize: parent.step
            value: root.preferences[parent.preferenceKey] || from
            editable: false
            locale: strings.numberLocale
            palette.text: root.foreground; palette.buttonText: root.foreground
            palette.base: root.backgroundColor; palette.button: root.backgroundColor
            onValueModified: root.preferenceRequested(parent.preferenceKey, value)
        }
    }
    function devices(rows, key, selected) {
        var choices = [{value: "auto", label: strings.t("automatic")}]
        for (var i = 0; i < rows.length; i++) choices.push({value: rows[i][key], label: String(rows[i].name || rows[i][key]) + (rows[i].model ? " · " + rows[i].model : "") + (key === "id" ? " · " + rows[i][key] : "")})
        if (selected !== "auto" && !choices.some(function(c) { return c.value === selected }))
            choices.push({value: selected, label: selected + " · " + strings.t("notAvailable")})
        return choices
    }

    Grid {
        width: parent.width
        columns: 2
        spacing: Style.space(6)
        Repeater {
            model: ["general", "bar", "history", "alerts", "thermal", "updates"]
            Action {
                required property string modelData
                objectName: "settingsTab_" + modelData
                width: (parent.width - parent.spacing) / 2
                text: (root.section === modelData ? "✓ " : "") + F.safeTooltip(strings.t(modelData === "updates" ? "update" : "settings." + modelData))
                background: root.section === modelData ? Qt.rgba(root.accent.r,root.accent.g,root.accent.b,0.16) : "transparent"
                onClicked: root.section = modelData
            }
        }
    }
    PanelSeparator { foreground: root.foreground }
    Column {
        width: parent.width
        spacing: Style.space(14)
        Column {
            objectName: "appearanceSettings"
            visible: root.section === "general"
            width: parent.width; spacing: Style.space(10)
            Label { text: strings.t("language.label"); font.bold: true }
            Choice {
                objectName: "languagePicker"
                options: strings.choices.map(function(row) { return {value:row.code,label:row.name} })
                selected: root.languageMode
                onChosen: function(value) { root.languageRequested(value) }
            }
            Item { width: 1; height: Style.space(4) }
            Label { text: strings.t("theme.label"); font.bold: true }
            Row {
                width: parent.width; spacing: Style.space(5)
                Repeater {
                    model: ["system", "light", "dark"]
                    Action {
                        required property string modelData
                        objectName: "themeChoice_" + modelData
                        width: (parent.width - parent.spacing * 2) / 3
                        text: (root.themeMode === modelData ? "✓ " : "") + F.safeTooltip(strings.t("theme." + modelData))
                        background: root.themeMode === modelData ? Qt.rgba(root.accent.r,root.accent.g,root.accent.b,0.16) : "transparent"
                        onClicked: root.themeRequested(modelData)
                    }
                }
            }
        }
        Column {
            visible: root.section === "general"
            width: parent.width; spacing: Style.space(10)
            PanelSeparator { foreground: root.foreground }
            Label { text: strings.t("features.title"); font.bold: true }
            Action { objectName: "manageExtras"; text: F.safeTooltip(strings.t("features.manage")); enabled: root.capabilities.setup === true; onClicked: root.extrasRequested() }
            Label { visible: root.capabilities.setup !== true; text: strings.t("features.missing").arg("install.sh"); opacity: 0.7; font.pixelSize: Style.font.caption }
        }
        Column {
            objectName: "barSettings"
            visible: root.section === "bar"; width: parent.width; spacing: Style.space(7)
            Label { text: strings.t("settings.bar"); font.bold: true }
            Flow {
                width: parent.width; spacing: Style.space(4)
                Repeater {
                    model: [{key:"barCpu",label:"CPU"}, {key:"barGpu",label:"GPU"}, {key:"barMemory",label:"RAM"},
                        {key:"barNetwork",label:strings.t("network")}, {key:"barDisk",label:strings.t("storage")},
                        {key:"barTemperature",label:strings.t("temperatures")}, {key:"barClock",label:strings.t("clock")},
                        {key:"barPower",label:strings.t("power")}]
                    Action {
                        required property var modelData
                        text: (root.preferences[modelData.key] ? "✓ " : "○ ") + F.safeTooltip(modelData.label)
                        enabled: modelData.key !== "barPower" || root.preferences.barPower || F.finite(root.snapshot.cpu ? root.snapshot.cpu.power : null)
                        onClicked: root.preferenceRequested(modelData.key, !root.preferences[modelData.key])
                    }
                }
            }
            Label { text: "GPU" }
            Choice { objectName: "gpuPicker"; options: root.devices(root.snapshot.gpus || [], "id", root.preferences.gpu); selected: root.preferences.gpu; onChosen: function(value) { root.preferenceRequested("gpu", value) } }
            Label { text: strings.t("storage") }
            Choice { options: root.devices(root.snapshot.disks || [], "name", root.preferences.disk); selected: root.preferences.disk; onChosen: function(value) { root.preferenceRequested("disk", value) } }
            Label { text: strings.t("network") }
            Choice { options: root.devices(root.snapshot.network ? root.snapshot.network.all_interfaces || root.snapshot.network.interfaces || [] : [], "name", root.preferences.interface); selected: root.preferences.interface; onChosen: function(value) { root.preferenceRequested("interface", value) } }
        }
        Column {
            objectName: "historySettings"
            visible: root.section === "history"; width: parent.width; spacing: Style.space(7)
            Label { text: strings.t("settings.history"); font.bold: true }
            Choice {
                objectName: "historyPicker"
                options: [2, 15, 30, 60].map(function(v) { return {value:v,label:strings.formatNumber(v,0) + " min"} })
                selected: root.preferences.historyMinutes
                onChosen: function(value) { root.preferenceRequested("historyMinutes", value) }
            }
            Label { text: strings.t("history.window").arg(strings.formatNumber(root.preferences.historyMinutes,0)).arg(strings.formatNumber(root.preferences.historyMinutes,0)); opacity: 0.7; font.pixelSize: Style.font.caption }
            Label { text: strings.t("history.memory"); opacity: 0.7; font.pixelSize: Style.font.caption }
            Action { objectName: "btopAction"; text: "btop ↗"; enabled: root.capabilities.btop === true; onClicked: root.activityRequested() }
            Label { visible: root.capabilities.btop !== true; text: strings.t("features.missing").arg("btop"); opacity: 0.7; font.pixelSize: Style.font.caption }
            Action { visible: root.capabilities.btop !== true; text: F.safeTooltip(strings.t("features.manage")); enabled: root.capabilities.setup === true; onClicked: root.extrasRequested() }
        }
        Column {
            objectName: "alertsSettings"
            visible: root.section === "alerts"; width: parent.width; spacing: Style.space(7)
            Label { text: strings.t("settings.alerts"); font.bold: true }
            Action {
                objectName: "alertsToggle"
                enabled: root.capabilities.notifications === true
                text: (root.preferences.alerts ? "✓ " : "○ ") + F.safeTooltip(strings.t("settings.alerts"))
                onClicked: root.preferenceRequested("alerts", !root.preferences.alerts)
            }
            Label { visible: root.capabilities.notifications !== true; text: strings.t("features.missing").arg("libnotify"); opacity: 0.7; font.pixelSize: Style.font.caption }
            NumberSetting { enabled: root.capabilities.notifications === true; label: "CPU (°C)"; preferenceKey: "cpuAlert"; low: 50; high: 110 }
            NumberSetting { enabled: root.capabilities.notifications === true; label: "GPU (°C)"; preferenceKey: "gpuAlert"; low: 50; high: 110 }
            NumberSetting { enabled: root.capabilities.notifications === true; label: strings.t("free").arg("%") ; preferenceKey: "spaceAlert"; low: 1; high: 50; step: 1 }
            NumberSetting { enabled: root.capabilities.notifications === true; label: strings.t("alerts.delay"); preferenceKey: "alertDelay"; low: 10; high: 120; step: 10 }
            NumberSetting { enabled: root.capabilities.notifications === true; label: strings.t("alerts.cooldown"); preferenceKey: "alertCooldown"; low: 5; high: 60; step: 5 }
            Action {
                objectName: "smartAlertsToggle"
                enabled: root.capabilities.notifications === true && root.capabilities.smart === true
                text: (root.preferences.smartAlerts ? "✓ " : "○ ") + "SMART"
                onClicked: root.preferenceRequested("smartAlerts", !root.preferences.smartAlerts)
            }
            Label { visible: root.capabilities.smart !== true; text: strings.t("features.missing").arg("smartmontools + SMART"); opacity: 0.7; font.pixelSize: Style.font.caption }
            Action { visible: root.capabilities.notifications !== true || root.capabilities.smart !== true; text: F.safeTooltip(strings.t("features.manage")); enabled: root.capabilities.setup === true; onClicked: root.extrasRequested() }
        }

        ThermalControls {
            visible: root.section === "thermal"
            width: parent.width
            snapshot: root.snapshot; languageMode: root.languageMode
            foreground: root.foreground; backgroundColor: root.backgroundColor; accent: root.accent
            thermalBusy: root.thermalBusy; thermalResult: root.thermalResult
            onThermalRequested: function(action, target) { root.thermalRequested(action, target) }
            onExtrasRequested: root.extrasRequested()
        }
        Column {
            objectName: "updateSettings"
            visible: root.section === "updates"
            width: parent.width; spacing: Style.space(12)
            Label { text: strings.t("update"); font.bold: true }
            Label {
                objectName: "updateStatus"
                text: root.capabilities.updates !== true ? strings.t("features.missing").arg("ca-certificates") : root.updateStatus.available ? strings.t("updates.available").arg(root.updateStatus.latest)
                    : strings.t("updates." + (["current", "error", "checking"].indexOf(root.updateStatus.status) !== -1 ? root.updateStatus.status : "unknown"))
                color: root.updateStatus.available ? root.accent : root.foreground
                font.bold: !!root.updateStatus.available
            }
            Flow {
                width: parent.width; spacing: Style.space(6)
                Action { objectName: "checkUpdates"; text: F.safeTooltip(strings.t("updates.check")); enabled: root.capabilities.updates === true && root.updateStatus.status !== "checking"; onClicked: root.checkUpdatesRequested() }
                Action { objectName: "installUpdate"; enabled: root.capabilities.updates === true; text: F.safeTooltip(strings.t("update")); onClicked: root.updateRequested() }
            }
            PanelSeparator { foreground: root.foreground }
            Action {
                objectName: "automaticUpdates"
                enabled: root.capabilities.updates === true
                text: (root.automaticUpdates ? "✓ " : "○ ") + F.safeTooltip(strings.t("updates.auto"))
                onClicked: root.automaticUpdatesRequested(!root.automaticUpdates)
            }
            Action { visible: root.capabilities.updates !== true; text: F.safeTooltip(strings.t("features.manage")); enabled: root.capabilities.setup === true; onClicked: root.extrasRequested() }
            Label { text: strings.t("updates.notice"); opacity: 0.65; font.pixelSize: Style.font.caption }
        }

    }
}
