.pragma library

// Omarchy's CLI can save boolean settings as strings; the panel saves booleans.
// Unknown supplied values fail closed so a malformed setting cannot enable HTTP.
function automaticChecks(value) {
    if (value === undefined) return true
    return value === true || (typeof value === "string" && value.trim().toLowerCase() === "true")
}

function booleanValue(value, fallback) {
    return value === undefined ? fallback : automaticChecks(value)
}

function bounded(value, fallback, low, high) {
    if (value === undefined || value === null || value === "" || typeof value === "boolean") return fallback
    var n = Number(value)
    return isFinite(n) ? Math.max(low, Math.min(high, Math.round(n))) : fallback
}

function normalize(value) {
    var v = value || {}
    var minutes = Number(v.historyMinutes)
    return {
        historyMinutes: [2, 15, 30, 60].indexOf(minutes) !== -1 ? minutes : 2,
        barCpu: booleanValue(v.barCpu, true), barGpu: booleanValue(v.barGpu, true),
        barMemory: booleanValue(v.barMemory, true), barNetwork: booleanValue(v.barNetwork, true),
        barDisk: booleanValue(v.barDisk, false), barTemperature: booleanValue(v.barTemperature, true),
        barClock: booleanValue(v.barClock, false), barPower: booleanValue(v.barPower, false),
        gpu: typeof v.gpu === "string" && /^(auto|[0-9a-f]{4}:[0-9a-f]{2}:[0-9a-f]{2}\.[0-7])$/.test(v.gpu) ? v.gpu : "auto",
        disk: typeof v.disk === "string" && /^[a-zA-Z0-9_.-]{1,32}$/.test(v.disk) ? v.disk : "auto",
        interface: typeof v.interface === "string" && /^[a-zA-Z0-9_.:@-]{1,32}$/.test(v.interface) ? v.interface : "auto",
        alerts: booleanValue(v.alerts, false), smartAlerts: booleanValue(v.smartAlerts, true),
        cpuAlert: bounded(v.cpuAlert, 90, 50, 110), gpuAlert: bounded(v.gpuAlert, 90, 50, 110),
        spaceAlert: bounded(v.spaceAlert, 10, 1, 50),
        alertDelay: bounded(v.alertDelay, 30, 10, 120), alertCooldown: bounded(v.alertCooldown, 10, 5, 60)
    }
}
