# TODO

## Decide

- [ ] Where the outcome record lives; then build the record and the "reviewed" mark an admin sets in the app.
- [ ] Sort workers whose analysis has not arrived below the ready ones?

## Verify

- [ ] All 50 hot-list workers have an analysis of 120 days or more.
- [ ] Overlapping pipeline runs: no worker claimed by two runs, and `next run: started` in the output of a run that left people's requests waiting.
- [ ] Runs the apps start: no request queued past 5 minutes with `DISPATCHED_AT` set, and no `EVIDENCE_T: keeping rows failed` in a run's output.
- [x] Open both published apps and confirm their texts show (they now come from the Wording component).
- [x] Try Hex's "Update available" button on the Wording component in an app.
- [ ] Find the cause of duplicate stale outputs in "Case header" and the request status (seen once). Until then, check before each publish.
- [x] `user_metrics` type 2: confirm it is paid plus pending, fix the "Earnings summary" comment, and explain the $23,000 gap for `3J46M43DQNAN`.

## Do

- [x] Datadog typing test: list the projects whose recordings are masked.
- [ ] Datadog typing test: find why recordings with unmasked input records count zero keystrokes.
- [x] Datadog recordings card: call out a recording with only some fields masked.

## Later

- [ ] Replace `HEX_RUN_TOKEN` with a workspace token ("Run projects" scope) before 2027-02-07, when the personal token expires.
  - Needs an admin to make the token. Replace the secret's value in both apps and the pipeline; no code change.

## Maybe

- [ ] Innocent explanation: a hint for pastes into variant fields (needs a new field label or a field-name rule).
- [ ] Innocent explanation: "quoting the model" for text copied outside the task.
- [ ] Datadog exposure test: check "prior familiarity" (a reviewer line only).
- [ ] Callback projects: payload read and shell reconciliation (shown as could-not-check).
- [ ] An hourly scheduled run of the published app to keep its saved results recent (Hex UI).
