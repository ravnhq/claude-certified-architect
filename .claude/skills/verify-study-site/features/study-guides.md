# Study guides and site chrome

The study guides render each track's markdown guide as a page with a contents rail and linkable headings. Every page shares the chrome: a search dialog over all guides with a language filter, a theme toggle that persists, and the home page's track chooser.

## Sub-features

- `guide-read` renders a guide with its `Contents` navigation and heading anchors.
- `guide-search` opens `Search the study guides`, searches all guides, filters by `ALL` / `EN` / `ES` / `PT`, and links each hit to its section.
- `site-theme` toggles dark and light and keeps the choice across pages and reloads.
- `site-home` offers five track cards with links to each track's guide, practice exam, question bank, and registration. Each card's `N MORE` disclosure holds the preflight checklist, and on Foundations the cheatsheets and guide PDFs. The Associate card alone carries `Does not count towards Claude Partner Network tier eligibility.` above its register link.

## How to get to it (user POV)

- Home page (`index.html`) → a track card's `Study guide EN` link, or a Foundations `EN` / `ES` / `PT` guide link.
- Direct pages: `guides/en.html`, `guides/es.html`, `guides/pt.html`, `guides/professional-en.html`, `guides/developer-en.html`, `guides/developer-professional-en.html`, `guides/associate-en.html`.
- `Search` and `Toggle theme` buttons in the `Page controls` navigation on every page that carries the site header. `Meta+k` or `Control+k` also opens search.

## Driving it with Browse

Preconditions:

- Baseline from the index; no `theme` key.

- **Home.** `open('index.html')`. The heading reads `Claude certifications — choose your track.` with headings `Architect — Foundations`, `Architect — Professional`, `Developer — Foundations`, `Developer — Professional`, `Associate — Foundations`. `proof('study-guides', 'home')`.
- **Open a guide.** `page.getByRole('link', { name: "Study guide EN" }).first().click()` opens `guides/professional-en.html` (the first of four such links), or `open('guides/en.html')`. The `Contents` navigation lists chapter links such as `Chapter 1: Claude API — Fundamentals of Model Interaction`.
- **Contents jump.** `page.getByRole('link', { name: "Chapter 2: Tools and tool_use" }).click()`. The URL gains `#chapter-2-tools-and-tool-use` and that heading is in view. `proof('study-guides', 'contents-jump')`.
- **Search.** `page.getByRole('button', { name: "Search" }).click()`. A dialog headed `Search the study guides` opens with `Search terms`. `page.fill('#search-input', 'stop_reason')`, `page.waitForTimeout(1200)`. `text('#search-status')` reads `<n> results`, or `1 result` (20 when this map was written) and the hits link into guide sections (`guides/<page>.html#<slug>`). `page.getByRole('button', { name: "EN", exact: true }).click()` limits hits to the English guides: `guides/en.html`, `guides/professional-en.html`, `guides/developer-en.html`, `guides/developer-professional-en.html`, `guides/associate-en.html`. `proof('study-guides', 'search')`. `page.keyboard.press('Escape')` closes it.
- **More links.** On the home page, `page.click('details.chooser-more > summary')` opens the first card's `3 MORE`. `page.getByRole('link', { name: "Preflight checklist" }).click()` opens `preflight/architect-foundations.html`. `proof('study-guides', 'home-more')`.
- **Theme.** `page.evaluate('document.documentElement.dataset.theme')` reads `dark`. `page.getByRole('button', { name: "Toggle theme" }).click()` makes it `light` and `localStorage.theme` `light`. `page.reload()` keeps `light`. Toggle again to restore `dark`.

## Gotchas

- Search loads its index on first open; query only after the dialog shows `Search terms` and `page.waitForTimeout(1200)` has passed.
- Links inside a closed `N MORE` disclosure are hidden, so `snapshot()` omits them and a locator cannot click them. Open the disclosure first.
- `Study guide EN` names the Professional, both Developer and Associate card links, so a strict `getByRole` fails; add `.first()`, or use `open()` for a specific guide.
- Search spans every language by default, so the first hit may be Spanish or Portuguese. Use the language buttons before asserting an English hit.
- Heading ids are slugs of the heading text with a counter for repeats (`-2`, `-3`). Assert the slug the contents link carries, not one you derive.
- Pages carry `<base href="/claude-certified-architect/">`. A bare `#id` link would resolve to the home page; guide links are page-qualified for that reason.
- The PDF download links return 404 on a local run because PDFs are not built.
