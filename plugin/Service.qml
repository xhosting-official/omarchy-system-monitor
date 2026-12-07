import QtQuick
import Quickshell
import Quickshell.Io
import qs.Commons as Commons
import "Language.js" as Language
import "Preferences.js" as Preferences
import "Format.js" as F

Item {
    id: root
    property var shell: null
    property var snapshot: ({})
    property var history: []
    property double lastUpdate: 0
    readonly property bool locked: !!shell && shell.sessionLocked === true
    property var updateStatus: ({status: "unknown", available: false})
    property int nextUpdateDelay: 15000
    property bool manualUpdateCheck: false
    property string configurationPath: (Quickshell.env("XDG_CONFIG_HOME") || Quickshell.env("HOME") + "/.config") + "/omarchy/shell.json"
    Commons.WatchedFile { id: configuration; path: root.configurationPath }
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
        if (line.length > 131072) return
        try {
            var value = JSON.parse(line)
            if (value.version !== 1 || !value.cpu || !value.memory || !value.network
                || !Array.isArray(value.gpus) || !Array.isArray(value.disks)) return
            root.snapshot = value
            root.lastUpdate = Date.now()
            root.history = root.history.slice(-59).concat([F.historyPoint(value)])
        } catch (error) {
            console.warn("System monitor: ignored invalid metrics")
        }
    }

    onLockedChanged: {
        collector.running = !locked
        if (locked) root.history = []
        if (locked) updateChecker.running = false
    }

    Process {
        id: collector
        command: ["/usr/bin/python3", "-u", decodeURIComponent(String(Qt.resolvedUrl("sampler.py")).replace(/^file:\/\//, ""))]
        running: !root.locked
        stdout: SplitParser { onRead: function(line) { root.receive(line) } }
        stderr: StdioCollector {
            onStreamFinished: if (text.trim()) console.warn("System monitor collector: " + text.slice(0, 500))
        }
    }

    Timer {
        interval: 10000
        repeat: true
        running: !root.locked && !collector.running
        onTriggered: collector.running = true
    }
}
