.pragma library

// Omarchy's CLI can save boolean settings as strings; the panel saves booleans.
// Unknown supplied values fail closed so a malformed setting cannot enable HTTP.
function automaticChecks(value) {
    if (value === undefined) return true
    return value === true || (typeof value === "string" && value.trim().toLowerCase() === "true")
}
