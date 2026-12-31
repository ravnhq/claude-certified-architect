#!/usr/bin/env node
import { createHash } from 'node:crypto';
import fs from 'node:fs/promises';
import path from 'node:path';
import { fileURLToPath } from 'node:url';
import { marked } from 'marked';
import MiniSearch from 'minisearch';

const ROOT = path.resolve(path.dirname(new URL(import.meta.url).pathname), '..');
const DOCS = path.join(ROOT, 'docs');

// Keep deployed routes stable. All numerical facts and domain labels come
// from the same blueprints that drive the practice exams.
const TRACKS = [
  {
    dir: 'ccaf', slug: 'architect-foundations', output: 'en', name: 'Architect — Foundations',
    summary: 'For practitioners building with Claude Code, the Agent SDK, the Claude API, and MCP.',
    exercise: 'Walk through a support request. Decide when the agent should call a tool, pause for approval or hand off to a person.',
  },
  {
    dir: 'ccap', slug: 'architect-professional', output: 'professional-en', name: 'Architect — Professional',
    summary: 'For architects responsible for production architecture, evaluation, governance, and rollout.',
    exercise: 'Defend an end-to-end design. Explain why you chose the integration, how you would evaluate it and when you would stop the rollout.',
  },
  {
    dir: 'ccdf', slug: 'developer-foundations', output: 'developer-en', name: 'Developer — Foundations',
    summary: 'For engineers building and shipping applications, agents, and workflows with Claude.',
    exercise: 'Build a small agent, consume a streamed response and trace a failed tool call. Explain how batching and caching would affect cost.',
  },
  {
    dir: 'ccdp', slug: 'developer-professional', output: 'developer-professional-en', name: 'Developer — Professional',
    summary: 'For engineers running Claude systems at scale and managing reliability, quality, latency, cost, and safety.',
    exercise: 'Trace a production latency spike across model, retrieval and tool calls. Decide which change to roll back and which metrics would confirm recovery.',
  },
  {
    dir: 'ccaof', slug: 'associate-foundations', output: 'associate-en', name: 'Associate — Foundations',
    summary: 'For professionals using Claude for research, analysis, drafting, planning, and workflow improvement.',
    exercise: 'Choose a Claude workflow for a customer brief. Identify what data you may use, how to verify each claim and who should approve the result.',
    registerNote: 'Does not count towards Claude Partner Network tier eligibility.',
  },
];

const LANGS = [
  { code: 'en', label: 'English' },
  { code: 'es', label: 'Español' },
  { code: 'pt', label: 'Português' },
];
const GUIDES = [];
for (const track of TRACKS) {
  const { dir, output, slug, name } = track;
  const foundation = dir === 'ccaf';
  const file = foundation ? 'blueprint.json' : 'objectives.json';
  track.blueprint = JSON.parse(await fs.readFile(path.join(ROOT, dir, 'data', file), 'utf8'));
  const { _exam: exam, _source_url: source } = track.blueprint;
  if (!source || exam.scored_items + exam.unscored_items !== exam.items) {
    throw new Error(`${dir}: incomplete exam metadata`);
  }
  track.code = exam.code;
  track.register = `https://anthropic-partners.skilljar.com/claude-certified-${slug}-certification`;
  track.guides = (foundation ? LANGS : LANGS.slice(0, 1)).map(({ code, label }) => ({
    code, label, dir, examCode: exam.code, title: `${name} · ${label}`,
    output: foundation ? code : output,
    guide: `${dir}/guide_${code}.md`,
    test: `${dir}/dist/exam_${code}.html`,
    bank: `${dir}/dist/bank_${code}.html`,
  }));
  GUIDES.push(...track.guides);
}

// Published exam page -> the bank JSON it fetches. Every page shell carries it,
// so a link into an exam can warm that fetch before the click (app.js).
let bankHrefs = {};

const RAVN_BASE_HREF = '/claude-certified-architect/';
const MINISEARCH_BROWSER = path.resolve(
  path.dirname(fileURLToPath(import.meta.resolve('minisearch'))),
  '../umd/index.js',
);
const PDFJS_VERSION = '4.10.38';
const PDFJS_BUILD = path.join(ROOT, 'node_modules', 'pdfjs-dist', 'build');

// Official RAVN wordmark — inlined so `fill: currentColor` follows the theme
// (white on the dark canvas, near-black on the light variant).
const RAVN_LOGO = '<svg viewBox="0 0 148 33" role="img" aria-label="Ravn"><path d="M147.001 0.000976562H139.097V21.1196L120.763 0.00198534H112.859V32.9979H120.763V11.8853L139.095 33.001L139.098 32.9979H147.001V0.000976562Z"/><path d="M94.3156 33H85.8811L73.0273 0H81.4608L90.0978 22.1056L98.7348 0H107.169L94.3156 33Z"/><path d="M64.4406 0H56.0061L43.1523 33H51.5868L60.2238 10.8934L68.8598 33H77.2943L64.4406 0Z"/><path d="M28.8517 22.5101C33.8779 21.1825 37.5735 16.7376 37.5735 11.4583C37.5735 5.23989 32.4481 0.178564 26.0589 0.00605301V0H7.64995H0L6.34956 7.63688H7.64995V7.6389H25.7781C27.9333 7.66916 29.671 9.36703 29.671 11.4573C29.671 13.5668 27.902 15.2768 25.7197 15.2768H22.8382H12.7002L27.4355 33H37.5724L28.8517 22.5101Z"/><path d="M8.53644 32.9974C11.4172 32.9974 13.7526 30.7402 13.7526 27.9557C13.7526 25.1713 11.4172 22.9141 8.53644 22.9141C5.65565 22.9141 3.32031 25.1713 3.32031 27.9557C3.32031 30.7402 5.65565 32.9974 8.53644 32.9974Z"/></svg>';

// Localized labels for the per-guide navigation chrome (TOC + heading anchors).
const GUIDE_UI = {
  en: { contents: 'Contents', anchor: 'Copy link to this section' },
  es: { contents: 'Contenido', anchor: 'Copiar el enlace a esta sección' },
  pt: { contents: 'Conteúdo', anchor: 'Copiar o link para esta seção' },
};

let headingSlug = createSlugger();
let anchorLabel = GUIDE_UI.en.anchor;
let appHref = 'app.js';
// The pages carry a <base href>, so a bare "#id" would resolve against the
// site root (the home page). Fragment links must be page-qualified.
let pageHref = '';

marked.use({
  useNewRenderer: true,
  renderer: {
    heading({ tokens, depth }) {
      const raw = tokens.map(t => t.raw ?? t.text ?? '').join('');
      const id = headingSlug(raw);
      const inner = this.parser.parseInline(tokens);
      // aria-hidden + tabindex="-1": the glyph only appears on hover, so it was
      // never a keyboard affordance, but its text was landing inside every
      // heading's accessible name ("Introduction #") on ~294 headings per page.
      const anchor = `<a class="heading-anchor" href="${pageHref}#${id}" aria-hidden="true" tabindex="-1" title="${anchorLabel}">#</a>`;
      return `<h${depth} id="${id}">${inner} ${anchor}</h${depth}>\n`;
    },
  },
});

async function exists(p) {
  try { await fs.access(p); return true; } catch { return false; }
}

async function ensureDir(p) { await fs.mkdir(p, { recursive: true }); }

// The exam pages fetch their question bank from a sibling JSON file instead of
// inlining it; <track>/dist/banks.json records which file each page uses.
async function bankManifest(track) {
  const file = path.join(ROOT, track, 'dist', 'banks.json');
  if (!(await exists(file))) throw new Error(`${track}: exam data was not generated before the site build`);
  return JSON.parse(await fs.readFile(file, 'utf8'));
}

async function readExamBank(track, page) {
  const manifest = await bankManifest(track);
  const rel = manifest[page];
  if (!rel) throw new Error(`${track}: ${page} is missing from banks.json`);
  return JSON.parse(await fs.readFile(path.join(ROOT, track, 'dist', rel), 'utf8'));
}

