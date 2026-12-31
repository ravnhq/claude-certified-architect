# Practice exam

The practice exam draws a fresh attempt from a track's bank, lets the candidate answer in study mode (rationale shown per answer) or exam mode (revealed at the end), keeps progress across reloads, and scores the attempt on the 1,000 scale with a 720 cut and a per-domain breakdown.

## Sub-features

- `exam-draw` draws 60 weighted questions for Architect Foundations (16/11/12/12/9). The other four exams add ten hidden unscored questions for 70 total. Quick drills use about a third of the scored items.
- `exam-answer` records a choice; study mode locks the item and shows the rationale for the chosen option and the correct one.
- `exam-timer` counts up `Time m:ss / 120:00` in exam mode on a full-length draw only.
- `exam-persist` restores the attempt, answers, position, mode, length and drill after a reload.
- `exam-finish` warns about unanswered items, then shows the summary: verdict, scaled score, correct and incorrect counts, per-domain table, review of misses.
- `exam-restart` draws a new set from `⟳NEW SET` or the summary's `NEW ATTEMPT — NEW RANDOM DRAW`.
- `exam-drill` drills one domain's whole bank from the domain select, or past wrong answers from the misses button (`My misses · N`), scored raw with no pass/fail.

## How to get to it (user POV)

- Home page track card → `Practice exam EN` (Professional, Developer) or the Foundations `EN` / `ES` / `PT` practice links.
- Direct pages: `practical/en.html`, `practical/es.html`, `practical/pt.html`, `practical/professional-en.html`, `practical/developer-en.html`, `practical/developer-professional-en.html`, `practical/associate-en.html`.
- The question bank's `PRACTICE EXAM` link, and the preflight checklist's `Ravn practice exam` link.
- From the score report, `Start practice exam` opens the track's page with `?targeted=1` (see [score-report.md](./score-report.md)).

## Driving it with Browse

Preconditions:

- Baseline from the index; no `ccaf-exam-en` key in `localStorage` (fresh session).

- **Open.** `open('practical/en.html')`, then `page.waitForTimeout(1500)` for the bank fetch. `text('#qCounter')` reads `1 / 60`; `text('#totalCount')` reads `60`; the `Questions` navigation lists buttons `1`–`60`.
- **Study mode.** `page.getByRole('button', { name: "STUDY" }).click()`. `text('#modeHint')` reads `Answers reveal as you go`.
- **Answer.** `page.locator('#qCard .option-head').nth(0).click()` (option A; `nth 1` is B). `#answeredCount` reads `1` and `text('#qCard')` shows the rationale under the chosen and the correct option. `proof('practice-exam', 'answered')`.
- **Persistence.** `page.reload()`, `page.waitForTimeout(1500)`. `#answeredCount` still reads `1` and `#qCard` shows the same stem. `page.evaluate('Object.keys(localStorage)')` lists `ccaf-exam-en`. `proof('practice-exam', 'reloaded')`.
- **Finish.** `page.getByRole('button', { name: "FINISH & REVIEW" }).click()`. A confirm reads `59 question(s) are still unanswered…`; `browse.dialog({ action: 'accept' })`. `text('#summaryContent')` shows `Exam Complete`, `You answered 1 of 60 questions.`, a `PASS`/`FAIL` verdict, `<n>/1000`, and `Score by domain` with five rows with denominators 16, 11, 12, 12 and 9. `proof('practice-exam', 'summary')`.
- **Back to answers.** `page.getByRole('button', { name: "← Back to my answers" }).click()` returns to the question screen with the attempt intact.
- **New draw.** `page.getByRole('button', { name: "⟳NEW SET" }).click()`, then `browse.dialog({ action: 'accept' })` on `Start a new attempt with a fresh random draw?…`. `#answeredCount` returns to `0` and the first stem changes.
- **Domain drill.** `page.selectOption('#focusSelect', { label: 'Domain 2 · Tool Design and MCP Integration' })`, accepting any discard confirm. `#totalCount` becomes that domain's bank size (check against the generated bank), `#drawNote` starts `⟳Domain 2 drill`, and `FULL · 60` and `QUICK · 20` are disabled. Select `All domains` to return.
- **Misses drill.** After a finished attempt with a wrong answer, `page.getByRole('button', { name: "Drill my misses" }).click()`. `#totalCount` is the number of items answered wrong (unanswered ones do not count) and `#drawNote` starts `⟳Weak-spot drill`. The misses live in `ccaf-exam-en:misses`. Click the same button again to leave the drill.
- **Exam mode and timer.** On a full-length draw with no answers, `page.getByRole('button', { name: "EXAM" }).click()`. `#modeHint` reads `Answers reveal at the end` and `text('#examTimer')` reads `Time 0:00 / 120:00`. Answer one item, then click `STUDY`: a confirm reads `Switching to Study reveals the correct answer for every question you have already answered. Continue?`.
- **Quick length.** `page.getByRole('button', { name: "QUICK · 20" }).click()` (accept the confirm over a started attempt). `#totalCount` reads `20`.
- **Other tracks.** Repeat on Professional, both Developer tracks and Associate. Check 70 full questions and a summary with 60 scored and 10 unscored. The respective domain counts are 7, 8, 8 and 6.

