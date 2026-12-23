# Changelog

[Español](CHANGELOG.es.md)

All notable changes to this project are documented in this file.

The format is based on [Keep a Changelog](https://keepachangelog.com/en/1.1.0/), and this project adheres to
[Semantic Versioning](https://semver.org/spec/v2.0.0.html).

## [Unreleased]

## [0.15.0] - 2026-12-23

### Changed

- The command and the Python package are now `gvig` (0.15.0; the product was `gimg` until 0.14). Every text, message, fix hint and current document says `gvig`. Old names keep working until 1.0.0, then they are removed:

  | Before (0.14) | Now |
  | --- | --- |
  | `gimg` | `gvig` |
  | `python3 -m gimg` | `python3 -m gvig` |
  | `GIMG_*` (environment) | `GVIG_*` (the `GIMG_*` names are still read as a fallback) |
  | `~/.config/gimg` | `~/.config/gvig` |
  | `~/.local/share/gimg` | `~/.local/share/gvig` |
  | `~/.local/bin/gimg` launcher | `~/.local/bin/gvig`; `gimg` stays as an alias that warns on stderr and runs `gvig` |
  | `# gimg-app-install`, `Escrito por instalar.sh (gimg)`, `X-Gimg-App-Install` marks | `# gvig-app-install`, `Escrito por instalar.sh (gvig)`, `X-Gvig-App-Install` (the old ones are still recognised as ours) |
  | `id="gimg-…"`, `data-gimg-*` in composition templates | `id="gvig-…"`, `data-gvig-*` (templates saved before 0.15 are still read) |
  | `gimg-captura*` temporary names of the session hook | `gvig-captura*` |

  The `.desktop` entry and the icon keep their names (`galivelop-image-generator`). The PNG text chunk key `gimg` and the `<!-- gimg brand md` marker of `hoja.md` files stay as they are: they are on-disk formats.
- Migration: on the first start of `gvig serve` or `gvig ui` with no job running (no service, no live worker, no running entry), the folders `~/.config/gimg` and `~/.local/share/gimg` are moved to `~/.config/gvig` and `~/.local/share/gvig` and a link with the old name is left. Until then the old folders are used. If both names exist, nothing is merged or deleted and the new one is used. `gvig doctor` says whether the move is pending, why it would not happen now, or the conflict.
- The `gimg` alias and the bridge package `gimg/` warn on stderr and run `gvig`; they are removed in 1.0.0.

### Fixed

- While waiting for the GPU, a `gvig` holder (or a `gimg` one, from a 0.14 worker still running) whose pid is not found shows as «gvig (leftover?)»: it may be a leftover, but also a live holder in another pid space or a reused pid.

## [0.14.0] - 2026-12-21

### Added

- `gimg --json serve --status` prints the `gvig.status/1` contract (additive): `schema`, `running`, the `serve.json` keys, `engine`, `worker`, `paused`, `job` and `model`, with every key present (`null`/`false`) when the service is stopped. Without `--json` it also says the model in memory and the entry being drawn or what it waits for.
- `GET /api/health` adds `job` (the running entry: id, project, order, `batch` index and size, start, `waiting` and progress) and `model` (`name`, `memoryBytes`; `null` while the entry waits). The probe reads the queue without its lock and without writing, so a busy queue never makes a live service look stopped.

## [0.13.1] - 2026-12-19

### Fixed

- Waiting for the GPU: an error while looking for a cancel is no longer reported as a failure of the GPU lock; an orphaned `gimg` process that keeps the GPU is named as a leftover of gimg (`gpuWait`); the memory wait is cleared when the engine starts to draw, so the drawing time no longer counts as waiting; `gimg queue list` prints the name of the application holding the GPU without control characters and with a length limit. The pilot's `ronda.sh` takes the GPU lock around `generar.sh`.

## [0.13.0] - 2026-12-18

### Added

- Copy of `grun` 0.1.0 (`galivelop-runtime`, MIT) in `gimg/_vendor/grun`, pinned by a test: the base to share the machine's GPU with the other Galivelop applications.
- The service registers in the machine's application registry while it runs, and `gimg doctor` has a `grun` check: whether the GPU is free or which application holds it, and the problems of the shared lock.
- The engine takes the machine's GPU lock before it looks at the memory and frees it when the image is drawn, so gimg and the other Galivelop applications take turns. A waiting entry says which application has the GPU and for how long (`gimg queue list`, the interface, `gpuWait` in the API); the wait never expires, does not count for the time limit and can be paused or cancelled. If the lock cannot be taken because of an error, nothing is generated without it: the entry goes back to the queue with the reason (`engine.gpu_lock`) and the queue pauses.
- If Ollama still has models in memory, the entry waits and tries again instead of failing (and every queued one after it): it says which models (`gimg queue list`, the interface, `ollamaWait` in the API) and, after `lowMemoryWaitS`, it goes back to the queue with the reason and the queue pauses. `gimg doctor` also detects a GPU lock that cannot be opened for lack of permission.

### Fixed

- Installer (`gimg app`): a 429 from GitHub is also reported as a rate limit; undoing a failed install puts a symlink back without leaving a gap; a FIFO, a socket or a folder where the launcher, the `.desktop` or the icon goes is left alone and no longer hangs the install; versions with non-ASCII digits are rejected; `uninstall` says why it could not check the service (`serviceProbeError` with `--json`).
- Order screen: a click on "Choose" while another choice is being saved is no longer lost, and a double click on "Undo" undoes only one choice.

## [0.12.2] - 2026-12-17

### Added

- Link to the Galivelop Discord in both READMEs.

### Fixed

- Installer (`gimg app`): `update` orders prerelease numbers as integers (`rc2` < `rc10`) and treats an unreadable installed version as older; the `uninstall` service warning ignores a service running from a repository; a 404/403 on an asset download is no longer reported as a missing release or a rate limit; a failed first install removes the launcher, icon and `.desktop` it wrote and puts back the launcher `instalar.sh` had written. `uninstall --purge` warns (`serviceRunning`) when a service runs from a repository, and an error probing the service is no longer reported as `app.remove_failed`; a failed update puts back the icon, a launcher symlink and the folders it created, and stops before overwriting a file it cannot read; a non-ASCII digit in a prerelease no longer breaks `update`.

## [0.12.1] - 2026-12-16

### Fixed

- Installer (`gimg app`): `update` compares versions by order (a prerelease no longer "updates" backwards) and `--version X` requires the release to be X; new errors `app.release_not_found` (404) and `app.rate_limited` (403); a failure writing the user files rolls `current` back; a disk failure while extracting no longer looks like a corrupt archive (`app.write_failed`); `uninstall` warns when the service is still running; `--json` with `--purge` requires `--yes`; the `purge` prompt goes to stderr; `_exec_quote` follows the Desktop Entry specification; stale `.current.<pid>.tmp` files are pruned.

### Added

- Smoke test of `install.sh` against the real `gimg app install`, with a local server.
- Example project `galivelop` (corporate web) with its brand sheet and four Open Graph orders; brand sheets and bibles for the other Galivelop repos under `docs/marcas/`.

## [0.12.0] - 2026-12-15

### Added

- App install core (`gimg/appinstall.py`, 0.12.0 step 1): versions under `<data>/app/<version>/` with an atomic `current` link, launcher, `.desktop` entry, icon and `install.json`; release download checked against `SHA256SUMS` before extraction, safe extraction, `install`, `update`, `uninstall` (data and models kept unless a confirmed purge) and `status`. `gimg app install|update|uninstall|status` (step 2: `--version`, `uninstall --purge` asks for `--yes` or for the word `purge` in a terminal, `--json` everywhere) and a line in `gimg doctor` saying whether the app is installed. `--purge` deletes the data and configuration folders only when they are gimg's and hold no user folder, the current folder or a mount point (else nothing changes), and from a models folder outside the data folder only the catalog's files; downloads stay on GitHub over https with size and time limits, archives with links or over 512 MB are refused, a reinstall never moves the running copy, and a running service is told to restart.

- `install.sh` (0.12.0 step 3), a release asset (also listed in `SHA256SUMS`) to install without cloning: `curl -fsSL https://github.com/Zeldris/galivelop-image-generator/releases/latest/download/install.sh | sh`, or `sh install.sh [--version X.Y.Z] [--no-engine] [--with <id>]…`. It checks Python 3.10, downloads the release archive, verifies its sha256 against `SHA256SUMS` and refuses absolute, `..` and link members before extracting, then runs `gimg app install` from it and `instalar.sh --skip-launcher` for the engine and models (`--no-engine` skips them). A download cut short runs nothing. `instalar.sh` gained `--skip-launcher`, and `galivelop-product.json` now tells to run that command instead of cloning.

- «Application» screen in the web UI (0.12.0 step 4, `#/app`, a link in the header): installed and published version (or «installed from the repository» without `install.json`), «up to date / a new version is available», an «Update» button only for an installed app that runs from its own folder, a notice with the two commands (`gimg serve --stop`, `gimg ui`) to restart the service after updating (also after reloading the page), and «could not check» with the installed version when there is no network. Errors of the API are shown translated without breaking the screen. It never offers to uninstall. API: `GET /api/app` (the status plus `installedFrom` `app`|`repo`, `runningVersion` and `serviceVersionsInUse`) and `POST /api/app/update`, which answers 409 `app.not_installed` when the server runs from a repository and 409 `app.busy` when an update is already running.

- After `gimg app update` (0.12.0 block review) a running `gimg` keeps importing from the version folder it started from: the launcher and the `.desktop` entry resolve the `current` link in `sys.path` and in the `PYTHONPATH` its workers inherit, and an update from the web UI never prunes the folder its own server runs from, even when the service state is missing or stale. The «Application» screen gives the focus back to its button after updating or checking, and «Check again» waits while an update runs. `install.sh --help` works when piped into `sh`, and the script says «TEST MODE» when `GIMG_RELEASE_BASE` is set.

## [0.11.1] - 2026-12-14

### Fixed

- Tray sweep (FM.T): `tray.json` is not rewritten when `add` returns the pending duplicate, an entry without `id` or `state` is a `tray.bad_file` error, the order stamp carries the attempts' notes (only for `judgment` and `choice` tasks), a tray entry with an unknown `type` or a malformed `order` is a `tray.bad_file` error (HTTP 500, not 400), the tray count and `agent answer` skip a damaged tray, and `agent todo` marks the read only for `--state pending` with `--by` (no default) and skips a damaged tray of one project instead of aborting.

## [0.11.0] - 2026-12-13

### Added

- Agent tray (0.11.0): `gimg agent todo|answer|ask`, the tray API and the Tray tab with its header pill and the `B` key, the «Ask the tray» buttons (subject, judgement, redesign, choice, first sheet) with their «in the tray» chip, «Ask again» on expired pending tasks (an answered one warns that the order changed and can still be applied), an answered subject checked against the sheet before Apply, and arrow keys between cards.

### Fixed

- Delivery sweep (0.11.0): approval folders follow an automatic grade or discard, `pendiente/` is cleaned when a piece stops qualifying, a malformed `files` list in the manifest reports `delivery.manifest_corrupt` instead of crashing, and `deliveredTo` follows the manifest.

## [0.10.3] - 2026-12-13

### Added

- `gimg/check/`: image check primitives (free zone, object box, horizon, safe crop, colour share) for the brand-rule bench (FC.1).
- `gimg check IMAGE --rules FILE|--project P [--piece T] [--evidence PNG]`: report per acceptance rule (value, met or not, hard or soft) and an evidence image with the measured regions; the sheet schema accepts `acceptance.rules`; exit 1 if a rule fails (FC.2).

## [0.10.0] - 2026-12-11

### Added

- `galivelop-product.json` (marketplace manifest, with `docs/icono.svg`) in the root, and the release workflow now
  attaches the source archive, the manifest and `SHA256SUMS` to each release.

- Project resources: `gimg brand resources <project> [--json]`, `gimg brand ref add|remove|inherit <project> [path]
  [--base] [--dry-run]`, `GET …/brand/resources`, `GET …/brand/resources/image?path=&from=` and
  `POST …/brand/resources/references`. The list shows what was delivered, approved, kept in the workshop, the own or
  inherited references and the chosen attempts not yet delivered; in a child, adding or removing a reference leaves the
  own list with only its own entries.

- Project resources in the web UI: the brand tab has a "Resources" subtab with a grid of what was delivered, approved,
  kept in the workshop and used as a reference, filtered by origin. A file becomes a grade reference or stops being
  one from its card or by typing its path, with a confirmation that lists what is written and, in a child project,
  warns that the inherited references are no longer used; "Back to inherited" removes the own list. A chosen attempt
  that was not delivered can be delivered from there, and an attempt can be saved as a template ("Use as layer").

- Brand sheet editing: `gimg brand edit <project> --set PATH=JSON --unset PATH [--base] [--dry-run]`, `gimg brand undo`,
  and `POST …/brand/sheet` and `…/brand/sheet/undo`. Edits by dotted path to the project's own `marca.json` with a file
  version check, inherited units filled in a child, a history of 10 copies, all-or-nothing writes and the regenerated
  `hoja.md` block of the project and its children (`brand.sheetMarkdown`, in the language it already has). `GET …/brand/sheet` adds
  `fileVersion`, `children` and `undo`.

- Brand sheet editing in the web UI: the cards of the sheet (identity, palette, registers, vetoes, piece types and
  acceptance) are edited and saved with a confirmation of the changes, and the last save can be undone.
  `GET …/brand/sheet?edit=1` adds `valid` and `errors`, so a sheet with errors can still be edited and mended.

- Web UI, linked workshop: the order of a brand piece shows a strip with its steps (Generate, Choose, the piece's
  workshop steps, Deliver) and a «Next: …» button; the workshop opens linked to that piece, shows only its steps and
  saves only its files.
- Linked workshop in the API: the order `GET` returns `steps`, `POST …/brand/matte` takes `link` and `background`
  (the piece's chroma by default), and `…/brand/save` saves only the files of the linked piece type.
- Web UI, brand grades of a project with a brand sheet: free attempts show theirs as «informative», each attempt has
  «Calculate»/«Recalculate», and the order and the orders list ask «The brand has changed. Recalculate the grades?»
  when grades are stale, listing the ones that fail.
- Web UI, orders list of a project with a brand sheet: each row says its delivery (delivered, approved, pending) and
  two new filters, «Waiting for judgement» and «In troubleshooting».
- Web UI, order view of a project with a brand sheet: a «Delivery» card with the four folders (root, `aprobadas/`,
  `pendiente/`, `descartes/`), a confirmation before replacing the delivered one («Replace the delivered one?»), the
  «View LEEME» viewer and «Approve without choosing».
- Projects with a brand sheet deliver by folders: the chosen file at the root, `aprobadas/`, `pendiente/`, `descartes/`
  and a generated `LEEME.md`; a replaced choice is kept, never overwritten. `gimg approve`, `gimg delivery sync|readme`,
  `--force` on `choose` and `undo`, the matching API routes and the `delivery.foreign_file` error (409).
- Recalculate brand grades after the sheet changes: one attempt, or the stale grades of an order or a whole project
  (`gimg attempt score`, `gimg order regrade [--order KEY PROFILE] [--check]` and the matching API routes).
- `gimg queue list --id N` (repeatable) lists only those queue entries, also with `--json`.
- Free attempts of a project with a brand sheet get an informative brand grade: it never stops a batch, adds failures,
  discards or moves delivery files.

### Fixed

- Discarding a batch of drafts, or «None is any good» on it, no longer counts as a brand failure.
- Switching an order to a free image removes `piece`, `subject`, `cleanZone` and `sheetVersion` from the order.

## [0.9.1] - 2026-12-10

### Changed

- The default README is now English (`README.md`); the Spanish one is `README.es.md` and `README.en.md` no longer
  exists. GitHub release notes put the English sections first.

### Fixed

- The serverless test UI (`gimg/ui/mock/api-mock.js`) mirrors grading and discards: grades consistent with their traits and carrying `sheetVersion`, a brand order with batches and `scoreFailed`, `POST discard-proposal`, `discardedAt` on discard and `auto-discard`.
- The worker no longer grades drafts: no grade, no batch stop, no failure and no automatic discard.
- An attempt's grade stores in `sheetVersion` the version of the brand sheet it was really graded with.
- `gimg grade --approved … --discarded …` calibrates with the project's `brand.discardBelow` and, with no grades to
  compare, says «no data» instead of giving a result.
- `brand.discardBelow` accepts 1 to 9 (the grade that stops a batch): a higher value makes the project configuration
  invalid (`project.config_invalid`, reported by `gimg doctor`) instead of being accepted; it used to allow up to 10.
- `gimg grade --ref` with a missing reference says it cannot be read (`measure.unreadable`).
- A discard reason by grade (`{trait: score}`) requires a finite numeric grade.
- Restoring a discarded attempt removes the temporary composition left in `discarded/`.
- The proposed discard can be read and applied per batch (`GET …/discard-proposal?batch=` and `POST` with `{batch}`).
- Measuring also retries reading the image size (`base=1` with a zone) if the file is being rewritten.
- Restoring a discarded attempt whose image is in neither folder gives a clear error (`order.file_missing`, 409) and
  leaves the attempt unchanged.
- UI: each batch with proposed attempts has its own «Discard the N», which discards only that batch; «None are good» is
  no longer offered in a batch failed by grade; the discards section and its cards have their own styles.

## [0.9.0] - 2026-12-06

### Added

- `gimg grade IMAGE... [--project P | --palette HEX,...] [--ref IMG]` grades 0-10 (CIEDE2000 palette, luminance,
  saturation, frame and engraving) with a breakdown and «Not measured»; `--approved DIR --discarded DIR` calibrates and
  says whether the grade separates. There is a grade only if the palette or a reference trait was measured (weight
  above 0): the frame alone does not grade. Provisional thresholds, to be calibrated.
- The worker grades every attempt of a brand order when it finishes (raw image, palette and acceptance of the project) and
  stores `score` (`value`, breakdown, `unmeasured`, `sheetVersion`) on the attempt; a grade of 9 or more stops the rest
  of its batch. Best effort: a grading failure is printed and never fails the entry.
- Discarding an attempt moves its image and raw to `discarded/` (recoverable: marking it again moves them back; the
  grade and note stay, the discard reason is removed). With a calibrated grade (`brand.gradeCalibrated`; otherwise it is only informative), a
  batch with no attempt reaching 5 adds one failure to the order (once per batch, reason `score`). The
  proposed discard (`GET`/`POST .../discard-proposal`, attempts graded under `brand.discardBelow`, 7 by default) works
  without calibration: the person decides.
- Automatic discard per project, off by default (`GET`/`POST /api/projects/{p}/auto-discard`): it only works with
  `brand.gradeCalibrated` and the switch on (by default the sheet's `acceptance.autoDiscard`). The worker then discards the brand
  attempts graded under `brand.discardBelow`, never the chosen one, without counting a "whole batch discarded" failure.
- UI for the grade: a grade chip with its breakdown on each attempt, ordering by grade, discards that leave the gallery for
  a folded «Discards» section and can be brought back («Restore», the U key, «Undo» on the notice), the proposed
  discard in the batch header and on the cards, and the automatic discard switch in Brand › Sheet.

### Fixed

- In Firefox, Enter on an attempt card opened the viewer and closed it at once.

## [0.8.1] - 2026-12-05

### Added

- `gimg brand fit`: reframes an image so the motif falls in a zone and the rest is paper with feathered edges (`--anchor`, `--min-x`/`--max-x`, `--margin`, `--paper`, `--tol`, `--feather`, `--max-scale`, `--json`).
- `gimg brand overlay`: centres one SVG over another (`--fit`, `--box`, `--recolor`, `--skip-rect`).
- `gimg brand rose`: compass rose drawn by code with a single stroke weight (`--points 4|8|16`, `--ink`, `--accent`, `--paper`, `--ticks`).
- `gimg brand trace --ink-only [--paper #HEX]`: keeps only the ink and drops the paper from the traced SVG.

### Fixed

- UI: after switching to a free image, the order page updates at once instead of when a queued image ends.
- The order list shows the configured failure limit, and an unused extension does not survive a raised limit.
- "Switch to free image" stays available, with the stored prompt, when the prompt check fails.
- "Vary" on a brand order waits for the prompt check and only queues when it passes.
- "Switch to free image" keeps the negative prompt, parameters, draft, template and model, and stays disabled while the prompt is being checked.
- In a new brand order, the profile follows the piece only after the check and no longer wipes the copied values.
- A batch failed with "other" shows the written note in its header.
- Card mode chips update when the order mode changes, and ↑/↓ in the gallery follow the rows across batch headers.
- Holding N no longer discards without a reason from the reason dialog.
- If the order fails to reload after noting a troubleshooting row, the form is removed so the row cannot be duplicated.
- `gimg order submit` (and the API) refuse an `initImage` that does not exist (`order.init_image_missing`) instead of failing at generation.
- Prompt lint: an abbreviation (`e.g.`) in the palette sentence no longer makes a missing hex be searched in earlier sentences.
- Brand orders: concurrent attempts no longer lose a mode change; the failure limit shown and applied follows `brand.failureLimit`; `gimg order fail` says when one more batch is allowed; blank `by`/`redesign` of a troubleshooting row count as absent.
- A batch that cannot be recorded in its order is no longer queued (a retry duplicated it); moving or cancelling a finished batch answers `queue.batch_not_movable` / `queue.batch_not_cancellable` instead of naming an entry.
- Troubleshooting tab and «Try a subject»: focus returns to the opener when the confirmation is cancelled, the empty
  Problem notice no longer reads «Something failed:», the row count has a singular form, `aria-live` moves to a small
  status region and the known row shows as «key @ profile».

## [0.8.0] - 2026-11-26

### Added

- Brand piece (0.8.0): orders with `mode: brand|free`, `piece`, `subject` and `cleanZone`. In brand mode the server
  assembles and checks the prompt from the sheet (422 `brand.blocked` with the errors); profile, seed, count and model
  come from the piece type. "Switch to free image" changes the mode and notes it.
- Batches: queue entries carry `batch:{id,index,size}`; move and cancel by batch (API and CLI); the gallery groups
  attempts by batch and the queue shows the groups.
- Failures and troubleshooting: "No" with a reason and "None is good" per batch, `failures` counter in `order.json`,
  block at the third failure in a row (409 `order.troubleshooting`, batches held in the queue), troubleshooting rows as
  data (`gimg brand` registry, API) that reset the counter, and "one more batch" once per failure cycle (409
  `order.extend_used`).
- Interface: Brand/Free switch in the new order and retouch panels, the checks list, the Brand/Free badge, the "Failures
  n of m" marker, the troubleshooting form and its tab under Brand, and the "failed before" notice.
- Agent task schema (`agent-task.schema.json`) fixed for the answer bodies of the forms.

### Fixed

- Brand workshop: an SVG's colours come out as `rsvg-convert` paints them, also with malformed values (skipped, no
  extra black) and huge `hsl()` hues (chroma-less grey); the cut-out tolerance rejects negative values, as `matte.py`
  does.

## [0.7.0] - 2026-11-18

### Added

- Brand sheet as data (0.7.0 step 1): `gimg/schemas/brand-sheet.schema.json`, `brand.sheet` in the project
  config (kept inside the root) and `gimg/brandsheet.py`, which resolves `extends` by registered project, derives the
  palette and the accent tones (OKLCH, 4.5:1), assembles the prompt in the sheet order and lints it.

- `gimg brand init --project P [--extends Q] [--force]` creates the sheet; `gimg brand prompt --project P --piece ID
  --subject TEXT [--clean-zone TEXT]` assembles the prompt of a piece type from its subject; `gimg brand lint --project
  P (--prompt TEXT | --file PATH) [--piece ID] [--mode brand|free]` checks a prompt against the vetoes, the words range
  and the closing. Each piece type may carry its own `closing`, `paletteSentence`, `cleanZone` (`beforeRegister` or
  `afterClosing`) and `promptWords`; a type inherited from a parent takes its profile and model from the project that
  declared it.

- Brand sheet API: `GET /api/projects/{p}/brand/sheet` (resolved sheet, with the origin of every value),
  `POST …/brand/prompt` and `POST …/brand/lint`; `GET /api/projects/{p}` adds `sheet` and `pieceTypes`. The doctor adds
  the `sheet.present`, `sheet.valid`, `sheet.extends` and `sheet.contrast` rows.

- The Portal and its four products are migrated to sheet data (`examples/portal/`, `marca.json`): `brand prompt`
  reproduces the approved Portal prompts from their subject, and `brand lint` rejects the vetoed discards by their reason.

- `gimg brand md PROJECT [--write FILE | --check FILE]` generates the `hoja.md` block (between markers, the prose is
  not touched) from the data, in `es` or `en`; optional `brand.sheetMarkdown` in the project config and the doctor row
  `sheet.markdown` (OK if the block matches the data, FAIL if it differs, has no markers or cannot be read).

- The Brand tab shows the sheet in sub-tabs `?s=hoja|probar|check|taller`: Sheet (cards with own/inherited origin),
  Try a subject (assembles and checks without queueing), Check and Pieces by type.

### Fixed

- The interface, crop and layout editors: an error on saving shows only inside the dialog (it used to come back as a
  toast on closing); "Repeat the same box on…" is disabled, with its notice, when the order's profile composes; while
  dragging the box, the preview is painted at most once per frame.
- `releases.py check` works without GraphQL (it queries the release through the REST API), also from the cloud.

## [0.6.0] - 2026-11-16

### Added

- `gimg brand trace --ink-only [--paper #hex]`: a single-ink SVG; the paper becomes transparent and the rest is one
  path with `fill="currentColor"`.
- `gimg brand overlay BASE MOTIF`: places a motif SVG over a base SVG without touching it (`--fit`, `--box x,y,w,h`,
  `--recolor #hex|currentColor`, `--skip-rect`); the motif's `id`s are prefixed so they do not clash.
- `gimg brand rose`: a compass rose drawn by code as an exact SVG (`--points 4|8|16`, one stroke width,
  `--ink`/`--accent` as hex or `currentColor` for a single ink, `--png` through rsvg-convert); with `--paper none` the hub stays an open hole (mask).
- `gimg brand fit`: reframes an image so its motif falls in a zone (`--anchor`, `--min-x`, `--max-x`); the rest is
  paper and the moved image's edges fade into it (`--feather`, `--feather-y`).
- Optional negative prompt: order field `negative` (empty or whitespace-only is the same as absent), `gimg attempt new
  --negative`, API field `negative` for new attempts, and "Negative prompt" fields in the interface (new order and
  retouch). It is passed to `sd-cli` as `--negative-prompt` and kept in the attempt and in the delivery manifest.

- `gimg crop PROJECT KEY PROFILE ATTEMPT --box x0,y0,x1,y1 [--free] [--to KEY] [--to-profile PROFILE]` and
  `POST …/attempts/{id}/crop`: crop the raw image of an attempt and store the piece as a **derived attempt**
  (`derivedFrom` points at the source and the box, to repeat it; the original is not touched). With the proportion of
  the profile locked (the default) the result is exactly its size (`crop.ratio_mismatch` if the box differs by more than
  1 %); with `--free`, the size of the box. `--to` takes the piece to another order, created if it does not exist.
  Area-average reduction and bilinear enlargement (`export.resize`).

- "Crop" in the interface (More actions of an attempt): a dialog over the raw image with one box (profile ratio or free,
  2×2 / 3×3 grid whose cells place the box, 1/10/50 px step, move/size mode, box in editable numbers, output size and a
  canvas preview) that saves a derived attempt or takes it to another order; on a crop, "Repeat the same box on…"
  another attempt of the batch. Derived attempts carry a "Crop of q…" badge.

### Changed

- `gimg brand lockup` no longer overwrites an existing file: it gives `brand.exists` unless `--force` is passed (like
  `system` and `square`).

### Fixed

- `gimg brand square --force --png`: if a PNG fails midway, the previous files stay intact (the SVG and PNGs are written
  under temporary names and renamed at the end).
- The interface: a `/api/health` answer launched before pausing or resuming the queue no longer puts the old state back.

## [0.5.0] - 2026-11-13

### Added

- `gimg measure --family NAME=#hex,#hex,...` (repeatable) splits the pixels by colour family (nearest colour, ΔE76 < 15,
  the rest as `other`), to check rules such as 60/30/10. New `families` key in the JSON and error `measure.bad_family`.
- `gimg export --crop X,Y,W,H` (box in pixels of the original, applied before `--size`, also for ICO) and
  `--anchor` (`center` by default, `top`, `bottom`, `left`, `right` or a corner such as `top-left`: where the
  proportion crop of `--size` sits). The result carries `crop` and the CLI prints it, so a crop chain stays a
  repeatable command. Errors `export.bad_crop`, `export.crop_outside` and `export.bad_anchor`.
- `gimg queue pause` and `gimg queue resume`: pausing leaves the `queue.paused` mark in the data directory; the worker
  finishes the image in progress and takes no other, `gimg serve` launches no worker meanwhile and `queue list` says
  so. On resume the service relaunches the worker at its next beat (a few seconds). While paused, what is queued does
  not keep the service alive, and `gimg queue resume` starts it again if anything is still queued. The queue drawer
  of the interface has a "Pause queue" / "Resume queue" button and the queue pill says "paused".
- `gimg brand system --margin` (free space around both lockups) and `--mono` (lockups with the one-ink emblem: the
  whole lockup in `currentColor`, as the family's sheets ask).
- Example profiles for the channels the brand sheets ask for: `lateral` 704×1344 (Windows installer), `linkedin`
  1584×396, `discord` 960×540 and `panorama` 1600×900 in `examples/tarkor/`, and `icon` 512×512 in `examples/toveriai/`.
- `gimg export IMAGE OUT`: copies a delivered PNG to lossless WebP, ICO (one PNG per side, 16 to 256) or 24-bit BMP
  without alpha (over `--background`), or to a PNG of another size; `--size` crops around the centre and scales
  down, never up. Pure-Python encoders; the delivery stays the PNG with its provenance.
- English translation of the local API: `docs/en/api.md`; the API doc test now checks both languages.
- Logo system (`gimg brand`, D37): `matte` removes the flat background of a generated emblem (`--holes` also empties
  what is enclosed), `trace` turns it into an SVG with the brand palette or in one ink, `wordmark` turns the name into
  paths with an installed font, `lockup` composes emblem and name horizontally or vertically, and `system` does it
  all in one go with its contact sheet. The name needs `rsvg-convert`; the rest, only Python.
- `gimg brand square DRAWING.svg --fill #RRGGBB --ink #RRGGBB`: the family symbol, a flat square with a 45-degree
  chamfer (28/128 by default) on the top right corner and the drawing from `trace`/`wordmark` fitted inside in one ink;
  `--png 512,128,32` also writes one PNG per side and the contrast of ink on fill is reported (warning under 4.5:1).
- "Logo system" workshop in the Brand tab: the same steps from an attempt of the project, previewed on light and
  dark, and "Save" to the project's data or to its `brand.dir` folder. New API routes:
  `GET /api/projects/{p}/brand`, `POST .../brand/matte`, `trace`, `wordmark`, `lockup` and `save`, and
  `GET .../brand/files/{name}/{file}`.
- `tileable` (`xy`, `x` or `y`) in the profile and in the order: seamless textures.
- Model `zimage-turbo-q6` (Z-Image-Turbo, Apache-2.0) in the catalogue.

### Changed

- The interface is light by default (it was dark); the dark theme stays available. Palette by roles from the r9 brand
  sheet.
- New interface fonts: Big Shoulders Display, Literata and JetBrains Mono replace Inter and Sora.
- Logo and favicon redrawn (r9 brand sheet): flat tile, light and dark lockups and line versions.
- The product's visible name is "Galivelop IG" (GVIG) in the README and in `cli.description` (D38); the repository,
  the package and the command stay `galivelop-image-generator` and `gimg`.
- `gimg brand wordmark` and `system`, and the "Logo system" workshop, space the letters 0.01 em by default (it was
  0.12), the family's tracking.

### Fixed

- `gimg work` no longer gives up when it only finds shared probes of `worker.lock` (`_single_worker` keeps waiting);
  if a probe never lets go, it fails after a few seconds with `worker.already_running` instead of spinning forever.
- The indeterminate progress bar uses `--accent`, with enough contrast on its track in the dark theme.
- When another CLI has just replaced the service with one of other code, the CLI that waited keeps it and now warns
  about it (it used to say nothing).

## [0.4.1] - 2026-11-06

### Fixed

- Two CLIs starting at once over a service of an older version sometimes kept the old one: the `worker.lock` and
  `serve.lock` probes take the shared lock and the running service is recognised by the pid in `serve.json`.
- `arrancar.sh` (and `gimg ui`) replaces the running service when its code is older, even with the same version:
  `/api/health` and `serve.json` carry `build`, a fingerprint of the code. With a job running, it only warns.

## [0.4.0] - 2026-11-05

### Added

- `releases.py`: release notes from the two CHANGELOGs and a check that the `origin/main` version has a `vX.Y.Z` tag
  and a GitHub release.
- MIT license (`LICENSE`); the catalog models keep their own licenses.
- `arrancar.sh`: opens the interface by double click or from the VS Code sandbox (sets the config and data folders).
- Interface tests in a headless Chrome (`tests/test_ui_browser.py`), without generating images; skipped without Chrome.
- Selectable templates per profile (F4b): `compose.templates`, `zone` and `textColor`; `gimg templates`,
  `--template` on `compose` and `attempt new`, API routes and a per-attempt template selector in the interface
  (also in the retouch panel). The contrast chip measures with the template's zone and text color.
- Element editor in the interface (F4c): move and resize the headline, logo and ornaments of a composed attempt with
  pointer or keyboard, live contrast chip per text element, apply, back to the template and save as a new template
  (local or project), export of local templates. `GET …/templates` lists the `elements` of each template. It replaces
  the HTML text preview.
- New order panel and F4d views in the interface (F4d): profile, prompt, count, draft, template and model (blocked
  models disabled with their reason), "copy from…", banned-word warning; a Pieces tab (the project's profiles), a
  read-only Brand tab with the `/check` result, a model selector in the retouch panel, and move up/down/top plus a
  confirmed "clear queue" in the queue drawer. `POST …/orders` and `gimg order submit` accept `model`.

## [0.3.0] - 2026-11-05

### Added

- Core (F1): registered projects (`gimg project add|remove|list`), per-profile orders with attempts, notes, states,
  choose and undo (`gimg order submit|list|show`, `gimg attempt new|mark|note`, `gimg choose`, `gimg undo`), with the
  project config and orders validated against their JSON Schema.
- Persistent queue and worker (`gimg queue list|cancel|move|clear`, `gimg work`), with limits on what is set, a
  per-attempt log with an estimate, schema errors in the queue and recovery of interrupted work.
- Delivery when an attempt is chosen: copy to the profile's target in the project, manifest, own lock and restore on
  undo (`gimg/delivery.py`). `python3 -m gimg` CLI in Spanish and English, with `--json` output.
- Real engine (F2): `SdCppEngine`, which launches `sd-cli` (stable-diffusion.cpp) as a process, with queue progress,
  preview, per-attempt log and a `gimg` chunk in the PNG; the worker kills the `sd-cli` group on SIGTERM/SIGHUP.
- Engine protections: free memory before starting (`min_free_mb`), Ollama handling (`engine.ollama`: `abort` or
  `unload`) and a watchdog for the out-of-memory driver.
- Model catalog (`gimg/models.json`) and machine profiles (`gimg/machine_profiles/steam-deck.json`, with `engine.*`),
  which resolve model and machine; `instalar.sh` installs the engine and the `installDefault` models, and
  `gimg doctor` (with `--verify`) diagnoses the environment with the fixing command.
- Drafts (`draft` in the profile and the order, `--draft`; not choosable) and img2img (`initImage`, `strength`).
- Composition (`gimg compose`, `recompose`): `text` in the order, raw and composed images (headline, logo and
  ornaments), with fonts checked by `gimg doctor`.
- Brand measurement (`gimg measure`, `--project`) with palette, signalstats, distance to the reference and WCAG
  contrast; `brand.palette` in the project; `gimg sheet` builds contact sheets.
- `examples/` with config and orders for seven projects, and a minimal style sheet per project with its template.
- Local HTTP API and service (`gimg serve`, `--detach`, `--status`, `--stop`, `--idle-min`): projects, orders,
  attempts, choose/undo, compose, measure and queue, with localhost-only access, Host/Origin/Content-Type checks and
  JSON errors in Spanish and English. Documented in `docs/api.md`.
- On-demand start of the service (`GIMG_AUTOSTART=0` turns it off) and `gimg ui`, which opens the interface.
- `GET /api/projects` adds `profiles`, `orders` and `delivered` per project; the order and the answers of
  `choose`/`undo` add `deliveredTo` (path relative to the project root).
- A test that checks every registered route appears in `docs/api.md`.

## [0.1.0] - 2026-10-25

### Added

- JSON Schemas for project config, order and machine profile.
- `steam-deck` machine profile preset.
- Minimal stdlib JSON Schema validator.
- User-facing texts in Spanish and English.
- Unit tests.
