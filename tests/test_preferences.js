const assert = require('node:assert/strict');
const fs = require('node:fs');
const vm = require('node:vm');
const path = require('node:path');
const api = {};
vm.runInNewContext(fs.readFileSync(path.join(__dirname, '../plugin/Preferences.js'), 'utf8').replace('.pragma library', ''), api);
for (const value of [false, 'false', 'FALSE', ' false ', '', 'yes', 'anything', 1, 0, {}, [], null])
    assert.equal(api.automaticChecks(value), false);
for (const value of [true, 'true', 'TRUE', ' true ', undefined])
    assert.equal(api.automaticChecks(value), true);
console.log('Daily-check preferences: GUI booleans, CLI strings and malformed values verified.');
