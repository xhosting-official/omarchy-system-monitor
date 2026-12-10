.pragma library

function append(history, point, now) {
    if (typeof now !== "number" || !isFinite(now)) return []
    var previous = history.length ? history[history.length - 1].time : 0
    var rows = previous > now ? [] : history.filter(function(p) { return p.time > now - 3600000 })
    rows.push({time: now, value: point})
    return rows.slice(-1801)
}

function series(history, minutes, now) {
    if (!history.length) return []
    var width = minutes * 60000 / 60
    var buckets = [], counts = []
    for (var i = 0; i < 60; i++) { buckets.push({}); counts.push({}) }
    for (var n = 0; n < history.length; n++) {
        var index = 59 - Math.floor((now - history[n].time) / width)
        if (index < 0 || index > 59) continue
        var point = history[n].value
        for (var key in point) {
            var value = point[key]
            if (typeof value !== "number" || !isFinite(value)) continue
            buckets[index][key] = (buckets[index][key] || 0) + value
            counts[index][key] = (counts[index][key] || 0) + 1
        }
    }
    for (var b = 0; b < buckets.length; b++)
        for (var metric in buckets[b]) buckets[b][metric] /= counts[b][metric]
    return buckets
}
