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
assert.equal(averaged[0].cpu, undefined);
assert.equal(api.series([{time: 100, value: {cpu: NaN}}], 2, 100)[59].cpu, undefined);
assert.equal(api.append(rows, {cpu: 1}, -1).length, 1);
assert.equal(api.append(rows, {}, NaN).length, 0);
console.log('History: one-hour bound, four ranges, averages, missing data and clock rollback passed.');
let jitter = [];
for (let time = 0; time <= 118800; time += 2200) jitter.push({time, value:{cpu:20,'gpu:a':0}});
const jitterSeries = api.series(jitter, 2, 118800);
assert(jitterSeries.some(row => row._count === 0));
for (const key of ['cpu', 'gpu:a']) {
    const points = api.graphPoints(jitterSeries, key);
    assert.equal(points.filter(p => p.begin).length, 1, 'normal sampling jitter must not break the curve');
}
const pause = api.series([{time:0,value:{cpu:10}},{time:2000,value:{cpu:20}},
    {time:20000,value:{cpu:30}},{time:22000,value:{cpu:40}}],2,22000);
assert.equal(api.graphPoints(pause,'cpu').filter(p=>p.begin).length,2);
const missing = api.series([{time:0,value:{cpu:10}},{time:2000,value:{cpu:null}},
    {time:4000,value:{cpu:30}},{time:6000,value:{cpu:40}}],2,6000);
assert.equal(api.graphPoints(missing,'cpu').filter(p=>p.begin).length,2);
assert.equal(api.graphPoints(api.series(jitter,15,118800),'cpu').filter(p=>p.begin).length,1);
console.log('Graph continuity: scheduler jitter bridged, real pauses and unavailable metrics kept as gaps.');
