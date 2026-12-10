const assert = require('node:assert/strict');
const fs = require('node:fs');
const vm = require('node:vm');
const path = require('node:path');
const api = {};
vm.runInNewContext(fs.readFileSync(path.join(__dirname, '../plugin/Format.js'), 'utf8').replace('.pragma library', ''), api);
const n = (value, decimals) => value.toFixed(decimals);

// Every shared tooltip receives neutralized plain text, even if a future
// translation contains markup. This must never yield a resource-loading tag.
for (const value of ['<img src="https://example.invalid/x">', '<b>GPU</b>', '&lt;img src=x&gt;']) {
    const result = api.safeTooltip(value);
    assert(!result.includes('<'));
    assert(!result.includes('>'));
    assert(!result.includes('&'));
}
assert.equal(api.temp(null, n), '—');
assert.equal(api.percent(NaN, n), '—');
assert.equal(api.percent(110, n), '100%');
assert.equal(api.rate(0, n, false), '0 B/s');
assert.equal(api.rate(1536, n, false), '1.5 KiB/s');
assert.equal(api.size(1024 ** 4, n), '1.0 TiB');
assert.equal(api.frequency(null, n), '—');
assert.equal(api.frequency(0, n), '—');
assert.equal(api.frequency(419421000, n), '419 MHz');
assert.equal(api.frequency(3210000000, n), '3.21 GHz');
assert.equal(api.frequency(999900000, n), '1.00 GHz');
assert.equal(api.frequency(500, n), '500 Hz');
assert(!api.barLabel({}, n).includes('undefined'));
const sample = {cpu: {usage: 42}, network: {down: 10, up: 20},
    gpus: [{id:'0000:01:00.0',usage:90}, {id:'0000:06:00.0',usage:15}]};
const first = api.historyPoint(sample);
sample.gpus.reverse();
const second = api.historyPoint(sample);
assert.equal(first['gpu:0000:01:00.0'], second['gpu:0000:01:00.0']);
assert.equal(first['gpu:0000:06:00.0'], 15);
console.log('Formatter and tooltip regression checks passed.');
const complete = {cpu: {usage: 25, temp: 60, frequency_hz: 4e9, power: 20}, memory: {usage: 50},
    gpus: [{id: 'a', usage: 90}, {id: 'b', usage: 15}],
    disks: [{name: 'sda', mounted: true, total: 100, used: 30}],
    network: {down: 100, up: 20, all_interfaces: [{name: 'eth1', down: 2048, up: 1024}]}};
const selected = api.barLabel(complete, n, {barGpu: true, gpu: 'b', barDisk: true, disk: 'sda',
    barNetwork: true, interface: 'eth1', barClock: true, barPower: true});
assert(selected.includes('GPU 15%'));
assert(selected.includes('SSD/HDD 30%'));
assert(selected.includes('↓2.0K'));
assert(selected.includes('4.00 GHz'));
assert(selected.includes('20.0 W'));
assert(!selected.includes('CPU 25%'));
assert.equal(api.selectedNetwork(complete.network, 'absent').down, undefined);
assert(api.barLabel(complete, n, {barGpu: true, gpu: 'absent'}).includes('GPU —'));
console.log('Bar selections: explicit devices, missing devices, clocks, power and hidden fields passed.');