function pageShell({ title, lang, body, baseHref, extraScripts = '', extraHead = '' }) {
  return `<!doctype html>
<html lang="${lang}" data-theme="dark">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width,initial-scale=1">
<title>${title}</title>
<base href="${baseHref}">
<link rel="preload" as="font" type="font/woff2" crossorigin href="assets/Inter-variable.woff2">
<link rel="preload" as="font" type="font/woff2" crossorigin href="assets/JetBrainsMono-variable.woff2">
<link rel="stylesheet" href="assets/fonts.css">
<link rel="stylesheet" href="styles.css">
<link rel="icon" type="image/png" href="assets/favicon.png">
${extraHead}<script type="application/json" id="bank-map">${JSON.stringify(bankHrefs)}</script>
<script>
  // theme bootstrap (no FOUC) — defaults to dark, matches Ravn's identity
  (() => {
    const t = localStorage.getItem('theme');
    document.documentElement.dataset.theme = t || 'dark';
  })();
</script>
</head>
<body>
${body}
${siteFooter()}
<script src="vendor/minisearch.js" defer></script>
<script src="${appHref}" defer></script>
${extraScripts}
</body>
</html>`;
}

function siteFooter() {
  return `<footer class="site-footer">
  <p>© Ravn</p>
  <p><a href="THIRD_PARTY_NOTICES.txt">Third-party notices</a></p>
  <p><a href="https://ravn.com/">ravn.com</a></p>
</footer>`;
}

function header(_currentLang) {
  return `<header class="topbar">
  <a class="brand" href="index.html" aria-label="Ravn — Claude certifications">
    ${RAVN_LOGO}
    <span>Claude certifications</span>
  </a>
  <nav class="topbar-actions" aria-label="Page controls">
    <button type="button" id="search-toggle" class="icon-btn" aria-label="Search">⌕</button>
    <button type="button" id="theme-toggle" class="icon-btn" aria-label="Toggle theme">◐</button>
  </nav>
</header>
<dialog id="search-dialog" aria-labelledby="search-title">
  <h2 id="search-title" class="visually-hidden">Search the study guides</h2>
  <div class="search-filter" role="group" aria-label="Filter by language">
    <button type="button" class="search-lang active" data-lang="all" aria-pressed="true">All</button>
    <button type="button" class="search-lang" data-lang="en" aria-pressed="false">EN</button>
    <button type="button" class="search-lang" data-lang="es" aria-pressed="false">ES</button>
    <button type="button" class="search-lang" data-lang="pt" aria-pressed="false">PT</button>
  </div>
  <label class="visually-hidden" for="search-input">Search terms</label>
  <input id="search-input" type="search" placeholder="Search the guide…" autocomplete="off">
  <p id="search-status" class="search-status" role="status" aria-live="polite"></p>
  <ul id="search-results" aria-label="Search results"></ul>
</dialog>`;
}

function landing() {
  function resources(track) {
    const row = (label, prefix) => ({
      label,
      langs: track.guides.map(g => [g.code.toUpperCase(), `${prefix}${g.output}.html`]),
    });
    return [
      row('Study guide', 'guides/'),
      row('Practice exam', 'practical/'),
      row('Question bank', 'practical/bank-'),
      ...(track.dir === 'ccaf' ? [
        row('Cheatsheet', 'cheatsheet/'),
        { label: 'PDF', langs: LANGS.map(l => [l.code.toUpperCase(), `pdf/guide_${l.code}.pdf`]) },
      ] : []),
      { label: 'Preflight checklist', langs: [['EN', `preflight/${track.slug}.html`]] },
    ];
  }

  const CORE_RESOURCES = ['Study guide', 'Practice exam', 'Question bank'];

  // A row with one language has one destination, so the whole row is the link
  // rather than a chip-sized target beside inert text. Multi-language rows keep
  // a chip per language, because each one goes somewhere different.
  const resourceRows = rs => rs.map(r => r.langs.length === 1 ? `
        <li><a class="cr-row" href="${r.langs[0][1]}"><span class="cr-label">${r.label}</span><span class="cr-langs"><span class="cr-chip">${r.langs[0][0]}</span></span></a></li>` : `
        <li><span class="cr-label">${r.label}</span><span class="cr-langs">${
          r.langs.map(([code, href]) => `<a href="${href}">${code}</a>`).join('')
        }</span></li>`).join('');

  // The card answers "which track am I?" above the fold, shows the three core
  // materials, and keeps the rest one disclosure away, so a track with six
  // materials and a track with four stay the same height in the grid.
  const trackCard = tr => {
    const materials = resources(tr);
    const core = CORE_RESOURCES
      .map(label => materials.find(r => r.label === label))
      .filter(Boolean);
    const rest = materials.filter(r => !CORE_RESOURCES.includes(r.label));
    return `
    <article class="card chooser-card">
      <h2 class="chooser-name"><a class="chooser-primary" href="${materials[0].langs[0][1]}">${tr.name}</a></h2>
      <p class="card-summary">${tr.summary}</p>
      <dl class="chooser-facts">
        <div class="chooser-fact"><dt class="chooser-fact-k">Exam</dt><dd class="chooser-fact-v">${tr.code}</dd></div>
        <div class="chooser-fact"><dt class="chooser-fact-k">Items</dt><dd class="chooser-fact-v">${tr.blueprint._exam.items}</dd></div>
        <div class="chooser-fact"><dt class="chooser-fact-k">Study languages</dt><dd class="chooser-fact-v">${tr.guides.map(g => g.code.toUpperCase()).join(' · ')}</dd></div>
      </dl>
      <ul class="chooser-res chooser-res-core">${resourceRows(core)}
      </ul>${rest.length ? `
      <details class="chooser-more">
        <summary class="chooser-more-summary">${rest.length} more</summary>
        <ul class="chooser-res">${resourceRows(rest)}
        </ul>
      </details>` : ''}${tr.registerNote ? `
      <p class="chooser-reg-note">${tr.registerNote}</p>` : ''}
      <a class="chooser-reg" href="${tr.register}">Register with Anthropic</a>
    </article>`;
  };

  return `<main class="landing">
  <section class="hero">
    <p class="eyebrow">Ravn study materials</p>
    <h1>Claude certifications <span class="accent">— choose your track.</span></h1>
    <p class="lede">Free, open study material for the Anthropic Partner Network certifications — guides, practice exams, and cheatsheets, in English, Spanish, and Portuguese for Architect Foundations.</p>
  </section>
  <section class="track-chooser" aria-labelledby="chooser-title">
    <div class="track-heading">
      <p class="track-label">Choose your track</p>
      <h2 id="chooser-title">Five exams, three roles</h2>
      <p>Choose Architect for solution design, Developer for building and operating systems, or Associate for everyday work with Claude. Both Professional exams are open without a Foundations credential.</p>
    </div>
    <div class="cards chooser-cards">${TRACKS.map(trackCard).join('')}</div>
  </section>
  <section class="report-entry" aria-labelledby="report-entry-title">
    <div>
      <p class="track-label">After the exam</p>
      <h2 id="report-entry-title">Turn your score report into a study plan.</h2>
      <p>Upload your Pearson VUE score report PDF and get the readings and practice questions that target your weakest objectives — the report never leaves your device.</p>
    </div>
    <a class="chooser-link" href="score-report.html">Upload a score report</a>
  </section>
</main>`;
}

