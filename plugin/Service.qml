import QtQuick
import Quickshell
import Quickshell.Io
import qs.Commons as Commons
import "Language.js" as Language
import "Preferences.js" as Preferences
import "Format.js" as F
import "History.js" as History
import "Alerts.js" as Alerts

Item {
    id: root
    property var shell: null
    property var snapshot: ({})
    property bool collectionEnabled: true
    property var rawHistory: []
    readonly property var history: History.series(rawHistory, preferences.historyMinutes, lastUpdate)
    property var alertState: ({})
    property var noticeQueue: []
    property bool thermalBusy: false
    property string thermalResult: ""
    property double lastUpdate: 0
    readonly property bool locked: !!shell && shell.sessionLocked === true
    property var updateStatus: ({status: "unknown", available: false})
    property int nextUpdateDelay: 15000
    property bool manualUpdateCheck: false
    property string configurationPath: (Quickshell.env("XDG_CONFIG_HOME") || Quickshell.env("HOME") + "/.config") + "/omarchy/shell.json"
    Commons.WatchedFile { id: configuration; path: root.configurationPath }
    readonly property var savedEntry: {
        var saved = Language.parseCatalog(configuration.text)
        var layout = saved.bar ? saved.bar.layout || {} : {}
        for (var section in layout) {
            var entries = layout[section] || []
            for (var i = 0; i < entries.length; i++)
                if (entries[i] && entries[i].id === "xhosting.system-monitor") return entries[i]
        }
        return ({})
    }
    readonly property var preferences: Preferences.normalize(savedEntry)
    onPreferencesChanged: if (!preferences.alerts) { root.noticeQueue = []; root.alertState = ({}) }
    Labels { id: strings; preference: root.savedEntry.language || "system" }
    readonly property bool automaticUpdates: {
        // Watch our saved preference directly; accept both GUI booleans and
        // the string values written by the native Omarchy CLI.
        var saved = Language.parseCatalog(configuration.text)
        if (configuration.text.trim() && (!saved.bar || !saved.bar.layout)) return false
        var layout = saved.bar ? saved.bar.layout || {} : {}
        for (var section in layout) {
            var entries = layout[section] || []
            for (var i = 0; i < entries.length; i++)
                if (entries[i] && entries[i].id === "xhosting.system-monitor") return Preferences.automaticChecks(entries[i].automaticUpdates)
        }
        return true
    }

    function checkUpdates(manual) {
        if (!root.shell || root.locked || updateChecker.running) return
        root.manualUpdateCheck = manual
        root.updateStatus = Object.assign({}, root.updateStatus, {status: "checking"})
        updateChecker.command = ["/usr/bin/python3", decodeURIComponent(String(Qt.resolvedUrl("update_check.py")).replace(/^file:\/\//, ""))]
            .concat(manual ? ["--force"] : [])
        updateChecker.running = true
    }

    onAutomaticUpdatesChanged: if (!automaticUpdates && updateChecker && !manualUpdateCheck) updateChecker.running = false

    function receiveUpdate(line) {
        if (line.length > 4096) return
        try {
            var value = JSON.parse(line)
            if (["current", "available", "error"].indexOf(value.status) === -1) return
            if (typeof value.available !== "boolean") return
            if (value.latest && !/^\d{1,6}\.\d{1,6}\.\d{1,6}$/.test(value.latest)) return
            if (value.available && !value.latest) return
            root.updateStatus = value
            root.nextUpdateDelay = Math.max(60000, Math.min(86400000, (F.finite(value.next_after) ? value.next_after : 86400) * 1000))
        } catch (error) { root.updateStatus = {status: "error", available: false} }
    }

    IpcHandler {
        target: "xhosting.system-monitor"
        function updates(): string { return JSON.stringify(Object.assign({}, root.updateStatus, {automatic: root.automaticUpdates})) }
        function checkUpdates(): void { root.checkUpdates(true) }
    }

    Process {
        id: updateChecker
        stdout: SplitParser { onRead: function(line) { root.receiveUpdate(line) } }
        onRunningChanged: if (running) updateDeadline.restart(); else updateDeadline.stop()
        onExited: function(code, status) {
            if (code !== 0 || root.updateStatus.status === "checking") {
                root.updateStatus = Object.assign({}, root.updateStatus,
                    {status: root.updateStatus.available ? "available" : "error", failed: true})
                root.nextUpdateDelay = 86400000
            }
        }
    }
    Timer {
        id: updateDeadline
        interval: 12000
        onTriggered: updateChecker.running = false
    }
    Timer {
        interval: root.nextUpdateDelay
        repeat: true
        running: !!root.shell && root.automaticUpdates && !root.locked
        onTriggered: root.checkUpdates(false)
    }

    function receive(line) {
        if (root.locked) return
        if (line.length > 131072) return
        try {
            var value = JSON.parse(line)
            if (value.version !== 1 || !value.cpu || !value.memory || !value.network
                || !Array.isArray(value.gpus) || !Array.isArray(value.disks)) return
            root.snapshot = value
            root.lastUpdate = Date.now()
            root.rawHistory = History.append(root.rawHistory, F.historyPoint(value), root.lastUpdate)
            var available = value.platform ? value.platform.capabilities || {} : {}
            var effective = Object.assign({}, root.preferences, {alerts: root.preferences.alerts && available.notifications === true,
                smartAlerts: root.preferences.smartAlerts && available.smart === true})
            var evaluated = Alerts.evaluate(value, effective, root.lastUpdate, root.alertState)
            root.alertState = evaluated.state
            if (root.shell && !root.locked) root.noticeQueue = root.noticeQueue.concat(evaluated.notices).slice(-8)
        } catch (error) {
            console.warn("System monitor: ignored invalid metrics")
        }
    }

    onLockedChanged: {
        collector.running = root.collectionEnabled && !locked
        if (locked) {
            root.rawHistory = []
            root.noticeQueue = []
            for (var key in root.alertState) { root.alertState[key].since = undefined; root.alertState[key].lastSeen = 0 }
        }
        if (locked) updateChecker.running = false
    }

    function sendNextNotice() {
        if (!root.preferences.alerts || !root.snapshot.platform || !root.snapshot.platform.capabilities || root.snapshot.platform.capabilities.notifications !== true) { if (root.noticeQueue.length) root.noticeQueue = []; return }
        if (root.locked || !root.shell || notification.running || !root.noticeQueue.length) return
        var item = root.noticeQueue[0]
        root.noticeQueue = root.noticeQueue.slice(1)
        var message = strings.t(item.key)
        for (var i = 0; i < item.args.length; i++) message = message.arg(typeof item.args[i] === "number" ? strings.formatNumber(item.args[i],0) : String(item.args[i]))
        notification.command = ["/usr/bin/notify-send", "--app-name=System Monitor", "--icon=utilities-system-monitor",
            "--expire-time=8000", "--", F.safeTooltip(strings.t("title")), F.safeTooltip(message)]
        notification.running = true
    }
    onNoticeQueueChanged: Qt.callLater(root.sendNextNotice)
    Process { id: notification; onExited: Qt.callLater(root.sendNextNotice) }

    function setThermal(action, target) {
        if (!root.shell || root.locked || root.thermalBusy || ["set", "reset", "status"].indexOf(action) === -1) return
        var thermal = root.snapshot.platform ? root.snapshot.platform.thermal || {} : {}
        if (!root.snapshot.platform || !root.snapshot.platform.thermal_installed || !root.snapshot.platform.capabilities || root.snapshot.platform.capabilities.thermal !== true) return
        if (action !== "status" && thermal.status !== "ready") return
        if (action !== "status" && thermal.persistence_supported !== true) return
        if (action === "set" && (!F.finite(thermal.ceiling) || !F.finite(target) || target % 5 || target < 50 || target > thermal.ceiling)) return
        thermalCommand.command = ["/usr/bin/pkexec", "/usr/local/bin/omarchy-system-monitor-thermal", action]
            .concat(action === "set" ? [String(target)] : [])
        root.thermalBusy = true
        root.thermalResult = ""
        authorizationReason.command = ["omarchy-shell", "-q", "omarchy.polkit", "expect",
            thermalCommand.command.slice(1).join(" "), strings.t("thermal.auth")]
        authorizationReason.running = true
    }
    Process {
        id: authorizationReason
        onExited: thermalCommand.running = true
    }
    Process {
        id: thermalCommand
        stdout: StdioCollector { id: thermalOutput }
        onExited: function(code, status) {
            root.thermalBusy = false
            var value = Language.parseCatalog(thermalOutput.text)
            root.thermalResult = code === 0 && value.status === "ready" ? "success" : "error"
        }
    }

    Process {
        id: collector
        command: ["/usr/bin/python3", "-u", decodeURIComponent(String(Qt.resolvedUrl("sampler.py")).replace(/^file:\/\//, ""))]
        running: root.collectionEnabled && !root.locked
        stdout: SplitParser { onRead: function(line) { root.receive(line) } }
        stderr: StdioCollector {
            onStreamFinished: if (text.trim()) console.warn("System monitor collector: " + text.slice(0, 500))
        }
    }

    Timer {
        interval: 10000
        repeat: true
        running: root.collectionEnabled && !root.locked && !collector.running
        onTriggered: collector.running = true
    }
}
