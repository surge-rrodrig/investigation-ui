# Cell 1: Settings
# type CODE, cellId db34677f-5178-44dd-bd74-1f45529015da

# Settings: every number the Worker Investigation app, the Suspicious Workers Investigation app and the
# private pipeline share or that someone may want to tune: windows, queue sizes, thresholds and limits.
# This cell is the one place to change them. It lives in the component "Worker Investigation: Settings".
# After an edit: publish the component, then in each project that imports it press "Update available"
# on the component and publish that project.
#
# Change the value on the right; never rename a setting (the cells of the projects read it by name).
# Python cells read a setting by name; SQL cells read it as {{ WIS_NAME }}.
# Not here: texts (the Wording component), prompt and table versions, addresses, and the pipeline's
# hand-run switches, which stay in the pipeline's own Settings cell.
# The check at the bottom stops this cell with an error when two settings contradict each other.

# ======================================================================
# REVIEW WINDOW
# ======================================================================
WIS_WINDOW_OPTIONS_DAYS = (30, 60, 90, 120)   # the choices of the "Review window" input in both apps, in days. In the one-worker app a choice other than
                                              # these four is offered without its task count (the counts come from four columns of the query "Recent work")
WIS_WINDOW_DEFAULT_DAYS = 120                 # the window of a request without dates, of a hand run and of the hot list's automatic requests.
                                              # The input's preselected choice is set in Hex on the input itself: keep it the same
WIS_WINDOW_MAX_DAYS = 120                     # a request for a longer window is failed with a message
WIS_SCAN_BOUND_MIN_DAYS = 90                  # the pipeline reads the larger of this and (window + WIS_SCAN_BOUND_EXTRA_DAYS) days of history
WIS_SCAN_BOUND_EXTRA_DAYS = 60
WIS_WORK_LOOKBACK_DAYS = 400                  # how far back the apps read a worker's responses (Recent work, last work, profile)
WIS_SIGNALS_LOOKBACK_MONTHS = 6               # paste signals and untrusted input ratio: months counted

# ======================================================================
# REQUESTS AND RUNS
# ======================================================================
WIS_RUN_MAX_WORKERS = 3                       # workers one pipeline run takes; the rest wait for the next run
WIS_RUN_MAX_PARALLEL = 2                      # pipeline runs analyzing at once: the many-worker app starts this many, and a finishing run starts the next only below it
WIS_REQUEST_RECENT_MINUTES = 30               # a worker analyzed for the same dates in the last this many minutes gets no new request
WIS_REQUEST_STALE_MINUTES = 45                # a request still running this long after it was taken belongs to a run that died: back to waiting once, then failed
WIS_REQUEST_MAX_ATTEMPTS = 2                  # how many runs may take one request
WIS_REBUILD_AFTER_MINUTES = 60                # a worker's tables built less than this long ago with the same workers, queries and window are not rebuilt; 0 always rebuilds
WIS_EVIDENCE_BUSY_MINUTES = 30                # a worker another run took less than this long ago keeps their evidence rows while that run rebuilds them
# The request status line (estimated wait)
WIS_SCHEDULE_MINUTES = (0, 15, 30, 45)        # minutes past each hour at which the pipeline's schedules start. The schedules themselves are set in Hex: keep this the same
WIS_SCHEDULE_LAG_MINUTES = 5                  # minutes after its slot by which a scheduled run has started
WIS_RUN_MINUTES = 15                          # about how long a run takes
WIS_DISPATCH_MINUTES = 10                     # about how long a request takes when the app starts the run itself
WIS_DISPATCH_GRACE_MINUTES = 5                # a started run that has not taken the request after this long is given up on: the estimate goes back to the schedule

