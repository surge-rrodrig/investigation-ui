# Worker Investigation

Hex apps for investigating Surge workers suspected of disallowed AI use, inflated time, or poor work.

Hex is the source of truth. This repo is a readable mirror plus one build script.

## What's in Hex

| Project | ID | What it does |
|---|---|---|
| Worker Investigation | `01a22ca3-68f5-73c8-a5c1-cc21c2d787a0` | One worker per page. Public app. |
| Suspicious Workers Investigation | `01a2602e-745d-716e-826f-455d365939f1` | Many workers in a list: the hot list or pasted IDs. Public app. |
| Worker Investigation pipeline (private) | `01a233cd-4b50-709a-9960-ab00a4bec040` | Builds every table both apps read. Runs every 15 minutes and on request. |
| Worker Investigation: Wording (component) | `01a26576-6b39-7129-8f0f-33f286b28bb8` | Every human-readable string both apps show. Imported by both. |
| Worker Investigation: Settings (component) | `01a274bd-3a4f-774d-b561-2093863dbe48` | Every shared number: windows, queue sizes, thresholds and limits. Imported by both apps and the pipeline. |

The pipeline writes to `HEX_DATA.__WORKER_INVESTIGATION`. The apps only read it, plus the `REQUESTS` table they write to queue an analysis.

## Layout

```
projects/          mirror of the five Hex projects, one file per cell. Generated. Don't edit.
projects/sync.py   regenerates the mirror from Hex
build/suspicious/  builds the many-worker app from the one-worker app's cells
backups/           exports taken before edits. Not in git.
CLAUDE.md          working rules
TODO.md            open work, as a checklist
```

## Setup

- Hex CLI at `~/.local/bin/hex`
- API token in `~/.hex-token`
- `python3` with `pyyaml`

## Workflow

Code lives in `projects/<name>/`. `INDEX.md` in each folder lists the cells in notebook order.

Change something:

1. Edit it in Hex. Or export, edit the YAML, and `hex project import` it back.
2. Publish in Hex.
3. `python3 projects/sync.py`, then commit. It also says which drafts differ from what's published.

Change a string: edit the Wording component, publish it, press "Update available" on it in each app, publish each app.

Change a number: edit the Settings component, publish it, press "Update available" on it in the pipeline and in each app, publish all three.

The many-worker app's cards are the one-worker app's cells wrapped as functions. Never edit them in Hex. Change the one-worker app, then:

```
hex project export 01a22ca3-68f5-73c8-a5c1-cc21c2d787a0 -o backups/app.yaml
hex project export 01a2602e-745d-716e-826f-455d365939f1 -o backups/sw.yaml
python3 build/suspicious/build_app.py backups/app.yaml backups/sw-new.yaml backups/sw.yaml
hex project import backups/sw-new.yaml
```

Its own cells live in `build/suspicious/cells/`.

## Gotchas

- Export fresh before every edit. Other people might edit in Hex too.
- The builder finds cells by label. Rename a label in Hex, rename it in `build_app.py` before the next build, or Hex resets the app layout.
- `hex project import` ignores label changes on existing cells. Rename in the Hex UI.
- A component update does nothing until each app updates its import and is published.
