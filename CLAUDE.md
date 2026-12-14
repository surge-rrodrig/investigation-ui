# Worker Investigation Hex

This directory holds the Worker Investigation Hex work (the one-worker app, the many-worker app "Suspicious Workers Investigation" and their private pipeline), which replaced the `worker-investigation-skill`.

Read `TODO.md` first: it holds every open decision and all unbuilt work. Hex mechanics are in the `hex` skill.

## Projects

- Public app "Worker Investigation": project `01a22ca3-68f5-73c8-a5c1-cc21c2d787a0`.
- Public app "Suspicious Workers Investigation": project `01a2602e-745d-716e-826f-455d365939f1`. Many workers in one list (the hot list, or the IDs pasted into its text box), each with identity, chips, key numbers, prior verdicts and the analysis; "Request analysis" queues every pasted worker (bulk requests, `REQUESTS.BATCH_ID`). Its cards are the one-worker app's cells turned into functions: never edit them in Hex. Change the one-worker app, then rebuild with `build/suspicious/build_app.py <fresh app export> <out> <fresh export of this project>` and import. Its own cells are in `build/suspicious/cells/`; the builder finds cells by label, so a label renamed in Hex must be renamed in the builder before the next rebuild; its own texts are the last section of the Wording component.
- Component "Worker Investigation: Wording": `01a26576-6b39-7129-8f0f-33f286b28bb8` (since 2026-12-11). One cell with every text both apps show; both apps import it as their first cell. Publishing it is not publishing a public app, but the apps only show a change after their import is updated and they are published.
- Component "Worker Investigation: Settings": `01a274bd-3a4f-774d-b561-2093863dbe48` (since 2026-12-14). One cell with every shared number (`WIS_` settings: windows, queue sizes, thresholds, limits). Both apps and the pipeline import it; the many-worker app gets its version from `build_app.py`, like Wording.
- Private pipeline "Worker Investigation pipeline (private)": project `01a233cd-4b50-709a-9960-ab00a4bec040`. It writes to schema `HEX_DATA.__WORKER_INVESTIGATION`, and both apps read from it. It runs on four hourly schedules (minutes 0, 15, 30 and 45; 15 and 45 added 2026-12-11). The apps also start runs themselves right after requests are written (Hex API, project secret `HEX_RUN_TOKEN`); such a run takes people's requests only. Without the secret, or when the call fails, the requests wait for the next scheduled run. Runs can overlap. A run takes at most 3 workers (`REQUEST_MAX_WORKERS_PER_RUN`; 3 since 2026-12-10, because both apps default to a 120-day review window): one-worker requests first, then bulk requests, then the hot list's. A run that finishes while people's requests are waiting starts the next run (needs `HEX_RUN_TOKEN` in the pipeline too), at most 2 at a time.
- Before editing, always export the project fresh, because others edit it too. Keep a backup export in `backups/` (not in git).
- `projects/` holds read-only copies of the three projects and the Wording and Settings components for contributors to read and audit: `app.yaml`, `pipeline.yaml`, `suspicious.yaml`, `wording.yaml` and `settings.yaml` (the drafts), and `app/`, `pipeline/`, `suspicious/`, `wording/` and `settings/` (one file per cell, plus `INDEX.md`). After any import or publish, run `python3 projects/sync.py`. It also reports whether a draft has unpublished changes. Never edit these copies to change Hex. Keep only the current state: no git or revision history for now.

## Wording

- Every text both apps show lives in the one cell of the component "Worker Investigation: Wording" (`WI_WORDING`, rendered by `wi_t` / `wi_tk`; the syntax is in the cell's header). That cell is the only source: contributors edit it in Hex. Read it from `projects/wording/`; never regenerate it from a file.
- After a change to the component: publish it, then update the import in each app ("Update available" on the component in Hex; or by file: the one-worker app's import cell gets the new version number from `component_version.py` and no `cellId`, and `build_app.py` copies that version into the many-worker app), then publish the apps (ask first).
- New app text goes into the Wording component's cell as a whole sentence, never into SQL or cell code. The pipeline sends keys and raw values only (`EVIDENCE.LABEL_KEY` / `TEXT_KEY` / `QUOTE_KEY` + `TEXT_ARGS`, Datadog flag `key` / `args`, `DD_WORKER.NOTES`, `PROJECT_SHAPE.AI_USE_NOTE_KEY`, `DD_EXPOSURE.HOW_CODE`). A key the cell lacks falls back to the pipeline's old text column, so add the cell entry before or with the pipeline change.
- Button text and input labels are set in the Hex UI, not in the cell.
- The request row has one button, "Request analysis": it requests when nothing is waiting, and only re-reads the status while a request is waiting or running (or when the same dates were analyzed in the last 30 minutes).
- The app is one page with no tabs. Admin actions, Recent work, Teams and Linked accounts are collapsed sections (`wi_section`, defined in the cell "Admin actions list"); the Timeline is always shown, because native Hex cells cannot sit inside a collapsed section. The copy/paste log (CAPS) is not in the app: the AI analysis tile links to the CAPS app after "Paste signals (6 mo)", with the worker in "User ID" and a 6-month date range (link built in the cell "Overview tiles"). CAPS itself (`019ce706-3b7d-7004-b685-e7b43771ed2c`) is read-only: never modify it.

## Settings

- Every shared or tunable number lives in the one cell of the component "Worker Investigation: Settings" (`WIS_NAME`; Python cells read it by name, SQL cells as `{{ WIS_NAME }}`). Read it from `projects/settings/`.
- A new number goes into that cell, never as a literal into SQL or cell code. The pipeline's Settings cell keeps its own names, set from the `WIS_` ones, plus its versions, addresses and hand-run switches.
- After a change to the component: publish it, update the import in the pipeline and in each app (by file: a new version number and no `cellId` on the import cell; `build_app.py` copies the one-worker app's version into the many-worker app), then publish the pipeline and the apps (ask first for the apps).
- Still set in the Hex UI, to keep in step by hand: the preselected choice of "Review window" and "Workers per page", and the pipeline's schedules.

## Standing rules

- Do not start a stage or import anything without explicit go-ahead.
- Never publish a public app (either one) without asking first.
- The private pipeline is yours to publish when the work needs it; no need to ask. Say that you published. Use force publish (`publish.py … --force`), and never pass `--note`, because it overwrites the project description.
- Nothing written into Hex (cell comments, labels, descriptions) may mention this repo: no file or folder paths, script names or local tooling. A comment in a cell describes the cell, not how it was produced.
- Never print, log or store the value of `SURGE_LLM_TOKEN`, `DATADOG_TOKEN`, `HEX_RUN_TOKEN` or any other key.
- Report the estimated spend before any model inference.
- Commits are atomic and use Conventional Commits (`feat:`, `fix:`, `chore:`, `docs:`, with a scope such as `feat(suspicious):` where it helps): one concern per commit, never a mixed bag.
- No running log of work done. Keep `TODO.md` current instead. It is a checklist of work still to do (`- [ ] …`, one short line each, a detail line beneath only when needed) and nothing else: no documentation of what was built, no history, no dates of past work. Add anything left open. When an item is done or decided, check it (`- [x]`); do not delete it.