# ======================================================================
# HOT LIST
# ======================================================================
WIS_HOT_LIST_SIZE = 50                        # how many workers the list holds
WIS_HOT_MIN_WORKED_USD = 1000                 # floor: paid plus pending earnings, all time, in dollars
WIS_HOT_MIN_SCORED = 3                        # at least this many responses with an AI-detection z-score
WIS_HOT_RECENT_DAYS = 30                      # a submission within this many days
WIS_HOT_AUTO_PER_RUN = 5                      # automatic requests waiting or running at once; a person's requests are not counted and go first
WIS_HOT_REFRESH_HOURS = 24                    # a list member is analyzed again when the last analysis is older than this and the worker has submitted since

# ======================================================================
# SPEND
# ======================================================================
WIS_DAILY_SPEND_CAP_USD = 100.0               # estimated model spend per UTC day at which inference stops for the rest of the day
WIS_LLM_MAX_PARALLEL_CALLS = 6                # model calls at once (the model allows 10)
WIS_DETECTOR_REFRESH_HOURS = 24               # a project's field labels are asked of the detector again after this many hours

# ======================================================================
# AI-DETECTION SCORE (z-score)
# ======================================================================
WIS_Z_YELLOW = 2.1                            # "Likely AI use": average z-score at or above this
WIS_Z_RED = 3                                 # "Very likely AI use": average z-score strictly above this
WIS_Z_PROJECT_MIN_SCORED = 3                  # scored responses a project needs before its share of flagged responses counts

# ======================================================================
# CHIPS AND TILES
# ======================================================================
# Shares: the untrusted input ratio, the paste signal ratio, the share of scored responses above WIS_Z_RED, and a project's share of flagged responses
WIS_SHARE_YELLOW = 0.25                       # yellow at or above this
WIS_SHARE_RED = 0.5                           # red at or above this; a project is listed, and the evidence summary names the share, from here
WIS_WEEK_HOURS_YELLOW = 60                    # weekly claimed hours: yellow bar at or above this
WIS_WEEK_HOURS_RED = 80                       # red bar at or above this

# ======================================================================
# PASTE ANALYSIS
# ======================================================================
WIS_PASTE_LABEL_MIN_CONFIDENCE = 0.6          # a paste's label counts at this confidence or more
WIS_PASTE_HOLD_MIN_PCT = 40.0                 # a field "holds" a paste when this percent of the paste is still in the delivered text
WIS_STYLE_MIN_CHARS = 80                      # writing style: fields shorter than this are not compared
WIS_STYLE_PASTED_MIN_PCT = 50                 # writing style: a field counts as pasted when pastes cover this percent of it
WIS_LOG_TEXT_CAP = 5000                       # the copy/paste log stores at most this many characters per event; a longer paste is cut there
WIS_LOG_EVENTS_LIMIT = 500                    # the copy/paste log keeps at most this many events per response; a response at the limit may be missing events
WIS_EVIDENCE_MAX_TIER = 2                     # project owners are listed for evidence of this tier or stronger (1 is strongest)
# Text sent to the model, in characters
WIS_ROOT_LABEL_MAX_CHARS = 20000              # delivered text sent to the paste-label question
WIS_CONFORMS_ARTIFACT_MAX_CHARS = 4000        # pasted text sent to the "produced in response to it" question
WIS_CONFORMS_DELIVERED_MAX_CHARS = 12000      # delivered text sent to that question
WIS_ITEM_TEXT_MAX_CHARS = 1500                # per item, text shown to the field-rule question

# ======================================================================
# TIME REPORTS
# ======================================================================
WIS_TIME_GATE_HOURS = 24                      # reporting unlocks for about this long after a submission on the same project
WIS_TIME_SCREEN_RATIO = 1.05                  # screening line: reported time above WIS_TIME_SCREEN_RATIO x the task windows + WIS_TIME_SCREEN_SLACK_HOURS
WIS_TIME_SCREEN_SLACK_HOURS = 0.5
WIS_TIME_REPORT_GRACE_DAYS = 7                # reports filed up to this many days after the window end are read
WIS_TIME_STRETCH_HOURS = (48, 72, 96, 120, 144, 168)   # lengths of the stretches checked for continuous claimed work

