import QtQuick
import Quickshell.Io
import "Format.js" as F

Item {
    id: root
    property var shell: null
    property var snapshot: ({})
    property var history: []
    property double lastUpdate: 0
    readonly property bool locked: !!shell && shell.sessionLocked === true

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
