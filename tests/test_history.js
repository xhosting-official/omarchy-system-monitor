const assert = require('node:assert/strict');
const fs = require('node:fs');
const vm = require('node:vm');
const path = require('node:path');
const api = {};
vm.runInNewContext(fs.readFileSync(path.join(__dirname, '../plugin/History.js'), 'utf8').replace('.pragma library', ''), api);
let rows = [];
for (let time = 0; time <= 7200000; time += 2000)
    rows = api.append(rows, {cpu: time % 100, 'gpu:a': 10, 'gpu:b': 20}, time);
assert(rows.length <= 1801);
assert(rows.every(row => row.time > 3600000));
for (const minutes of [2, 15, 30, 60]) {
    const series = api.series(rows, minutes, 7200000);
    assert.equal(series.length, 60);
    assert.equal(series[59]['gpu:a'], 10);
    assert.equal(series[59]['gpu:b'], 20);
}
const averaged = api.series([{time: 59000, value: {cpu: 20}}, {time: 60000, value: {cpu: 80}}], 15, 60000);
assert.equal(averaged[59].cpu, 50);
assert.equal(Object.keys(averaged[0]).length, 0);
assert.equal(api.series([{time: 100, value: {cpu: NaN}}], 2, 100)[59].cpu, undefined);
assert.equal(api.append(rows, {cpu: 1}, -1).length, 1);
assert.equal(api.append(rows, {}, NaN).length, 0);
console.log('History: one-hour bound, four ranges, averages, missing data and clock rollback passed.');
