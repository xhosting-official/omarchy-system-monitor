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
    property bool expanded: false
    property string section: "bar"
    signal preferenceRequested(string key, var value)
    spacing: Style.space(8)
    Labels { id: strings; preference: root.languageMode }

    component Label: PlainText {
        width: parent.width
        color: root.foreground
        wrapMode: Text.Wrap
    }
    component Action: Button {
        foreground: root.foreground
        accent: root.accent
    }
    component Choice: Controls.ComboBox {
        id: choice
        property var options: []
        property var selected: "auto"
        signal chosen(var value)
        width: parent.width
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

    Action {
        objectName: "settingsToggle"
        width: parent.width
        bordered: true
        background: Qt.rgba(root.accent.r,root.accent.g,root.accent.b,0.12)
        text: (root.expanded ? "▾ " : "▸ ") + F.safeTooltip(strings.t("settings"))
        onClicked: root.expanded = !root.expanded
    }
    Column {
        visible: root.expanded
        width: parent.width
        spacing: Style.space(9)
        Grid {
            width: parent.width; columns: 2; spacing: Style.space(5)
            Repeater {
                model: ["bar", "alerts", "history"]
                Action {
                    required property string modelData
                    width: (parent.width - parent.spacing) / 2
                    text: (root.section === modelData ? "✓ " : "") + F.safeTooltip(strings.t("settings." + modelData))
                    onClicked: root.section = modelData
                }
            }
        }
        Column {
            visible: root.section === "bar"; width: parent.width; spacing: Style.space(7)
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
            visible: root.section === "history"; width: parent.width; spacing: Style.space(7)
            Choice {
                objectName: "historyPicker"
                options: [2, 15, 30, 60].map(function(v) { return {value:v,label:strings.formatNumber(v,0) + " min"} })
                selected: root.preferences.historyMinutes
                onChosen: function(value) { root.preferenceRequested("historyMinutes", value) }
            }
            Label { text: strings.t("history.memory"); opacity: 0.7 }
        }
        Column {
            visible: root.section === "alerts"; width: parent.width; spacing: Style.space(7)
            Action {
                text: (root.preferences.alerts ? "✓ " : "○ ") + F.safeTooltip(strings.t("settings.alerts"))
                onClicked: root.preferenceRequested("alerts", !root.preferences.alerts)
            }
            NumberSetting { label: "CPU (°C)"; preferenceKey: "cpuAlert"; low: 50; high: 110 }
            NumberSetting { label: "GPU (°C)"; preferenceKey: "gpuAlert"; low: 50; high: 110 }
            NumberSetting { label: strings.t("free").arg("%") ; preferenceKey: "spaceAlert"; low: 1; high: 50; step: 1 }
            NumberSetting { label: strings.t("alerts.delay"); preferenceKey: "alertDelay"; low: 10; high: 120; step: 10 }
            NumberSetting { label: strings.t("alerts.cooldown"); preferenceKey: "alertCooldown"; low: 5; high: 60; step: 5 }
            Action {
                text: (root.preferences.smartAlerts ? "✓ " : "○ ") + "SMART"
                onClicked: root.preferenceRequested("smartAlerts", !root.preferences.smartAlerts)
            }
        }

    }
}
