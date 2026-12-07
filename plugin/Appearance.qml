import QtQuick
import qs.Commons as Commons

QtObject {
    property string mode: "system"
    readonly property color background: mode === "light" ? "#f8fafc" : mode === "dark" ? "#14181f" : Commons.Color.popups.background
    readonly property color foreground: mode === "light" ? "#1e293b" : mode === "dark" ? "#e6edf3" : Commons.Color.popups.text
    readonly property color accent: mode === "light" ? "#0369a1" : mode === "dark" ? "#66c2ff" : Commons.Color.accent
    readonly property color border: mode === "light" ? "#cbd5e1" : mode === "dark" ? "#384454" : Commons.Color.popups.border
}
