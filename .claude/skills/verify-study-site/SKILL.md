---
name: verify-study-site
description: "Build, serve, and drive the published study site (docs/) in a real browser through the Browse MCP and keep evidence. Use to confirm a change to the guides, practice exams, question banks, preflight checklists, score-report reader, or site build works as a user sees it — beyond the stub-DOM checks in utils/test_exam_*.mjs."
---

# Verify the study site

The product is the static GitHub Pages site that `scripts/build-pages.mjs` writes to `docs/`. Verification means building it the way `.github/workflows/pages.yml` does, serving it under its `<base href>`, and driving it in a real Chrome through the **Browse** MCP (`execute`, `tabs`, `status`). Every run is **isolated**: it builds a snapshot of the working tree in its own directory, serves on its own port, and gets its own Browse tab group, so it never dirties `<track>/dist/` and never touches another run.

Scripts live in `.claude/skills/verify-study-site/scripts/`; call them from the repo root. `<run-id>` is what `launch.sh` prints.

| Path | Holds | Survives cleanup |
|---|---|---|
| `$TMPDIR/verify-study-site/runs/<run-id>/` | snapshot, built `docs/`, `build.log`, `server.log`, `run.env` | no |
| `$TMPDIR/verify-study-site/evidence/<run-id>/` | proof per feature, fixtures, copies of `run.env` and `build.log` | yes |
| `$TMPDIR/verify-study-site/deps/` | pinned build deps, shared across runs | yes |

## Launch

```bash
RUN_ID=$(.claude/skills/verify-study-site/scripts/launch.sh)
```

- Snapshots tracked and untracked-not-ignored files as they are on disk, so uncommitted edits are what gets built. `.corpus/` is left out; only `import_practice_bank.py` reads it.
- Installs the pinned deps from `pages.yml` into `deps/` on first use (~20 s).
- Builds in CI order: `build_exam_html.py`, `build_professional_exam.py`, `build_associate_exam.py`, `build-pages.mjs`, `minify-docs.mjs`. Like CI, it does not run `build_developer_exam.py` or `build_cheatsheet.py`; the Developer exam and the cheatsheets come from their committed output, so regenerate those yourself before a launch that should show changes to them.
- Starts `node scripts/serve-docs.mjs <free-port>` (gzip + base path, as Pages serves) on every interface.
- Creates its directories private (`umask 077`): Browse uploads from and writes into a directory only when no one else can write to it.
- **Ready** when the server log says `Serving docs` and `GET index.html` returns 200. Then it prints the run id as its only stdout line. A non-zero exit prints the tail of `build.log` or `server.log`; run cleanup on that id anyway.

The guide PDFs are not built (CI makes them with `md-to-pdf` and Puppeteer), so the download links under `pdf/` return 404 locally.

## Doctor

```bash
.claude/skills/verify-study-site/scripts/doctor.sh "$RUN_ID"
```

Read-only. Passes only when the evidence directory is private, the recorded pid is `serve-docs.mjs` on the recorded port with its cwd in this run's snapshot, `lsof` shows that pid owning the port, the served `index.html` is byte-identical to this run's build, `build.log` holds both `docs/ built` and minify's closing `Minified N pages`, and the main pages answer 200. It prints `URL`, `HOST_URL`, `TAB`, and `EVIDENCE`, and records the source commit and uncommitted-file count. Then call Browse `status`: it must list a connected browser. Run doctor before driving, and again whenever a result looks like it came from a different build.

## Drive

Open the run's tab once with Browse `tabs`: `{ action: "new", id: TAB, group: TAB, url: <HOST_URL>index.html }`, adding `browser` when `status` lists more than one. Use `HOST_URL` (this host's name) unless the browser runs on this machine, where `URL` (localhost) works too. Then pass `tab: TAB` to every `execute`, and start each script with the run's values and three helpers (a script's functions do not survive into the next one):

