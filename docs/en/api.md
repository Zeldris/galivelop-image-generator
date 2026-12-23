# galivelop-image-generator local API

[Español](../api.md)

HTTP API of the local service (`gvig serve`), API version **1** (`GET /api/health` → `"api": 1`). It is the same layer
as the CLI: each route calls the function that `gvig/cli.py` already calls, so the responses match those of
`--json`. Reference text; the design and decisions are in `docs/plan.md` (D17, D25, "F3 en detalle"; the plan is in
Spanish, see [`../plan.md`](../plan.md)).

The doc is checked by `tests/test_api_doc.py`: every route registered in `gvig/server.py` has its section here.

## Startup

| Command | What it does |
|---|---|
| `gvig serve` | Service in the foreground on `127.0.0.1:8737` (Ctrl-C stops it). `--port N`, `--idle-min N` |
| `gvig serve --detach` | Starts it in the background, waits for `health` up to 5 s and prints the URL (`--json`: the state) |
| `gvig serve --status` / `--stop` | Says whether it is running / stops it (SIGTERM; does not cut a generation in progress) |
| `gvig ui [--no-browser]` | Starts the service if needed and opens the interface in the browser; always prints the URL |

- **Port:** `--port`, else `GVIG_PORT`, else `"serve": {"port"}` in `<config>/config.json`, else **8737**. If it is
  taken, error `serve.port_busy` (no other port is tried). It always listens on `127.0.0.1` only.
