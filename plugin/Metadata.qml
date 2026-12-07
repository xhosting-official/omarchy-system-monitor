import QtQuick
import qs.Commons as Commons
import "Language.js" as Language

QtObject {
    readonly property var manifest: Language.parseCatalog(file.text)
    readonly property string version: /^\d+\.\d+\.\d+$/.test(String(manifest.version || "")) ? manifest.version : "0.0.0"
    property Commons.WatchedFile file: Commons.WatchedFile {
        path: decodeURIComponent(Qt.resolvedUrl("manifest.json").toString().replace(/^file:\/\//, ""))
    }
}
