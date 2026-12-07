.pragma library

function normalize(value) {
    var code = String(value || "").trim().split(":")[0].split(".")[0].split("@")[0].replace(/_/g, "-")
    if (!/^[A-Za-z]{2,3}(-[A-Za-z0-9]{2,8})*$/.test(code)) return "en"
    return code.split("-").map(function(part, index) {
        return index === 0 ? part.toLowerCase() : part.length === 2 ? part.toUpperCase()
            : part.length === 4 ? part[0].toUpperCase() + part.slice(1).toLowerCase() : part
    }).join("-")
}

function resolve(value, registry) {
    var code = normalize(value)
    if (registry[code]) return code
    var base = code.split("-")[0]
    if (base === "zh") {
        if (/(^|-)(Hant|TW|HK|MO)(-|$)/.test(code) && registry["zh-TW"]) return "zh-TW"
        if (registry["zh-CN"]) return "zh-CN"
    }
    return registry[base] ? base : "en"
}

function parseCatalog(raw) {
    if (typeof raw !== "string" || raw.length > 131072) return ({})
    try {
        var parsed = JSON.parse(raw)
        return parsed && typeof parsed === "object" && !Array.isArray(parsed) ? parsed : ({})
    } catch (error) { return ({}) }
}

function translate(key, selected, english) {
    var value = (selected || {})[key]
    if (typeof value !== "string" || !value.trim()) value = (english || {})[key]
    return typeof value === "string" ? value : String(key)
}
