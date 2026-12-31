# Preflight checklist

The preflight checklist gives each track ten readiness checks, the exam blueprint, and links to practice material. Ticks stay in the browser across visits and clear with one reset.

## Sub-features

- `preflight-tick` ticks or unticks a check by its label.
- `preflight-persist` restores ticks after a reload.
- `preflight-reset` clears every tick with `RESET CHECKLIST`.
- `preflight-tracks` switches between all five checklists.

## How to get to it (user POV)

- Home page track card → its `N MORE` disclosure → `Preflight checklist EN` (`preflight/architect-foundations.html` and the other four tracks' pages).
- The README links the Foundations checklist at `preflight/en.html`, the same checklist as `architect-foundations.html` with the same storage key.
- From a checklist, the links to the other four tracks.
- Direct pages: `preflight/en.html`, `preflight/architect-foundations.html`, `preflight/architect-professional.html`, `preflight/developer-foundations.html`, `preflight/developer-professional.html`, `preflight/associate-foundations.html`.

## Driving it with Browse

Preconditions:

- Baseline from the index; no `ccaf-preflight:state` key.

- **Open.** `open('preflight/en.html')`. The heading reads `Ten checks before you book the slot.`; the `Readiness checklist` region holds ten checkboxes, all `checked=false`.
- **Tick.** `page.getByRole('checkbox', { name: "04 Can name and explain all 5 domains" }).click()`. That checkbox reports `checked=true`. `proof('preflight', 'ticked')`.
- **Persistence.** `page.reload()`. `page.evaluate('[...document.querySelectorAll("input[type=checkbox]")].map(c=>c.checked?1:0).join("")')` reads `0001000000`, and `page.evaluate('localStorage["ccaf-preflight:state"]')` reads `{"checked":["04"]}`. `proof('preflight', 'reloaded')`.
- **Reset.** `page.getByRole('button', { name: "RESET CHECKLIST" }).click()`. All ten read `0` and `ccaf-preflight:state` is gone. No confirm appears.
- **Other tracks.** `page.getByRole('link', { name: "Architect — Professional" }).click()` opens `preflight/architect-professional.html` with its own ten checks. Ticking one there writes `ccarp-preflight:state`, not `ccaf-preflight:state`.

## Gotchas

- A checkbox's accessible name is its whole label text, including the description and link text. `getByRole` matches a name by substring, so the leading number and title are enough; add `exact: true` only with the full label.
- Reset clears immediately, without a confirm; there is no undo.
- Each track keeps its own storage key: `ccaf-preflight:state` (Foundations, both pages), `ccarp-preflight:state` (Professional), `ccdvf-preflight:state`, `ccdvp-preflight:state`, `ccaof-preflight:state`. Read the key on the page you ticked.