# ======================================================================
# SESSION RECORDINGS (Datadog)
# ======================================================================
WIS_DD_DAYS = 30                              # Datadog keeps recordings about 30 days
WIS_DD_REPLAY_MAX_VIEWS = 10                  # recordings read per worker
WIS_DD_REPLAY_MIN_SECONDS = 120               # a page view shorter than this is not worth a recording read
WIS_DD_REPLAY_MAX_MB = 80                     # a larger recording is skipped
WIS_DD_FAST_CPM = 300                         # a long field typed with no pause over 5 seconds is flagged at this many characters a minute or more
WIS_DD_MACHINE_SHARE = 0.02                   # machine-speed keystrokes are flagged at this share of the typed keystrokes (and 50 or more of them)
WIS_DD_UNEXPLAINED_MIN_CHARS = 500            # characters that reached one field with no keystroke and no recorded paste
WIS_DD_ROUNDTRIP_GAP_SECONDS = 180            # typed round trip: text copied out of a field and a different version typed back within this long
WIS_DD_ROUNDTRIP_MIN_COPY_CHARS = 40          # shortest copy that counts
WIS_DD_ROUNDTRIP_MAX_SIMILARITY = 0.97        # the typed version must be less similar to the copy than this
WIS_DD_LONG_PASTE_CHARS = 5000                # recordings card: a paste longer than this is counted as a long paste
# How much one run reads
WIS_DD_BUDGET_SECONDS = 480                   # the recordings step starts no new work after this long; a later run picks up the rest
WIS_DD_BACKFILL_PER_RUN = 6                   # analyzed workers without recording data that one run picks up
WIS_DD_BACKFILL_MIN_AGE_MINUTES = 30          # a worker analyzed less than this long ago is left to the run that analyzed them
WIS_DD_ERROR_RETRY_HOURS = 6                  # a worker whose read ended in an error is tried again after this long
# Billed time before the material was on screen
WIS_EX_MIN_MINUTES = 20                       # billed minutes before the material appeared that make a finding
WIS_EX_COVERAGE_MIN = 0.9                     # share of a task's page views that must have been read
WIS_EX_MATERIAL_MIN_CHARS = 300               # characters of text a task must carry to count as carrying material
WIS_EX_VIEWS_PER_TASK = 4                     # a task with more page views to read than this is left unresolved
WIS_EX_RETENTION_DAYS = 29                    # tasks older than this are not judged (recordings are gone after about 30 days)
WIS_EX_BUDGET_SECONDS = 240                   # this step starts no new work after this long
WIS_EX_WORKERS_PER_RUN = 8                    # workers judged per run
WIS_EX_FETCH_PER_WORKER = 10                  # recordings fetched per worker per run

# ======================================================================
# LINKED ACCOUNTS
# ======================================================================
WIS_LINK_PHONE_MIN_DIGITS = 8                 # a phone number with fewer digits is not matched
WIS_LINK_MAX_SHARED = 50                      # an email, phone, LinkedIn, IP or name and birth date shared by more accounts than this links nobody

# ======================================================================
# LISTS AND PAGES
# ======================================================================
WIS_RECENT_WORK_DAYS = 30                     # Recent work lists the responses and time reports of the last this many days
WIS_RECENT_WORK_MAX_ROWS = 2000               # responses read for Recent work; the page says so when the limit is reached
WIS_RECENT_WORK_DAYS_PER_PAGE = 3             # days of work per page of Recent work
WIS_ADMIN_ACTIONS_MAX_ROWS = 1000             # admin actions read per worker
WIS_REFERRALS_MAX_ROWS = 500                  # referrals read per worker
WIS_PROJECT_SCORES_MAX_ROWS = 200             # projects read for the detector score by project
WIS_EVIDENCE_MAX_LINKS = 5                    # example links per line of the evidence summary
WIS_EVIDENCE_MAX_NAMES = 3                    # project or team names spelled out per line of the evidence summary
WIS_BULK_MAX_IDS = 500                        # many-worker app: IDs used from the text box
WIS_BULK_PAGE_SIZES = (5, 10, 25, 50)         # many-worker app: the choices of "Workers per page"
WIS_BULK_PAGE_SIZE_DEFAULT = 5                # many-worker app: workers per page when no choice is made. The input's preselected choice is set in Hex: keep it the same