const REPORT_THEME_READINGS = {
  A: [
    { label: 'Chapter 3 · Agentic systems', href: 'guides/en.html#chapter-3-claude-agent-sdk-building-agentic-systems' },
    { label: 'Chapter 8 · Task decomposition', href: 'guides/en.html#chapter-8-task-decomposition-strategies' },
  ],
  B: [{ label: 'Chapter 3 · Agentic systems', href: 'guides/en.html#chapter-3-claude-agent-sdk-building-agentic-systems' }],
  C: [{ label: 'Chapter 9 · Human oversight', href: 'guides/en.html#chapter-9-escalation-and-human-in-the-loop' }],
  D: [{ label: 'Chapter 5 · Claude Code', href: 'guides/en.html#chapter-5-claude-code-configuration-and-workflows' }],
  E: [{ label: 'Chapter 3 · Agentic systems', href: 'guides/en.html#chapter-3-claude-agent-sdk-building-agentic-systems' }],
  F: [{ label: 'Chapter 13 · Built-in tools', href: 'guides/en.html#chapter-13-claude-code-built-in-tools' }],
  G: [{ label: 'Chapter 11 · Context management', href: 'guides/en.html#chapter-11-context-management-in-production-systems' }],
  H: [
    { label: 'Chapter 2 · Tools and structured output', href: 'guides/en.html#chapter-2-tools-and-tool-use' },
    { label: 'Chapter 7 · Message Batches API', href: 'guides/en.html#chapter-7-message-batches-api' },
  ],
  I: [{ label: 'Chapter 6 · Prompt engineering', href: 'guides/en.html#chapter-6-prompt-engineering-advanced-techniques' }],
  J: [{ label: 'Chapter 4 · MCP', href: 'guides/en.html#chapter-4-model-context-protocol-mcp' }],
};

const REPORT_ALIASES = {
  C3: [
    'Select the appropriate agentic review architecture—plan mode, direct execution, or multi-phase workflow—based on task scope, risk level, and human approval requirements.',
    'Determine when to use plan mode versus direct execution based on task scope, reversibility, stakeholder uncertainty, and the need for stakeholder review before implementation.',
  ],
  J4: [
    "Write MCP tool descriptions that clearly distinguish each tool's purpose, input formats, use-case boundaries, and relationships to semantically similar tools, reducing misrouting and incorrect tool selection.",
    'Improve tool selection reliability by expanding tool descriptions with use-case examples, input format specifications, and explicit disambiguation guidance for semantically similar tools.',
  ],
};

function guideHeadingSlug(value) {
  return slug(String(value).replace(/`/g, ''));
}

// The report reader serves every exam. Foundations keeps its own shape
// (report objectives keyed A1–J5 mapped to official subdomains); the other
// blueprint exams share buildBlueprintExamData below, where the report
// objective ids are the blueprint task ids themselves.
async function buildFoundationsReportData({ blueprint, questions }) {
  const meta = JSON.parse(await fs.readFile(path.join(ROOT, 'ccaf', 'data', 'objectives.json'), 'utf8'));
  // Domain weights decide how much of the exam a weak objective actually costs,
  // which is what orders the study plan. Foundations keeps them in its blueprint;
  // utils/exam_data.py carries the same numbers for the exam generators.
  const guidance = JSON.parse(await fs.readFile(path.join(ROOT, 'ccaf', 'data', 'objective_guidance.json'), 'utf8'));
  for (const id of Object.keys(meta.objectives)) {
    if (!['explanation', 'example', 'guidance'].every(field => typeof guidance[id]?.[field] === 'string' && guidance[id][field].trim())) {
      throw new Error(`Missing study guidance for ${id}`);
    }
  }
  const guide = await fs.readFile(path.join(ROOT, 'ccaf', 'guide_en.md'), 'utf8');
  // Theory chapters reuse the same numbers as the task statements. Never
  // link a report to a theory heading that happens to share its number.
  const headings = new Map();
  let domain;
  guide.split(/\r?\n/).forEach(line => {
    if (line.startsWith('# ')) domain = line.match(/^# Domain (\d+)\b/)?.[1];
    if (!domain) return;
    const match = line.match(/^## (\d+\.\d+) (.+)$/);
    if (match?.[1].startsWith(domain + '.')) headings.set(match[1], { title: match[2], href: `guides/en.html#${guideHeadingSlug(`${match[1]} ${match[2]}`)}` });
  });

  const questionCounts = {};
  Object.entries(meta.objective_subdomains).forEach(([id, subdomain]) => {
    questionCounts[id] = questions.filter(question => String(question.task_id || '') === String(subdomain)).length;
  });

  const readings = {};
  Object.entries(meta.objective_subdomains).forEach(([id, subdomain]) => {
    const heading = headings.get(subdomain);
    if (!heading) throw new Error(`CCAR-F: missing domain notes for ${subdomain}`);
    readings[id] = { label: `${subdomain} · ${heading.title.replace(/`/g, '')}`, href: heading.href };
  });

  // A report objective sits under the official task statement it was folded
  // into ("1.4"), so its domain is that id's first segment.
  const domains = Object.fromEntries(Object.entries(blueprint.domains)
    .map(([key, value]) => [key, { name: value.name, weight: value.weight }]));
  const objectiveDomains = {};
  Object.entries(meta.objective_subdomains).forEach(([id, subdomain]) => {
    const domain = String(subdomain).split('.')[0];
    if (domains[domain]) objectiveDomains[id] = domain;
  });

  return {
    code: 'CCAR-F',
    name: 'Claude Certified Architect Foundations',
    practice: { href: 'practical/en.html', questions: blueprint._exam.scored_items, bank: { href: 'practical/bank-en.html' } },
    themes: meta.themes,
    domains,
    sections: Object.fromEntries(Object.entries(domains).map(([id, d]) => [id, [d.name]])),
    objectiveDomains,
    objectives: meta.objectives,
    objectiveThemes: Object.fromEntries(Object.keys(meta.objectives).map(id => [id, id.slice(0, 1)])),
    objectiveSubdomains: meta.objective_subdomains,
    aliases: REPORT_ALIASES,
    readings,
    themeReadings: REPORT_THEME_READINGS,
    guidance,
    questionCounts,
  };
}

// Domain-guidance headings carry the weight ("### 3. Integration - 19%"),
// which separates them from every other numbered heading in the guide.
function guideDomainHeadings(markdown) {
  const headings = new Map();
  markdown.split(/\r?\n/).forEach(line => {
    const match = line.match(/^### (\d+)\. (.+ [—–-] \d+(?:\.\d+)?%)$/);
    if (match && !headings.has(match[1])) headings.set(match[1], `${match[1]}. ${match[2]}`);
    const named = line.match(/^# Domain (\d+) [—–-] .+ \(\d+(?:\.\d+)?%\)$/);
    if (named && !headings.has(named[1])) headings.set(named[1], line.replace(/^# /, ''));
  });
  return headings;
}

async function buildBlueprintExamData({ dir, output, code, name, blueprint: meta, questions: bank }) {
  const guideHref = `guides/${output}.html`;
  const [guidanceRaw, guide] = await Promise.all([
    fs.readFile(path.join(ROOT, dir, 'data', 'objective_guidance.json'), 'utf8'),
    fs.readFile(path.join(ROOT, dir, 'guide_en.md'), 'utf8'),
  ]);
  const guidance = JSON.parse(guidanceRaw);

  const themes = {};
  const domains = {};
  const objectives = {};
  const objectiveThemes = {};
  const objectiveDomains = {};
  Object.keys(meta.domains).sort((a, b) => Number(a) - Number(b)).forEach(d => {
    themes[d] = meta.domains[d].name;
    domains[d] = { name: meta.domains[d].name, weight: meta.domains[d].weight };
    meta.domains[d].objectives.forEach((text, i) => {
      objectives[`${d}.${i + 1}`] = text;
      objectiveThemes[`${d}.${i + 1}`] = d;
      objectiveDomains[`${d}.${i + 1}`] = d;
    });
  });

  // The report matcher needs consistent objective wording, and the bank
  // deep links need every objective to carry questions — enforce both here.
  const bankObjective = new Map();
  bank.forEach(question => {
    const id = String(question.task_id);
    if (!Object.prototype.hasOwnProperty.call(objectives, id)) throw new Error(`${code}: bank task_id ${id} is not a blueprint objective`);
    if (bankObjective.has(id) && bankObjective.get(id) !== question.objective) throw new Error(`${code}: bank disagrees with itself on ${id}`);
    bankObjective.set(id, question.objective);
  });
  Object.keys(objectives).forEach(id => {
    if (!bankObjective.has(id)) throw new Error(`${code}: objective ${id} has no bank questions`);
    if (bankObjective.get(id) !== objectives[id]) throw new Error(`${code}: bank wording differs from the blueprint for ${id}`);
  });

  const questionCounts = {};
  bank.forEach(question => {
    const id = String(question.task_id);
    questionCounts[id] = (questionCounts[id] || 0) + 1;
  });

  Object.keys(objectives).forEach(id => {
    const entry = guidance[id];
    if (!entry || !['explanation', 'example', 'guidance'].every(field => typeof entry[field] === 'string' && entry[field].trim())) {
      throw new Error(`Missing study guidance for ${code} ${id}`);
    }
  });

  const headings = guideDomainHeadings(guide);
  const themeReadings = {};
  Object.keys(themes).forEach(d => {
    const heading = headings.get(d);
    if (!heading) throw new Error(`${code}: guide has no domain heading for ${d}`);
    if (Number(heading.match(/([\d.]+)%/)[1]) !== domains[d].weight) {
      throw new Error(`${code}: guide weight differs from the blueprint for domain ${d}`);
    }
    themeReadings[d] = [{ label: themes[d], href: `${guideHref}#${slug(heading)}` }];
  });

  const objectiveSubdomains = {};
  Object.keys(objectives).forEach(id => { objectiveSubdomains[id] = id; });

  // Some reports print one percentage per section (domain) instead of one per
  // objective, and title the section differently from the blueprint. Each
  // domain matches by its blueprint name and by the report_section title the
  // report prints, so the reader can spread a section score over the domain.
  const sections = {};
  Object.keys(themes).forEach(d => {
    const report = meta.domains[d].report_section;
    sections[d] = [themes[d], ...(report && report !== themes[d] ? [report] : [])];
  });

  return {
    code,
    name: `Claude Certified ${name.replace(' — ', ' ')}`,
    practice: { href: `practical/${output}.html`, questions: meta._exam.scored_items, bank: { href: `practical/bank-${output}.html` } },
    legacyTasks: meta._legacy_tasks,
    themes,
    objectives,
    objectiveThemes,
    domains,
    objectiveDomains,
    objectiveSubdomains,
    sections,
    aliases: Object.fromEntries(Object.entries(meta._report_skills || {}).map(([id, title]) => [id, [title]])),
    readings: {},
    themeReadings,
    guidance,
    questionCounts,
  };
}

