import QtQuick
import QtQuick.Controls as Controls
import qs.Commons
import qs.Ui
import "Format.js" as F

Column {
    id: root
    objectName: "thermalSettings"
    property var snapshot: ({})
    property string languageMode: "system"
    property color foreground
    property color backgroundColor
    property color accent
    property bool thermalBusy: false
    property string thermalResult: ""
    property int pendingTarget: -1
    readonly property var thermal: snapshot.platform ? snapshot.platform.thermal || {} : {}
    readonly property bool installed: !!snapshot.platform && snapshot.platform.thermal_installed === true
    readonly property bool persistenceSupported: thermal.persistence_supported === true
    readonly property var capabilities: snapshot.platform ? snapshot.platform.capabilities || {} : {}
    readonly property bool dependenciesReady: capabilities.thermal === true
    readonly property bool ready: thermal.status === "ready" && persistenceSupported && dependenciesReady
    signal thermalRequested(string action, int target)
    signal extrasRequested()
    spacing: Style.space(6)
    Labels { id: strings; preference: root.languageMode }
    component Label: PlainText { width: parent.width; color: root.foreground; wrapMode: Text.Wrap }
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
    Label { text: strings.t("thermal.title"); font.bold: true }
    Label {
        objectName: "thermalStatus"
        text: !root.installed ? strings.t("thermal.setup") : !root.dependenciesReady ? strings.t("features.missing").arg((root.capabilities.thermal_missing || ["polkit"]).join(", ")) : !root.persistenceSupported ? strings.t("thermal.updateHelper")
            : root.thermal.status === "ready" ? strings.t("thermal.confirmed").arg(strings.formatNumber(root.thermal.current,0)) : strings.t("thermal.unsupported")
        font.pixelSize: Style.font.caption
    }
    Label { visible: root.ready; text: strings.t("thermal.range").arg(strings.formatNumber(root.thermal.ceiling,0)); opacity: 0.7; font.pixelSize: Style.font.caption }
    Choice {
        objectName: "thermalPicker"
        visible: root.ready
        enabled: !root.thermalBusy
        options: {
            var rows = []
            for (var v = 50; v <= root.thermal.ceiling; v += 5) rows.push({value:v,label:strings.formatNumber(v,0) + " °C"})
            return rows
        }
        selected: root.pendingTarget >= 50 && root.pendingTarget <= root.thermal.ceiling ? root.pendingTarget : Math.floor(root.thermal.current / 5) * 5
        onChosen: function(value) { root.pendingTarget = value }
    }
    Flow {
        width: parent.width; spacing: Style.space(5)
        Action { objectName: "thermalApply"; text: F.safeTooltip(strings.t("apply")); enabled: !root.thermalBusy && root.ready; onClicked: root.thermalRequested("set", root.pendingTarget >= 50 && root.pendingTarget <= root.thermal.ceiling ? root.pendingTarget : Math.floor(root.thermal.current / 5) * 5) }
        Action { text: F.safeTooltip(strings.t("restore")); enabled: !root.thermalBusy && root.ready; onClicked: root.thermalRequested("reset", 0) }
        Action { text: F.safeTooltip(strings.t("thermal.check")); enabled: !root.thermalBusy && root.installed && root.dependenciesReady; onClicked: root.thermalRequested("status", 0) }
    }
    Action { visible: !root.ready && !root.thermalBusy; text: F.safeTooltip(strings.t("features.manage")); enabled: root.capabilities.setup === true; onClicked: root.extrasRequested() }
    Label { visible: root.ready && F.finite(root.thermal.saved_target); text: strings.t("thermal.saved").arg(strings.formatNumber(root.thermal.saved_target,0)); font.pixelSize: Style.font.caption }
    Label { text: strings.t("thermal.saveNotice"); opacity: 0.7; font.pixelSize: Style.font.caption }
    Label { text: strings.t("thermal.notice"); opacity: 0.7; font.pixelSize: Style.font.caption }
    Label { visible: root.thermalBusy || root.thermalResult !== "" || root.thermal.persistence_error === true; text: strings.t(root.thermalBusy ? "thermal.busy" : "thermal." + (root.thermal.persistence_error ? "error" : root.thermalResult || "error")); font.pixelSize: Style.font.caption }
}
