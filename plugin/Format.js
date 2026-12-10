.pragma library

function finite(value) {
    return typeof value === "number" && isFinite(value)
}

function percent(value, number) {
    return finite(value) ? number(Math.max(0, Math.min(100, value)), 0) + "%" : "—"
}

function temp(value, number) {
    return finite(value) ? number(value, 0) + "°" : "—"
}

function size(value, number) {
    if (!finite(value) || value < 0) return "—"
    var units = ["B", "KiB", "MiB", "GiB", "TiB"]
    var index = 0
    while (value >= 1024 && index < units.length - 1) { value /= 1024; index++ }
    return number(value, index > 0 && value < 100 ? 1 : 0) + " " + units[index]
}

function capacity(value, number) {
    if (!finite(value)) return "—"
    return number(value / (value >= 1e12 ? 1e12 : 1e9), 1) + (value >= 1e12 ? " TB" : " GB")
}

function frequency(hz, number) {
    if (!finite(hz) || hz <= 0) return "—"
    var units = ["Hz", "kHz", "MHz", "GHz", "THz"]
    var index = 0
    while (hz >= 999.5 && index < units.length - 1) { hz /= 1000; index++ }
    return number(hz, index >= 3 ? 2 : 0) + " " + units[index]
}

function rate(value, number, compact) {
    if (!finite(value)) return "—"
    var units = compact ? ["B", "K", "M", "G"] : ["B/s", "KiB/s", "MiB/s", "GiB/s"]
    var index = 0
    while (value >= 1024 && index < units.length - 1) { value /= 1024; index++ }
    return number(value, index > 0 && value < 10 ? 1 : 0) + (compact ? "" : " ") + units[index]
}

function safeTooltip(value) {
    // Shared UI can gain rich-text behavior in a later shell version.
    return String(value || "").replace(/&/g, "＆").replace(/</g, "‹").replace(/>/g, "›")
}

function barLabel(snapshot, number, preferences, separator) {
    if (!snapshot.cpu || !snapshot.memory) return "CPU —  GPU —  RAM —"
    var p = preferences || {barCpu:true,barGpu:true,barMemory:true,barNetwork:true,barTemperature:true,gpu:"auto",interface:"auto",disk:"auto"}
    var gpus = snapshot.gpus || [], disks = snapshot.disks || []
    var g = p.gpu === "auto" ? gpus[0] : gpus.filter(function(row) { return row.id === p.gpu })[0]
    var network = selectedNetwork(snapshot.network || {}, p.interface)
    var d = p.disk === "auto" ? disks.filter(function(row) { return row.mounted })[0]
        : disks.filter(function(row) { return row.name === p.disk })[0]
    var parts = []
    if (p.barCpu) parts.push("CPU " + percent(snapshot.cpu.usage, number) + (p.barTemperature ? " " + temp(snapshot.cpu.temp, number) : ""))
    if (p.barClock) parts.push(frequency(snapshot.cpu.frequency_hz, number))
    if (p.barPower) parts.push(finite(snapshot.cpu.power) ? number(snapshot.cpu.power, 1) + " W" : "— W")
    if (p.barGpu) parts.push("GPU " + (g && g.sleeping ? "⏾" : percent(g ? g.usage : null, number)
        + (p.barTemperature ? " " + temp(g ? g.temp : null, number) : "")))
    if (p.barMemory) parts.push("RAM " + percent(snapshot.memory.usage, number))
    if (p.barDisk) parts.push("SSD/HDD " + percent(d && d.mounted && d.total > 0 ? 100 * d.used / d.total : null, number))
    if (p.barNetwork) parts.push("↓" + rate(network.down, number, true) + " ↑" + rate(network.up, number, true))
    return parts.join(separator || "  ") || "◉"
}

function selectedNetwork(network, name) {
    if (!name || name === "auto") return network
    return (network.all_interfaces || network.interfaces || []).filter(function(row) { return row.name === name })[0] || {}
}

function historyPoint(value) {
    var gpus = value.gpus || []
    var point = {cpu: value.cpu.usage, gpu: gpus.length ? gpus[0].usage : null,
                 down: value.network.down, up: value.network.up}
    for (var i = 0; i < Math.min(16, gpus.length); i++)
        point["gpu:" + String(gpus[i].id || i)] = gpus[i].usage
    var interfaces = value.network.all_interfaces || value.network.interfaces || []
    for (var j = 0; j < Math.min(32, interfaces.length); j++) {
        point["down:" + String(interfaces[j].name)] = interfaces[j].down
        point["up:" + String(interfaces[j].name)] = interfaces[j].up
    }
    return point
}