async function buildScoreReportData() {
  const exams = {};
  for (const track of TRACKS) {
    exams[track.code] = track.dir === 'ccaf'
      ? await buildFoundationsReportData(track)
      : await buildBlueprintExamData(track);
  }
  return { version: 3, exams };
}

function scoreReportPage() {
  return `<main class="report-page">
  <div id="report-intro">
    <section class="report-hero">
      <h1>Turn your score report into a study plan.</h1>
      <p class="report-lede">Upload your Pearson VUE score report PDF and get the guide readings and practice questions for your weakest objectives.</p>
    </section>
    <section class="report-upload" aria-label="Upload your report">
      <label class="file-picker" for="report-file"><span>Upload score report</span><input id="report-file" type="file" accept="application/pdf,.pdf"></label>
      <p class="report-file-note">PDF · Your report stays private on this device.</p>
      <p id="report-status" class="report-status" role="status" aria-live="polite"></p>
    </section>
  </div>

  <section id="exam-choice" class="report-panel" aria-labelledby="exam-choice-title" hidden>
    <h2 id="exam-choice-title">Which exam is this report for?</h2>
    <p id="exam-choice-message">Choose the exam shown on your report.</p>
    <label class="report-objective-field" for="exam-select">Exam
      <select id="exam-select">
        <option value="">Choose an exam</option>
        ${TRACKS.map(t => `<option value="${t.code}">${t.name.replace(' — ', ' ')} (${t.code})</option>`).join('\n        ')}
      </select>
    </label>
    <div class="report-actions"><button id="confirm-exam" class="report-primary" type="button" disabled>Continue</button></div>
  </section>

  <section id="plan" class="report-plan" aria-labelledby="plan-title" hidden>
    <div class="report-plan-heading">
      <div><p id="result-exam" class="track-label"></p><h1 id="plan-title">Your personalized study guide.</h1><p id="plan-count" class="plan-count"></p></div>
      <button id="replace-report" class="report-text-button" type="button">Upload another report</button>
    </div>
    <div class="report-result-actions"><a id="practice-link" class="report-primary disabled" href="practical/en.html?targeted=1" aria-disabled="true">Start practice exam</a><span id="practice-note"></span></div>
    <details class="report-share">
      <summary class="report-share-summary">Share or export</summary>
      <div class="report-result-actions report-share-actions">
        <button id="download-guide" class="report-secondary" type="button" disabled>Download study guide (.md)</button>
        <button id="copy-guide-link" class="report-secondary" type="button" disabled>Copy link to study guide</button>
        <button id="copy-exam-link" class="report-secondary" type="button" disabled>Copy link to custom exam</button>
        <button id="save-exam-file" class="report-secondary" type="button" disabled>Save custom exam (.json)</button>
        <label class="report-secondary report-file-label" for="load-exam-file">Load custom exam<input id="load-exam-file" type="file" accept="application/json,.json" hidden></label>
      </div>
    </details>
    <p id="share-status" class="report-status" role="status" aria-live="polite"></p>
    <p id="plan-status" class="report-status" role="status" aria-live="polite"></p>
    <p id="persistence-note" class="report-file-note"></p>
    <div id="plan-list" class="study-list"></div>
  </section>

  <details id="review" class="report-review" hidden>
    <summary id="review-title">Report details</summary>
    <button id="delete-saved-study" class="report-text-button" type="button">Delete saved study data</button>
    <p id="review-summary" class="review-summary"></p>
    <div id="review-list" class="review-list"></div>
    <button id="build-plan" type="button" hidden disabled>Update study guide</button>
  </details>
  <dialog id="objective-picker" aria-labelledby="objective-picker-title">
    <h2 id="objective-picker-title">Choose an objective</h2>
    <input id="objective-picker-search" type="search" placeholder="Search objectives…" autocomplete="off">
    <p id="objective-picker-status" class="search-status" role="status" aria-live="polite"></p>
    <ul id="objective-picker-results" aria-label="Objectives"></ul>
    <div class="report-actions"><button id="objective-picker-close" class="report-secondary" type="button">Close</button></div>
  </dialog>
</main>`;
}

// ---------- preflight checklist ----------