# ---- Check: stops the cell when two settings contradict each other ----
def _wis_check():
    g = globals()
    bad = []
    for name, value in sorted(g.items()):
        if not name.startswith('WIS_'):
            continue
        values = value if isinstance(value, tuple) else (value,)
        if not values or any(isinstance(v, bool) or not isinstance(v, (int, float)) or v < 0 for v in values):
            bad.append('%s must be a number (or numbers) of 0 or more' % name)
    def need(ok, message):
        if not ok:
            bad.append(message)
    need(WIS_WINDOW_DEFAULT_DAYS in WIS_WINDOW_OPTIONS_DAYS, 'WIS_WINDOW_DEFAULT_DAYS must be one of WIS_WINDOW_OPTIONS_DAYS')
    need(max(WIS_WINDOW_OPTIONS_DAYS) <= WIS_WINDOW_MAX_DAYS, 'every choice in WIS_WINDOW_OPTIONS_DAYS must be within WIS_WINDOW_MAX_DAYS')
    need(WIS_WORK_LOOKBACK_DAYS >= WIS_WINDOW_MAX_DAYS, 'WIS_WORK_LOOKBACK_DAYS must cover WIS_WINDOW_MAX_DAYS')
    need(WIS_RUN_MAX_WORKERS >= 1 and WIS_RUN_MAX_PARALLEL >= 1 and WIS_REQUEST_MAX_ATTEMPTS >= 1, 'a run needs at least 1 worker, 1 run at a time and 1 attempt')
    need(all(0 <= m < 60 for m in WIS_SCHEDULE_MINUTES), 'WIS_SCHEDULE_MINUTES holds minutes past the hour (0 to 59)')
    need(WIS_Z_YELLOW <= WIS_Z_RED, 'WIS_Z_YELLOW must not be above WIS_Z_RED')
    need(WIS_SHARE_YELLOW <= WIS_SHARE_RED <= 1, 'WIS_SHARE_YELLOW must not be above WIS_SHARE_RED, and both are shares (0 to 1)')
    need(WIS_BULK_PAGE_SIZE_DEFAULT in WIS_BULK_PAGE_SIZES, 'WIS_BULK_PAGE_SIZE_DEFAULT must be one of WIS_BULK_PAGE_SIZES')
    need(WIS_WEEK_HOURS_YELLOW <= WIS_WEEK_HOURS_RED, 'WIS_WEEK_HOURS_YELLOW must not be above WIS_WEEK_HOURS_RED')
    for name in ('WIS_PASTE_LABEL_MIN_CONFIDENCE', 'WIS_DD_MACHINE_SHARE', 'WIS_DD_ROUNDTRIP_MAX_SIMILARITY', 'WIS_EX_COVERAGE_MIN'):
        need(g[name] <= 1, '%s is a share (0 to 1)' % name)
    for name in ('WIS_PASTE_HOLD_MIN_PCT', 'WIS_STYLE_PASTED_MIN_PCT'):
        need(g[name] <= 100, '%s is a percent (0 to 100)' % name)
    need(WIS_EX_RETENTION_DAYS <= WIS_DD_DAYS, 'WIS_EX_RETENTION_DAYS must not be above WIS_DD_DAYS')
    if bad:
        raise ValueError('Settings: ' + '; '.join(bad))

_wis_check()
