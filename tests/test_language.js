const assert = require('node:assert/strict');
const fs = require('node:fs');
const vm = require('node:vm');
const path = require('node:path');
const language = {};
vm.runInNewContext(fs.readFileSync(path.join(__dirname, '../plugin/Language.js'), 'utf8').replace('.pragma library', ''), language);
const registry = JSON.parse(fs.readFileSync(path.join(__dirname, '../plugin/locales.json'), 'utf8'));
for (const [input, expected] of [['hu_HU.UTF-8','hu'], ['de_AT.UTF-8','de'], ['pt_BR.UTF-8','pt-BR'],
    ['zh_Hant_HK','zh-TW'], ['zh-Hans-SG','zh-CN'], ['zh','zh-CN'], ['mt_MT.UTF-8','mt'],
    ['C.UTF-8','en'], ['xx-YY','en'], ['../../hu','en'], ['','en']]) {
    assert.equal(language.resolve(input, registry), expected, input);
}
assert.equal(language.translate('title', {title:''}, {title:'English'}), 'English');
assert.equal(language.translate('title', {}, {title:'English'}), 'English');
assert.equal(language.translate('title', {title:'Magyar'}, {title:'English'}), 'Magyar');
assert.equal(language.translate('title', null, {title:'English'}), 'English');
assert.equal(Object.keys(language.parseCatalog('{')).length, 0);
assert.equal(Object.keys(language.parseCatalog('[]')).length, 0);
assert.equal(Object.keys(language.parseCatalog('x'.repeat(140000))).length, 0);
console.log('Language normalization, own catalog lookup and English fallback checks passed.');
