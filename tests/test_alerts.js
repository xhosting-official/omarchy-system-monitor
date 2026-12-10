const assert = require('node:assert/strict');
const fs = require('node:fs');
const vm = require('node:vm');
const path = require('node:path');
function load(name) {
    const api = {};
    vm.runInNewContext(fs.readFileSync(path.join(__dirname, '../plugin/' + name + '.js'), 'utf8').replace('.pragma library', ''), api);
    return api;
}
const api = load('Alerts'), prefs = load('Preferences').normalize({alerts: true});
const hot = {cpu: {temp: 95}, gpus: [], disks: []};
let state = {}, notices = [];
function feed(sample, time, options = prefs) {
    const result = api.evaluate(sample, options, time, state);
    state = result.state; notices.push(...result.notices);
}
for (let t = 0; t < 30000; t += 2000) feed(hot, t);
assert.equal(notices.length, 0);
feed(hot, 30000); assert.equal(notices.length, 1);
assert.equal(notices[0].key, 'alert.cpu');
for (let t = 32000; t < 630000; t += 2000) feed(hot, t);
assert.equal(notices.length, 1);
feed(hot, 630000); assert.equal(notices.length, 2);
// A brief drop inside the hysteresis band does not start a fresh event.
feed({cpu: {temp: 88}}, 632000);
assert.equal(notices.length, 2);
// Missing metrics and a long sampling gap cancel the pending sustained period.
state = {}; notices = [];
feed(hot, 0); feed(hot, 30000); assert.equal(notices.length, 0);
feed({}, 32000); feed(hot, 34000); assert.equal(notices.length, 0);
state = {}; notices = [];
const drives = {cpu: {}, gpus: [{id: 'gpu', name: '<img src=x>', temp: 100}], disks: [
    {name: 'sda', mounted: true, total: 1000, free: 50, smart_warning: true},
    {name: 'sdb', mounted: false, total: 0, free: 0, smart_warning: null}]};
for (let t = 0; t <= 30000; t += 2000) feed(drives, t);
assert.equal(notices.length, 3);
assert(notices.some(n => n.key === 'alert.smart'));
assert(!notices.some(n => n.args[0] === 'sdb'));
state = {}; notices = [];
for (let t = 0; t <= 30000; t += 2000) feed(drives, t, {...prefs, alerts: false});
assert.equal(notices.length, 0);
console.log('Alerts: sustained thresholds, cooldown, hysteresis, gaps, opt-out and missing readings passed.');
