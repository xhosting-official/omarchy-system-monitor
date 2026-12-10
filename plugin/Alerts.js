.pragma library

function finite(value) { return typeof value === "number" && isFinite(value) }

function evaluate(snapshot, settings, now, previous) {
    var state = {}, notices = []
    if (!settings.alerts) return {state: state, notices: notices}
    var cpu = snapshot.cpu || {}, observations = [
        {id: "cpu", bad: finite(cpu.temp) && cpu.temp >= settings.cpuAlert,
         clear: !finite(cpu.temp) || cpu.temp < settings.cpuAlert - 5, key: "alert.cpu", args: [settings.cpuAlert]}]
    var gpus = snapshot.gpus || [], disks = snapshot.disks || []
    for (var i = 0; i < Math.min(16, gpus.length); i++) {
        var g = gpus[i]
        observations.push({id: "gpu:" + String(g.id || i),
            bad: !g.sleeping && finite(g.temp) && g.temp >= settings.gpuAlert,
            clear: g.sleeping || !finite(g.temp) || g.temp < settings.gpuAlert - 5,
            key: "alert.gpu", args: [String(g.name || "GPU").slice(0, 96), settings.gpuAlert]})
    }
    for (var j = 0; j < Math.min(8, disks.length); j++) {
        var d = disks[j], valid = d.mounted && finite(d.total) && d.total > 0 && finite(d.free) && d.free >= 0
        var free = valid ? 100 * d.free / d.total : 100
        observations.push({id: "space:" + d.name, bad: valid && free <= settings.spaceAlert,
            clear: !valid || free > settings.spaceAlert + 2, key: "alert.space", args: [d.name, settings.spaceAlert]})
        if (settings.smartAlerts) observations.push({id: "smart:" + d.name, bad: d.smart_warning === true,
            clear: d.smart_warning !== true, key: "alert.smart", args: [d.name]})
    }
    for (var n = 0; n < observations.length; n++) {
        var item = observations[n], old = previous[item.id] || {}
        var signature = JSON.stringify([item.key, item.args, settings.alertDelay])
        var entry = {since: old.since, last: old.last, lastSeen: now, latched: !!old.latched, signature: signature}
        if (old.signature !== signature || !finite(old.lastSeen) || now < old.lastSeen || now - old.lastSeen > 8000 || item.clear) {
            entry.since = undefined
            entry.latched = false
        }
        if (item.bad) {
            if (!finite(entry.since)) entry.since = now
            if (now - entry.since >= settings.alertDelay * 1000 &&
                (!finite(entry.last) || now - entry.last >= settings.alertCooldown * 60000)) {
                notices.push({key: item.key, args: item.args})
                entry.last = now
                entry.latched = true
            }
        } else if (!entry.latched) entry.since = undefined
        state[item.id] = entry
    }
    return {state: state, notices: notices}
}
