import QtQuick
import qs.Commons
import qs.Commons as Commons

Canvas {
    id: root
    property var samples: []
    property string metric: "cpu"
    property string secondMetric: ""
    property real ceiling: 100
    property color lineColor: Commons.Color.accent
    property color secondColor: Commons.Color.popups.text
    implicitHeight: Style.space(42)
    onSamplesChanged: requestPaint()
    onWidthChanged: requestPaint()
    onHeightChanged: requestPaint()
    onLineColorChanged: requestPaint()
    onSecondColorChanged: requestPaint()

    onPaint: {
        var ctx = getContext("2d")
        ctx.clearRect(0, 0, width, height)
        if (width <= 0 || height <= 0) return
        var maxValue = ceiling
        if (maxValue <= 0) {
            maxValue = 1024
            for (var n = 0; n < samples.length; n++)
                maxValue = Math.max(maxValue, Number(samples[n][metric]) || 0, Number(samples[n][secondMetric]) || 0)
            maxValue *= 1.15
        }
        ctx.strokeStyle = Qt.rgba(secondColor.r, secondColor.g, secondColor.b, 0.1)
        ctx.lineWidth = 1
        for (var j = 1; j <= 3; j++) {
            ctx.beginPath(); ctx.moveTo(0, height * j / 3 - 1); ctx.lineTo(width, height * j / 3 - 1); ctx.stroke()
        }
        function draw(key, color, fill) {
            if (!key || samples.length < 2) return
            ctx.beginPath()
            var started = false
            for (var i = 0; i < samples.length; i++) {
                var v = samples[i][key]
                if (typeof v !== "number" || !isFinite(v)) { started = false; continue }
                var x = width * (60 - samples.length + i) / 59
                var y = height - 2 - Math.min(1, Math.max(0, v / maxValue)) * (height - 4)
                if (!started) { ctx.moveTo(x, y); started = true } else ctx.lineTo(x, y)
            }
            ctx.strokeStyle = color; ctx.lineWidth = Style.spaceReal(1.5); ctx.stroke()
        }
        draw(metric, lineColor, true)
        draw(secondMetric, secondColor, false)
    }
}
