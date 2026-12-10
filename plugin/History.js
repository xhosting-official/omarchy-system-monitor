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
    var buckets = [], counts = [], coverage = []
    for (var i = 0; i < 60; i++) { buckets.push({}); counts.push({}); coverage.push({_count:0}) }
    for (var n = 0; n < history.length; n++) {
        var index = 59 - Math.floor((now - history[n].time) / width)
        if (index < 0 || index > 59) continue
        var cell = coverage[index]
        cell._count++
        cell._first = cell._first === undefined ? history[n].time : Math.min(cell._first, history[n].time)
        cell._last = cell._last === undefined ? history[n].time : Math.max(cell._last, history[n].time)
        var point = history[n].value
        for (var key in point) {
            var value = point[key]
            if (typeof value !== "number" || !isFinite(value)) continue
            buckets[index][key] = (buckets[index][key] || 0) + value
            counts[index][key] = (counts[index][key] || 0) + 1
        }
    }
    for (var b = 0; b < buckets.length; b++) {
        for (var metric in buckets[b]) buckets[b][metric] /= counts[b][metric]
        Object.assign(buckets[b], coverage[b])
    }
    return buckets
}

function graphPoints(samples, key) {
    var points = [], previous = null, broken = true
    for (var i = 0; i < samples.length; i++) {
        var row = samples[i], value = row[key]
        if (typeof value !== "number" || !isFinite(value)) {
            // An empty time bucket can be scheduling jitter; an explicit
            // missing metric must still interrupt this device's curve.
            if (row._count !== 0) broken = true
            continue
        }
        var gap = previous && typeof previous._last === "number" && typeof row._first === "number"
            && row._first - previous._last > 8000
        points.push({index:i,value:value,begin:broken || !previous || !!gap})
        previous = row
        broken = false
    }
    return points
}
