#!/usr/bin/env node
// Regression harness for the parts of the engine that write the DOM.
//
// test_exam_engine.mjs stops at the sidebar boundary, so it covers the pure
// logic only. The summary screen is where a scoring rule turns into something
// the candidate can read, and a defect there is silent: an item can be counted
// as incorrect and still never appear in the review pane. This file runs the
// whole engine against a stub DOM, drives it, and reads the HTML it produced.
//
// Usage: node utils/test_exam_render.mjs

import fs from 'node:fs';
import path from 'node:path';
import vm from 'node:vm';
import { fileURLToPath } from 'node:url';

const ROOT = path.resolve(path.dirname(fileURLToPath(import.meta.url)), '..');

let failures = 0;
function check(name, cond, detail = '') {
  if (cond) { console.log(`  ok   ${name}`); }
  else { console.log(`  FAIL ${name}${detail ? ' — ' + detail : ''}`); failures++; }
}

// Stub DOM: only what init(), renderQuestion() and showSummary() touch.
function makeEl(id) {
  const el = {
    id, textContent: '', innerHTML: '', children: [], disabled: false, value: '',
    classList: {
      _s: new Set(),
      add(...c) { c.forEach(x => this._s.add(x)); },
      remove(...c) { c.forEach(x => this._s.delete(x)); },
      toggle(c, on) { on ? this._s.add(c) : this._s.delete(c); },
      contains(c) { return this._s.has(c); },
    },
    setAttribute() {},
    appendChild(c) { this.children.push(c); },
    addEventListener() {},
  };
  Object.defineProperty(el, 'className', {
    get() { return [...el.classList._s].join(' '); },
    set(v) { el.classList._s = new Set(String(v).split(/\s+/).filter(Boolean)); },
  });
  return el;
}

// The page fetches its bank at boot from the file banks.json names. The vm has
// no fetch, so the harness installs the bank and runs init() the same way the
// resolved fetch does.
function bankFor(file) {
  const dir = path.dirname(path.join(ROOT, file));
  const manifest = JSON.parse(fs.readFileSync(path.join(dir, 'banks.json'), 'utf8'));
  const rel = manifest[path.basename(file)];
  if (!rel) throw new Error(`${file}: missing from banks.json`);
  return JSON.parse(fs.readFileSync(path.join(dir, rel), 'utf8'));
}

// `boot: false` stops short of init(), which is the page between its first
// paint and the bank's arrival. `store` seeds localStorage; `globals` adds to
// the vm, for the timer and fetch stubs.
function loadPage(file, { boot = true, store = new Map(), globals = {} } = {}) {
  const html = fs.readFileSync(path.join(ROOT, file), 'utf8');
  const script = html.slice(html.lastIndexOf('<script>') + 8, html.lastIndexOf('</script>'));
  const els = new Map();
  const ctx = {
    console,
    document: {
      getElementById(id) { if (!els.has(id)) els.set(id, makeEl(id)); return els.get(id); },
      createElement() { return makeEl(''); },
    },
    localStorage: {
      getItem: k => (store.has(k) ? store.get(k) : null),
      setItem: (k, v) => store.set(k, String(v)),
      removeItem: k => store.delete(k),
    },
    // The browse search debounces; running it inline keeps the check
    // synchronous without letting the engine skip the debounce path.
    setTimeout: fn => { fn(); return 0; },
    clearTimeout() {},
    ...globals,
  };
  vm.createContext(ctx);
  ctx.__bank = bankFor(file);
  vm.runInContext(script + (boot ? '\ninstallBank(this.__bank); init();' : '') +
    '\nthis.__api = { state, showSummary, renderQuestion, answer, orderedQuestions,' +
    ' selectCount, isMulti, T, DOMAINS, QUESTIONS, shuffleOrder, qById, restart, setFocus,' +
    ' examSize, GROUPS, gotoSub, gotoGroup, toggleBrowse, renderBrowse, filteredBank, browseBody, setBrowseDomain,' +
    ' onBrowseSearch, toggleMisses, updateMissesUI, missedIds, saveMisses, MISS_KEY,' +
    ' parseReportRecord, serializeReportRecord, OWN_EXAM_CODE, REPORT_SUBDOMAINS,' +
    ' reportWeight, reportQuotas, PER_DOMAIN, onReportStorageChange,' +
    ' setMode, newDraw, setLength, backToAnswers };', ctx);
  return { api: ctx.__api, el: id => ctx.document.getElementById(id), store, ctx };
}

