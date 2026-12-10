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
const defaults = api.normalize({});
assert.equal(defaults.historyMinutes, 2);
assert.equal(defaults.alerts, false);
assert.equal(api.normalize({alerts: 'false'}).alerts, false);
assert.equal(api.normalize({alerts: 'true'}).alerts, true);
assert.equal(api.normalize({historyMinutes: '60'}).historyMinutes, 60);
assert.equal(api.normalize({historyMinutes: 61}).historyMinutes, 2);
assert.equal(api.normalize({cpuAlert: 999}).cpuAlert, 110);
assert.equal(api.normalize({cpuAlert: true}).cpuAlert, 90);
assert.equal(api.normalize({alertDelay: 'NaN'}).alertDelay, 30);
assert.equal(api.normalize({gpu: '0000:01:00.0'}).gpu, '0000:01:00.0');
assert.equal(api.normalize({gpu: '$(whoami)'}).gpu, 'auto');
assert.equal(api.normalize({interface: 'eth0;id'}).interface, 'auto');
console.log('Monitor preferences: types, bounds, defaults and device identifiers passed.');