- **`gvig --json serve --status`** prints the `gvig.status/1` contract (additive): `{"schema": "gvig.status/1",
  "running": bool, "engine", "worker": bool, "paused": bool, "job", "model"}` and, while it runs, the keys of
  `serve.json` (`pid`, `port`, `url`, `version`, `build`, `startedAt`). `engine`, `job` and `model` are those of
  [`GET /api/health`](#get-apihealth); stopped, or with no answer from `health` within 1 s: `running: false`, `engine`,
  `job` and `model` set to `null`, `worker` and `paused` to `false`. It exits with 1 if the service is not running.
  Without `--json`, one line with the URL, another with the model in memory if there is one, and another with the entry
  being drawn or what it waits for.
- **One instance:** `<data>/serve.lock`; the state lives in `<data>/serve.json` (`pid`, `port`, `url`, `version`,
  `build`, `startedAt`) and the log in `<data>/serve.log`.
- **On-demand start:** `gvig ui`, `gvig order submit` and `gvig attempt new` start the service if it is not running.
  `GVIG_AUTOSTART=0` (also `false`, `no`, `off`, case-insensitive) turns it off.
- **Inactivity:** it stops by itself after 15 min with no requests, no worker and no `queued`/`running` entries
  (`--idle-min`, `"serve": {"idleMinutes"}`; `0` = never).
- **Worker:** the service does not generate: it launches `gvig work` as a separate process, unless the queue is paused, when there are entries in the
  queue.

The examples use `B=http://127.0.0.1:8737`.

## Conventions

- **Prefix** `/api`. `{p}` is the project, `{profile}` the profile, `{key}` the order key in **a single segment**:
  the `/` of `fauna/lobo` is encoded `%2F` (`fauna%2Flobo`). `{id}` is the attempt number.
- **Bodies** are JSON, an object in every route that writes (`{}` is valid). An unexpected field gives `api.bad_param`.
- **Responses** are JSON except images (`image/png`), the log (`text/plain`) and SVGs (`image/svg+xml`). Those under
  `/api` carry `Cache-Control: no-store`; attempt images carry `private, no-cache` with `ETag` and `304` on
  `If-None-Match`.
- **Project paths** never come out as absolute paths: images are requested by attempt id, and `deliveredTo` is relative
  to the project root.

## Security

Before touching anything, on every request and in this order:

1. **Host:** `127.0.0.1:<port>` or `localhost:<port>`; otherwise 403 `api.bad_host` (stops *DNS rebinding*).
2. **Origin:** if present, `http://127.0.0.1:<port>` or `http://localhost:<port>`; otherwise 403 `api.bad_origin`.
   Without `Origin` it is accepted (CLI, `curl`, other programs). `Sec-Fetch-Site`, if present, must be `same-origin` or
   `none`.
3. **Methods:** only `GET`, `POST` and `PUT`; the rest (`OPTIONS` too) give 405 `api.method_not_allowed`.
4. **Content-Type:** `POST` and `PUT` require `Content-Type: application/json` (415 `api.content_type`),
   `Content-Length` (411 `api.length_required`) of up to 1 MiB (413 `api.body_too_large`) and a JSON object (400
   `api.bad_json`). That is why a form on another website cannot write.
5. **No CORS:** no `Access-Control-*` header is sent; another origin cannot read the responses.

A segment with `..`, `\`, NUL or empty gives 404 without reaching the disk. All responses carry `X-Content-Type-Options:
nosniff`, `Referrer-Policy: no-referrer` and `Cross-Origin-Resource-Policy: same-origin`. There is no access token.

## Errors and language

Every error response is:

```json
{"error": {"code": "order.unknown", "params": {"key": "x", "profile": "banner"}, "message": "…", "errors": ["…"]}}
```

`code` and `params` are those of the `GvigError`; `message` is in the language of the request; `errors` (optional) are
the schema lines when the order does not validate. Language: `?lang=es|en`, else the first supported one in
`Accept-Language`, else the system's. Statuses: 400 malformed request or invalid value (`api.bad_json`,
`api.bad_param`, `*.invalid`, `limit.*`, `path.*`, `key.*`); 403 Host or Origin; 404 `project.unknown`,
`order.unknown`, `order.profile_unknown`, `order.attempt_unknown`, `order.batch_unknown`, `queue.unknown`, `queue.batch_not_found`, `api.not_found`; 405, 411, 413, 415
as above; 409 state that does not allow it (`compose.template_exists`, `order.choose_*`, `order.undo_*`,
`order.history_empty`, `order.troubleshooting`, `order.batch_failed`, `order.not_blocked`, `order.extend_pending`, `order.extend_used`, `brand.missing_piece`, `brand.exists`, `queue.not_cancellable`, `queue.not_movable`, `queue.batch_not_cancellable`, `queue.batch_not_movable`, `compose.busy`, `measure.busy`,
`api.heavy_busy`, `delivery.target_taken`, `delivery.foreign_file`, `grade.not_gradable`, `grade.no_score`, `app.not_installed`, `app.busy`); 422 the brand sheet does not allow building it (`brand.blocked`, `brand.no_sheet` and the `brandsheet.*` codes about the sheet's content); 500 server-side failures (`api.unexpected` carries `"message":
"Type: text"`). The texts of all codes: `GET /api/locales/{lang}`.

## Routes

### GET /api/health

Service status. Response: `{"ok": true, "api": 1, "version", "build", "pid", "port", "engine", "worker": bool, "paused": bool, "job", "model"}`. `paused` is `true` while the queue is paused (`gvig queue pause`).
`engine` is the engine provider (`"sd-cli"`…) or `null` if it does not load.

- `job`: the entry the live worker is drawing, or `null` with no worker or no `running` entry:
  `{"id": int, "project": str, "order": str (the order key), "batch": {"index": int (from 1), "size": int} | null
  (no batch), "since": str (ISO, `startedAt`) | null, "waiting": "memoryWait" | "gpuWait" | "ollamaWait" | null (what
  it waits for before drawing), "progress": {"step", "steps", "etaS"} | null}`.
- `model`: `{"name": str (`params.model`), "memoryBytes": null}` (the engine does not know how much it takes) or `null`
  with no `job`, while `job.waiting` is not `null` (nothing is loaded yet) or if the entry names no model.
- The read takes no queue lock, does not recover the queue and writes nothing: it reads `queue.json` as it is (its
  writes are atomic); an unreadable `queue.json` gives `job` and `model` as `null`. New keys are added without removing
  any.

`build` is a fingerprint of the code the service is running, taken from the paths and contents of the `.py` and `.json`
files of `gvig`, excluding `gvig/ui/` (the interface is read from disk on every request). Two copies of the same code
give the same fingerprint. With the same version and different code (after a `git pull`), `gvig ui` (`arrancar.sh`)
stops the old service and starts a new one, unless a worker is alive.

```sh
curl -s $B/api/health
```

### GET /api/locales/{lang}

The texts (errors and interface) of `es` or `en`, as they are in `gvig/locales/<lang>.json`. Error: `api.not_found`.

```sh
curl -s $B/api/locales/es
```

### GET /api/projects

Registered projects. Response: `[{"name", "root", "ok", "profiles": [name], "orders": n, "delivered": n,
"error"?}]`; `delivered` counts the orders with a chosen attempt. A project whose configuration does not load comes out
with `"ok": false`, `error` and the counters at zero: it does not break the list.

```sh
curl -s $B/api/projects
```

### GET /api/projects/{p}

`{"name", "root", "config", "sheet", "pieceTypes"}` (profiles, `compose`, `brand`). `sheet`: `{"present", "valid", "version", "path", "extends": [..], "errors": [..]}` (no sheet: `present: false` and `pieceTypes: []`, no error); `pieceTypes`: `[{"id", "label", "profile", "register", "chroma", "seed", "count", "workshop", "profileProject", ..}]` (`profileProject`: the project whose `profiles` holds that profile; an inherited type uses the one of the project that declared it, never a same-named profile of the child). Errors: `project.*`.

```sh
curl -s $B/api/projects/mi-proyecto
```

### GET /api/projects/{p}/orders

The project's orders, like `order list --json`. Query: `profile=<profile>`, `chosen=true|false`. Errors:
`order.profile_unknown`, `api.bad_param`.

```sh
curl -s "$B/api/projects/mi-proyecto/orders?profile=banner&chosen=false"
```

### POST /api/projects/{p}/orders

Creates an order (the JSON of `order.schema.json`, with its `count`) and enqueues the attempts; `"draft": true` requests
them as drafts. `"template"` (optional, not saved in the order): id of the composition template for the attempts
(`gvig order submit --template`); it is validated before saving and before enqueuing anything. `"model"` (optional,
also not saved in the order): model for the attempts (`gvig order submit --model`); if it is not in the catalog,
`model.unknown` and nothing is saved; a value that is not text, `api.bad_param`. Each queue entry carries `position`
(the worker serves the queue from lowest to highest; `POST /api/queue/{id}/move` changes it). Response 201: `{"order",
"entries", "estimateMs"}`. Errors: `order.invalid` (with `errors`), `limit.*`, `key.*`, `order.init_image_missing` (`initImage` is not a file of the project), `order.profile_unknown`,
`compose.template_unknown` (400).

Brand mode (0.8.0): `"mode": "brand"` (absent or `"free"` is the usual order) with `"piece"` (a piece type of the sheet),
`"subject"` (not blank, up to 4000 characters) and `"cleanZone"` (optional). The sheet builds the prompt (`brand/prompt`)
and it is stored in `order.prompt`; the profile comes from the piece (a different one is `order.profile_mismatch`; if
missing it is filled in) and `seed`, `count` and the model come from the piece when the body does not give them. The
profile `style` is not appended. The order stores `mode`, `piece`, `subject`, `cleanZone` and `sheetVersion`; each
attempt and queue entry stores `mode` and (in brand mode) `sheetVersion` (older ones read as `free`). `sheetVersion` and
`modeChanges` in the body are ignored. 400 errors: `order.piece_required`, `order.subject_required`, `order.brand_prompt`
(no `prompt` in brand mode), `order.profile_mismatch`, `brandsheet.unknown_piece`; 422: `brand.no_sheet` (the project has
no sheet), `brand.blocked` (the sheet lint fails: `errors` carries the failing checks) and the `brandsheet.*` codes of a
broken sheet. With a valid sheet the response also carries `checks` (the lint: warnings in brand mode; in a free order
every problem is a warning and it never blocks); without a sheet there is no `checks`.

```sh
curl -s -X POST -H 'Content-Type: application/json' $B/api/projects/mi-proyecto/orders \
  -d '{"key":"fauna/lobo","profile":"banner","prompt":"un lobo en la nieve","count":2}'
```

### GET /api/projects/{p}/orders/{profile}/{key}

The order with its attempts, like `order show --json`, plus `deliveredTo`: path of the delivered file relative to the
project root, or `null` if there is no chosen attempt. On a brand order (`order.json` stores `failures: {count, limit, reasons}` and
`troubleshooting: {rows, extendPending, extensions}`; an old one without them is fine) the response carries `failures` (always, with `count: 0` and
by default; `limit` is the project's current `brand.failureLimit`, 3 without it, not the stored one) and `troubleshooting: {"state": "open|blocked|extended", "extensionUsed"?, "row"?}` (`row`: the latest row). Error: `order.unknown`.

A brand order whose `piece` is a piece type of the resolved sheet also carries `steps` (linked workshop; otherwise, or
if the sheet cannot be resolved, the field is absent): `[{"id", "state", "reason"?, "attempt"?, "name"?}]`, in this order:
`generate`, `choose`, the type's `workshop` steps (`crop`, `matte`, `trace`, in the sheet's order) and `deliver`.
`state` is `done` (there is evidence: an attempt with an image; there is a chosen one; the chosen one is a crop; a
workshop draft linked to the chosen one has `emblema-alpha.png`, for `matte`, or `emblema.svg` and `emblema-mono.svg`,
for `trace`; the chosen one is at the delivery root), `current`
(the first not done) or `blocked` (the later ones). `deliver` depends only on `choose`: with the chosen one undelivered it
is `current` even if a workshop step is missing. `reason` (only on `blocked`) is `{"key", "params"}`, an i18n key:
`steps.after_<missing step>`. `attempt` is the attempt it acts on (the chosen one) and `name`, on the workshop steps, the
slug proposed for the brand: that of the draft already linked to this profile and key (the chosen one's first) and,
without one, that of the last segment of the key; if a draft unrelated to the order holds that slug, `<segment>-<profile>`,
`<segment>-<profile>-2`... (60 characters at most). No `href` is sent: the interface builds it.

```sh
curl -s $B/api/projects/mi-proyecto/orders/banner/fauna%2Flobo
```

### PUT /api/projects/{p}/orders/{profile}/{key}/text

Replaces the order's texts. Body: `{"text": {"title": "…"}}` (`{}` clears them). Response: the order. Errors:
`order.text_unknown_field`, `order.invalid`, `api.bad_param`.

```sh
curl -s -X PUT -H 'Content-Type: application/json' $B/api/projects/mi-proyecto/orders/og/fauna%2Flobo/text \
  -d '{"text":{"title":"El lobo"}}'
```

### POST /api/projects/{p}/orders/{profile}/{key}/attempts

More attempts (another seed, a prompt tweak, several in a row, draft). Body, all optional: `{"count", "seed",
"prompt", "negative", "steps", "cfg", "sampler", "draft", "template", "model", "subject", "cleanZone", "mode"}` (`negative`: a retouched negative prompt; `""` removes it; `template`: id of a template from
`GET …/profiles/{profile}/templates`, the one for the new attempts; without it, `default`; `model`: id from
`GET /api/models` that replaces the profile's in these attempts, like `gvig attempt new --model`). Response 202:
`{"entries", "estimateMs"}`; each entry carries its `template`. Errors: `order.count_invalid`,
`order.prompt_too_long`, `limit.*`, `order.unknown`, `compose.template_unknown` (400, before enqueuing anything),
`model.unknown` (400), `limit.steps` if the model does not fit the machine profile.

On a brand-mode order, `subject` and `cleanZone` (`""` removes it) rebuild the prompt with the current sheet and lint it
(`brand.blocked`, 422, the order stays untouched); without them it is rebuilt from the stored ones. The order's
`subject`, `cleanZone`, `prompt` and `sheetVersion` are updated. A `prompt` on a brand order is `order.brand_prompt`,
unless sent with `"mode": "free"` («switch to free image»): the order becomes free with that prompt (the profile `style`
is appended as usual) and the change is recorded in `modeChanges: [{"from", "to", "at"}]`; the order loses `piece`,
`subject`, `cleanZone` and `sheetVersion` (its attempts keep theirs); `mode: "free"` without
`prompt`, or with `subject` or `cleanZone`, is `order.mode_conflict`. On a free order, `subject`, `cleanZone` or
`mode: "brand"` are `order.not_brand` (free to brand does not exist here). The response carries `checks` like order
creation.

A brand order with as many failures in a row as its limit is in troubleshooting: `order.troubleshooting` (409, with `count` and `limit`; also when
the order is submitted again, even with another subject) until a troubleshooting row, a switch to free or `…/troubleshooting/extend`.
Its entries already queued are held (`held`, in `GET /api/queue`) and the worker does not start them; changing the subject of an order
that is not blocked puts the counter to zero.

```sh
curl -s -X POST -H 'Content-Type: application/json' \
  $B/api/projects/mi-proyecto/orders/banner/fauna%2Flobo/attempts -d '{"count":2,"seed":7}'
```

### POST /api/projects/{p}/orders/{profile}/{key}/attempts/{id}/mark

Marks an attempt. Body: `{"state": "new|candidate|discarded", "reason"?: {"trait", "text"?}}`. `reason` is the "No" with a reason
(only with `discarded`; a trait of the sheet, or `other` with `text`) and is stored in the attempt. A discarded attempt carries
`discardedAt`, removed when it leaves `discarded`. When every attempt of a brand batch is
discarded (the batch has its `size` attempts: a cancelled entry or one the engine failed does not make one) the batch fails: one failure in
`failures`, with the last one's reason. Response: the attempt. Errors: `order.reason_invalid` (400),
`order.state_invalid`, `order.discard_chosen` (409), `order.file_missing` (409, leaving `discarded` with its image in neither `attempts/` nor `discarded/`), `order.attempt_unknown`.

```sh
curl -s -X POST -H 'Content-Type: application/json' \
  $B/api/projects/mi-proyecto/orders/banner/fauna%2Flobo/attempts/1/mark -d '{"state":"candidate"}'
```

### POST /api/projects/{p}/orders/{profile}/{key}/batches/{id}/fail

"None is good": batch `id` (its first queue entry's, the one in `order.json` `batches`) of a brand order failed. It discards its
attempts (not the chosen one: `order.discard_chosen`), marks the batch `failed` with its `reason` and adds one failure to the order. Body:
`{"reason": {"trait": "<trait of the sheet or other>", "text": "note"}}` (`other` needs `text`; the traits are those of the
sheet's `acceptance.traits` and `acceptance.unmeasured`). Response: `{"failures": {"count", "limit", "reasons"},
"troubleshooting": {"state", "row?"}}`. Only brand orders count: the failure by hand adds and so does, with a calibrated grade, a batch with no attempt reaching 5; a technical failure of the
engine or a cancellation does not. The counter is per order and reaches its limit (3; `brand.failureLimit` in the project config changes it) and the
order is then in troubleshooting; an attempt scoring 5 or more, a new subject or a troubleshooting row put it back to
zero. Errors: `order.reason_invalid` (400), `order.not_brand` (400), `order.batch_unknown` (404), `order.batch_failed` (409, the
batch already counts), `order.discard_chosen` (409). CLI: `gvig order fail <project> <key> <profile> <batch> --reason TRAIT [--note TEXT]`.
A batch of drafts is only discarded: it is not marked `failed` and adds no failure, nor does discarding its attempts one by one.
Failure by grade: only with `brand.gradeCalibrated: true` (uncalibrated, a low grade is informative), an attempt graded under 5 adds one failure if no attempt of its batch reaches 5 (once per batch, reason `score`); an attempt of 5 or more that comes later in the batch takes it back and puts the counter to zero. Entries of that batch still in the queue are not cancelled by it (`POST /api/queue/batches/{id}/cancel`) and, when that failure is the one reaching the limit, they are still generated.

```sh
curl -s -X POST -H 'Content-Type: application/json' \
  $B/api/projects/mi-proyecto/orders/banner/fauna%2Flobo/batches/3/fail -d '{"reason":{"trait":"horizon"}}'
```

### GET /api/projects/{p}/orders/{profile}/{key}/discard-proposal

The proposed discard ("Discard the N"): `{"enabled", "below", "attempts": [{"id", "score"}]}`. It only applies to brand orders
(`enabled: false`, `attempts: []` on others) and needs no calibration: the person decides (only the automatic discard waits for
`brand.gradeCalibrated`, set after seeing `separates: yes` in `gvig grade`). It lists the attempts with a grade under `below` (7, or
`brand.discardBelow`) that are neither discarded nor the chosen one. With `?batch=<n>` (the batch, its first entry's id), only that batch's; without it, every batch's, and a batch with no attempts gives `attempts: []`. It changes nothing. Errors: `api.bad_param` (400, `batch` is not a non-negative integer), `project.unknown`, `order.unknown`.

```sh
curl -s $B/api/projects/mi-proyecto/orders/banner/fauna%2Flobo/discard-proposal
```

### POST /api/projects/{p}/orders/{profile}/{key}/discard-proposal

Applies the proposed discard: marks the attempts of `GET` as discarded (with reason `{"trait": "score", "text": "<grade>"}`) and
returns what `GET` gives with what was discarded. With the proposal off it does nothing (`attempts: []`). Body: `{}` (every batch) or `{"batch": <n>}` (only that batch, as `GET`'s `?batch=`; `api.bad_param`, 400, if not an integer). Discarding moves the
attempt's image (and the raw one) from `attempts/` to the order's `discarded/`; marking it `new` or `candidate` again puts it back.

```sh
curl -s -X POST -H 'Content-Type: application/json' \
  $B/api/projects/mi-proyecto/orders/banner/fauna%2Flobo/discard-proposal -d '{}'
```

### POST /api/projects/{p}/orders/{profile}/{key}/attempts/{id}/score

Recalculates the brand grade of one attempt against the current sheet and returns the attempt. Body: `{}`. Only `score` changes: no
state change, discard, failure or batch stop. One heavy task at a time (409 `api.heavy_busy`). Errors: `grade.not_gradable` (409:
a draft, or a free image of a project without a sheet), `grade.no_score` (409: no palette or references to compare with),
`measure.*`, `order.*`, `brandsheet.*`.

```sh
curl -s -X POST -H 'Content-Type: application/json' \
  $B/api/projects/my-project/orders/banner/fauna%2Flobo/attempts/1/score -d '{}'
```

### GET /api/projects/{p}/orders/{profile}/{key}/scores

The stale grades of the order (calculated with another version of the sheet): `{"stale": [{"key", "profile", "id"}]}`. Empty
without a brand sheet.

```sh
curl -s $B/api/projects/my-project/orders/banner/fauna%2Flobo/scores
```

### POST /api/projects/{p}/orders/{profile}/{key}/scores

Recalculates the stale grades of the order, one by one. Body: `{}`. Answer: `{"recalculated": [{"key", "profile", "id"}],
"failed": [{"key", "profile", "id", "error": {"code", "message", "params"}}]}`; the failed ones stay stale. With the heavy slot
taken, 409 `api.heavy_busy`: what was recalculated is stored and asking again goes on with the rest.

```sh
curl -s -X POST -H 'Content-Type: application/json' \
  $B/api/projects/my-project/orders/banner/fauna%2Flobo/scores -d '{}'
```

### GET /api/projects/{p}/scores

As for the order, for every order of the project.

```sh
curl -s $B/api/projects/my-project/scores
```

### POST /api/projects/{p}/scores

As for the order, for every order of the project.

```sh
curl -s -X POST -H 'Content-Type: application/json' $B/api/projects/my-project/scores -d '{}'
```

### GET /api/projects/{p}/auto-discard

The project's automatic discard: `{"enabled", "calibrated", "below"}`. `enabled` is what the worker obeys: it is `true` only with
the grade calibrated (`brand.gradeCalibrated: true`) **and** the switch on. gvig keeps the switch in its own data
(`<data>/projects/<p>/settings.json`, never in the configuration or the sheet); while it has never been toggled, the sheet's
`acceptance.autoDiscard` applies. `below` is the threshold (7, or `brand.discardBelow`). When on, the worker discards every brand
attempt graded under `below` (reason `{"trait": "score", "text": "<grade>"}`), never the chosen one; an automatic discard does not
count as a "whole batch discarded" (the failure by grade of a batch with no attempt reaching 5 still counts). Errors: `project.unknown`.

```sh
curl -s $B/api/projects/mi-proyecto/auto-discard
```

### POST /api/projects/{p}/auto-discard

Switches it on or off. Body: `{"enabled": true|false}`. Response: that of `GET`. Errors: `brand.not_calibrated` (409, switching it
on without a calibrated grade; switching it off is always accepted), `api.bad_param`, `project.unknown`.

```sh
curl -s -X POST -H 'Content-Type: application/json' \
  $B/api/projects/mi-proyecto/auto-discard -d '{"enabled":true}'
```

### POST /api/projects/{p}/orders/{profile}/{key}/troubleshooting/extend

"One more batch" for an order in troubleshooting: the next call to `attempts` (or order submit) is accepted although the order is
blocked. The entries of that batch carry `extended: true` (they are not held) and the extension is noted in `order.json`
`troubleshooting.extensions` (`{at, batch}`); when the batch ends, the order is still blocked if the counter did not go down.
Only one per failure cycle (the cycle ends when the counter goes back to zero); meanwhile `troubleshooting` carries
`extensionUsed: true`. Body: `{}`. Response: `{"failures", "troubleshooting"}` (`state: "extended"`). Errors:
`order.not_blocked` (409), `order.extend_pending` (409, one is already waiting), `order.extend_used` (409, already used
in this cycle). CLI: `gvig troubleshoot extend <project> <key> <profile>`.

```sh
curl -s -X POST -H 'Content-Type: application/json' \
  $B/api/projects/mi-proyecto/orders/banner/fauna%2Flobo/troubleshooting/extend -d '{}'
```

### GET /api/projects/{p}/troubleshooting

The troubleshooting rows of every order of the project, oldest first: `[{"piece", "key", "profile", "problem", "attempts": [..],
"redesign", "terms": [..], "at", "by"}]`. Errors: `project.unknown`. CLI: `gvig troubleshoot list <project>`.

```sh
curl -s $B/api/projects/mi-proyecto/troubleshooting
```

### POST /api/projects/{p}/troubleshooting

Writes a row in the order named by `key` + `profile`. Body: `{"key", "profile", "problem", "attempts"?: [ids], "redesign"?,
"terms"?: [..], "by"?}` (`by` defaults to `person`). Response 201: the row. It puts the order's failure counter to zero, which
releases what the queue held, and gvig generates the Markdown (`brand.troubleshootingMarkdown` of the project, relative to its root;
without it, `troubleshooting.md` in the project's data folder). Errors: `api.bad_param` (400), `order.unknown` (404), `order.not_brand`
(400), `order.attempt_unknown` (404). CLI: `gvig troubleshoot add <project> <key> <profile> --problem TEXT [--attempt N]
[--redesign TEXT] [--term T] [--by NAME]`.

```sh
curl -s -X POST -H 'Content-Type: application/json' $B/api/projects/mi-proyecto/troubleshooting \
  -d '{"key":"fauna/lobo","profile":"banner","problem":"the islet comes out flat","attempts":[1,2],"terms":["islet"]}'
```

### POST /api/projects/{p}/orders/{profile}/{key}/attempts/{id}/note

The attempt's note. Body: `{"text": "…"}`. Response: the attempt. Error: `order.note_invalid`.

```sh
curl -s -X POST -H 'Content-Type: application/json' \
  $B/api/projects/mi-proyecto/orders/banner/fauna%2Flobo/attempts/1/note -d '{"text":"buenas alas"}'
```

### POST /api/projects/{p}/orders/{profile}/{key}/choose

Chooses an attempt and delivers its PNG and the manifest to the project. Body: `{"attempt": <id>}` (integer). Response:
`{"old", "new", "deliveredTo"}`; `deliveredTo` is relative to the project root. Errors: `order.choose_*` (409),
`delivery.*`, `order.attempt_unknown`.

```sh
curl -s -X POST -H 'Content-Type: application/json' \
  $B/api/projects/mi-proyecto/orders/banner/fauna%2Flobo/choose -d '{"attempt":1}'
```

### POST /api/projects/{p}/orders/{profile}/{key}/undo

Goes back to the previous chosen attempt (or to none, and then withdraws what was delivered). Body: `{}`. Response:
`{"old", "new", "deliveredTo"}` (`null` if there is no chosen attempt any more). Errors: `order.history_empty`,
`order.undo_*` (409).

```sh
curl -s -X POST -H 'Content-Type: application/json' \
  $B/api/projects/mi-proyecto/orders/banner/fauna%2Flobo/undo -d '{}'
```

### POST /api/projects/{p}/orders/{profile}/{key}/attempts/{id}/approve

"Approve without choosing": copies the attempt (neither discarded nor a draft) to `aprobadas/` without touching the root
and records it on the attempt (`approved`). Projects with a brand sheet only (`brand.no_sheet`, 422). Body: `{}` or
`{"force": true}`. Reply: the attempt.

```sh
curl -s -X POST -H 'Content-Type: application/json' \
  $B/api/projects/my-project/orders/banner/fauna%2Flobo/attempts/1/approve -d '{}'
```

### GET /api/projects/{p}/orders/{profile}/{key}/delivery/readme

`{"path", "text"}` of the `LEEME.md` of the order's delivery folder (`text` is empty if nothing was delivered yet).
Projects with a brand sheet only.

```sh
curl -s $B/api/projects/my-project/orders/banner/fauna%2Flobo/delivery/readme
```

**Delivery by folders** (projects with a brand sheet, their free orders too): the base folder is
`pieceTypes.<piece>.delivery` (brand order whose piece declares it) or `delivery.dir`; the chosen file goes at its root,
and `aprobadas/`, `pendiente/`, `descartes/` (files `<name>-q<attempt>.png`) and `LEEME.md` are shared by all pieces.
`svg/` stays unused: gvig has no SVG of an attempt. `choose` and `undo` add `replaced` (`{"attempt", "movedTo"}` or
`null`) and take `"force": true`: without it, a delivery file gvig did not put there or that was changed by hand is
`delivery.foreign_file` (409) and nothing is touched; with it a copy is kept in `aprobadas/` (`LEEME.md`, next to it as
`.bak`). The manifest records the hash of every delivered file in `files`. The order `GET` adds `delivery: {root,
approved, pending, discards, svg, paths}` (relative to the project root). Marking, discarding and failing a batch update
the folders; if that fails the change stands and the reply carries `deliveryError`.

On the CLI: `gvig choose|undo … [--force]`, `gvig approve <project> <key> <profile> <attempt> [--force]`,
`gvig delivery sync|readme <project> <key> <profile>`.

### POST /api/projects/{p}/orders/{profile}/{key}/attempts/{id}/compose

Recomposes the text and the logo over the attempt (needs ffmpeg and rsvg-convert). Optional body: `{"text": {"campo":
"valor"}, "template": "id", "layout": {"title": {"x", "y", "w", "h"}}}`. With `template` it composes with that template
and the attempt keeps it (`compose.templateId`); without it, with the one it already had (else `default`). `layout`
moves the template's elements (`id="gvig-<name>"` with `data-gvig-box`), in whole pixels of the target, and the attempt
keeps it (`compose.layout`, only what was moved); `{}` goes back to the template, and without `layout` the attempt's own
is kept unless the template changes (then it is emptied). `compose.contrast` stores the contrast of each text over the
base image. Response: the attempt (with `delivered` if it is the chosen one). Only one heavy task at a time: the second
waits up to 60 s and gives 409 `api.heavy_busy`. Errors: `compose.busy` (409), `compose.template_unknown` (400; a stored
`templateId` that no longer exists also fails, without switching to another), `compose.element_unknown`,
`compose.bad_layout`, `compose.bad_element` (400, before changing anything if the `layout` comes in the request),
`compose.*`.

```sh
curl -s -X POST -H 'Content-Type: application/json' \
  $B/api/projects/mi-proyecto/orders/og/fauna%2Flobo/attempts/1/compose -d '{"text":{"title":"El lobo"}}'
```

### POST /api/projects/{p}/orders/{profile}/{key}/attempts/{id}/crop

Crops the attempt with a box and stores the piece as a **derived attempt**; the original is not touched. Body: `{"box":
[x0, y0, x1, y1], "lockRatio": true, "to": {"profile": "p", "key": "k"}}`. `box` is four integers in pixels of the raw
image of the attempt (`x1` and `y1` are not included); `lockRatio` (default `true`) requires the box to have the
proportion of the destination profile (1 % tolerance) and gives exactly its `width`x`height`; with `false` the derived
attempt has the size of the box, without resampling. Reducing averages the area, enlarging is bilinear. `to` (optional)
takes the piece to another order of the project; if it does not exist it is created with the `prompt` of the source
order, and the profile must exist. The derived attempt is in state `new`, with `image` `attempts/<id>.png`, the seed,
prompt, `params` (with the new `width` and `height`), references, negative and draft of the source, and `derivedFrom`:
`{"profile", "key", "attempt", "box", "lockRatio"}`; it is chosen with `choose` like any other. Response: `{"attempt":
{…}, "profile": "p", "key": "k", "created": false}` (`created` is `true` if the destination order was new). One heavy
task at a time: the second waits up to 60 s and gets 409 `api.heavy_busy`. Errors: `crop.bad_box` (400: not four
integers, or the box has no area), `crop.outside` (400: it leaves the image), `crop.ratio_mismatch` (400), `crop.compose_unsupported` (400: the destination profile composes),
`crop.bad_target` (400), `order.unknown` and `order.attempt_unknown` (404), `order.profile_unknown` (404, the
destination's too).

```sh
curl -s -X POST -H 'Content-Type: application/json' \
  $B/api/projects/my-project/orders/portada/fauna%2Flobo/attempts/1/crop -d '{"box":[0,64,1536,928]}'
```

### GET /api/projects/{p}/orders/{profile}/{key}/attempts/{id}/image

The attempt's PNG; `?raw=1` gives the raw image (without composition). With `ETag`: `If-None-Match` returns 304. Error:
`api.not_found`.

```sh
curl -s -o intento.png "$B/api/projects/mi-proyecto/orders/banner/fauna%2Flobo/attempts/1/image?raw=1"
```

### GET /api/projects/{p}/orders/{profile}/{key}/attempts/{id}/log

`text/plain` of the attempt's log. Error: `api.not_found`.

```sh
curl -s $B/api/projects/mi-proyecto/orders/banner/fauna%2Flobo/attempts/1/log
```

### GET /api/projects/{p}/orders/{profile}/{key}/attempts/{id}/measure

Measures the attempt's image like `gvig measure --json`, with the `brand` palette. Query: `raw=1` (the raw one, as is)
or `base=1` (the base image: the raw one taken to the target size, without the layer; with `zone` in pixels of the
target, which is taken to the raw one with `compose.zone_to_raw`, and the response repeats that `zone`), and together
`zone=x,y,w,h` and `text=%23RRGGBB`. `raw=1` and `base=1` do not go together (`api.bad_param`). One heavy task at a time
(409 `api.heavy_busy`). Errors: `measure.*`, `api.bad_param`.

```sh
curl -s "$B/api/projects/mi-proyecto/orders/og/fauna%2Flobo/attempts/1/measure?zone=40,40,600,120&text=%23FFFFFF"
```

### GET /api/projects/{p}/profiles/{profile}/templates

The profile's composition templates: `[{"id", "template", "logo", "fields", "zone"?, "textColor"?, "source",
"default"}]`, `default` first and the rest by id (`logo` and `zone`/`textColor` inherited as `compose.effective` says).
`source` says where it comes from: `config` (`compose.templates`), `project` (`<compose.templatesDir>/<profile>/`) or
`local` (`<data>/projects/<p>/templates/<profile>/`); an id repeated across sources takes the first one's. A profile
without `compose` gives `[]`. Each entry also carries `"elements"`: what `compose.elements` reads in its SVG
(`[{"id", "kind": "text|logo|ornament", "box": {x, y, w, h}, "color"?}]`), `[]` if the `viewBox` is not the target's, if
there are no elements or if the SVG cannot be read (the rest of the list comes out the same). It is the same list as
`gvig templates --json`. Whether the profile allows saving into the project is stated by `compose.templatesDir` in the
configuration (`GET /api/projects/{p}`). Error: `order.profile_unknown`.

```sh
curl -s $B/api/projects/mi-proyecto/profiles/og/templates
```

### POST /api/projects/{p}/profiles/{profile}/templates

Saves as a new template the one from an attempt with its `layout` applied and the gaps left unfilled. Body: `{"from":
{"key": "<order>", "attempt": <id>}, "name": "<new id>", "dest": "local|project"}` (`dest` defaults to `local`).
`local` writes `<data>/projects/<p>/templates/<profile>/<name>.svg`; `project`,
`<compose.templatesDir>/<profile>/<name>.svg` inside the project. Next to it goes `<name>.json` with `base` (the source
template) and what is inherited (`logo`, `fields`, `zone`, `textColor`). Response 201: the new entry of the template
list. It never overwrites. Errors: `compose.template_exists` (409, the name already exists in any source),
`compose.templates_dir_missing` (400, `project` without `templatesDir`), `compose.bad_name`, `compose.bad_dest`,
`compose.element_unknown`, `compose.template_unknown` (400), `order.unknown`, `order.attempt_unknown`,
`order.profile_unknown` (404), `api.bad_param`.

```sh
curl -s -X POST -H 'Content-Type: application/json' $B/api/projects/mi-proyecto/profiles/og/templates \
  -d '{"from":{"key":"fauna/lobo","attempt":1},"name":"lobo-izquierda","dest":"local"}'
```

### GET /api/projects/{p}/profiles/{profile}/assets/{kind}

The SVG declared in the profile's `compose`; `{kind}` is `template` or `logo`. With `?id=<template>`, that template's
(without `id`, the `default` one). It is served with a CSP that prevents running script. Errors:
`compose.template_missing`, `compose.logo_missing`, `compose.template_unknown` (400), `api.not_found`.

```sh
curl -s "$B/api/projects/mi-proyecto/profiles/og/assets/template?id=claro"
```

### GET /api/queue

The queue: each entry with `progress`, `errorText`, `held: "troubleshooting"` (a `queued` entry of a brand order in troubleshooting: the
worker does not start it until it is resolved or cancelled; an entry of an `extended` batch is not held), `gpuWait` (`{app, pid, entry, sinceS}`: only while the `running` entry waits for another application to release the GPU; `app`, `pid` and `entry` are `null` when unknown; text from another program, the UI shows it as text), `ollamaWait` (`{models, sinceS, limitS}`: only while the `running` entry waits for Ollama to let go of the models it has in memory; `models` is the list of their names, also text from another program, and after `limitS` seconds the entry goes back to the queue with `engine.ollama_loaded` and the queue pauses; never together with `gpuWait`) and `estimateMs` where applicable (without the preview path). A `queued` entry also carries `errorText` when the worker put it back with a reason (for example a broken resources file). Query:
`state=queued|running|done|failed|cancelled`. Error: `queue.bad_state`. The response carries the header
`X-Queue-Paused: 1|0` (whether the queue is paused, as `paused` of `/api/health`); the body is still the list. On the CLI, `gvig queue list [--state S] [--id N]`
(`--id` repeatable: only those entries, also with `--json`; the API has no such filter).

```sh
curl -s "$B/api/queue?state=running"
```

### GET /api/queue/{id}/preview

PNG of the preview while the entry runs (`Cache-Control: no-store`). Error: `api.not_found`.

```sh
curl -s -o preview.png $B/api/queue/3/preview
```

### POST /api/queue/{id}/cancel

Cancels an entry. Body: `{}`. Response: the entry. Errors: `queue.unknown`, `queue.not_cancellable` (409).

```sh
curl -s -X POST -H 'Content-Type: application/json' $B/api/queue/3/cancel -d '{}'
```

### POST /api/queue/{id}/move

Moves a waiting (`queued`) entry in the line the worker takes from. Body: `{"to": "up|down|top"}` (`up`/`down` one
place; `top` the first). Response: the entry. Errors: `queue.unknown`, `queue.not_movable` (409, it is not `queued`),
`queue.bad_move` (400). CLI: `gvig queue move <id> up|down|top`.

```sh
curl -s -X POST -H 'Content-Type: application/json' $B/api/queue/5/move -d '{"to":"top"}'
```

### POST /api/queue/batches/{id}/move

Moves a whole batch. A batch is the entries of one order submit or one `attempts` call; brand-mode ones always make a
batch (even of one entry), free ones only when there is more than one. Each batch entry carries
`batch: {"id", "index", "size"}` (`id` is its first entry's; also in `GET /api/queue`), the attempt it generates carries
`batch: <id>` and `order.json` stores `batches: [{id, size, mode, subject?, cleanZone?, draft?, warnings, createdAt}]`. The
batch's `queued` entries move together as one block: `up`/`down` pass one neighbouring entry or batch; `top` makes
them first. Body: `{"to": "up|down|top"}`. Response: `{"entries": [...]}` (the ones moved). Errors:
`queue.batch_not_found` (404), `queue.batch_not_movable` (409, none is `queued`), `queue.bad_move` (400). CLI:
`gvig queue move --batch <id> up|down|top`.

```sh
curl -s -X POST -H 'Content-Type: application/json' $B/api/queue/batches/4/move -d '{"to":"top"}'
```

### POST /api/queue/batches/{id}/cancel

Cancels the batch's `queued` entries and requests the cancellation of the running one (like `cancel`). Body: `{}`.
Response: `{"entries": [...]}` (all of the batch's). Errors: `queue.batch_not_found` (404), `queue.batch_not_cancellable`
(409, none is `queued` or `running` any more). CLI: `gvig queue cancel --batch <id>`. Stop on score: when an attempt
of a brand batch finishes with `score.value` >= 9 (`queue.STOP_SCORE`; the worker grades it like `gvig grade` does and stores it with `orders.set_score`), the worker cancels the
batch's remaining `queued` entries and sets `stoppedBy: <attempt id>` on them.

Informative grade: in a project with a brand sheet, free attempts (`mode` other than `brand`) also get a `score`, of the same shape. It only informs: it does not stop the batch, add failures, take part in the discard (proposed or automatic) or move files to `pendiente/`. Without a sheet it is not computed.

```sh
curl -s -X POST -H 'Content-Type: application/json' $B/api/queue/batches/4/cancel -d '{}'
```

### POST /api/queue/clear

Cancels all `queued` entries (only those of `project`, if given); it never touches a `running` one. Body:
`{"project"?}`. Response: the list of cancelled entries. CLI: `gvig queue clear [--project P]`.

```sh
curl -s -X POST -H 'Content-Type: application/json' $B/api/queue/clear -d '{"project":"mi-proyecto"}'
```

### POST /api/queue/pause

Pause and resume the queue (body `{}`, with `Content-Type: application/json`). While paused the worker finishes the image in progress and takes no
other, and the service launches no worker; on resume it relaunches one at its next beat (a few seconds). Response:
`{"paused": bool, "changed": bool}` (`changed` is `false` if it was already so). The state is read in `paused` of
`GET /api/health`. While paused, what waits in the queue does not keep the service alive: it stops when idle as with
an empty queue, and `gvig queue resume` starts it again if anything is still queued. CLI: `gvig queue pause` and
`gvig queue resume`.

```sh
curl -s -X POST -H 'Content-Type: application/json' $B/api/queue/pause -d '{}'
```

### POST /api/queue/resume

Removes the pause (body `{}`); response `{"paused": false, "changed": bool}`. See `POST /api/queue/pause`. CLI: `gvig queue resume`.

```sh
curl -s -X POST -H 'Content-Type: application/json' $B/api/queue/resume -d '{}'
```

### GET /api/models

The model catalog (`gvig/models.json`) against the machine profile: `[{"id", "license", "defaults": {"steps",
"cfg", "sampler"}, "installDefault", "allowed", "reason"?}]`. If `allowed` is `false`, `reason` is the `{"code",
"message"}` of the `limit.*` that prevents it (today `limit.steps`: the model's default steps exceed `maxSteps`).

```sh
curl -s $B/api/models
```

### GET /api/projects/{p}/check

The `gvig doctor` checks that concern the project (sources of `compose.fonts`, template and logo files, editable
elements and `viewBox`): `[{"id", "status": "ok|warn|fail", "message", "fix"?}]`. With a brand sheet (or a warning without one) it adds the rows `sheet.present`, `sheet.valid`, `sheet.extends` and `sheet.contrast` (ink and the accent's deep tone on paper, 4.5:1 minimum; a broken parent sheet or config shows in `sheet.extends`). With a valid sheet and `brand.sheetMarkdown` in the config (path relative to the root: the `hoja.md` holding the `gvig brand md` block) it adds `sheet.markdown`: OK if the block matches the data (in `es` or `en`), FAIL if it differs, has no markers or cannot be read. Error: `project.unknown`.

```sh
curl -s $B/api/projects/mi-proyecto/check
```

### GET /api/projects/{p}/brand

The project's brand drafts: `[{"slug", "files": [keys present], "modified", "link"}]` (`link`:
`{"profile", "key", "attempt", "piece"}` of the order it was made for, or `null`). Each brand's workshop is
`<data>/projects/<p>/brand/<slug>/` (slug = the name without accents, lowercase and with hyphens); the keys are those of
the system files: `emblema-alpha.png`, `emblema.svg`, `emblema-mono.svg`, `wordmark.svg`, `lockup-h.svg`, `lockup-v.svg`,
`contactos.png`. Each step overwrites its own copy in the workshop and never touches the source attempt. Error:
`project.unknown`.

```sh
curl -s $B/api/projects/mi-proyecto/brand
```

### GET /api/projects/{p}/brand/sheet

The resolved brand sheet (`extends` applied): `name`, `version`, `chain` (projects, own first), `roles`
(`{role: {"hex", "name"}}` for `paper`, `ink`, `accent`, `halo`, `grid`), `palette` (the tokens), `registers`, `closing`,
`paletteSentence` and `paletteSentenceText` (colours filled in), `vetoes`, `pieceTypes` (a list, each type with `profileProject` as in `GET /api/projects/{p}`), `acceptance`,
`promptWords` and `origin`: for every value (dotted path, e.g. `palette.paper.$value`; veto exceptions by position in the
merged list) `{"origin": "own|inherited", "project", "file"}`. Also: `fileVersion` (sha256 of the bytes of `marca.json`; it is the `base` of an edit), `children` (`[{"name", "direct"}]`, the projects that inherit from this one, direct and indirect) and `undo` (`{"available", "last"}`: copies to undo and the ISO date of the newest). Errors: `brandsheet.none` and `brandsheet.missing` (404),
`brandsheet.invalid`, `brandsheet.unreadable`, `brandsheet.extends_missing`, `brandsheet.extends_broken`, `brandsheet.extends_cycle`,
`brandsheet.incomplete`, `brandsheet.unknown_register`, `brandsheet.no_tone` (no accent tone reaches 4.5:1 on the paper), `brandsheet.markdown_marker_in_data`, `brandsheet.bad_placeholder`, `brandsheet.bad_hex` and any other `brandsheet.*` without its own status (422), `project.unknown`.

```sh
curl -s $B/api/projects/mi-proyecto/brand/sheet
```

### POST /api/projects/{p}/brand/sheet

Edits the project's **own** sheet (its `marca.json`, never the parent's). Body: `{"base": "<sha256>", "set": {path: value}, "unset": [path], "dryRun": false}`;
`base` is required and is the `fileVersion` of `GET .../brand/sheet` (unknown fields and bad types give `api.bad_param`); at least one of `set` and `unset`.
Paths are dotted, the same as in `origin`: object keys by name; `vetoes.groups.<id>[.field…]` addresses the group with that `id` (a missing one is appended as `{"id": id}`);
`vetoes.exceptions` only as a whole list (the parent's exceptions are never touched); lists are set whole. `name`, `schemaVersion`, `extends` and `$schema` cannot be edited.
All `unset` run first, then all `set`; unsetting what the own sheet does not have is `brandsheet.not_own`, and objects left empty are pruned.
When the edit creates an own object in a child (a palette role, a register, a piece type, a veto group, a `label`, `promptWords`), the fields the schema requires and that are missing
are filled from what the project inherits at the same path (only those); they appear in `changes`.
Before writing, the new sheet is validated (schema and resolution, 422 with their codes) and the generated block of the `hoja.md` of the project and of each child (direct or indirect) that declares
`brand.sheetMarkdown` is computed; if anything fails, nothing is written. All under one gvig-wide lock for every edit and undo of any sheet (in gvig's data; an edit writes the children's `hoja.md`): if `base` is not the current `fileVersion`, `brandsheet.changed` (409, with `current`).
A copy of the previous `marca.json` is kept in gvig's data (`brand-history/`, the 10 newest) and the write is all or nothing. `marca.json` is rewritten with indent 2 and the key order it had: hand formatting is lost.
Returns `{"project", "fileVersion" (the new one), "version" (the new resolved one), "changes": [{"path", "before", "after"}] (own-sheet values, `null` when absent), "files": [{"project", "path", "kind": "sheet|markdown"}],
"children": [{"name", "direct", "markdown"}], "noMarkdown": [projects without `brand.sheetMarkdown`], "dryRun"}`; with `dryRun: true` nothing is written and `fileVersion` is the current one.
Errors: `brandsheet.field_locked`, `brandsheet.bad_path`, `brandsheet.not_own`, `brandsheet.nothing_to_edit` (400), `brandsheet.changed`, `brandsheet.markdown_markers` (a `hoja.md` of the project or of a child with broken block markers) (409), `brandsheet.invalid` and the resolution ones (422), `path.*` (400, a `brand.sheetMarkdown` that leaves its root), `api.bad_param`, `brandsheet.none` (404), `project.unknown`.

```sh
curl -s -X POST $B/api/projects/mi-proyecto/brand/sheet -H 'Content-Type: application/json' \
  -d '{"base": "<fileVersion>", "set": {"pieceTypes.icon.seed": 99}, "unset": ["closing"], "dryRun": true}'
```

### POST /api/projects/{p}/brand/sheet/undo

Undoes the last save: the newest copy in `brand-history/` becomes `marca.json` again (as stored) and the `hoja.md` of the project and of its children with `brand.sheetMarkdown` is regenerated; the copy is removed (it can be undone several times).
Body: `{"base"?: "<sha256>"}` (if given and not the current `fileVersion`, `brandsheet.changed`). Even without `base`, it refuses with `brandsheet.changed` (409, with `current`) when `marca.json` is not what gvig last wrote (every edit and undo records its sha256 in `brand-history/last-written`): a hand edit would be lost with no copy. Under the same gvig-wide lock as the edit.
Returns `{"project", "fileVersion", "version", "restored" (ISO UTC date of the copy), "remaining", "files"}`.
Errors: `brandsheet.history_empty`, `brandsheet.changed`, `brandsheet.markdown_markers` (409), the resolution ones (422), `path.*` (400), `api.bad_param`, `project.unknown`.

```sh
curl -s -X POST $B/api/projects/mi-proyecto/brand/sheet/undo -H 'Content-Type: application/json' -d '{}'
```

### GET /api/projects/{p}/brand/resources

The project's resources, computed (0.10.0): `{sheet, fileVersion, references: {own, project}, resources: [...]}`. `references.project` owns the `acceptance.references` list (the project or one it inherits from). Each resource: `{path, source: delivered|approved|workshop|reference|chosen, inside, exists, referable, reference: own|inherited|null, referenceProject?, order?: {profile, key, attempt}, score?, workshop?: {slug, file}}`. One entry per file (the first source in that order wins; `reference` is still marked). `path` is relative to the project root (or the owner's root, for inherited references) and is `null` for `chosen` (chosen attempt not delivered) and for workshop drafts (`workshop`, their image comes from `GET …/brand/files/{name}/{file}`). `referable`: inside the root, exists and is PNG, JPEG or WebP. A reference that no longer exists shows `exists: false`. Without a sheet: `sheet: false` and no references. Unreadable manifest records are skipped.

```sh
curl -s $B/api/projects/mi-proyecto/brand/resources
```

### GET /api/projects/{p}/brand/resources/image

Parameters `?path=<path>&from=<project>` (`from` optional). The image (`.png .jpg .jpeg .webp .svg`; SVG with `Content-Security-Policy: sandbox`) at `path` inside the project root, or inside the root of `from`, which must be in the project's `extends` chain (inherited references). A path leaving the root, a `from` outside the chain or an unsupported suffix give `api.not_found` (404).

```sh
curl -s -o ref.png "$B/api/projects/mi-proyecto/brand/resources/image?path=marca/logo.png"
```

### POST /api/projects/{p}/brand/resources/references

Changes the sheet's reference list; it writes with the same save as `POST …/brand/sheet` and returns its response. Body: `{"action": "add"|"remove"|"inherit", "path"?: "<path>", "base"?: "<sha256>", "dryRun"?: false}`. `add` requires a PNG, JPEG or WebP file inside the root; in a child with an inherited list, `add` leaves the own list with only the new one and `remove` of an inherited one leaves it empty (Q-47: lists replace when inherited); `inherit` deletes the own list.

```sh
curl -s -X POST -H 'Content-Type: application/json' -d '{"action":"add","path":"marca/logo.png"}' \
  $B/api/projects/mi-proyecto/brand/resources/references
```

Errors: `resources.not_found` (404), `resources.not_image`, `path.*` (400), `resources.already_reference`, `resources.not_reference`, `resources.no_parent` (409), those of `POST …/brand/sheet` (`brandsheet.changed`, `brandsheet.none`, …), `api.bad_param`.

CLI: `gvig brand resources <project> [--json]` and `gvig brand ref add|remove|inherit <project> [path] [--base HEX] [--dry-run] [--json]`.

### POST /api/projects/{p}/brand/prompt

Assembles the prompt of a brand piece and checks it, with no side effects and off the queue: the same as
`gvig brand prompt --json`. Fields: `piece`, `subject`, `cleanZone` (optional). Returns `{"prompt", "words", "segments",
"checks", "blocked", "defaults", "known"}` (`known`: `[{"term", "row"}]`, the terms of the project's troubleshooting rows that appear in the
subject, whole word and case-insensitive, each with its row); each check carries `message: {"key", "params"}` (an i18n key). `from`
(converting a free prompt) does not exist yet: `brandsheet.convert_unsupported` (400). Errors: `brandsheet.unknown_piece`
(400), `api.bad_param`, those of `GET .../brand/sheet`, `project.unknown`.

```sh
curl -s -X POST $B/api/projects/mi-proyecto/brand/prompt -H 'Content-Type: application/json' \
  -d '{"piece": "cover", "subject": "A fox in the snow", "cleanZone": "top left"}'
```

### POST /api/projects/{p}/brand/lint

Checks a hand-written prompt against the sheet in free mode (errors drop to warnings; never `blocked`). Fields: `prompt`,
`piece` (optional). Returns `{"checks"}`. Errors: `brandsheet.unknown_piece` (400), `api.bad_param`, those of the sheet,
`project.unknown`.

```sh
curl -s -X POST $B/api/projects/mi-proyecto/brand/lint -H 'Content-Type: application/json' \
  -d '{"prompt": "a red fox in the snow", "piece": "cover"}'
```

### POST /api/projects/{p}/brand/matte

Removes the flat background of one of the project's attempts. Fields: `name` (the brand name), `source`
(`{"profile", "key", "attempt"}`, resolved like `attempt_image`), `tol` (60), `soft` (110), `border` (6), `grow` (3, 0 to 32),
`holes` (false: with `true`, background-coloured regions not connected to the edge are emptied too, such as an enclosed
ring; in any case, an already transparent pixel of the input empties what is connected to it, if the border has an opaque colour).
`link` (optional, `{"profile", "key", "attempt", "piece"}`) links the draft to an attempt of a brand order of that
piece type; its `profile`, `key` and `attempt` are those of `source`. It is stored in the draft (`link.json`) and a
cut-out without `link` removes that of an earlier one. `background` (optional, hex) is the background colour to remove;
without it, the `chroma` of the `link`'s piece type, and if there is no `link` or the type has none, the border colour;
`""` is the border colour even with a `link`. A malformed hex gives `brand.bad_option`.
Writes `emblema-alpha.png` and returns what `gvig brand matte` returns. Errors: `api.bad_param` (also a malformed `link`
or one whose order is not a brand order of that piece), `brand.bad_name`, `brand.empty_text`, `brand.no_matte`,
`order.unknown` (404), `order.attempt_unknown` (404), `api.not_found` (404), `project.unknown`.

```sh
curl -s -X POST $B/api/projects/mi-proyecto/brand/matte -H 'Content-Type: application/json' \
  -d '{"name": "Mi Marca", "source": {"profile": "og", "key": "fauna/lobo", "attempt": 1}}'
```

### POST /api/projects/{p}/brand/trace

Turns the cut-out emblem into SVG. Fields: `name`, `mode` (`color` or `mono`), `colors` (`color` only, 1 to 64), `usePalette`
(`color` only; takes the project's `brand.palette` and excludes `colors`), `dp_tol` (1.2), `min_island` (12). Writes
`emblema.svg` or `emblema-mono.svg`. Errors: `brand.missing_piece` (409, the cut-out is missing), `brand.no_palette`,
`brand.bad_option`, `api.bad_param`.

```sh
curl -s -X POST $B/api/projects/mi-proyecto/brand/trace -H 'Content-Type: application/json' \
  -d '{"name": "Mi Marca", "mode": "color", "usePalette": true}'
```

### POST /api/projects/{p}/brand/wordmark

Draws the name as outlines. Fields: `name`, `font` (an installed family, e.g. `Cinzel`; resolved with `fc-match`, never
a path), `text` (defaults to the name in capitals), `weight` (800), `spacing` (by family: 0.01 Big Shoulders Display, 0.12 any other). Writes `wordmark.svg`. Errors:
`brand.font_unknown`, `brand.font_unreadable`, `brand.tool_missing` (500), `brand.wordmark_no_fit`,
`brand.text_too_long`.

```sh
curl -s -X POST $B/api/projects/mi-proyecto/brand/wordmark -H 'Content-Type: application/json' \
  -d '{"name": "Mi Marca", "font": "Cinzel", "weight": 700}'
```

### POST /api/projects/{p}/brand/lockup

Joins the workshop's emblem and wordmark. Fields: `name`, `layout` (`h` or `v`), `cap` (0.45), `gap` (0.25), `width`
(1.6). Writes `lockup-h.svg` or `lockup-v.svg`. Errors: `brand.missing_piece` (409, `emblema.svg` or `wordmark.svg` is
missing), `brand.bad_option`.

```sh
curl -s -X POST $B/api/projects/mi-proyecto/brand/lockup -H 'Content-Type: application/json' \
  -d '{"name": "Mi Marca", "layout": "h"}'
```

### POST /api/projects/{p}/brand/save

Contact sheet and the whole system (7 files prefixed with the slug). Fields: `name`, `dest` (`data`: the
`brand-out/<slug>/` folder in the project's data; `project`: the `brand.dir` folder of its configuration, inside the
root, like `compose.templatesDir`), `force` (false). Returns `{name, slug, dest, out_dir, files, contact_size,
overwritten}`.
A draft linked to a piece type other than `logo` requires and copies only the files of that type's `workshop` steps
(`matte`: `emblema-alpha.png`; `trace`: `emblema.svg` and `emblema-mono.svg`), without a contact sheet
(`contact_size`: `null`; `brandsheet.unknown_piece` if the type is no longer in the sheet). The whole system is saved, as
without a link, if the draft already has `wordmark.svg` or any lockup, or if the type's `workshop` has neither `matte` nor `trace`.
Errors: `brand.missing_piece` (409), `brand.exists` (409, without `force`), `brand.dir_missing` (400,
`dest: project` without `brand.dir`), `path.outside` (400, a `brand.dir` that leaves the root through a link),
`brand.bad_option`.

```sh
curl -s -X POST $B/api/projects/mi-proyecto/brand/save -H 'Content-Type: application/json' \
  -d '{"name": "Mi Marca", "dest": "project", "force": true}'
```

### GET /api/projects/{p}/brand/files/{name}/{file}

A workshop file: `name` is the slug and `file` one of the keys above (`emblema.svg`, not the prefixed name); any other
name gives `api.not_found` (404). SVGs carry `Content-Security-Policy: sandbox` and `nosniff`; caching is `no-cache` with
an ETag. A malformed slug gives `brand.bad_name`.

```sh
curl -s $B/api/projects/mi-proyecto/brand/files/mi-marca/emblema.svg
```

## Tray task (contract, 0.11.0)

`gvig/schemas/agent-task.schema.json` fixes since 0.8.0 the shape of an agent tray task; the tray
(`gvig agent todo/answer` and this API; the tab arrives in 0.11.0). A task has `schemaVersion`, `id`, `type`, `state`
(`pending`, `answered`, `applied`, `rejected`, `expired`), `question`, `order` (`{key, profile}`; absent for `sheet`),
`context`, `answer`, `answeredBy` (`claude`, `ollama`, `person`), `rejection`, `createdAt` and `answeredAt`.

Each `answer` is **the body of a route that exists today**, so a form and `gvig agent answer` share one shape (the
gvig validator has no conditional keywords: `answer` is checked against the definition `type` names):

| `type` | Definition | Body |
|---|---|---|
| `subject` | `answerSubject` | `subject` and `cleanZone` of `POST …/attempts` and `POST …/brand/prompt` |
| `judgment` | `answerJudgment` | `{attempt, human: {<trait>: ok\|bad}}`; each `bad` is a `reason.trait` of `POST …/attempts/{id}/mark` |
| `redesign` | `answerRedesign` | the body of `POST /api/projects/{p}/troubleshooting` |
| `choice` | `answerChoice` | `{attempt, reason}`: `attempt` is the body of `POST …/choose`; `reason` stays in the task |
| `sheet` | `answerSheet` | `{sheet}`: a whole sheet per `brand-sheet.schema.json` (references between files are not followed) |

`tests/test_agent_task.py` checks that what the schema accepts is accepted by the API function and what that rejects,
the schema rejects too.

### GET /api/projects/{p}/tray

The project's tray tasks by id: `{"tasks": [..], "lastRead": {"by", "at"} | null}`. `?state=` (`pending`, `answered`,
`applied`, `expired`) filters; `lastRead` is who read the tray with `gvig agent todo`, and when. Errors: `project.unknown`
(404), `api.bad_param` (400), `tray.bad_file` (500: the project's `tray.json` is damaged; this route, `count`, `ask`, `answer`, `reject`, `apply` and `expire` give it with that status, except that `count` skips the damaged project). CLI: `gvig agent todo [--project P] [--state S] [--by claude|ollama|person]` prints as JSON
the tasks (`pending` by default) of one or all projects, with `project` on each. It records the read (`lastRead`) only with `--state pending` **and** `--by`: `--by` has no default, so a person's manual read is not logged as anybody's. Without `--project`, a damaged tray of one project is reported on stderr and the others are still read; with `--project` the error stands (`tray.bad_file`).

```sh
curl -s "$B/api/projects/my-project/tray?state=pending"
```

### GET /api/tray/count

The pending tasks of every project: `{"total": 3, "projects": {"my-project": 3}}` (only projects with some). The header
pill reads it.

```sh
curl -s $B/api/tray/count
```

### POST /api/projects/{p}/tray

Creates a task. Body: `{"type", "question"?, "order"?: {"key", "profile"}, "context"?}`. Without `question`, a default
sentence of the type (in the request's language). `subject`, `judgment`, `redesign` and `choice` need `order` and that it
exists; the server fills `context` with what the order and the sheet hold, inventing nothing: `subject`, the order's
`brief`/`subject`/`prompt`/`cleanZone` and `sheet` (piece and vetoed groups); `judgment`, the attempts with `unmeasured`
traits and their note; `redesign`, `failures` (count, limit and reasons); `choice`, the attempts graded 7 or more and their
note. `sheet` takes no order. Every `context` carries `stamp` (`{attempts, failures, troubleshooting, ids, chosen, subject, prompt}` and, only in `judgment` and `choice`, `notes`, the attempts' notes: the order's state
when asked; a task whose `stamp` lacks a key ignores it, so a changed note does not expire a `subject` or `redesign` task). If a `pending` task of the same type and order exists, it is returned. Response 201: the task. Errors:
`tray.order_required`, `tray.bad_type` and `api.bad_param` (400), `tray.bad_file` (500), `order.unknown` and `project.unknown` (404).

**Expiry.** A `pending` task with a `stamp` expires (`expired`) when its order's `stamp` changes or the order
is gone, and a `sheet` one when the sheet exists; `GET …/tray`, `GET /api/tray/count`, `gvig agent todo` and `answer` check
it, so nobody sees an expired task as valid. Answering a task whose order changed gives `tray.expired` (409). A task
without `stamp` (made with the Python API) does not expire by its order. An `answered` task **does not expire** when its order changes: `GET …/tray` and `gvig agent todo` add `changed: true` (computed, not stored) and the person decides; `apply` still works.
CLI: `gvig agent ask --project P --type T [--order PROFILE/KEY] [--question TEXT]` prints the task as JSON.

```sh
curl -s -X POST -H 'Content-Type: application/json' $B/api/projects/my-project/tray \
  -d '{"type":"choice","order":{"key":"fauna/lobo","profile":"banner"}}'
```

### POST /api/projects/{p}/tray/{id}/answer

Answers a `pending` task. Body: `{"answer": {..}, "by": "claude"|"ollama"|"person"}` (the person uses `person`); `answer`
is checked against the definition of its `type` (table above). Response: the task, now `answered`. Errors:
`tray.unknown_task` (404), `tray.not_pending` (409), `tray.invalid_answer` and `tray.bad_answerer` (400), `api.bad_param`
(400), `tray.bad_file` (500). CLI: `gvig agent answer ID --by claude|ollama|person (--file F | --answer '{..}') [--project P]`; without
`--project` it looks for the id in every project and, if several have it, gives `tray.ambiguous_task` (409).

```sh
curl -s -X POST -H 'Content-Type: application/json' $B/api/projects/my-project/tray/1/answer \
  -d '{"answer":{"attempt":3,"reason":"the cleanest composition"},"by":"person"}'
```

### POST /api/projects/{p}/tray/{id}/reject

The person refuses an `answered` task: it goes back to `pending` with `rejection` and the answer is dropped. Body:
`{"reason": "text"}` (1 to 500 characters). Errors: `tray.unknown_task` (404), `tray.not_answered` (409), `api.bad_param` (400), `tray.bad_file` (500).

```sh
curl -s -X POST -H 'Content-Type: application/json' $B/api/projects/my-project/tray/1/reject \
  -d '{"reason":"the wolf does not fit"}'
```

### POST /api/projects/{p}/tray/{id}/apply

**Only marks** an `answered` task as `applied`; it applies nothing: the person applies the answer with the usual forms and
routes. Body: `{}`. Errors: `tray.unknown_task` (404), `tray.not_answered` (409), `tray.bad_file` (500).

```sh
curl -s -X POST -H 'Content-Type: application/json' $B/api/projects/my-project/tray/1/apply -d '{}'
```

### POST /api/projects/{p}/tray/{id}/expire

Ends a `pending` or `answered` task as `expired` because its order changed. Body: `{}`. Errors: `tray.unknown_task` (404),
`tray.closed` (409), `tray.bad_file` (500).

```sh
curl -s -X POST -H 'Content-Type: application/json' $B/api/projects/my-project/tray/1/expire -d '{}'
```

## The app (0.12.0)

What `gvig app status` and `gvig app update` do (`gvig/appinstall.py`), for the «Application» screen of the interface
(`#/app`, the «Application» link in the header). **There is no route to uninstall**: that is for the terminal (`gvig app uninstall`).

### GET /api/app

Says which version is installed and which is published. It asks GitHub: only this request waits (up to ~35 s; every request
has its own thread), and **it does not fail without a network**: `published` and `upToDate` are `null`. Answer: what
`gvig app status --json` prints (`installed`, `version`, `installedAt`, `published`, `upToDate`) plus `installedFrom`
(`"app"` when this server runs from `<data>/app/<version>/`, `"repo"` when it runs from a repository), `runningVersion` (the
version of the code that runs, to know whether a restart is due: installed differs from running) and, only with
`installedFrom: "app"`, `serviceVersionsInUse` (the versions a running service may use; `null`: any, e.g. with a live worker).
Errors: the `app.*` codes of the query that are not network ones (502).

```sh
curl -s $B/api/app
```

### POST /api/app/update

Installs the published release if it is newer than the installed one (downloads the `.tar.gz`, checks `SHA256SUMS`, extracts and
switches `current`); the request takes as long as the download. Body: `{}`. Answer: what `gvig app update --json` prints
(`updated`, `version`, `previous` and the `launcherSkipped` and `desktopDirect` warnings) plus `installedFrom` and
`runningVersion`. When `updated` is `true` it always carries `restartService: true`: this server keeps the code it loaded, so
it has to be stopped (`gvig serve --stop`, with the queue empty) and the interface opened again (`gvig ui`). Errors: 409
`app.not_installed` (the server runs from a repository and does not update itself), 409 `app.busy` (an update is already
running: it does not wait, it answers at once), 409 `app.bad_path` (a local path with a newline does not fit the `.desktop`), 409 `app.write_failed` (the disk could not be written: permissions or full disk; not a corrupt archive), 502 `app.no_network`, `app.release_not_found`, `app.rate_limited`, `app.bad_release`, `app.asset_missing`,
`app.sha_missing`, `app.sha_mismatch`, `app.unsafe_archive`, `app.bad_archive`, `app.bad_url`,
`app.too_large`, `app.archive_too_large` (the release or the network failed; nothing was changed).

```sh
curl -s -X POST -H 'Content-Type: application/json' $B/api/app/update -d '{}'
```

## Interface

`GET /` serves `gvig/ui/index.html` and `GET /ui/<path>` the files of `gvig/ui/` (extensions `.html .css .js .svg
.png .woff2 .ttf .json`), with a CSP without inline JS or external resources.