function checkPage(file) {
  console.log(`\nSummary screen (${file})`);
  const { api, el } = loadPage(file);
  const drawn = api.orderedQuestions();
  const multi = drawn.find(q => api.isMulti(q));

  // Leave everything blank except one half-picked multiple-response item.
  api.state.mode = 'exam';
  api.state.answers = {};
  if (multi) {
    api.state.answers[multi.id] = multi.correct.slice(0, multi.correct.length - 1);
  }
  api.showSummary();
  const out = el('summaryContent').innerHTML;

  check('the review section renders', out.includes(api.T.review_wrong));
  check('the study approximation is disclosed', out.includes(api.T.practice_note));
  check('an unanswered item is listed in the review pane',
    out.includes(drawn.find(q => !multi || q.id !== multi.id).id.toUpperCase()));
  check('an unanswered row says so instead of showing an empty dash',
    out.includes(api.T.not_answered));
  // Compare against the page's own string, so es and pt are checked too.
  check('the unanswered warning still renders',
    out.includes(api.T.unanswered.split('{n}').pop().trim()));

  if (multi) {
    const need = api.selectCount(multi);
    const picked = api.state.answers[multi.id].slice().sort().join(', ');
    // The defect this file exists for: a half-picked item was counted as
    // incorrect and dropped from the review pane, so no rationale was shown.
    check(`a half-picked item (${multi.id}, ${need} needed) is listed in the review pane`,
      out.includes(multi.id.toUpperCase()));
    check('a half-picked row is tagged as incomplete',
      out.includes(api.T.incomplete_answer));
    check('a half-picked row shows the letters it did pick', out.includes(picked));

    // Each correct letter gets its own rationale, not one merged paragraph.
    const perLetter = (out.match(/<strong>Why [A-H]:<\/strong>/g) || []).length;
    check(`each correct letter gets its own rationale (${perLetter} found, ${need} needed)`,
      perLetter >= need);
    check('no merged multi-letter rationale heading remains',
      !/<strong>Why [A-H], /.test(out));
  }

  // Nothing may escape as markup. Look for a tag no template writes.
  check('no unescaped item text reached the page', !/<img|<iframe|onerror=/i.test(out));

  // Rotation must be stated where it matters: on the question screen (the
  // strip under the brand bar) and again at the end of an attempt.
  check('the summary says the questions rotate',
    out.includes(api.T.summary_rotate.split('{n}')[0]));
  check('the question screen carries the fresh-draw note',
    el('drawNote').innerHTML.includes(api.T.draw_note_full.split('{n}')[0]));
  check('the length toggle shows both draw sizes',
    el('lengthFull').textContent.length > 0 && el('lengthQuick').textContent.length > 0);
  // The new-set control is server-rendered into the always-on header, so it is
  // visible from the first question on — check the shipped markup itself.
  // Same for the domain-drill selector: its options are built at runtime, so
  // only the empty select and its accessible label can be checked here.
  const rawHtml = fs.readFileSync(path.join(ROOT, file), 'utf8');
  check('a new-set control sits in the always-on header',
    rawHtml.includes('id="newDrawBtn"') && rawHtml.includes(api.T.new_set));
  check('a domain-drill selector sits in the always-on header',
    rawHtml.includes('id="focusSelect"') && rawHtml.includes(api.T.focus_label));
  check('the drill strings ship on this page',
    typeof api.T.focus_all === 'string' && typeof api.T.focus_note === 'string' &&
    typeof api.T.drill_score === 'string');

  // At-capacity options stay reachable: aria-disabled, not disabled.
  if (multi) {
    console.log(`Question screen (${file})`);
    api.state.answers[multi.id] = multi.correct.slice();   // complete: at capacity
    const idx = drawn.findIndex(q => q.id === multi.id);
    api.renderQuestion(idx);
    const card = el('qCard').innerHTML;
    check('an at-capacity option reports itself unavailable',
      card.includes("aria-disabled='true'"));
    // The attribute, not the word: imported option text says "disabled" often
    // enough that a substring search fails on the prose instead of the markup.
    check('an at-capacity option keeps its place in the tab order',
      !/<button[^>]*\sdisabled[\s>]/.test(card));
    check('the page explains why the other options are unavailable',
      card.includes(api.T.select_full.replace('{n}', api.selectCount(multi))));

    // The counterpart, which also proves the check above is not vacuous: once
    // study mode reveals the answer the options are inert for good, and there
    // `disabled` is exactly right.
    api.state.mode = 'study';
    api.renderQuestion(idx);
    check('a revealed option is disabled outright',
      /<button[^>]*\sdisabled[\s>]/.test(el('qCard').innerHTML));
    api.state.mode = 'exam';
  }
}