```js
const SITE = '<HOST_URL>';                 // from doctor
const EVIDENCE = '<EVIDENCE>';             // from doctor
const open = async p => { await page.goto(SITE + p.replace(/^\//, '')); await page.waitForLoadState('load'); };
const text = s => page.locator(s).innerText();
const proof = async (feature, step) => {   // → evidence/<run-id>/<feature>/<step>.{url.txt,aria.txt,png}
  const base = `${EVIDENCE}/${feature}/${step}`;
  await files.write(`${base}.url.txt`, page.url());
  await files.write(`${base}.aria.txt`, String(await snapshot()));
  await page.screenshot({ path: `${base}.png` });
  return base;
};
```

```js
await open('practical/en.html');
await page.getByRole('button', { name: 'FINISH & REVIEW' }).click();
await browse.dialog({ action: 'accept' });
return await text('#answeredCount');
```

- Read [`features/README.md`](features/README.md) first, then follow the feature file for the behaviour under test. It lists the user entry points, handles, and expected results.
- Prefer roles and accessible names (`page.getByRole(role, { name })`) for controls; inspect with `snapshot()` and act on its refs with `ref('e12')` when a name is awkward. Element ids (`#qCard`, `#browseCount`, `#report-file`) are fine for reading state.
- Native `confirm()` dialogs block the page until `browse.dialog({ action: 'accept' })` or `{ action: 'dismiss' }` answers them. The click that raised one returns at once; `browse.dialog({})` shows whether one is open.
- Phone layouts: `browse.emulate({ viewport: { width: 390, height: 844, deviceScaleFactor: 3, mobile: true }, touch: true })`, then reload; `browse.emulate({ viewport: null, touch: false })` restores the desktop.
- Upload a fixture with `page.locator('#report-file').setInputFiles('<absolute path>')`; Browse reads it from this host, so it must sit under a private directory such as the run's evidence.
- `page.evaluate` runs in an isolated world: DOM and `localStorage`, not the page's globals. To stub page code, append a `<script>` element from `evaluate`.
- Changing generator code means relaunching: a run serves the snapshot it was built from.

## Evidence

- `proof(feature, step)` writes `evidence/<run-id>/<feature>/<step>.{url.txt,aria.txt,png}`. Capture the user action and the state it produced: one `proof` before a change and one after, not only the final screen.
- Persistence claims need a second view: `page.reload()`, or open the other page that reads the same store, and capture that.
- Read stored state with `page.evaluate(() => localStorage['<key>'])` as a read-only second view. Drive state changes through the UI, never by writing storage, since that skips the code under test.
- Write the verdict in your report with the feature id, entry point, and proof paths. An entry point you could not reach is reported as unreached, with the code tried and the unmet precondition.

## Cleanup

```bash
.claude/skills/verify-study-site/scripts/cleanup.sh "$RUN_ID"
```

First close the run's tabs with Browse `tabs` (`{ action: "close", group: TAB }`). The script stops the server only if the pid is still this run's `serve-docs.mjs` with its cwd in this run's snapshot, and deletes `runs/<run-id>/`. Evidence and `deps/` stay. It is safe to re-run and safe after a failed launch, so clean up failed attempts too. Afterwards, `ls` the evidence directory to confirm the proof survived.

## Helpers

| Script | Invocation | Does |
|---|---|---|
| `launch.sh` | `launch.sh` | snapshot, build, serve; prints `<run-id>` |
| `doctor.sh` | `doctor.sh <run-id>` | read-only identity and health checks |
| `make-score-report.sh` | `make-score-report.sh <run-id> [CCAR-F\|CCAR-P\|CCDV-F\|CCAO-F] [rows] [--no-code]` | prints a synthetic score-report PDF into `evidence/<run-id>/fixtures/` with headless Chrome on this host (`CHROME` overrides the binary) and prints its path |
| `cleanup.sh` | `cleanup.sh <run-id>` | stops owned processes, removes scratch, keeps evidence |

## Upkeep

When a feature, handle, or build step changes, update the matching feature file and script in the same change. Use the `maintain-verification-skill` skill for that upkeep.
