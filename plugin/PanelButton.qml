import QtQuick
import qs.Commons
import qs.Ui

Button {
    bordered: true
    focusable: true
    opacity: enabled ? 1 : 0.45
    background: Qt.rgba(accent.r, accent.g, accent.b, 0.06)
    color: hot || activeFocus ? Qt.rgba(accent.r, accent.g, accent.b, 0.16) : background
    borderSpec: Border.flat(hot || activeFocus ? accent : Qt.rgba(foreground.r, foreground.g, foreground.b, 0.22), Style.space(1))
}