// A drill attempt holds one domain's whole bank and scores it raw: no scaled
// score, no pass/fail verdict — but the review pane and the unanswered warning
// must still render, and leaving the drill must restore the full draw.
function checkDrill(file) {
  console.log(`\nDrill mode (${file})`);
  const { api, el } = loadPage(file);
  const d = Object.keys(api.DOMAINS).sort((a, b) => a - b)[0];

  api.setFocus(d);   // no answers yet, so no discard prompt
  check('focusing a domain scopes the attempt', String(api.state.focus) === String(d));
  const drilled = api.orderedQuestions();
  const bank = api.QUESTIONS.filter(q => String(q.domain) === String(d)).length;
  check('a drill holds the whole domain bank and only that domain',
    drilled.length === bank && drilled.every(q => String(q.domain) === String(d)),
    `${drilled.length} vs bank ${bank}`);
  check('a new drill set keeps the same bank',
    (() => {
      const before = new Set(api.orderedQuestions().map(q => q.id));
      api.restart();   // the "New set" button: reshuffle, same questions
      const after = api.orderedQuestions();
      return after.length === bank && after.every(q => before.has(q.id));
    })());
  check('the question screen names the drill',
    el('drawNote').innerHTML.includes(
      api.T.focus_note.replace('{n}', drilled.length).replace('{d}', d)));
  check('the length toggle is disabled mid-drill',
    el('lengthFull').disabled === true && el('lengthQuick').disabled === true);

  api.state.mode = 'exam';
  api.showSummary();
  const out = el('summaryContent').innerHTML;
  check('a drill summary reports the raw domain score',
    out.includes(api.T.drill_score.replace('{d}', d)));
  check('a drill summary shows no scaled score', !out.includes('/1000'));
  check('a drill summary shows no pass/fail verdict',
    !out.includes('verdict pass') && !out.includes('verdict fail'));
  check('a drill summary still lists the review pane', out.includes(api.T.review_wrong));
  check('a drill summary still warns about unanswered items',
    out.includes(api.T.unanswered.split('{n}').pop().trim()));

  api.setFocus('all');
  check('leaving the drill restores the full draw', api.state.focus === 'all');
  check('the full draw returns to the blueprint size',
    api.orderedQuestions().length === api.examSize('full', 'all'),
    `${api.orderedQuestions().length} vs ${api.examSize('full', 'all')}`);
  check('the draw note returns to the full-draw text',
    el('drawNote').innerHTML.includes(api.T.draw_note_full.split('{n}')[0]));
}

// The imported banks carry items with six, seven and eight options and select
// counts up to five. The engine letters and renders whatever an item holds, so
// the check is against the widest item the page actually ships.
function checkWideItems(file) {
  const { api, el } = loadPage(file);
  const byWidth = api.QUESTIONS.slice().sort((a, b) => b.options.length - a.options.length);
  const wide = byWidth[0];
  const most = api.QUESTIONS.slice().sort((a, b) => api.selectCount(b) - api.selectCount(a))[0];
  console.log(`\nWide items (${file})`);
  if (wide.options.length <= 5 && api.selectCount(most) <= 3) {
    console.log(`  --   this bank tops out at ${wide.options.length} options / ` +
      `select ${api.selectCount(most)}; the wide-item checks did not run`);
    return;
  }

  const renderOnly = q => {
    api.state.order = [q.id];
    api.state.unscored = [];
    api.state.current = 0;
    api.state.answers = {};
    api.state.mode = 'study';
    api.renderQuestion(0);
    return el('qCard').innerHTML;
  };

  const card = renderOnly(wide);
  const drawn = (card.match(/class='opt-letter'>[^<]+</g) || []).length;
  check(`every option renders on a ${wide.options.length}-option item (${wide.id})`,
    drawn === wide.options.length, `${drawn} rendered`);
  check('each option keeps its own letter',
    wide.options.every(o => card.includes("data-letter='" + o.letter + "'")),
    wide.options.map(o => o.letter).join(''));
  check('letters stay inside A..H',
    wide.options.every(o => 'ABCDEFGH'.includes(o.letter)));

  const need = api.selectCount(most);
  const wideCard = renderOnly(most);
  check(`the select badge states the real count (${most.id}, ${need})`,
    wideCard.includes(api.T.select_n.replace('{n}', need)));

  // All-or-nothing still holds at five: picking N-1 of N leaves the item
  // editable and unscored, and the Nth click completes it.
  if (!api.isMulti(most)) return;
  most.correct.slice(0, need - 1).forEach(L => api.answer(most.id, L));
  check('a wide multi item is not answered one letter short',
    api.state.answers[most.id].length === need - 1);
  api.answer(most.id, most.correct[need - 1]);
  check('a wide multi item completes at its full select count',
    api.state.answers[most.id].length === need);
  api.state.mode = 'exam';
  api.showSummary();
  check('a wide multi item answered in full stays out of the review pane',
    !el('summaryContent').innerHTML.includes(most.id.toUpperCase()));
}

