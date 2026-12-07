import QtQuick
import qs.Commons
import qs.Commons as Commons

Rectangle {
    id: root
    property real percentage: 0
    property color foreground: Commons.Color.accent
    implicitHeight: Style.space(4)
    radius: height / 2
    color: Qt.rgba(foreground.r, foreground.g, foreground.b, 0.15)
    Rectangle {
        height: parent.height
        width: parent.width * Math.max(0, Math.min(100, root.percentage)) / 100
        radius: parent.radius
        color: root.foreground
    }
}
