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

function barLabel(snapshot, number) {
    if (!snapshot.cpu || !snapshot.memory) return "CPU —  GPU —  RAM —"
    var g = snapshot.gpus && snapshot.gpus.length ? snapshot.gpus[0] : null
    return "CPU " + percent(snapshot.cpu.usage, number) + " " + temp(snapshot.cpu.temp, number)
        + "  GPU " + (g && g.sleeping ? "⏾" : percent(g ? g.usage : null, number) + " " + temp(g ? g.temp : null, number))
        + "  RAM " + percent(snapshot.memory.usage, number)
        + "  ↓" + rate(snapshot.network.down, number, true) + " ↑" + rate(snapshot.network.up, number, true)
}

function historyPoint(value) {
    var gpus = value.gpus || []
    var point = {cpu: value.cpu.usage, gpu: gpus.length ? gpus[0].usage : null,
                 down: value.network.down, up: value.network.up}
    for (var i = 0; i < Math.min(16, gpus.length); i++)
        point["gpu:" + String(gpus[i].id || i)] = gpus[i].usage
    return point
}