// Preserve the meaning and position of the original saved checklist ticks.
function checklist(track) {
  const { code, dir, output, name, slug, register, exercise, blueprint } = track;
  const { _exam: exam, _source_url: guide, domains } = blueprint;
  const isArchitectFoundations = dir === 'ccaf';
  const format = isArchitectFoundations
    ? 'The real exam presents four of six scenarios with multiple-choice questions. Practice draws by domain and does not reproduce those scenario blocks.'
    : `Follow each item’s instructions on how many responses to select. Only ${exam.scored_items} count toward your score. The ${exam.unscored_items} unscored items are unmarked, so answer every question.`;
  const course = 'https://anthropic-partners.skilljar.com/page/claude-certification-exam-prep-courses';
  const faq = 'https://anthropic-partners.skilljar.com/page/faq-certifications';
  const study = `guides/${output}.html`;
  const practice = `practical/${output}.html`;
  const bank = `practical/bank-${output}.html`;
  const prep = {
    label: 'Reviewed the prep courses',
    detail: `Compare the ${extLink(course, 'Partner Academy courses')} with your weakest domains. The courses are optional.`,
  };
  const read = {
    label: 'Read the exam guide end-to-end',
    detail: `Use the ${extLink(guide, 'official exam guide')} for scope and sample questions. Review the decisions behind each answer in the <a href="${study}">Ravn study guide</a>.`,
  };
  const explain = {
    label: `Can name and explain all ${Object.keys(domains).length} domains`,
    detail: 'Without notes, give an example of a decision in each domain. Check the blueprint above for gaps.',
  };
  const drill = {
    label: 'Drilled the question bank by domain',
    detail: `Filter the <a href="${bank}">question bank</a> by domain. For each missed item, explain which detail rules out your choice. Check disputed answers against Anthropic’s guidance.`,
  };
  const timed = {
    label: 'Sat a full-length attempt under time',
    detail: `Complete ${exam.items} questions in ${exam.minutes} minutes in the <a href="${practice}">practice exam</a>. Review misses by domain. A practice score cannot predict your official scaled result.`,
  };
  const handsOn = { label: 'Worked through a real use case', detail: exercise };
  const eligibility = {
    label: 'Eligibility confirmed',
    detail: `You must be at least 18 and use a recognized Claude Partner Network company email. Check your region and payment eligibility in the ${extLink(faq, 'certification FAQ')}.`,
  };
  const firstSix = isArchitectFoundations
    ? [prep, {
        label: 'Reviewed subagents and MCP',
        detail: `Practice delegating a task and connecting a tool. See ${extLink('https://anthropic-partners.skilljar.com/introduction-to-subagents', 'Introduction to subagents')} and ${extLink('https://anthropic-partners.skilljar.com/model-context-protocol-advanced-topics', 'MCP Advanced Topics')}.`,
      }, read, explain, drill, timed]
    : dir === 'ccap' ? [prep, read, explain, timed, eligibility, handsOn]
      : [prep, read, explain, drill, timed, handsOn];
  const items = [
    ...firstSix,
    {
      label: 'Registered and slot booked',
      detail: `${extLink(register, 'Register in Partner Academy')} and continue to Pearson via single sign-on to choose the language, schedule and pay. Cancel or reschedule at least 48 hours before a test center appointment or one hour before OnVUE. A late change or no-show forfeits the fee.`,
    },
    {
      label: 'Test setup confirmed',
      detail: `For OnVUE, run the ${extLink('https://www.pearsonvue.com/us/en/anthropic/onvue.html', 'Pearson system test')} on your exam machine and network. For a test center, check the address and arrival instructions.`,
    },
    {
      label: 'ID and workspace ready',
      detail: 'Check that your registration name matches your valid government photo ID. For OnVUE, prepare a quiet room with a clear desk and one monitor.',
    },
    {
      label: 'Ready for exam day',
      detail: 'Allow about 135 minutes including check-in, instructions and the survey. The exam is closed book. Browser translation is prohibited.',
    },
  ];
  const numbering = (item, index) => ({ ...item, n: String(index + 1).padStart(2, '0') });
  const otherTracks = TRACKS.filter(t => t !== track)
    .map(t => `<a href="preflight/${t.slug}.html">${t.name}</a>`).join(' · ');
  return {
    files: isArchitectFoundations ? ['architect-foundations.html', 'en.html'] : [`${slug}.html`],
    storageKey: `${isArchitectFoundations ? 'ccaf' : code.replace('-', '').toLowerCase()}-preflight:state`,
    title: `Preflight checklist — Claude Certified ${name} · Ravn`,
    eyebrow: `${name} &middot; ${code}`,
    heading: 'Ten checks before <span class="accent">you book the slot.</span>',
    lede: `You must be 18 or older and register with a recognized partner company email. Check the ${extLink(faq, 'certification FAQ')} for regional eligibility and discounts. Each exam allows four attempts per rolling 12 months. After a failure, wait 14, 30, then 90 days.`,
    scope: `Other checklists &middot; ${otherTracks}`,
    note: `${format} Pearson VUE offers online proctoring and test centers. Confirm English or Japanese availability when booking.`,
    facts: [
      { k: 'Code', v: code },
      { k: 'Questions', v: exam.items },
      { k: 'Time', v: `${exam.minutes} min` },
      { k: 'Pass', v: `${exam.pass_score} / ${exam.scale[1]}` },
      { k: 'List fee', v: `$${exam.fee_usd}` },
      { k: 'Valid', v: `${exam.validity_months} months` },
    ],
    domains: Object.values(domains).map(d => ({ name: headingText(d.name), weight: d.weight })).map(numbering),
    items: items.map(numbering),
    resources: [
      {
        group: 'Ravn materials',
        items: [
          { name: 'Study guide', href: study, note: isArchitectFoundations
            ? 'Also in <a href="guides/es.html">Spanish</a> and <a href="guides/pt.html">Portuguese</a>. Download a PDF in <a href="pdf/guide_en.pdf">EN</a>, <a href="pdf/guide_es.pdf">ES</a> or <a href="pdf/guide_pt.pdf">PT</a>.'
            : `Study the ${Object.keys(domains).length} domains and the decisions each one tests.`, internal: true },
          { name: 'Practice exam', href: practice, note: `${exam.items} questions per full attempt. Practice scoring is approximate.` + (isArchitectFoundations
            ? ' Also in <a href="practical/es.html">Spanish</a> and <a href="practical/pt.html">Portuguese</a>.' : ''), internal: true },
          { name: 'Question bank', href: bank, note: `Browse ${track.questions.length} English questions by domain and read the explanations for each choice.` + (isArchitectFoundations
            ? ' Also in <a href="practical/bank-es.html">Spanish</a> and <a href="practical/bank-pt.html">Portuguese</a>.' : ''), internal: true },
          ...(isArchitectFoundations ? [{ name: 'Cheatsheet', href: 'cheatsheet/en.html', note: 'Five domains at a glance. Also in <a href="cheatsheet/es.html">Spanish</a> and <a href="cheatsheet/pt.html">Portuguese</a>.', internal: true }] : []),
        ],
      },
      {
        group: 'Official preparation',
        items: [
          { name: 'Exam guide', href: guide, note: 'Review the blueprint and sample questions.' },
          { name: 'Partner Academy', href: course, note: 'Check which courses are available for your track.' },
          { name: 'Registration', href: register, note: 'Sign in with your partner email and continue to Pearson.' },
          { name: 'Certification FAQ', href: faq, note: 'Check eligibility, pricing, delivery, retakes and renewal.' },
          { name: 'Computer and network setup', href: 'https://anthropic-partners.skilljar.com/page/computer-and-network-setup', note: 'Read this before booking an online exam.' },
        ],
      },
      ...(isArchitectFoundations ? COMMUNITY_RESOURCES : []),
    ],
  };
}

const COMMUNITY_RESOURCES = [
  {
    group: 'Drill after you have read the guide',
    items: [
      {
        name: 'claudecertificationguide.com — diagnostic',
        href: 'https://claudecertificationguide.com/learn/diagnostic',
        note: 'Short. Use it to gauge where you stand before spending time on full-length mocks.',
      },
      {
        name: 'claudecertificationguide.com — mock exam',
        href: 'https://claudecertificationguide.com/mock-exam',
        note: 'Full-length, and its questions rotate between attempts, so it stays useful after the first run.',
      },
      {
        name: 'krog.app',
        href: 'https://krog.app/exam/6a1a0c49ca96069990f7e8bc',
        note: 'Community practice across the five domains.',
      },
    ],
  },
  {
    group: 'Video',
    items: [
      {
        name: 'CCAF study playlist',
        href: 'https://www.youtube.com/playlist?list=PLmiDJB5zE0KGwFtDCSqHfQG7SV6VeQ_31',
        note: 'Community-curated audiovisual material.',
      },
    ],
  },
];

function extLink(href, text) {
  return `<a href="${href}" target="_blank" rel="noopener noreferrer">${text} →</a>`;
}

const CHECK_SVG = '<svg viewBox="0 0 24 24" width="14" height="14" fill="none" stroke="currentColor" stroke-width="3.5" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true"><path d="M20 6 9 17l-5-5"/></svg>';

