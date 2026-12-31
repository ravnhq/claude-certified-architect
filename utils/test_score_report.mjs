// Run after scripts/build-pages.mjs. Exercise the shipped report reader with
// generated exam metadata, without booting the PDF worker or reading real PDFs.
import assert from 'node:assert/strict';
import fs from 'node:fs';
import vm from 'node:vm';

const read = file => fs.readFileSync(new URL('../docs/' + file, import.meta.url), 'utf8');
const { exams } = JSON.parse(read('score-report-data.json'));
const status = {};
const window = { location: { hash: '' } };
const reader = read('score-report.js')
  .replace('import.meta.url', JSON.stringify(import.meta.url))
  .replace('  init();', '  globalThis.reader = { state, detectExamIdentity, mapRowsToObjectives, parseSavedReport, importHashRecord };');
const context = { URL, window, atob, document: { getElementById: id => id === 'report-status' ? status : null } };
vm.runInNewContext(reader, context);
const { state, detectExamIdentity, mapRowsToObjectives, parseSavedReport, importHashRecord } = context.reader;
state.exams = exams;
assert.deepEqual(Object.keys(exams).sort(), ['CCAO-F', 'CCAR-F', 'CCAR-P', 'CCDV-F', 'CCDV-P']);
for (const [code, data] of Object.entries(exams)) {
  state.data = data;
  assert.equal(detectExamIdentity(['Exam Code: ' + code]).code, code);
  assert.equal(detectExamIdentity([data.name.replace(/ (Foundations|Professional)$/, ' — $1')]).code, code);
  assert.equal(data.practice.questions, 60);
  const sections = Object.values(data.sections).map(names => ({ score: 66, text: names[0].replaceAll(' and ', ' & ').replaceAll(',', '') }));
  const rows = mapRowsToObjectives(sections);
  assert.equal(rows.length, Object.keys(data.objectives).length, code);
  assert.ok(rows.every(r => r.matchType === 'section' && r.score === 66 && data.questionCounts[r.objectiveId]), code);
  const scores = Object.fromEntries(rows.map(r => [r.objectiveId, r.score]));
  assert.equal(parseSavedReport(JSON.stringify({v: 3, examIdentity: {code}, scores})).examIdentity.code, code);
}

assert.match(exams['CCAR-F'].readings.A1.href, /#1-1-.*agentic-loop/);
state.data = exams['CCAR-P'];
assert.equal(mapRowsToObjectives([{ text: 'End-to-End Architecture Evaluation', score: 70 }])[0].objectiveId, '1.2');
const legacy = (code, scores) => JSON.stringify({v: 2, examIdentity: {code}, scores});
assert.equal(parseSavedReport(JSON.stringify({v: 1, scores: {A1: 72}})).scores.A1, 72);
assert.equal(parseSavedReport(legacy('CCAR-F', {A1: 0})).scores.A1, 0);
assert.equal(parseSavedReport(legacy('CCAO-F', {'2.4': 52})).scores['2.3'], 52);
assert.equal(parseSavedReport(legacy('CCAO-F', {'1.2': 50, '1.4': 80})), null);
assert.equal(parseSavedReport(legacy('CCAR-P', {'1.6': 55})).scores['1.5'], 55);
assert.equal(parseSavedReport(legacy('CCDV-F', {'1.1': 50})), null);
state.planVisible = true;
window.location.hash = '#r=' + Buffer.from(legacy('CCDV-F', {'1.1': 50})).toString('base64url');
assert.equal(importHashRecord(), true, 'explicit links take priority over saved plans');
assert.equal(state.planVisible, false);
assert.match(status.textContent, /Upload/);
console.log('Score reports passed for all five tracks, including previous blueprint migrations.');
