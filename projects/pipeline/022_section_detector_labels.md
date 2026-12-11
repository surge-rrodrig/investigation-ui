<!-- Cell 22: Section: detector labels | type MARKDOWN, cellId 92edef81-dccd-44c4-a51b-4b16b860d206 | app tab: Tab 1 -->

## 3c. LLM detector field labels (mirror)
One GET per project in scope to the detector's field-labels endpoint (no model inference; labels the detector already holds), mirrored into `DETECTOR_PROJECTS` and `DETECTOR_FIELDS`. Fresh for `DETECTOR_REFRESH_HOURS`; a failed request keeps the earlier mirror. Secrets `TEXT_SCORE_TOKEN_ID` / `TEXT_SCORE_TOKEN_SECRET` are never printed.