- **Phone layout.** `browse.emulate({ viewport: { width: 390, height: 844, deviceScaleFactor: 3, mobile: true }, touch: true })`, then open the page. The header shows only an `OPTIONS` button (`.options-btn`); clicking it opens `#optionsSheet` (class `open`, `body.sheet-open`) with the mode, length, domain, new-set, misses and bank controls. The thumb bar shows `#prevBtn`, `#navToggle` (text `1 / 60`, mirrored in `#qCounterM`) and `#nextBtn`. `#navToggle` opens `#qNavSheet`, a tile grid whose `#sb-<i>` buttons jump and close the sheet; `#finishBtnSheet` finishes from there. On the last question `#qNav` gets `on-last` and `FINISH & REVIEW` replaces Next. `page.keyboard.press('Escape')` closes a sheet and returns focus to its trigger. Swipe is touch-only: dispatch `TouchEvent`s on `.content` from an injected `<script>` (≥60px horizontal, under 600ms) to check it.

## Gotchas

- A sheet slides for 260ms. Wait about 400ms after opening or closing one before the next click, or the click lands on the sheet that is still moving. Clicking `#navToggle` straight after `NEXT` can also miss while the page is smooth-scrolling.

- The question text arrives with a bank fetch after load. Reading `#qCard` before `page.waitForTimeout(1500)` finishes shows a `Loading questions…` skeleton.
- Every attempt is a random draw. Assert counts, ids, and structure, not a particular stem or correct letter, across runs.
- Finishing with unanswered items, starting a new set, switching length, or switching focus over a started attempt each raise a native confirm. The click returns at once; the page stays blocked until `browse.dialog({ action: 'accept' })` or `browse.dialog({ action: 'dismiss' })` answers it. `browse.dialog({})` shows whether one is open.
- Switching to study mode over an exam-mode attempt with answers also asks to confirm.
- Each option is one `.option` holding its own `.option-head` button, so `#qCard button:nth-of-type(n)` matches every option at once. Use `page.locator('#qCard .option-head').nth(i)`.
- The drill persists across reloads. During a misses drill the domain select is disabled and reads `All domains`; the misses button (`aria-pressed=true`) is the way out. Check `#drawNote` before assuming a fresh full draw.
- `Drill my misses` and `Drill one domain` are accessible names only. The buttons read `My misses · N` (or `No misses yet`, disabled) and the select reads `All domains`.
- The timer shows only on a full-length exam-mode draw; it is empty in study mode and on a quick draw.
- `ES` and `PT` draw only from the 136 hand-authored items; English draws from 799. Bank sizes differ by language.
- `?targeted=1` uses its own key (`ccaf-exam-en:targeted`), so a targeted attempt and a normal one do not overwrite each other.
