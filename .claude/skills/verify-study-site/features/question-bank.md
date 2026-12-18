# Question bank

The question bank shows a track's whole item bank in one page, grouped by topic and objective, with a topic filter and a full-text search over stems, options, and explanations, and a live count of what matches.

## Sub-features

- `bank-browse` lists every item, grouped under topic headings and objective headings that carry their item counts.
- `bank-filter` narrows to one topic with the topic select (accessible name `Filter by domain`, default `All topics`).
- `bank-search` narrows by text; it combines with the topic filter.
- `bank-nav` uses the `Question bank` navigation: a topic button filters to that topic, an objective link scrolls to its heading.

## How to get to it (user POV)

- Home page track card → `Question bank EN`, or a Foundations `EN` / `ES` / `PT` bank link.
- The practice exam's `QUESTION BANK` link and the preflight checklist's `question bank` link.
- Direct pages: `practical/bank-en.html`, `bank-es.html`, `bank-pt.html`, `bank-professional-en.html`, `bank-developer-en.html`, `bank-associate-en.html`.

## Driving it with Browse

Preconditions:

- Baseline from the index.

- **Open.** `open('practical/bank-en.html')`, `page.waitForTimeout(1500)`. `text('#browseCount')` reads `607 of 607 questions`; headings include `AGENTIC LOOPS & ORCHESTRATION` and objective headings such as `1.1 Design and implement agentic loops…`. `proof('question-bank', 'all')`.
- **Search.** `page.fill('input[type=search]', 'PreToolUse')`, `page.waitForTimeout(500)`. `#browseCount` drops below 607 (`28 of 607` when this map was written).
- **Filter.** `page.selectOption('select', { label: 'Hooks' })`. `#browseCount` drops again (`15 of 607` with the search above). `proof('question-bank', 'hooks-pretooluse')`.
- **Empty state.** `page.fill('input[type=search]', 'stop_reason')` with `Hooks` still selected. `#browseCount` reads `0 of 607 questions` and the page shows `No question matches this filter.`
- **Clear.** `page.fill('input[type=search]', '')` and `page.selectOption('select', { label: 'All topics' })`. `#browseCount` returns to `607 of 607 questions`.
- **Objective jump.** `page.getByRole('link', { name: "4.6 Design multi-instance" }).click()`. The URL ends `#4.6` and the heading `#s-4.6` sits near the top of the `.content` pane. `proof('question-bank', 'nav-objective')`.
- **Topic jump.** `page.getByRole('button', { name: "HOOKS" }).click()`. The URL ends `#E` and `#browseCount` reads that topic's total (`19 of 607` when this map was written). `proof('question-bank', 'nav-hooks')`.
- **Other banks.** `#browseCount` reads `136 de 136 preguntas` on `bank-es.html`, `136 de 136 perguntas` on `bank-pt.html`, `421 of 421 questions` on `bank-professional-en.html`, `475 of 475 questions` on `bank-developer-en.html` and `770 of 770 questions` on `bank-associate-en.html`.

- **Phone layout.** `browse.emulate({ viewport: { width: 390, height: 844, deviceScaleFactor: 3, mobile: true }, touch: true })`. The contents rail is hidden; a floating `TOPICS` button (`.toc-fab`) opens it as `#tocSheet`. Clicking a subdomain closes the sheet, scopes the list, sets the hash (`#1.3`) and scrolls the document so `#s-1.3` sits just under the sticky group heading.

## Gotchas

- The bank arrives with a fetch after load; read counts after `page.waitForTimeout(1500)`.
- The exact counts move whenever the bank is re-imported. Assert direction and the empty state, and quote counts as observed.
- The search box and the topic filter combine. Clear both before asserting a total.
- The list scrolls inside `.content`, not the window: `scrollY` stays `0` after a jump. Measure the heading's position, or take a screenshot.
- The topic labels on the English Foundations bank (`Hooks`, `MCP`, …) are groupings, not the five exam domains the practice exam uses.