function preflightStyles() {
  return `<style>
.preflight { max-width: var(--max); margin: 0 auto; padding: 56px 32px 24px; }
.preflight .hero { margin-bottom: 0; }
.pf-headline { display: grid; grid-template-columns: 1fr auto; gap: 32px; align-items: end; }
.pf-count { text-align: right; line-height: 1; }
.pf-count .pf-count-n { font-size: clamp(3.4rem, 9vw, 5.6rem); font-weight: 600; color: var(--fg); font-variant-numeric: tabular-nums; }
.pf-count .pf-count-n.done { color: var(--accent); }
.pf-count .pf-count-label { display: block; margin-top: 6px; font-family: 'JetBrains Mono', monospace; font-size: 0.66rem; letter-spacing: 0.167em; text-transform: uppercase; color: var(--subtle); }
.pf-scope { max-width: 68ch; margin: 0; padding: 12px 14px; border-left: 2px solid var(--accent); background: var(--bg-elev); font-size: 0.84rem; line-height: 1.6; color: var(--muted); }
.pf-scope a { color: var(--accent); }
.pf-dots { display: flex; gap: 8px; margin: 28px 0 36px; }
.pf-dot { width: 8px; height: 8px; border-radius: 50%; background: var(--border-strong); transition: background .25s var(--ease); }
.pf-dot.on { background: var(--accent); }

.pf-panel { border: 1px solid var(--border); padding: 22px 24px; margin-bottom: 36px; }
.pf-eyebrow { font-family: 'JetBrains Mono', monospace; font-size: 0.68rem; letter-spacing: 0.167em; text-transform: uppercase; color: var(--subtle); margin: 0 0 16px; }
.pf-facts { display: grid; grid-template-columns: repeat(auto-fit, minmax(132px, 1fr)); border: 1px solid var(--border); border-radius: var(--radius-sm); overflow: hidden; margin-bottom: 22px; }
.pf-fact { display: grid; gap: 7px; padding: 14px 16px; border-right: 1px solid var(--border); }
.pf-fact:last-child { border-right: 0; }
.pf-fact-k { font-family: 'JetBrains Mono', monospace; font-size: 0.62rem; letter-spacing: 0.14em; text-transform: uppercase; color: var(--subtle); }
.pf-fact-v { font-family: 'JetBrains Mono', monospace; font-size: 0.95rem; color: var(--fg); font-weight: 600; }
.pf-note { font-size: 0.82rem; color: var(--muted); line-height: 1.55; margin: 0 0 18px; }
.pf-domains { display: grid; gap: 18px; }
.pf-domain-head { display: flex; justify-content: space-between; align-items: baseline; gap: 16px; margin-bottom: 6px; }
.pf-domain-name { display: flex; gap: 14px; align-items: baseline; min-width: 0; }
.pf-domain-n { font-family: 'JetBrains Mono', monospace; font-size: 0.72rem; color: var(--subtle); flex-shrink: 0; }
.pf-domain-w { font-family: 'JetBrains Mono', monospace; font-size: 0.88rem; color: var(--accent); font-weight: 600; flex-shrink: 0; }
.pf-bar { height: 4px; background: var(--border); border-radius: 2px; overflow: hidden; }
.pf-bar span { display: block; height: 100%; background: var(--accent); border-radius: 2px; }

.pf-list { border-top: 1px solid var(--border); }
.pf-row { display: grid; grid-template-columns: 34px 22px 1fr; gap: 18px; align-items: start; padding: 20px 14px; border-bottom: 1px solid var(--border); cursor: pointer; transition: background .2s var(--ease); position: relative; }
.pf-row:hover { background: var(--bg-elev); }
.pf-row:has(.pf-check:checked) { background: color-mix(in srgb, var(--accent) 7%, transparent); }
.pf-check { position: absolute; opacity: 0; width: 1px; height: 1px; margin: 0; }
.pf-n { font-family: 'JetBrains Mono', monospace; font-size: 0.85rem; padding-top: 2px; letter-spacing: 0.05em; color: var(--subtle); transition: color .25s var(--ease); }
.pf-row:has(.pf-check:checked) .pf-n { color: var(--accent); }
.pf-box { width: 22px; height: 22px; margin-top: 1px; border: 1.5px solid var(--border-strong); border-radius: 4px; display: flex; align-items: center; justify-content: center; flex-shrink: 0; color: transparent; transition: background .18s var(--ease), border-color .18s var(--ease); }
.pf-row:hover .pf-box { border-color: var(--fg); }
.pf-row:has(.pf-check:checked) .pf-box { background: var(--accent); border-color: var(--accent); color: var(--accent-fg); }
.pf-row:has(.pf-check:focus-visible) .pf-box { outline: 2px solid var(--accent); outline-offset: 3px; }
.pf-item-label { display: block; font-size: 0.98rem; font-weight: 600; color: var(--fg); margin-bottom: 5px; }
.pf-item-detail { display: block; max-width: 72ch; font-size: 0.85rem; color: var(--muted); line-height: 1.6; }
.pf-item-detail a { color: var(--accent); }

.pf-actions { margin-top: 24px; }
.pf-reset { background: transparent; color: var(--muted); border: 1px solid var(--border); border-radius: var(--radius-md); padding: 11px 18px; font: inherit; font-size: 0.76rem; letter-spacing: 0.06em; text-transform: uppercase; cursor: pointer; transition: color .15s var(--ease), border-color .15s var(--ease); }
.pf-reset:hover { color: var(--fg); border-color: var(--border-strong); }

.pf-resources { margin-top: 40px; border: 1px solid var(--border); }
.pf-resources > summary { padding: 14px 18px; cursor: pointer; display: flex; align-items: center; gap: 14px; color: var(--muted); font-size: 0.88rem; list-style: none; }
.pf-resources > summary::-webkit-details-marker { display: none; }
.pf-resources > summary::after { content: "▾"; margin-left: auto; color: var(--subtle); transition: transform .2s var(--ease); }
.pf-resources[open] > summary::after { transform: rotate(180deg); }
.pf-resources > summary:hover { background: var(--bg-elev); color: var(--fg); }
.pf-resources > summary .pf-eyebrow { margin: 0; }
.pf-resource-body { padding: 4px 24px 24px; display: grid; gap: 24px; }
.pf-resource-group > .pf-eyebrow { color: var(--accent); margin-bottom: 14px; }
.pf-resource-items { display: grid; gap: 14px; }
.pf-resource-items a { color: var(--accent); }
.pf-resource-note { font-size: 0.85rem; color: var(--muted); margin-top: 4px; line-height: 1.5; }

@media (max-width: 640px) {
  .preflight { padding: 40px 20px 16px; }
  .pf-headline { grid-template-columns: 1fr; align-items: start; }
  .pf-count { text-align: left; }
  .pf-row { grid-template-columns: 28px 22px 1fr; gap: 12px; padding: 16px 4px; }
  .pf-facts { grid-template-columns: repeat(2, 1fr); }
  .pf-fact { border-bottom: 1px solid var(--border); }
  .pf-fact:nth-child(odd) { border-right: 1px solid var(--border); }
  .pf-fact:nth-last-child(-n+2) { border-bottom: 0; }
}
</style>`;
}


