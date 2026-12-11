import QtQuick
import QtQuick.Controls as Controls
import qs.Commons
import qs.Commons as Commons
import qs.Ui
import "Format.js" as F
import "Preferences.js" as Preferences

Column {
    id: root
    property var snapshot: ({})
    property var history: []
    property bool stale: false
    property string themeMode: "system"
    property string languageMode: "system"
    property var updateStatus: ({status: "unknown"})
    property bool settingsOpen: false
    property bool automaticUpdates: true
    property var preferences: Preferences.normalize({})
    property bool thermalBusy: false
    property string thermalResult: ""
    signal preferenceRequested(string key, var value)
    signal thermalRequested(string action, int target)
    readonly property color backgroundColor: appearance.background
    readonly property color foreground: appearance.foreground
    readonly property color accent: appearance.accent
    readonly property var cpu: snapshot.cpu || ({})
    readonly property var memory: snapshot.memory || ({})
    readonly property var network: snapshot.network || ({interfaces: [], down: 0, up: 0})
    signal closeRequested()
    signal activityRequested()
    signal extrasRequested()
    signal themeRequested(string mode)
    signal languageRequested(string code)
    signal updateRequested()
    signal checkUpdatesRequested()
    signal automaticUpdatesRequested(bool enabled)
    spacing: Style.space(13)
    LayoutMirroring.enabled: strings.rightToLeft
    LayoutMirroring.childrenInherit: true

    Labels { id: strings; preference: root.languageMode }
    Appearance { id: appearance; mode: root.themeMode }
    Metadata { id: metadata }

    function n(value, decimals) { return strings.formatNumber(value, decimals) }
    function percent(value) { return F.percent(value, n) }
    function temp(value) { return F.finite(value) ? F.temp(value, n) + "C" : "—" }
    function size(value) { return F.size(value, n) }
    function rate(value) { return F.rate(value, n, false) }
    function power(value) { return F.finite(value) ? n(value, 1) + " W" : "—" }
    function frequency(value) { return F.frequency(value, n) }
    function powerSource() {
        if (root.cpu.power_source === "RAPL · Package") return "RAPL · " + strings.t("power.package")
        if (root.cpu.power_source === "RAPL · CPU") return "RAPL · " + strings.t("power.cores")
        return root.cpu.power_source || ""
    }

    component PanelLabel: PlainText {
        color: root.foreground
        horizontalAlignment: strings.rightToLeft ? Text.AlignRight : Text.AlignLeft
    }

    component StatLine: Row {
        id: row
        property string title: ""
        property string subtitle: ""
        property string value: ""
        property string detail: ""
        property string help: ""
        spacing: Style.space(8)
        width: parent.width
        Column {
            width: parent.width - numbers.width - parent.spacing
            spacing: Style.space(3)
            PanelLabel { width: parent.width; text: row.title + (row.help ? " ⓘ" : ""); font.bold: true }
            PanelLabel {
                width: parent.width; text: row.subtitle; visible: text !== ""
                font.pixelSize: Style.font.caption; opacity: 0.65
            }
        }
        HoverHandler { id: hover }
        Controls.ToolTip {
            visible: hover.hovered && row.help !== ""
            delay: 500
            width: Math.min(Style.space(360), root.width)
            contentItem: PanelLabel { text: row.help; wrapMode: Text.Wrap }
            background: Rectangle { color: root.backgroundColor; border.color: root.accent; radius: Style.cornerRadius }
        }
        Column {
            id: numbers
            width: Math.max(mainValue.implicitWidth, subValue.implicitWidth)
            spacing: Style.space(3)
            PanelLabel { id: mainValue; anchors.right: parent.right; text: row.value; font.bold: true }
            PanelLabel {
                id: subValue; anchors.right: parent.right; text: row.detail; visible: text !== ""
                font.pixelSize: Style.font.caption; opacity: 0.65
            }
        }
    }

    Row {
        width: parent.width
        spacing: Style.space(8)
        Column {
            width: parent.width - closeButton.implicitWidth - settingsButton.implicitWidth - parent.spacing * 2
            spacing: Style.space(3)
            PanelLabel { width: parent.width; text: root.settingsOpen ? strings.t("settings") : strings.t("title"); font.pixelSize: Style.font.subtitle; font.bold: true }
            PanelLabel {
                width: parent.width
                text: root.settingsOpen ? strings.t("title") : root.stale ? strings.t("unavailable") : !root.snapshot.cpu ? strings.t("loading") : strings.t("live")
                font.pixelSize: Style.font.caption
                opacity: 0.65
            }
        }
        PanelButton {
            id: settingsButton
            objectName: "settingsToggle"
            text: F.safeTooltip(strings.t(root.settingsOpen ? "back" : "settings"))
            foreground: root.foreground; accent: root.accent
            bordered: true; focusable: true
            background: Qt.rgba(root.accent.r, root.accent.g, root.accent.b, 0.1)
            onClicked: root.settingsOpen = !root.settingsOpen
        }
        Button {
            id: closeButton
            foreground: root.foreground
            accent: root.accent
            text: "×"
            tooltipText: F.safeTooltip(strings.t("close"))
            onClicked: root.closeRequested()
        }
    }

    PanelSeparator { foreground: root.foreground }

    Column {
        objectName: "metricsView"
        visible: !root.settingsOpen
        width: parent.width
        spacing: Style.space(18)
        Column {
            width: parent.width
            spacing: Style.space(6)
            StatLine {
                title: "CPU"
                help: strings.t("help.cpu") + (root.snapshot.platform ? "\n" + [root.snapshot.platform.driver, root.snapshot.platform.governor, root.snapshot.platform.epp].filter(function(v) { return !!v }).join(" · ") : "")
                subtitle: root.cpu.name || "—"
                value: root.percent(root.cpu.usage) + "  ·  " + root.temp(root.cpu.temp)
                detail: root.frequency(root.cpu.frequency_hz || (root.cpu.ghz ? root.cpu.ghz * 1e9 : null))
                    + (F.finite(root.cpu.power) ? "  ·  " + root.power(root.cpu.power) : "")
            }
            PanelLabel {
                width: parent.width
                text: strings.t("profile") + ": " + strings.t("profile." + (root.snapshot.platform && root.snapshot.platform.profile ? root.snapshot.platform.profile : "unknown"))
                font.pixelSize: Style.font.caption; opacity: 0.75
            }
            PanelLabel {
                width: parent.width
                wrapMode: Text.Wrap
                text: strings.t(!root.snapshot.platform || root.snapshot.platform.recent_thermal_events === null || root.snapshot.platform.recent_thermal_events === undefined
                    ? "throttle.unknown" : root.snapshot.platform.recent_thermal_events ? "throttle.events" : "throttle.none")
                font.pixelSize: Style.font.caption; opacity: 0.75
            }
            PanelLabel {
                width: parent.width
                visible: root.cpu.physical_cores > 0
                text: strings.t("cpu.topology").arg(root.n(root.cpu.physical_cores, 0)).arg(root.n(root.cpu.threads, 0))
                font.pixelSize: Style.font.caption; opacity: 0.65
            }
            PanelLabel {
                width: parent.width
                visible: F.finite(root.cpu.min_frequency_hz) || F.finite(root.cpu.max_frequency_hz)
                text: strings.t("cpu.limits").arg(root.frequency(root.cpu.min_frequency_hz)).arg(root.frequency(root.cpu.max_frequency_hz))
                font.pixelSize: Style.font.caption; opacity: 0.65
            }
            PanelLabel {
                width: parent.width
                visible: F.finite(root.cpu.power)
                text: root.powerSource() + (F.finite(root.cpu.core_power) ? "  ·  CPU " + root.power(root.cpu.core_power) : "")
                font.pixelSize: Style.font.caption; opacity: 0.65
            }
            HistoryGraph { width: parent.width; samples: root.history; metric: "cpu"; lineColor: root.accent; secondColor: root.foreground }
            Grid {
                width: parent.width
                columns: 2
                spacing: Style.space(10)
                Repeater {
                    model: root.cpu.cores || []
                    Column {
                        required property var modelData
                        width: (parent.width - parent.spacing) / 2
                        spacing: Style.space(3)
                        Row {
                            width: parent.width
                            PanelLabel {
                                width: parent.width - Style.space(45)
                                text: strings.t("cpu.core").arg(root.n(modelData.id + 1, 0)) + " · " + root.frequency(modelData.frequency_hz)
                                font.pixelSize: Style.font.caption
                            }
                            PanelLabel { width: Style.space(45); horizontalAlignment: strings.rightToLeft ? Text.AlignLeft : Text.AlignRight; text: root.percent(modelData.usage); font.pixelSize: Style.font.caption }
                        }
                        UsageBar { width: parent.width; percentage: modelData.usage; foreground: root.accent }
                    }
                }
            }
        }

        PanelSeparator { foreground: root.foreground; visible: (root.snapshot.gpus || []).length > 0 }

        Column {
            width: parent.width
            spacing: Style.space(10)
            Repeater {
                model: root.snapshot.gpus || []
                Column {
                    required property var modelData
                    required property int index
                    width: parent.width
                    spacing: Style.space(6)
                    PanelSeparator { foreground: root.foreground; visible: index > 0 }
                    StatLine {
                        help: strings.t("help.gpu")
                        title: "GPU " + root.n(index + 1, 0) + " · " + (modelData.vendor || (modelData.kind === "amd" ? "AMD" : "NVIDIA"))
                        subtitle: (modelData.id ? modelData.id + " · " : "") + modelData.name
                        value: modelData.sleeping ? strings.t("sleeping")
                            : root.percent(modelData.usage) + "  ·  " + root.temp(modelData.temp)
                        detail: modelData.sleeping ? "" : (F.finite(modelData.clock_mhz) ? root.n(modelData.clock_mhz, 0) + " MHz  ·  " : "")
                            + (modelData.kind === "amd" ? "PPT " : "") + root.power(modelData.power)
                    }
                    PanelLabel {
                        visible: !!modelData.usage_source
                        text: modelData.usage_source === "DRM clients" ? strings.t("gpu.clients") : (modelData.usage_source || "")
                        font.pixelSize: Style.font.caption; opacity: 0.65
                    }
                    Row {
                        visible: modelData.memory_total > 0 && !modelData.sleeping
                        width: parent.width
                        PanelLabel { text: "VRAM"; font.pixelSize: Style.font.caption; opacity: 0.65; width: Style.space(55) }
                        PanelLabel {
                            width: parent.width - Style.space(55)
                            text: root.size(modelData.memory_used) + " / " + root.size(modelData.memory_total)
                            font.pixelSize: Style.font.caption; opacity: 0.65
                        }
                    }
                    HistoryGraph {
                        width: parent.width; samples: root.history
                        metric: "gpu:" + String(modelData.id || index)
                        implicitHeight: Style.space(35)
                        lineColor: root.accent; secondColor: root.foreground
                    }
                }
            }
        }

        PanelSeparator { foreground: root.foreground }

        Column {
            width: parent.width
            spacing: Style.space(6)
            StatLine {
                title: "RAM"
                help: strings.t("help.memory")
                subtitle: root.size(root.memory.used) + " / " + root.size(root.memory.total)
                value: root.percent(root.memory.usage)
                detail: strings.t("free").arg(root.size(root.memory.available))
            }
            UsageBar { width: parent.width; percentage: root.memory.usage || 0; foreground: root.accent }
            PanelLabel {
                visible: root.memory.swap_total > 0
                text: strings.t("swap") + "  " + root.size(root.memory.swap_used) + " / " + root.size(root.memory.swap_total)
                opacity: 0.65; font.pixelSize: Style.font.caption
            }
        }

        PanelSeparator { foreground: root.foreground }

        Column {
            width: parent.width
            spacing: Style.space(10)
            PanelLabel { width: parent.width; text: strings.t("storage"); font.bold: true }
            Repeater {
                model: root.snapshot.disks || []
                Column {
                    required property var modelData
                    width: parent.width
                    spacing: Style.space(5)
                    StatLine {
                        help: strings.t("help.storage")
                        title: modelData.model
                        subtitle: modelData.name + "  ·  " + F.capacity(modelData.capacity, root.n)
                            + (modelData.mounted ? "  ·  " + modelData.mounts.join(", ") : "")
                        value: F.finite(modelData.temp) ? root.temp(modelData.temp) : ""
                        detail: ""
                    }
                    UsageBar {
                        width: parent.width
                        foreground: root.accent
                        visible: modelData.mounted
                        percentage: modelData.total > 0 ? 100 * modelData.used / modelData.total : 0
                    }
                    PanelLabel {
                        width: parent.width
                        text: modelData.mounted
                            ? strings.t("diskUsage").arg(root.size(modelData.used)).arg(root.size(modelData.total)).arg(root.size(modelData.free))
                            : strings.t("unmounted")
                        font.pixelSize: Style.font.caption; opacity: 0.65
                    }
                    PanelLabel {
                        visible: modelData.mounted
                        width: parent.width
                        text: strings.t("read") + " " + root.rate(modelData.read) + "    " + strings.t("write") + " " + root.rate(modelData.write)
                        font.pixelSize: Style.font.caption; opacity: 0.65
                    }
                }
            }
        }

        PanelSeparator { foreground: root.foreground }

        Column {
            width: parent.width
            spacing: Style.space(7)
            visible: (root.snapshot.sensors || []).length > 0
            PanelLabel { width: parent.width; text: strings.t("sensors"); font.bold: true }
            Repeater {
                model: root.snapshot.sensors || []
                StatLine {
                    required property var modelData
                    title: modelData.chip
                    subtitle: modelData.label
                    value: root.temp(modelData.temp)
                }
            }
        }

        PanelSeparator { foreground: root.foreground; visible: (root.snapshot.sensors || []).length > 0 }

        Column {
            width: parent.width
            spacing: Style.space(6)
            StatLine {
                title: strings.t("network")
                help: strings.t("help.network")
                subtitle: (root.network.interfaces || []).map(function(item) { return item.name }).join(" · ") || strings.t("offline")
                value: "↓ " + root.rate(root.network.down)
                detail: "↑ " + root.rate(root.network.up)
            }
            HistoryGraph { width: parent.width; samples: root.history; metric: "down"; secondMetric: "up"; ceiling: 0; lineColor: root.accent; secondColor: root.foreground }
            Row {
                width: parent.width
                spacing: Style.space(16)
                PanelLabel { text: "↓ " + strings.t("download"); color: root.accent; font.pixelSize: Style.font.caption }
                PanelLabel { text: "↑ " + strings.t("upload"); opacity: 0.65; font.pixelSize: Style.font.caption }
            }
        }
    }

    MonitorSettings {
        id: settings
        objectName: "monitorSettings"
        visible: root.settingsOpen
        width: parent.width
        preferences: root.preferences; snapshot: root.snapshot
        languageMode: root.languageMode; themeMode: root.themeMode
        updateStatus: root.updateStatus; automaticUpdates: root.automaticUpdates
        thermalBusy: root.thermalBusy; thermalResult: root.thermalResult
        foreground: root.foreground; backgroundColor: root.backgroundColor; accent: root.accent
        onPreferenceRequested: function(key, value) { root.preferenceRequested(key, value) }
        onThermalRequested: function(action, target) { root.thermalRequested(action, target) }
        onThemeRequested: function(mode) { root.themeRequested(mode) }
        onLanguageRequested: function(code) { root.languageRequested(code) }
        onUpdateRequested: root.updateRequested()
        onCheckUpdatesRequested: root.checkUpdatesRequested()
        onAutomaticUpdatesRequested: function(enabled) { root.automaticUpdatesRequested(enabled) }
        onActivityRequested: root.activityRequested()
        onExtrasRequested: root.extrasRequested()
    }
    PanelSeparator { foreground: root.foreground }
    PanelLabel {
        objectName: "versionLabel"
        width: parent.width
        text: "v" + metadata.version
        horizontalAlignment: Text.AlignHCenter
        opacity: 0.5
        font.pixelSize: Style.font.caption
    }
}