// Browse mode: the whole bank, filtered by domain and free text, each item
// expandable to its full answer key. The filter is pure, so it is checked
// directly; the row body is checked through the same function the DOM calls.
function checkBrowse(file) {
  console.log(`\nBrowse mode (${file})`);
  const { api, el } = loadPage(file);

  const gk = q => (api.GROUPS ? String(q.group || '') : String(q.domain));
  check('a bank page opens straight onto the browse screen',
    el('browseScreen').classList.contains('active'));
  check('rows are grouped under one heading per group',
    (el('browseList').innerHTML.match(/br-group/g) || []).length ===
      new Set(api.QUESTIONS.map(gk)).size);
  const subs = new Set(api.QUESTIONS.filter(q => q.task_id).map(q => gk(q) + ':' + q.task_id));
  check(`each blueprint subdomain gets one subheading (${subs.size})`,
    (el('browseList').innerHTML.match(/br-sub'/g) || []).length === subs.size);
  const scen = api.QUESTIONS.find(q => q.situation && q.situation.length > 40);
  if (scen) {
    const opening = scen.situation.slice(0, 30).replace(/[*_`]/g, '');
    check('a scenario row leads with its situation, not the ask',
      new RegExp("br-stem'>[^<]*" + opening.replace(/[.*+?^${}()|[\]\\]/g, '\\$&')).test(el('browseList').innerHTML));
  }
  check('the table of contents links every subdomain once',
    (el('bankToc').innerHTML.match(/class='toc-sub/g) || []).length === subs.size);
  const anySub = api.QUESTIONS.find(q => q.task_id);
  if (anySub) {
    api.gotoSub(anySub.task_id);
    check(`a subdomain link scopes the list to its group and marks itself (${anySub.task_id})`,
      api.state.browse.domain === gk(anySub) &&
      el('bankToc').innerHTML.includes("toc-sub active' id='toc-" + anySub.task_id) &&
      el('browseList').innerHTML.includes("id='s-" + anySub.task_id + "'"));
    api.gotoGroup('all');
  }
  check('browse lists the whole bank unfiltered',
    api.filteredBank().length === api.QUESTIONS.length);
  check('the count line names the bank size',
    el('browseCount').textContent.includes(String(api.QUESTIONS.length)));
  const listed = (el('browseList').innerHTML.match(/<details /g) || []).length;
  check('every bank item gets a row', listed === api.QUESTIONS.length, `${listed} rows`);
  check('rows ship closed, so 500 answer keys are not rendered at once',
    !el('browseList').innerHTML.includes('br-opt'));

  const d = api.GROUPS ? Object.keys(api.GROUPS).sort()[0] : Object.keys(api.DOMAINS).sort((a, b) => a - b)[0];
  const inD = api.QUESTIONS.filter(q => gk(q) === d).length;
  api.setBrowseDomain(d);
  check(`the group filter scopes the list to ${d} (${inD} items)`,
    api.filteredBank().length === inD &&
    api.filteredBank().every(r => gk(r.q) === d));

  // A term drawn from one item's own explanation must find that item, and the
  // domain filter must still apply on top of it.
  const target = api.QUESTIONS.find(q => gk(q) === d &&
    q.options.some(o => o.explanation) &&
    q.question.split(/\s+/).some(w => w.replace(/[^\w]/g, '').length > 7));
  const word = target.question.split(/\s+/).map(w => w.replace(/[^\w]/g, ''))
    .find(w => w.length > 7);
  api.onBrowseSearch(word);
  const hits = api.filteredBank();
  check(`a search term narrows the list ("${word}": ${hits.length} of ${inD})`,
    hits.length > 0 && hits.length <= inD && hits.some(r => r.q.id === target.id));
  check('search stacks on the group filter',
    hits.every(r => gk(r.q) === d));

  // Searching the blueprint subdomain id gathers every item on that objective.
  const withTask = api.QUESTIONS.find(x => x.task_id);
  if (withTask) {
    const want = api.QUESTIONS.filter(x => x.task_id === withTask.task_id).length;
    api.setBrowseDomain('all');
    api.onBrowseSearch(withTask.task_id);
    const byTask = api.filteredBank();
    check(`a task id finds its objective's items (${withTask.task_id}: ${want})`,
      byTask.length >= want && byTask.some(r => r.q.id === withTask.id));
  } else {
    console.log('  --   this bank ships no task ids');
  }

  api.setBrowseDomain(d);
  api.onBrowseSearch('zzz-no-such-term-zzz');
  check('a term nothing matches empties the list', api.filteredBank().length === 0);
  check('an empty list says so', el('browseList').innerHTML.includes(api.T.browse_none));

  api.onBrowseSearch('');
  api.setBrowseDomain('all');

  // The expanded body: every option, the correct ones marked, every rationale.
  const q = api.QUESTIONS.find(x => x.options.every(o => o.explanation)) || api.QUESTIONS[0];
  const body = api.browseBody(q.id);
  const shown = (body.match(/class='opt-letter'>/g) || []).length;
  check(`an expanded item shows all ${q.options.length} options (${q.id})`,
    shown === q.options.length, `${shown} shown`);
  check('the correct options are marked',
    q.options.filter(o => o.correct).every(o =>
      body.includes("<span class='opt-letter'>" + o.letter + "</span>")) &&
    (body.match(/is-correct/g) || []).length === q.options.filter(o => o.correct).length);
  // md() rewrites backticks and bold, so compare on a run of plain prose.
  const plain = t => (String(t).match(/[A-Za-z][A-Za-z ,.]{19,}/) || [''])[0];
  check('every explanation is visible',
    q.options.filter(o => plain(o.explanation)).every(o => body.includes(plain(o.explanation))));
  check('no unescaped item text reached the browse body', !/<img|<iframe|onerror=/i.test(body));


  // Clusters share a stem, so each row says which variant of it this is.
  const clustered = api.QUESTIONS.find(x => x.cluster &&
    api.QUESTIONS.filter(y => y.cluster === x.cluster).length > 1);
  if (clustered) {
    const n = api.QUESTIONS.filter(y => y.cluster === clustered.cluster).length;
    api.setBrowseDomain('all');
    api.renderBrowse();
    check(`a clustered item says which variant it is (${clustered.cluster}, ${n} variants)`,
      el('browseList').innerHTML.includes(
        api.T.cluster_note.replace('{i}', 1).replace('{n}', n)));
  } else {
    console.log('  --   this bank ships no clustered items');
  }

  const rawHtml = fs.readFileSync(path.join(ROOT, file), 'utf8');
  check('the bank page links back to the practice exam',
    rawHtml.includes(api.T.exam_link) && !rawHtml.includes('id="missesBtn"'));
  const examHtml = fs.readFileSync(path.join(ROOT, file.replace('bank_', 'exam_')), 'utf8');
  check('the practice exam links out to the bank',
    examHtml.includes(api.T.bank_link) && !examHtml.includes('id="browseScreen"'));
  check('a weak-spot entry point sits in the always-on exam header',
    examHtml.includes('id="missesBtn"') && examHtml.includes(api.T.misses_label));
}

// The weak-spot drill's UI half: the button counts what is stored, the drill
// scopes to it, and clearing the record is offered where the drill is running.
function checkMissesUI(file) {
  console.log(`\nWeak-spot drill (${file})`);
  const { api, el } = loadPage(file);

  api.updateMissesUI();
  check('with nothing missed the entry point is disabled',
    el('missesBtn').disabled === true);
  check('the disabled entry point still names itself',
    el('missesBtn').textContent === api.T.misses_empty);

  const picks = api.QUESTIONS.slice(0, 3);
  const misses = {};
  picks.forEach((q, i) => { misses[q.id] = { n: 3 - i, t: i }; });
  api.saveMisses(misses);
  api.updateMissesUI();
  check('the entry point counts the stored misses',
    el('missesBtn').textContent === api.T.misses_btn.replace('{n}', 3));
  check('the entry point is enabled once something has been missed',
    el('missesBtn').disabled === false);

  api.toggleMisses();
  check('the drill scopes the attempt to the missed items',
    api.state.focus === 'misses' && api.orderedQuestions().length === 3);
  check('the drill runs most-missed first',
    api.orderedQuestions()[0].id === picks[0].id, api.orderedQuestions()[0].id);
  check('the drill draws only missed items',
    api.orderedQuestions().every(q => misses[q.id] !== undefined));
  check('the question screen names the weak-spot drill',
    el('drawNote').innerHTML.includes(api.T.misses_note.replace('{n}', 3)));
  check('the drill offers a way to clear the record',
    el('drawNote').innerHTML.includes(api.T.misses_clear));
  check('the length toggle is disabled inside the weak-spot drill',
    el('lengthFull').disabled === true);
  check('the domain select goes inert inside the weak-spot drill',
    el('focusSelect').disabled === true);

  // Miss one of them again, leave the rest blank, and score the attempt.
  api.state.mode = 'exam';
  const again = api.orderedQuestions()[0];
  const wrong = Array.isArray(again.correct)
    ? again.options.filter(o => again.correct.indexOf(o.letter) < 0)
        .slice(0, again.correct.length).map(o => o.letter)
    : again.options.find(o => o.letter !== again.correct).letter;
  api.state.answers[again.id] = wrong;
  api.showSummary();
  const out = el('summaryContent').innerHTML;
  check('a weak-spot summary reports a raw score', out.includes(api.T.misses_score));
  check('a weak-spot summary shows no scaled score', !out.includes('/1000'));
  check('a weak-spot summary still lists the review pane', out.includes(api.T.review_wrong));

  // Scoring is a grading moment: the item missed again climbs the ranking,
  // and the two left blank are skipped rather than recorded.
  api.updateMissesUI();
  check('finishing an attempt records the miss it just scored',
    api.missedIds()[0] === again.id, api.missedIds()[0]);
  check('finishing does not record the questions left blank',
    el('missesBtn').textContent === api.T.misses_btn.replace('{n}', 3));

  api.toggleMisses();
  check('leaving the weak-spot drill restores the full draw',
    api.state.focus === 'all' &&
    api.orderedQuestions().length === api.examSize('full', 'all'));
}

// The header is rendered by the Python builder, not by the engine. A missing
// f-prefix there shipped `{length_full_label}` as the button's literal text,
// which the engine then hid by overwriting it on boot.
function checkShell(file) {
  console.log(`\nServer-rendered header (${file})`);
  const { api } = loadPage(file);
  const rawHtml = fs.readFileSync(path.join(ROOT, file), 'utf8');
  check('no unfilled template placeholder ships in the page',
    !/\{length_(full|quick)_label\}|\{ui\[/.test(rawHtml),
    (rawHtml.match(/\{length_(full|quick)_label\}|\{ui\[[^}]*\}/) || [''])[0]);
  const shipped = id => (rawHtml.match(new RegExp(`id="${id}"[^>]*>([^<]*)<`)) || [])[1];
  for (const [id, len, label] of [['lengthFull', 'full', api.T.length_full],
                                  ['lengthQuick', 'quick', api.T.length_quick]]) {
    const want = label.replace('{n}', api.examSize(len, 'all'));
    check(`the ${len}-length button ships the label boot would write ("${want}")`,
      shipped(id) === want, `shipped "${shipped(id)}"`);
  }
  check('the mode hint ships the study-mode text',
    shipped('modeHint') === api.T.mode_hint_study, `shipped "${shipped('modeHint')}"`);
}

// The summary stops the exam clock. Both ways off the summary screen used to
// leave it stopped, so the next attempt ran untimed.
function checkTimer(file) {
  console.log(`\nExam timer (${file})`);
  const live = new Set();
  let next = 0;
  const globals = {
    setInterval: () => { live.add(++next); return next; },
    clearInterval: h => { live.delete(h); },
  };
  const { api, el } = loadPage(file, { globals });
  api.setMode('exam');
  check('a full-length exam attempt runs the clock', live.size === 1 && el('examTimer').textContent.includes('/ 120:00'));
  api.setFocus('1');
  check('a domain drill has no exam clock', live.size === 0 && el('examTimer').hidden);
  api.setFocus('all');
  api.setLength('quick');
  check('a quick drill has no exam clock', live.size === 0 && el('examTimer').hidden);
  api.setLength('full');
  api.showSummary();
  check('the summary stops the clock', live.size === 0, `${live.size} running`);
  api.backToAnswers();
  check('going back to the answers restarts the clock', live.size === 1, `${live.size} running`);
  api.showSummary();
  api.restart();
  check('a new attempt from the summary restarts the clock', live.size === 1,
    `${live.size} running`);
  check('the next attempt can be finished from both navigation layouts',
    !el('finishBtn').hidden && !el('finishBtnSheet').hidden);
}

// The header controls are clickable before the bank arrives. setMode() saved
// an empty order over the stored attempt, and every control then threw.
function checkPreBoot(file) {
  console.log(`\nControls before the bank loads (${file})`);
  const { store } = loadPage(file);   // a booted page saves a real attempt
  const saved = new Map(store);
  check('a booted page leaves a saved attempt to protect', saved.size > 0);
  const { api } = loadPage(file, { boot: false, store });
  let threw = null;
  try {
    api.setMode('exam');
    api.newDraw();
    api.setLength('quick');
  } catch (err) { threw = err; }
  check('the header controls do nothing before boot', threw === null, String(threw));
  check('the saved attempt survives clicks before boot',
    [...saved].every(([k, v]) => store.get(k) === v) && store.size === saved.size);
}

// Only a failed download is a load failure. An exception inside init() was
// caught by the same handler and shown as "failed to load", hiding the bug.
async function checkBootChain(file) {
  console.log(`\nBoot chain (${file})`);
  const bankText = JSON.stringify(bankFor(file));
  const settle = async () => { for (let i = 0; i < 10; i++) await new Promise(r => setImmediate(r)); };
  const failedShown = el => el('qCard').innerHTML.includes('bank-error');

  // The bank arrives, then init() throws: the mode toggle is the first header
  // node it touches. The fetch has fired by the time loadPage returns but has
  // not resolved, so breaking the node here is still ahead of init().
  const rejections = [];
  const onRejection = err => { rejections.push(err); };
  process.on('unhandledRejection', onRejection);
  const ok = { ok: true, status: 200, text: () => Promise.resolve(bankText) };
  const broken = loadPage(file, { boot: false, globals: { fetch: () => Promise.resolve(ok) } });
  const getById = broken.ctx.document.getElementById;
  broken.ctx.document.getElementById = id => {
    if (id === 'modeStudy') throw new Error('stub: init failed');
    return getById(id);
  };
  await settle();
  process.off('unhandledRejection', onRejection);
  check('an error inside init() is not reported as a failed download',
    !failedShown(broken.el));
  check('an error inside init() surfaces as an uncaught error',
    rejections.some(e => String(e && e.message).includes('stub: init failed')),
    `${rejections.length} rejection(s)`);

  // The counterpart: a real download failure still says so.
  const bad = { ok: false, status: 404, text: () => Promise.resolve('') };
  const quiet = console.error;
  console.error = () => {};
  const failed = loadPage(file, { boot: false, globals: { fetch: () => Promise.resolve(bad) } });
  await settle();
  console.error = quiet;
  check('a failed download still shows the load-failed message', failedShown(failed.el));
}

function checkUnscored(file) {
  console.log(`\nHidden practice items (${file})`);
  const first = loadPage(file);
  first.api.setMode('exam');
  const { api, el } = loadPage(file, { store: first.store });
  const { order, unscored } = api.state;
  check('reload keeps the exact positions and scoring selection',
    order.length === 70 && unscored.length === 10 &&
    JSON.stringify(order) === JSON.stringify(first.api.state.order) &&
    JSON.stringify(unscored) === JSON.stringify(first.api.state.unscored));
  const extra = api.qById(unscored[0]);
  api.renderQuestion(order.indexOf(extra.id));
  check('the question card does not identify a hidden item',
    !el('qCard').innerHTML.includes(api.T.unscored));
  for (const q of api.orderedQuestions()) {
    if (!unscored.includes(q.id)) api.state.answers[q.id] = q.correct;
  }
  const wrong = extra.options.find(o => !o.correct).letter;
  api.state.answers[extra.id] = api.isMulti(extra)
    ? [wrong, ...extra.correct.slice(1)] : wrong;
  api.showSummary();
  const out = el('summaryContent').innerHTML;
  check('completion covers all 70 items', out.includes('You answered 61 of 70 questions.'));
  check('missing every unscored item still earns full credit',
    out.includes("class='big'>1000<") && out.includes("class='score-card correct-c'><div class='big'>60<") &&
    out.includes("class='score-card wrong-c'><div class='big'>0<"));
  const domainTotals = [...out.matchAll(/class='ds-pct'>(\d+)\/(\d+) · (\d+)%/g)];
  check('domain scores include only the 60 scored questions',
    domainTotals.every(m => m[3] === '100') &&
    domainTotals.reduce((sum, m) => sum + Number(m[2]), 0) === 60);
  check('all ten unscored misses are reviewable and labelled',
    unscored.every(id => out.includes(id.toUpperCase() + '<br>' + api.T.unscored)));
  check('weak spots keep a wrong unscored response and skip blanks',
    api.missedIds().length === 1 && api.missedIds()[0] === extra.id);
  api.state.answers = {};
  for (const id of unscored) api.state.answers[id] = api.qById(id).correct;
  api.showSummary();
  check('answering only the unscored items earns no credit',
    el('summaryContent').innerHTML.includes("class='score-card total'><div class='big'>0<"));
}

function checkReport(file) {
  const { api } = loadPage(file);
  const code = api.OWN_EXAM_CODE;
  const id = Object.keys(api.REPORT_SUBDOMAINS)[0];
  const payload = { v: 3, examIdentity: { code }, scores: { [id]: 40 } };
  const record = api.parseReportRecord(JSON.stringify(payload));
  check('a new report round-trips using current IDs',
    record?.scores[id] === 40 && JSON.parse(api.serializeReportRecord(record)).v === 3);
  const v1 = api.parseReportRecord(JSON.stringify({ v: 1, scores: payload.scores }));
  check('only Architect Foundations accepts a report without an exam code', !!v1 === (code === 'CCAR-F'));
  const storage = new Map();
  const localStorage = {
    getItem: key => storage.get(key) ?? null,
    setItem: (key, value) => storage.set(key, value),
    removeItem: key => storage.delete(key),
  };
  const targeted = data => loadPage(file, { globals: {
    URLSearchParams, atob,
    window: { localStorage, location: {
      search: '?targeted=1', hash: '#r=' + Buffer.from(JSON.stringify(data)).toString('base64url'),
    } },
  } });
  const partial = targeted(payload).api;
  const drill = partial.state;
  check('a shared score report opens 60 targeted questions without unscored extras',
    drill.focus === 'report' && drill.order.length === 60 && drill.unscored.length === 0);
  const task = api.REPORT_SUBDOMAINS[id];
  check('a partial score boosts its task without boosting unrelated tasks',
    partial.reportWeight({ task_id: task }) > 1 && partial.reportWeight({ task_id: 'unrelated' }) === 1);
  const base = api.PER_DOMAIN;
  const scores = Object.fromEntries(Object.entries(api.REPORT_SUBDOMAINS)
    .map(([key, task]) => [key, task.startsWith('1.') ? 0 : 100]));
  const section = { ...payload, scores };
  const practice = targeted(section).api;
  const counts = {};
  for (const q of practice.orderedQuestions()) counts[q.domain] = (counts[q.domain] || 0) + 1;
  check('a weak section gets extra questions while preserving all domains and 60 distinct items',
    counts[1] > base[1] && Object.keys(base).every(d => counts[d] > 0) &&
    new Set(practice.state.order).size === 60, JSON.stringify(counts));
  const capped = practice.reportQuotas(base, { ...base, 1: base[1] + 1 });
  check('a small section bank redistributes seats instead of shortening the drill',
    capped[1] === base[1] + 1 && Object.values(capped).reduce((a, b) => a + b, 0) === 60);
  check('a section-weighted drill resumes in the same order',
    JSON.stringify(targeted(section).api.state.order) === JSON.stringify(practice.state.order));
  const key = 'ccaf-score-report-target';
  const replacement = api.serializeReportRecord(record);
  storage.set(key, replacement);
  practice.onReportStorageChange({ key });
  check('another tab can replace the shared report without the old link overwriting it',
    practice.state.reportSignature === drill.reportSignature && storage.get(key) === replacement);
  storage.delete(key);
  storage.set(key + ':cleared', '1');
  practice.onReportStorageChange({ key });
  check('a shared exam cannot resurrect deleted report data',
    !storage.has(key) && storage.has(key + ':cleared') && practice.state.reportSignature === null);
  const invalid = targeted({ ...payload, scores: { obsolete: 10 } });
  check('an obsolete shared link offers re-upload instead of using a different saved report',
    invalid.el('qCard').innerHTML.includes(api.T.report_upload) && invalid.api.state.order.length === 0);
  if (code === 'CCAO-F') {
    const old = scores => api.parseReportRecord(JSON.stringify({ ...payload, v: 2, scores }));
    check('legacy Associate objectives are remapped before targeting', old({ '7.1': 32 })?.scores['1.3'] === 32);
    check('conflicting legacy scores are not merged silently', old({ '7.1': 32, '7.2': 85 }) === null);
  }
}

// Every shipped page, so a UI string missing from one language cannot pass.
for (const track of ['ccaf', 'ccap', 'ccdf', 'ccaof', 'ccdp']) {
  for (const lang of track === 'ccaf' ? ['en', 'es', 'pt'] : ['en']) {
    const file = `${track}/dist/exam_${lang}.html`;
    checkPage(file);
    checkDrill(file);
    checkBrowse(file.replace('exam_', 'bank_'));
    checkMissesUI(file);
    checkReport(file);
    checkTimer(file);
    checkPreBoot(file);
    checkShell(file);
    if (track !== 'ccaf') {
      checkUnscored(file);
      checkWideItems(file);
    }
  }
}
await checkBootChain('ccaf/dist/exam_en.html');

console.log(failures === 0 ? '\nAll render checks passed.' : `\n${failures} check(s) FAILED.`);
process.exit(failures === 0 ? 0 : 1);