function preflightScript(track) {
  return `<script>
(() => {
  const KEY = '${track.storageKey}';
  const boxes = [...document.querySelectorAll('.pf-check')];
  const dotFor = n => document.querySelector('.pf-dot[data-n="' + n + '"]');
  const counter = document.getElementById('pf-remaining');
  const total = boxes.length;

  const read = () => {
    try {
      const raw = localStorage.getItem(KEY);
      const data = raw ? JSON.parse(raw) : null;
      return new Set(Array.isArray(data && data.checked) ? data.checked : []);
    } catch (err) {
      return new Set();
    }
  };
  const write = () => {
    try {
      const checked = boxes.filter(b => b.checked).map(b => b.dataset.n);
      localStorage.setItem(KEY, JSON.stringify({ checked }));
    } catch (err) { /* private mode — in-session state still works */ }
  };
  const render = () => {
    const done = boxes.filter(b => b.checked).length;
    counter.textContent = String(total - done).padStart(2, '0');
    counter.classList.toggle('done', done === total);
    boxes.forEach(b => {
      const dot = dotFor(b.dataset.n);
      if (dot) dot.classList.toggle('on', b.checked);
    });
  };

  const saved = read();
  boxes.forEach(b => { b.checked = saved.has(b.dataset.n); });
  render();

  boxes.forEach(b => b.addEventListener('change', () => { write(); render(); }));

  const reset = document.getElementById('pf-reset');
  if (reset) reset.addEventListener('click', () => {
    boxes.forEach(b => { b.checked = false; });
    try { localStorage.removeItem(KEY); } catch (err) {}
    render();
  });
})();
<\/script>`;
}

function preflight(track) {
  const facts = track.facts.map(f => `
        <div class="pf-fact"><span class="pf-fact-k">${f.k}</span><span class="pf-fact-v">${f.v}</span></div>`).join('');
  const domains = track.domains.map(d => `
        <div>
          <div class="pf-domain-head">
            <span class="pf-domain-name"><span class="pf-domain-n">${d.n}</span><span>${d.name}</span></span>
            <span class="pf-domain-w">${d.weight}%</span>
          </div>
          <div class="pf-bar"><span style="width:${d.weight}%"></span></div>
        </div>`).join('');
  const dots = track.items.map(i => `<span class="pf-dot" data-n="${i.n}"></span>`).join('');
  const rows = track.items.map(i => `
      <label class="pf-row">
        <input type="checkbox" class="pf-check" data-n="${i.n}" autocomplete="off">
        <span class="pf-n">${i.n}</span>
        <span class="pf-box">${CHECK_SVG}</span>
        <span>
          <span class="pf-item-label">${i.label}</span>
          <span class="pf-item-detail">${i.detail}</span>
        </span>
      </label>`).join('');
  const resources = track.resources.map(g => `
        <div class="pf-resource-group">
          <p class="pf-eyebrow">${g.group}</p>
          <div class="pf-resource-items">${g.items.map(item => `
            <div>
              ${item.internal ? `<a href="${item.href}">${item.name}</a>` : extLink(item.href, item.name)}
              <div class="pf-resource-note">${item.note}</div>
            </div>`).join('')}
          </div>
        </div>`).join('');

  return `${preflightStyles()}
<main class="preflight">
  <section class="hero">
    <div class="pf-headline">
      <div style="display:grid;gap:16px">
        <p class="eyebrow">${track.eyebrow}</p>
        <h1>${track.heading}</h1>
        <p class="lede">${track.lede}</p>
        <p class="pf-scope">${track.scope}</p>
      </div>
      <div class="pf-count">
        <div class="pf-count-n" id="pf-remaining">${String(track.items.length).padStart(2, '0')}</div>
        <span class="pf-count-label">Left</span>
      </div>
    </div>
    <div class="pf-dots">${dots}</div>
  </section>

  <section class="pf-panel" aria-labelledby="pf-blueprint">
    <p class="pf-eyebrow" id="pf-blueprint">Exam blueprint</p>
    <div class="pf-facts">${facts}
    </div>
    <p class="pf-note">${track.note}</p>
    <div class="pf-domains">${domains}
    </div>
  </section>

  <section class="pf-list" aria-label="Readiness checklist">${rows}
  </section>

  <div class="pf-actions">
    <button type="button" id="pf-reset" class="pf-reset">Reset checklist</button>
  </div>

  <details class="pf-resources">
    <summary><span class="pf-eyebrow">Resources</span><span>Practice mocks and study materials</span></summary>
    <div class="pf-resource-body">${resources}
    </div>
  </details>
</main>
${preflightScript(track)}`;
}

async function buildPreflight() {
  const out = path.join(DOCS, 'preflight');
  await ensureDir(out);
  for (const track of TRACKS.map(checklist)) {
    const html = pageShell({
      title: track.title,
      lang: 'en',
      baseHref: RAVN_BASE_HREF,
      body: `${header('en')}${preflight(track)}`,
    });
    for (const file of track.files) {
      await fs.writeFile(path.join(out, file), html);
    }
  }
}

async function buildGuides() {
  const searchDocs = [];
  for (const l of GUIDES) {
    const src = path.join(ROOT, l.guide);
    const md = await fs.readFile(src, 'utf8');
    const ui = GUIDE_UI[l.code] || GUIDE_UI.en;

    // walk the tokens once: search-index entries + TOC outline (h1/h2).
    // The slugger advances on every heading so ids stay in step with the
    // renderer's slugger, which also sees every heading.
    const tokens = marked.lexer(md);
    const tocEntries = [];
    let currentHeading = null;
    let currentHeadingId = null;
    let buffer = '';
    let id = 0;
    const searchSlug = createSlugger();
    const flush = () => {
      if (currentHeading) {
        searchDocs.push({
          id: `${l.output}#${++id}`,
          lang: l.code,
          heading: headingText(currentHeading),
          examCode: l.examCode,
          body: buffer.slice(0, 400),
          url: `guides/${l.output}.html#${currentHeadingId}`,
        });
      }
      buffer = '';
    };
    for (const t of tokens) {
      if (t.type === 'heading') {
        flush();
        currentHeading = t.text;
        const raw = t.tokens?.map(token => token.raw ?? token.text ?? '').join('') || t.text;
        currentHeadingId = searchSlug(raw);
        if (t.depth <= 2) {
          tocEntries.push({ depth: t.depth, text: headingText(raw), id: currentHeadingId });
        }
      }
      else if (t.type === 'paragraph' || t.type === 'code') { buffer += ' ' + (t.text || t.raw || ''); }
    }
    flush();

    headingSlug = createSlugger();
    anchorLabel = ui.anchor;
    pageHref = `guides/${l.output}.html`;
    // The global base URL would otherwise send Markdown #links to the home page.
    const html = marked.parse(md).replaceAll('href="#', `href="${pageHref}#`);
    const out = path.join(DOCS, 'guides', `${l.output}.html`);
    await ensureDir(path.dirname(out));
    // A guide reader has exactly one matching practice exam, so its bank is
    // worth fetching at idle priority: by the time they click through, the
    // exam page has nothing left to download and never shows its skeleton.
    const ownBank = bankHrefs[`practical/${l.output}.html`];
    await fs.writeFile(out, pageShell({
      title: `Claude Certified ${l.title} · Ravn`,
      lang: l.code,
      baseHref: RAVN_BASE_HREF,
      extraHead: ownBank ? `<link rel="prefetch" as="fetch" href="${ownBank}">
` : '',
      body: `${header(l.code)}<main class="guide">${renderToc(tocEntries, ui.contents, pageHref)}<div class="guide-body">${html}</div></main>`,
    }));
  }

  const mini = new MiniSearch({ fields: ['heading', 'body'], storeFields: ['heading', 'lang', 'url', 'examCode'] });
  mini.addAll(searchDocs);
  await fs.writeFile(path.join(DOCS, 'search-index.json'), JSON.stringify(mini.toJSON()));
}

// Plain text for TOC entries: drop inline markdown, escape for HTML.
function headingText(s) {
  return String(s)
    .replace(/`([^`]*)`/g, '$1')
    .replace(/\[([^\]]*)\]\([^)]*\)/g, '$1')
    .replace(/(\*\*|__)(.*?)\1/g, '$2')
    .replace(/(\*|_)(.*?)\1/g, '$2')
    .replace(/&/g, '&amp;').replace(/</g, '&lt;').replace(/>/g, '&gt;')
    .trim();
}

// Collapsible table of contents from h1/h2 headings. h2s nest under the
// preceding h1; a leading h2 with no h1 stays at the top level.
function renderToc(entries, label, pageHref) {
  if (entries.length < 2) return '';
  const tree = [];
  for (const e of entries) {
    const last = tree[tree.length - 1];
    if (e.depth === 1 || !last || last.depth !== 1) tree.push({ ...e, children: [] });
    else last.children.push(e);
  }
  const li = e =>
    `<li><a href="${pageHref}#${e.id}">${e.text}</a>${e.children?.length ? `<ol>${e.children.map(li).join('')}</ol>` : ''}</li>`;
  return `<details class="guide-toc">
<summary>${label}</summary>
<nav aria-label="${label}"><ol>${tree.map(li).join('')}</ol></nav>
</details>\n`;
}

function slug(s) {
  return String(s).toLowerCase().replace(/[^a-z0-9]+/g, '-').replace(/^-|-$/g, '');
}

function createSlugger() {
  const counts = new Map();
  return value => {
    const base = slug(value) || 'section';
    const count = counts.get(base) || 0;
    counts.set(base, count + 1);
    return count === 0 ? base : `${base}-${count + 1}`;
  };
}

async function copyBrowserDependencies() {
  const vendor = path.join(DOCS, 'vendor');
  await ensureDir(vendor);
  await fs.copyFile(MINISEARCH_BROWSER, path.join(vendor, 'minisearch.js'));
  await fs.copyFile(`${MINISEARCH_BROWSER}.map`, path.join(vendor, 'index.js.map'));
  const pdfjs = path.join(vendor, 'pdfjs');
  await ensureDir(pdfjs);
  await fs.copyFile(path.join(PDFJS_BUILD, 'pdf.min.mjs'), path.join(pdfjs, 'pdf.min.mjs'));
  await fs.copyFile(path.join(PDFJS_BUILD, 'pdf.worker.min.mjs'), path.join(pdfjs, 'pdf.worker.min.mjs'));
}

async function copyScoreReport() {
  const data = await buildScoreReportData();
  // The theme readings deep-link into the generated guide pages; a slug
  // drift would silently produce dead links, so verify them post-build.
  for (const { code, output } of TRACKS) {
    const page = `guides/${output}.html`;
    const html = await fs.readFile(path.join(DOCS, page), 'utf8');
    const { readings, themeReadings } = data.exams[code];
    [...Object.values(readings), ...Object.values(themeReadings).flat()].forEach(reading => {
      if (!html.includes(`id="${reading.href.split('#')[1]}"`)) throw new Error(`${code}: guide is missing the anchor ${reading.href}`);
    });
  }
  const scripts = await Promise.all(['report-migration.js', 'score-report.js'].map(file =>
    fs.readFile(path.join(ROOT, 'scripts', file), 'utf8')));
  await fs.writeFile(path.join(DOCS, 'score-report.js'), scripts.join('\n'));
  await fs.writeFile(path.join(DOCS, 'score-report-data.json'), JSON.stringify(data));
  await fs.writeFile(path.join(DOCS, 'score-report.html'), pageShell({
    title: 'Score Report · Ravn',
    lang: 'en',
    baseHref: RAVN_BASE_HREF,
    body: `${header('en')}${scoreReportPage()}`,
    extraScripts: '<script type="module" src="score-report.js"></script>',
  }));
  console.log(`Score report reader built with PDF.js ${PDFJS_VERSION} (${Object.keys(data.exams).length} exams, ${Object.values(data.exams).reduce((n, exam) => n + Object.keys(exam.objectives).length, 0)} objectives)`);
}

// One JSON per bank, shared by a practice page and its bank twin and named by
// content hash, so a browser that has one page's bank already has the other's.
async function copyExamBanks() {
  const out = path.join(DOCS, 'practical', 'data');
  await ensureDir(out);
  const kept = new Set();
  for (const { dir: track } of TRACKS) {
    const manifest = await bankManifest(track);
    for (const rel of new Set(Object.values(manifest))) {
      const name = path.basename(rel);
      await fs.copyFile(path.join(ROOT, track, 'dist', rel), path.join(out, name));
      kept.add(name);
    }
  }
  // An edit to a bank changes its hash, so the previous file would otherwise
  // stay published forever.
  for (const f of await fs.readdir(out)) {
    if (f.endsWith('.json') && !kept.has(f)) await fs.rm(path.join(out, f));
  }
  console.log(`Question banks: ${kept.size} files in practical/data`);
}

async function collectBankHrefs() {
  const map = {};
  for (const l of GUIDES) {
    const manifest = await bankManifest(l.dir);
    const exam = manifest[path.basename(l.test)];
    const bank = l.bank && manifest[path.basename(l.bank)];
    if (exam) map[`practical/${l.output}.html`] = `practical/data/${path.basename(exam)}`;
    if (bank) map[`practical/bank-${l.output}.html`] = `practical/data/${path.basename(bank)}`;
  }
  bankHrefs = map;
}

async function copyPracticalTests() {
  const out = path.join(DOCS, 'practical');
  await ensureDir(out);
  for (const l of GUIDES) {
    await fs.copyFile(path.join(ROOT, l.bank), path.join(out, `bank-${l.output}.html`));
    await fs.copyFile(path.join(ROOT, l.test), path.join(out, `${l.output}.html`));
  }
}

async function copyCheatsheets() {
  const out = path.join(DOCS, 'cheatsheet');
  await ensureDir(out);
  for (const l of LANGS) {
    const src = path.join(ROOT, 'ccaf', 'dist', `cheatsheet_${l.code}.html`);
    const dest = path.join(out, `${l.code}.html`);
    if (await exists(src)) {
      await fs.copyFile(src, dest);
    } else {
      const body = `${header(l.code)}<main class="placeholder">
        <h1>Cheatsheet — ${l.label}</h1>
        <p>This cheatsheet has not been generated yet.</p>
        <p><a href="index.html">← back to home</a></p>
      </main>`;
      await fs.writeFile(dest, pageShell({
        title: `${l.label} — Cheatsheet (pending) · Ravn`,
        lang: l.code,
        baseHref: RAVN_BASE_HREF,
        body,
      }));
    }
  }
}

async function copyPdfs() {
  const src = path.join(ROOT, 'pdf');
  const dest = path.join(DOCS, 'pdf');
  if (!(await exists(src))) return;
  await ensureDir(dest);
  for (const f of await fs.readdir(src)) {
    if (f.endsWith('.pdf')) await fs.copyFile(path.join(src, f), path.join(dest, f));
  }
}

async function writeIndex() {
  await fs.writeFile(path.join(DOCS, 'index.html'), pageShell({
    title: 'Claude certification study guides and practice exams · Ravn',
    extraHead: '<meta name="description" content="Prepare for Claude Certified Architect, Developer and Associate exams with free study guides, weighted practice exams, question banks and score report review.">',
    lang: 'en',
    baseHref: RAVN_BASE_HREF,
    body: `${header('en')}${landing()}`,
  }));
  await fs.writeFile(path.join(DOCS, '.nojekyll'), '');
}

async function main() {
  await ensureDir(DOCS);
  const appSource = await fs.readFile(path.join(DOCS, 'app.js'));
  const appVersion = createHash('sha256').update(appSource).digest('hex').slice(0, 12);
  appHref = `app.js?v=${appVersion}`;
  for (const track of TRACKS) track.questions = await readExamBank(track.dir, 'exam_en.html');
  await collectBankHrefs();
  await copyBrowserDependencies();
  await fs.copyFile(path.join(ROOT, 'THIRD_PARTY_NOTICES.txt'), path.join(DOCS, 'THIRD_PARTY_NOTICES.txt'));
  await writeIndex();
  await buildGuides();
  await copyScoreReport();
  await copyPracticalTests();
  await copyExamBanks();
  await copyCheatsheets();
  await buildPreflight();
  await copyPdfs();
  console.log('docs/ built');
}

main().catch(e => { console.error(e); process.exit(1); });
