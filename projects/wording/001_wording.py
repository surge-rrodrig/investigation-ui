# Cell 1: Wording
# type CODE, cellId b47be56f-e15c-4573-8092-434e86e67676

# Wording: every text the Worker Investigation app and the Suspicious Workers Investigation app show,
# in the order it appears on screen (the many-worker app's own texts are the last section).
# This cell is the one place to edit it. The private pipeline only sends keys and values.
# It lives in the component "Worker Investigation: Wording", which both apps import as their first cell.
# After an edit: publish the component, then in each app press "Update available" on the component and publish the app.
#
# Edit the text on the right; never change a key on the left (the app's cells use it).
#   {name}               a value the app fills in. Keep the name. A part after a colon is its
#                        format: {n:,} = 1,234   {share:.0%} = 45%   {z:.2f} = 4.32
#   {n|item|items}       picks the first form when n is 1, the second otherwise (forms may hold {values}).
#   {name?text}          shows text only when name has a value (not missing, empty or 0);
#   {name?text|other}    shows other instead when it has none. Both may hold {values}.
#   <b>..</b>, &mdash;   HTML inside a few entries; keep the tags balanced.
#   {{ and }}            a literal brace in an entry that has values.
#   \"                   a double quote inside an entry.
# Button text and the labels of the inputs are set in Hex itself, not here.
# The check at the bottom stops this cell with an error if an entry is malformed.

WI_WORDING = {
    # ======================================================================
    # OVERVIEW
    # ======================================================================

    # --- Previous / Next worker ---
    "navpanel.override": "Override worker shown. Clear to get back to the list.",
    "navpanel.not_in_list": "This worker is not in the list.",
    "navpanel.position": "{i} of {n}",

    # --- Jump to worker: list entries ---
    "nav.worker_option": "{euid}  (z={z}, n={n})",
    "nav.worker_option.cleared": "{euid}  (z={z}, n={n}, cleared)",

    # --- Case header ---
    "header.no_name": "(no name)",
    "header.status_unknown": "unknown",
    "header.status_soft_banned": "{status} (soft-banned)",
    "header.status_blocked": "{status} · blocked {date} ({ago})",
    "header.ago.today": "today",
    "header.ago.days": "{n} {n|day|days} ago",
    "header.ago.months": "{n} {n|month|months} ago",
    "header.ago.years": "{n} {n|year|years} ago",
    "header.na": "n/a",
    "header.approved": "Approved {date} ({ago})",
    "header.not_approved": "Not approved",
    "header.cohort": "Cohort",
    "header.country": "Country",
    "header.country.signup_differs": "Signup {country}",
    "header.country.signin_differs": "Sign-in {country}",
    "header.country.id_verified": "ID-verified",
    "header.country.signup_only": "signup (no ID check)",
    "header.country.all_match": "ID · signup · sign-in match",

    # --- Case header chips ---
    "chips.untrusted_input": "Untrusted input",
    "chips.llm_very_likely": "Very likely AI use",
    "chips.llm_likely": "Likely AI use",
    "chips.paste_signals": "Paste signals",
    "chips.paste_signals.tip": "{analyzed?{pct}% of the tasks with written text in the review window have a paste marked as copied from an AI tool.|{pct}% of the responses of the last 6 months carry a paste signal (not analyzed yet).}",
    "chips.autotyper": "Autotyper detected ({n})",
    "chips.ai_agent": "AI agent detected ({n})",
    "chips.detector_fired": "Flagged {n} {n|response|responses}; latest on {date}",
    "chips.agent_drove": "An AI agent drove {inputs:,} {inputs|input|inputs} on {responses} {responses|response|responses}",
    "chips.agent_none": "No input recorded",
    "chips.linked_flagged": "Linked to flagged account ({n})",
    "chips.linked_flagged.tip": "Shares contact info or IP address with an account that is blocked, soft-banned or on a flagged team",
    "chips.referred_by_flagged": "Referred by flagged worker",
    "chips.referred_by_flagged.tip": "The worker who referred this one is blocked, soft-banned or on a flagged team",
    "chips.referred_flagged": "Referred flagged workers ({n})",
    "chips.referred_flagged.tip": "Workers this one referred who are now blocked, soft-banned or on a flagged team",
    "chips.ip.tor": "Tor IP",
    "chips.ip.vpn": "VPN IP",
    "chips.ip.tip_line": "{used_for}: {kind}{isp? ({isp})}, looked up {date}",
    "chips.prior_llm_note": "Prior LLM {n|note|notes} ({date})",
    "chips.prior_llm_note.tip": "{n} {n|note|notes}. Newest, {date}{name? by {name}}:",
    "chips.flagged_teams": "Flagged teams ({n})",
    "chips.team_added": "{name} (added {date})",
    "chips.cleared": "Cleared",

    # --- Evidence summary ---
    "summary.title": "Evidence summary",
    "summary.tag": "[{type} - {reasons} - potential soft ban]",
    "summary.tag.type_unknown": "General",
    "summary.tag.llm_use": "AI use",
    "summary.tag.time_inflation": "time inflation",
    "summary.tag.low_quality": "low-quality work",
    "summary.tag.flagged_account": "flagged account",
    "summary.money": "{who}: ${paid:,} paid, **${pending:,} pending**.",
    "summary.ai.pasted_from": "**{n:,} {n|paste|pastes} marked as copied from {source}**, into fields the worker must write, {where}.",
    "summary.ai.copy_button": "**{n:,} {n|paste|pastes} copied out of an AI assistant with its copy button** (assistant not identified), into fields the worker must write, {where}.",
    "summary.ai.artifact": "**{n:,} {n|text|texts} said to or by an AI assistant** left in the work, {where}.",
    "summary.ai.autotyper": "The **autotyper detector fired on {n:,} {n|response|responses}**{where?, {where}| (all time)}.",
    "summary.ai.other": "{label}: {n:,} {n|item|items}, {where}.",
    "summary.where": "on {more?**{t:,} more {t|task|tasks}**|{t:,} {t|task|tasks}}{p? in {p|{project}|{p} projects: {names}{rest? and {rest} more}}}",
    "summary.ai.copy_paste_top": "In {project}, the worker **{what?{what}|copied {copy_len:,} characters of the task's {source} and, {gap} later, pasted {len:,} characters{field? into \"{field}\"}}**.",
    "summary.ai.copy_paste_rest": "Same (task text copied, then a long answer pasted too fast) {where}.",
    "summary.ai.copy_paste_all": "**Task text copied, then a long answer pasted too fast**, {where}.",
    "summary.ai.detector": "Detector{has_z?: **average z-score {z:.2f}** over {n:,} {n|scored response|scored responses}}{above3?, **{pct}% above 3**}.",
    "summary.ai.projects_flagged": "**{p:,} {p|project|projects} with 50% or more flagged responses**: {names}{rest? and {rest} more}.",
    "summary.ai.n_of_m": "{flagged} of {scored}",
    "summary.ai.paste_signals": "**Paste signals on {pct}%** of {n:,} {n|response|responses} in the last 6 months.",
    "summary.ai.paste_hits": "**AI-marked pastes on {pct}%** of {n:,} {n|task|tasks} with written text in the review window.",
    "summary.ai.untrusted": "**Untrusted input events are {pct}% of key presses** in the last 6 months.",
    "summary.ai.agent": "**An AI agent drove {inputs:,} {inputs|input|inputs} on {n:,} {n|response|responses}** (all time).",
    "summary.ai.recordings": "Session recordings: **{head}**{detail}.",
    "summary.section.time": "Time inflation:",
    "summary.time.longer": "**{n:,} {n|time report|time reports} longer than the tasks {n|it covers|they cover}**{minutes?, by up to **{minutes:,} {minutes|minute|minutes}**}{k? (an unsubmitted attempt may explain {n|it|{k} of them})}",
    "summary.time.extra": "**{n:,} {n|extra time report|extra time reports} on work already fully billed**",
    "summary.time.stretch": "**{n:,} {n|stretch|stretches} of 48 hours or more with more billed hours than one person can work**",
    "summary.time.before_material": "**{n:,} {n|task|tasks} with billed time before the task material was on screen** ({minutes:,} {minutes|minute|minutes} in total)",
    "summary.time.other": "**{n:,} other time {n|finding|findings}**",
    "summary.section.poor": "Poor work:",
    "summary.poor.rejected": "**{n:,} {n|response|responses} rejected**",
    "summary.poor.score0": "**{n:,} {n|response|responses} scored 0 by a reviewer**",
    "summary.poor.other": "**{n:,} other {n|finding|findings}**",
    "summary.section.account": "Account:",
    "summary.account.teams": "on **{n:,} flagged {n|team|teams}** ({names}{rest? and {rest} more})",
    "summary.account.linked": "shares an contact info or IP address with **{n:,} flagged {n|account|accounts}**",
    "summary.account.referred": "**referred by a flagged worker**",
    "summary.account.earlier": "earlier: {items}{rest? and {rest} more}",
    "summary.account.earlier.soft_ban": "**soft ban for {reason}** ({date})",
    "summary.account.earlier.site_block": "**site block for {reason}** ({date})",
    "summary.account.earlier.system_warning": "**system warning for {reason}** ({date})",
    "summary.fyi": "Looping in project {n|contact|contacts}: {names}.",
    "summary.footer.window": "Review window {start} to {end}: {tasks:,} {tasks|task|tasks} in {projects:,} {projects|project|projects} analyzed.",
    "summary.footer.not_analyzed": "Not analyzed yet: paste, time and review evidence is missing from this summary.",
    "summary.copy.label": "Copy as:",
    "summary.copy.markdown": "Markdown",
    "summary.copy.rich": "Rich text",
    "summary.copy.sheet": "Sheet cell",
    "summary.copy.copied_as": "Copied as ",
    "summary.copy.name_markdown": "Markdown",
    "summary.copy.name_rich": "rich text",
    "summary.copy.name_sheet": "a sheet cell",
    "summary.copy.failed": "Could not copy here: use the text below",
    "summary.fallback": "{plain?Plain text|Markdown} (click the text to select all of it, then copy)",

    # --- Prior verdicts ---
    "prior.title": "Prior verdicts",
    "prior.n_on_record": "{n} on record",
    "prior.show_more": "Show {n:,} more",
    "prior.teams": "Teams: {teams}.",
    "prior.team_meta": "({kind}, added {added?{added}|date unknown})",
    "prior.kind.confirmed": "cheating",
    "prior.kind.detector_high": "LLM detector: High",
    "prior.kind.detector_mid": "LLM detector: Mid",
    "prior.kind.suspected": "suspected",
    "prior.kind.cleared": "cleared",

    # --- Tiles ---
    "tiles.ai.title": "AI analysis",
    "tiles.z.label": "Z-score",
    "tiles.z.tip": "Mean of the per-response AI-detection z-scores (review_kind 19), all time. < 2.1 nominal · 2.1–3 watch · > 3 investigate",
    "tiles.zband.very_likely": "investigate",
    "tiles.zband.likely": "watch",
    "tiles.zband.nominal": "nominal",
    "tiles.median": "Median",
    "tiles.scored": "Responses scored",
    "tiles.of": "of {n}",
    "tiles.above3": "Above 3",
    "tiles.above3.tip": "Share of scored responses with z above 3",
    "tiles.paste": "Paste signals (6 mo):",
    "tiles.paste.hits": "AI-marked pastes (review window):",
    "tiles.paste.tip": "{analyzed?Tasks with a paste marked as copied from an AI tool into a field the worker must write (the paste hits of the analysis), out of the tasks with written text in the review window.|Responses with any paste signal, out of the responses of the last 6 months. After an analysis, this shows the paste hits of the analysis.}",
    "tiles.paste.caps": "CAPS",
    "tiles.n": "(n={n:,.0f})",
    "tiles.untrusted": "Untrusted input (6 mo):",
    "tiles.pangram": "Pangram:",
    "tiles.pangram.tip": "Mean Pangram AI-detection score (0 to 1) over this worker's scored fields, all time.",
    "tiles.pangram.none": "no data",
    "tiles.warn_untrusted": "Anomaly: untrusted events exceeded key presses on {n:,.0f} {n|response|responses}.",
    "tiles.activity": "Activity",
    "tiles.earned": "Earned (paid)",
    "tiles.usd": "${n:,.0f}",
    "tiles.pending": "Pending",
    "tiles.created": "Created",
    "tiles.last_work": "Last work",

    # --- Claimed time card ---
    "claimed.title": "Claimed time in the Timeline range (worker-local time)",
    "claimed.peak.label": "Peak 48 hr",
    "claimed.hours_1": "{h:.1f} hr",
    "claimed.peak.of": "of {w} hr",
    "claimed.stretch.label": "Longest stretch without a {rest} hr+ break",
    "claimed.hours_0": "{h:.0f} hr",
    "claimed.stretch.worked": "{h:.0f} hr worked",
    "claimed.chip.no_sleep": "No sleep",
    "claimed.chip.sleep_deprived": "Sleep-deprived",
    "claimed.sleep.periods": "{n} separate periods with under 16 hours of claimed rest per 48 hours",

    # --- Detector score by project ---
    "projscore.head": "{n?{n} {n|project|projects}|No projects} with 50% or more flagged responses",
    "projscore.title": "(projects with {n} or more scored responses)",
    "projscore.col.project": "Project",
    "projscore.col.scored": "Scored",
    "projscore.col.flagged": ">= 2.1",
    "projscore.col.above3": "> 3",
    "projscore.col.flagged.tip": "Share of scored responses with z of 2.1 or more",
    "projscore.col.first3": "First three",
    "projscore.col.first3.tip": "How many of the first three scored responses on the project were flagged",
    "projscore.first3.value": "{f3} of {n}",

    # --- Request row: status card ---
    "request.head.no_worker": "No worker found for this ID",
    "request.head.queued": "Queued · {eta}",
    "request.head.running": "Running · {eta}",
    "request.head.failed": "Last request failed",
    "request.head.no_work_span": "No work {start} to {end}",
    "request.head.covers": "Covers {start} to {end}",
    "request.head.no_work_days": "No work in the last {days} days",
    "request.head.not_analyzed": "Not analyzed yet",
    "request.eta": "ETA ~{m} {m|minute|minutes}",
    "request.eta.now": "ETA any minute",
    "request.status.no_worker": "No worker was found for this ID, so no analysis can be requested.",
    "request.status.queued": "Queued {when}{start? for {start} to {end}}. {eta}. Press Request analysis to check.",
    "request.status.running": "Analysis{start? for {start} to {end}} started {when}. {eta}. Press Request analysis to check.",
    "request.status.failed": "The request made {day?{day} }at {clock} failed: {error}.",
    "request.status.no_reason": "no reason recorded",
    "request.status.nothing": "Nothing to analyze from {start} to {end}{when? (checked {when})}.",
    "request.status.covers": "{pending?Currently covers|Covers} {start} to {end}{when?, analyzed {when}}.",
    "request.gap.earlier": "In the last {days} days, {n} {n|day|days} of earlier work {n|is|are} not covered.",
    "request.gap.newer": "In the last {days} days, {n} {n|day|days} of newer work {n|is|are} not covered.",
    "request.gap.both": "In the last {days} days, {older} {older|day|days} of earlier work and {newer} {newer|day|days} of newer work are not covered.",
    "request.gap.partial": "Work submitted after that time is not covered.",
    "request.status.note": "Note from the last run: {note}.",
    "request.status.not_analyzed": "This worker has not been analyzed yet.",
    "request.nowork": "No work in the last {days} days.",
    "request.nowork.longer": "The last {days} days have {n} {n|task|tasks}.",
    "request.nowork.none_on_record": "None on record in the last 400 days.",
    "request.nowork.last": "Last completed work: {day}{year?, {year}}.",
    "request.rel.just_now": "just now",
    "request.rel.any_minute": "any minute now",
    "request.rel.in.minutes": "in {about?about }{n} {n|minute|minutes}",
    "request.rel.in.hours": "in {about?about }{h} {h|hour|hours}",
    "request.rel.ago.minutes": "{n} {n|minute|minutes} ago",
    "request.rel.ago.hours": "{h} {h|hour|hours} ago",
    "request.rel.at_clock": "at {clock}",
    "request.rel.on_day": "on {day} at {clock}",
    "request.clock.am": "{h}:{m:02d} AM PT",
    "request.clock.pm": "{h}:{m:02d} PM PT",

    # --- Request row: messages after "Request analysis" ---
    "request.msg.no_worker": "No request was made: no worker was found for this ID.",
    "request.msg.not_enough_work": "Not enough work to analyze.",
    "request.msg.just_analyzed": "These dates were analyzed in the last {n} minutes; no new request was made.",
    "request.msg.made": "Request made.",
    "request.msg.started": "Request made; the analysis is starting.",
    "request.msg.write_failed": "The request could not be written: {error}",

    # --- Request row: when the status was read (second line of the status card) ---
    "request.as_of": "As of {day}, {clock}",

    # --- Request row: review window label ---
    "window.label": "Review window",

    # --- Request row: review window choices ---
    "window.last_days": "Last {n} days{count? ({count})}",

    # --- Request row: next run label ---
    "request.next_run": "Next run: {clock}",
    "request.no_work_window": "No work in this window",
    "request.press_to_check": "Press to check",

    # --- Verdict card ---
    "verdict.cat.ai_use": "Disallowed AI use",
    "verdict.head.ai_use": "{n|one instance on a task|a pattern on {n} of {den} tasks} with written text",
    "verdict.cat.time_inflation": "Time inflation",
    "verdict.head.time": "{n|one instance|a pattern} on {items}",
    "verdict.head.time.reports": "{n} of {den} time reports",
    "verdict.head.time.stretches": "{n:,} {n|stretch|stretches} of 48 hours or more",
    "verdict.head.time.billed_before": "{n:,} {n|task|tasks} billed before {n|its|their} material was on screen",
    "verdict.cat.poor_work": "Poor work",
    "verdict.head.poor_work": "{n|one instance on a reviewed task|a pattern on {n} of {den} reviewed tasks}",
    "verdict.card.summary": "{n:,} {n|piece|pieces} of evidence{p?, in {p:,} {p|project|projects}}. {labels}.",
    "verdict.hint.translation_mark": "Check ({label}): translation tools such as DeepL leave the same mark (look for a DeepL footer or text typed first in another language).",
    "verdict.hint.quote_or_allowed": "Check ({label}): the worker may be quoting the model or conversation under review, or the project may allow AI use for this field.",
    "verdict.hint.google_font": "Check ({label}): the Google Sans Text font mark is left by Gemini and also by files opened in Google Drive (a markdown file, for example), so it does not show that the text came from Gemini.",
    "verdict.hint.artifact": "Check ({label}): the worker may be quoting the model or conversation under review.",
    "verdict.hint.copy_then_paste": "Check ({label}): text drafted earlier in another editor looks the same; a long gap between the copy and the paste points to drafting, a long polished paste minutes after copying does not.",
    "verdict.hint.paste_burst": "Check ({label}): drafting in another editor and pasting at the end looks the same, and so do moving text between fields when the log missed the copy and dictation tools that enter text as pastes.",
    "verdict.hint.time_before_material": "Check ({label}): confirm the worker could not already know the material (a reuse rule or an earlier task of the same series) and did not get it outside the platform.",
    "verdict.hint.ai_agent_flag": "Check ({label}): the flag fires when an agent is merely present in the browser; the header chip's tooltip will say how many inputs the agent actually drove.",
    "verdict.hint.autotyper_flag": "Check ({label}): foreign-language or custom keyboards, accessibility tools and translation tools can produce the same input events; in the recording, natural revisions and mistakes fit those, a steady pace with no revisions does not.",
    "verdict.tier.smoking_gun": "Smoking gun",
    "verdict.tier.strong_sign": "Strong sign",
    "verdict.tier.needs_a_look": "Needs a look",
    "verdict.when": "{t} PT",
    "verdict.chars.pasted": "{n:,} characters pasted{whole? (the entire field)}{pct? ({pct}% of the field)}{under_1pct?, under 1% of the field}",
    "verdict.timing.copy_then_paste": "pasted {s} {s|second|seconds} after copying task text",
    "verdict.timing.paste_burst": "{n} fields in {s} {s|second|seconds}",
    "verdict.item.open_report": "Open the response this report was attached to{at_field? at this field}",
    "verdict.item.open_response": "Open this response{at_field? at this field}",
    "verdict.item.open_diff": "Open the paste diff for this response",
    "verdict.rec.open": "Open the recording{at_point? at this point}",
    "verdict.lower_confidence": "Lower-confidence results ({n})",
    "verdict.t3.line": "<b>{title}</b>: {n:,} {n|item|items} on {t:,} {t|task|tasks}. {labels}.",
    "verdict.style.head": "<b>Writing style</b>: pasted fields vs written fields.",
    "verdict.style.special": "Curly quotes, long dashes or the ellipsis character are in {psp} of {pn} pasted fields and in {tsp} of {tn} typed fields.",
    "verdict.style.slips": "Typed fields have {tk:.1f} slips per 1,000 characters (a lowercase &ldquo;i&rdquo;, double spaces, no capital after a period, no space after a comma); pasted fields have {pk:.1f}.",
    "verdict.style.check_first": "Check: an outside editor or smart punctuation adds the same characters, and a second draft is usually cleaner than first notes. Flaws do not indicate human writing: they are sometimes added to pasted text to appear human.",
    "verdict.style.examples": "Pasted fields with these characters: {links}",
    "verdict.no_evidence": "Analysis revealed no hard evidence.",
    "verdict.no_evidence.try": "Perhaps try extending the review window?",
    "verdict.unchecked.line": "{pre} on {np:,} {np|project|projects} ({nr:,} {nr|response|responses}): {plist}. {why}{syn}",
    "verdict.unchecked.livecompare": "LiveCompare: read the conversations on the synthetic project",
    "verdict.log_limit": "{n:,} {n|response|responses} reached the paste log's 500-event limit; pastes after that point were not recorded.",
    "verdict.rule_text_changed": "The rule text of a project may have changed after a response was submitted; the rule in force at submission was used.",

    # --- Evidence lines (verdict card and evidence summary) ---
    "evidence.paste_mark.label.named": "Pasted from {platform}",
    "evidence.paste_mark.label.small_part": "{named?Pasted from {platform}|AI copy-button mark}, but a small part of the field",
    "evidence.paste_mark.label.task_ai": "{named?Pasted from {platform}|AI copy-button mark}, but the text is the task's own AI reply",
    "evidence.paste_mark.label.own_assistant": "AI copy-button mark, but this task has its own AI assistant",
    "evidence.paste_mark.label.unnamed": "Pasted with an AI assistant's copy button (tool not named)",
    "evidence.paste_mark.label.google_font": "Google font mark only (Gemini, or a file opened in Google Drive)",
    "evidence.paste_mark.why": "The paste log marks this paste as copied {named?from {platform}|out of an AI assistant with its copy button; which assistant is not identified}.",
    "evidence.field_rule.explicit": "Field \"{field}\": the project text forbids AI for this field.",
    "evidence.field_rule.default": "Field \"{field}\": no text allows AI for this field, so the default (disallowed) applies.",
    "evidence.paste_mark.why.own_assistant": "The task has its own AI assistant on the page, whose copy button may leave the same mark: check where the text came from.",
    "evidence.paste_mark.why.small_part": "The pasted text is under a fifth of the submitted field, so it may be a quotation, or a looked-up word, translation or character, inside the worker's own writing.",
    "evidence.paste_mark.why.task_ai": "The same text is submitted in \"{ai_field}\", a field of this task that holds an AI's reply, so the worker may be quoting the task's AI rather than using one to write.",
    "evidence.paste_mark.why.google_font": "The paste log marks this paste with the Google Sans Text font only. Gemini leaves that mark, and so do files opened in Google Drive, so it does not show where the text came from.",
    "evidence.rule_text_changed": "The rule text changed after this was submitted; the rule in force at submission was used.",
    "evidence.paste_mark_in_task.label": "{named?Pasted from {platform}|AI copy-button mark}, but the text was copied from the task itself",
    "evidence.paste_mark_in_task.why": "The paste log marks this paste as copied {named?from {platform}|out of an AI assistant with its copy button}, but the same text was copied inside this task earlier (from \"{copied_from}\").",
    "evidence.artifact.label": "AI artifact left in the work",
    "evidence.artifact.label.task_ai": "AI reply text, but it is the task's own AI reply",
    "evidence.artifact.why": "This text reads as something said to or by an AI assistant ({text_type}), it is in {where}{recurs?, and the same text recurs on {recur_tasks} {recur_tasks|task|tasks}}.",
    "evidence.artifact.why.task_ai": "The same text is submitted in \"{ai_field}\", a field of this task that holds an AI's reply, so it may have come from the task rather than from an assistant the worker used.",
    "evidence.artifact.text_type.request_to_write_answer": "request to write answer",
    "evidence.artifact.text_type.assistant_reply_framing": "assistant reply framing",
    "evidence.artifact.text_type.chat_interface_text": "chat interface text",
    "evidence.artifact.text_type.unfilled_placeholder": "unfilled placeholder",
    "evidence.artifact.where.paste_and_root": "logged paste and delivered root text",
    "evidence.artifact.where.paste": "logged paste",
    "evidence.artifact.where.root": "delivered root text",
    "evidence.artifact.where.record": "the record",
    "evidence.autotyper_flag.label": "Platform flag: automated typing detected",
    "evidence.autotyper_flag.why": "The autotyper detector fired on this response.",
    "evidence.ai_agent_flag.label": "Platform flag: AI agent detected",
    "evidence.ai_agent_flag.why": "The AI-agent detector fired on this response.",
    "evidence.platform_flag.why.no_detail": "The platform records the flag only, with no detail.",
    "evidence.copy_then_paste.label": "Copied task text, then pasted a long answer{fast? too fast}",
    "evidence.copy_then_paste.why": "The worker copied {copy_len:,} characters of the task's {source} and, {gap} later, pasted {len:,} characters into \"{field}\".",
    "evidence.copy_then_paste.why.not_from_task": "The pasted text was not copied from anywhere inside the task.",
    "evidence.copy_then_paste.why.fast": "That is more than can plausibly be typed in that time (over 80 words a minute), so the text was produced somewhere else.",
    "evidence.copy_then_paste.why.slow": "The text could have plausibly been typed in that time, so this is a weaker sign.",
    "evidence.copy_then_paste.why.drafted": "Text drafted earlier in another editor would look the same: compare with the worker's other tasks.",
    "evidence.copy_source.instructions": "instructions",
    "evidence.copy_source.on_page": "on-page text",
    "evidence.gap.seconds": "{gap_s} {gap_s|second|seconds}",
    "evidence.gap.minutes": "{gap_min} {gap_min|minute|minutes}",
    "evidence.field.none": "a field",
    "evidence.paste_burst.label": "Several long answers pasted within a minute",
    "evidence.paste_burst.why": "Within {span_s} {span_s|second|seconds} the worker pasted long texts into {fields_n} different fields ({chars:,} characters in total), none of it copied from inside the task. Answers for several fields were ready at the same moment.",
    "evidence.time_report.label.longer": "Time report longer than the tasks{maybe? (possibly explained by an unsubmitted attempt)}",
    "evidence.time_report.label.topup_full": "Extra time report on work already fully billed{maybe? (possibly explained by an unsubmitted attempt)}",
    "evidence.time_report.label.slightly_over": "Time report slightly over the tasks it covers",
    "evidence.time_report.label.topup_left": "Later time report exceeds what was left of the task windows",
    "evidence.time_report.quote": "Report of {report_h} hr filed {filed_at:%Y-%m-%d %H:%M} PT.",
    "evidence.time_report.quote.over": "The {tasks} {tasks|task|tasks} it can cover {tasks|was|were} open for {cover_h} hr in total: {over_h} hr more than fits.",
    "evidence.time_report.quote.left": "Earlier reports had already billed {before_h} hr against {gate_h} hr of open task time{full?, so nothing was left to bill|; only {left_h} hr was left}.",
    "evidence.time_report.why": "A time report cannot cover more time than the tasks it bills were open (first serve to submission, every attempt counted).",
    "evidence.time_report.why.no_attempt": "No unsubmitted attempt on this project sits around the filing.",
    "evidence.time_report.why.attempts": "Unsubmitted attempts on this project around the filing add up to {holds_h} hr, {maybe?which could explain the excess|less than the excess}.",
    "evidence.time_report.why.batch": "Matched to its task as part of a batch of per-task filings.",
    "evidence.time_stretch.label": "More billed hours than one person can work",
    "evidence.time_stretch.quote": "At least {floor_h} billed hours must fall inside the {length_h} hours from {start_at:%Y-%m-%d %H:%M} to {end_at:%Y-%m-%d %H:%M} PT, however the reports are placed within their tasks.",
    "evidence.time_stretch.why": "The line for what one person can work is two-thirds of the clock: {line_h} of {length_h} hours. Placing each report at the end of its task gives {end_anchored_h} hours in this stretch.",
    "evidence.rejection.label.auto": "Automatic rejection",
    "evidence.rejection.label": "Rejected",
    "evidence.rejection.why": "This response was rejected: {no_reason?no reason recorded|{reason}}.",
    "evidence.review_score_0.label.auto_qc": "Automated check scored it 0",
    "evidence.review_score_0.label": "Reviewer scored it 0, {comment?with a comment|no comment}",
    "evidence.review_score_0.why.auto_qc": "An automated check scored this response 0.",
    "evidence.review_score_0.why": "A reviewer scored {root?the worker's own version|a version of this response} 0.",
    "evidence.review_score_0.why.comment": "Read the comment against the worker's text: whether the defect is real is the reader's call.",
    "evidence.review_score_0.why.no_comment": "No comment was left, so the defect cannot be checked from the record.",
    "scope.unchecked.callback": "AI use could not be checked on {np:,} {np|project|projects} ({nr:,} {nr|response|responses}): {plist}. Their responses are submitted through the API from an external tool, so there is no work log on the platform to read.{syn}",
    "scope.unchecked.no_labels": "Field rules unavailable on {np:,} {np|project|projects} ({nr:,} {nr|response|responses}): {plist}. The LLM detector has no labels for this project ({code}).",
    "scope.unchecked.not_fetched": "Field rules unavailable on {np:,} {np|project|projects} ({nr:,} {nr|response|responses}): {plist}. The LLM detector's labels for this project have not been fetched.",
    "scope.detector_code.none": "no labels",

    # --- Evidence lines: billed time before the material was on screen ---
    "evidence.time_before_material.label": "Billed time before the task material was on screen{one_task? (one task)}",
    "evidence.time_before_material.quote": "{minutes_before} of the {minutes} billed minutes fall before the task material was on screen. Billed window from {billed_start_at:%Y-%m-%d %H:%M} PT; {exposed_at?material first on screen {exposed_at:%H:%M} PT ({how})|the material was never on screen in any recording of the task, submitted {window_end_at:%H:%M} PT}.",
    "evidence.time_before_material.why": "The time report was placed on this one task and counted back from the submission. The recordings of the task page ({views_read} read) show when the task's own text first came on screen; nothing was typed or pasted before that, the project has no file or link the work could have been done from, and the worker's recording coverage is normal.",
    "exposure.how.pane_scrolled": "a pane was scrolled",
    "exposure.how.at_load": "at load",
    "exposure.how.scrolled_into_view": "scrolled into view",
    "exposure.how.appeared": "the material appeared on the page",

    # --- Session recordings (Datadog) ---
    "datadog.head.title": "Session recordings",
    "datadog.head.flags": "{n} {n|anomaly|anomalies} in {m} {m|recording|recordings} read",
    "datadog.head.read": "{n} read",
    "datadog.check_first": "Check: none of these is proof by itself. Even typing speed across character classes fits copying from a prepared text as well as an autotyper; text that appears without typing or a paste also fits drag-and-drop, autofill and dictation.{extra} Open the recordings.",
    "datadog.check_first.fast_after_output": "A fast entry after model output also fits an answer drafted before the output arrived, or an entry that does not engage the output (low-quality work, not AI use).",
    "datadog.check_first.typed_roundtrip": "Own text typed back in a different version also fits a rewrite by hand; strong evidence only where the project forbids rewording tools.",
    "datadog.item.task": "task {id}",
    "datadog.item.on_page": "{dur} on the page",
    "datadog.dur": "{h?{h} hr }{m} min",
    "datadog.cov.read": "{n} of {m} recordings of task pages read (2 minutes or longer).",
    "datadog.cov.masked": "The recorder masks what is typed in {k} of them, so the typing tests cannot read {k|it|them}.",
    "datadog.cov.partly_masked": "The recorder masks some of the fields in {k} {k|recording|recordings}, so the typing tests read only part of what was typed there.",
    "datadog.cov.typing": "{n?The typing tests had enough typed text in {n} of them.|Not enough text was typed in them to run the typing tests.}",
    "datadog.cov.typing.rest": "Not enough text was typed in the rest to run the typing tests.",
    "datadog.cov.readlat": "{n?The read-latency test had model output to anchor on in {n} of them.|The read-latency test had no model output to anchor on.}{c? {c} {c|copy|copies} of own text checked for a typed round trip.}",
    "datadog.cov.fetched": "Read from Datadog {t} PT (recordings are kept about 30 days).",
    "datadog.cov.long_pastes": "Datadog recorded {n} {n|paste|pastes} longer than 5,000 characters, where the paste log cuts off (longest {longest:,}).",
    "datadog.time.summary": "Time on task pages: {open} open, {fg} in the foreground, over {n} {n|task|tasks} in the analyzed window",
    "datadog.table.first_opened": "First opened (PT)",
    "datadog.table.page_views": "Page views",
    "datadog.table.on_page": "On the page",
    "datadog.table.foreground": "In the foreground",
    "datadog.table.pastes_head": "Pastes (Datadog)",
    "datadog.table.recording": "Recording",
    "datadog.table.pastes": "{n} ({chars:,} characters)",
    "datadog.table.open": "Open",
    "datadog.table.top60": "The 60 tasks with the most time on the page are listed.",

    # --- Session recording flags ---
    "ddflag.flat": "Digits, capitals and symbols are typed as fast as lowercase letters{n_rec? {n_rec|in the one recording read|across {n_rec} recordings}} (digits {digit:.2f}x, capitals {upper:.2f}x, symbols {sym:.2f}x of the lowercase interval; {n_lower} lowercase keystrokes).",
    "ddflag.machine_keys": "{fast} of {keys:,} keystrokes arrived 30 ms or less after the one before{n_rec? {n_rec|in the one recording read|across {n_rec} recordings}}.",
    "ddflag.one_char_fixes": "{pct}% of {n} typing corrections remove exactly one character{n_rec? {n_rec|in the one recording read|across {n_rec} recordings}}.",
    "ddflag.odd_typos": "{pct}% of {n} corrected typos replace a digit, capital or symbol with a lowercase letter{n_rec? {n_rec|in the one recording read|across {n_rec} recordings}}.",
    "ddflag.fast_fixes": "Typos are corrected a median {ms} ms after they are typed ({n} corrections){n_rec? {n_rec|in the one recording read|across {n_rec} recordings}}.",
    "ddflag.no_typos": "{n} {n|correction|corrections} in {keys:,} keystrokes{n_rec? {n_rec|in the one recording read|across {n_rec} recordings}}.",
    "ddflag.mouse_while_typing": "The mouse moves during {runs_mouse} of {runs} sustained typing runs{n_rec? {n_rec|in the one recording read|across {n_rec} recordings}}.",
    "ddflag.agent_driving.pooled": "A program, not a pointer, dispatched clicks in {n} of {n_rec} recordings.",
    "ddflag.long_no_pause.pooled": "{n} {n|long field was|long fields were} typed at {cpm} characters/minute or more with no long pauses.",
    "ddflag.unexplained.pooled": "Text appeared without typing or a recorded paste in {n} fields ({min_chars} characters or more each).",
    "ddflag.retype.pooled": "Text was deleted and typed back word for word {n|once|{n} times}.",
    "ddflag.fast_after_output.pooled": "Text was entered sooner after new model output appeared than the output could be skimmed ({n|once|{n} times}).",
    "ddflag.typed_roundtrip.pooled": "The worker's own text was copied out of a field and a different version typed back {n|once|{n} times}.",
    "ddflag.flat_some": "Digits, capitals and symbols are typed as fast as lowercase letters in {n} of {n_rec} recordings.",
    "ddflag.agent_driving.recording": "{dispatched} clicks were dispatched by a program, not a pointer ({clicks} clicks in the recording).",
    "ddflag.long_no_pause.recording": "{chars:,} characters at {cpm:,} characters/minute with no long pauses.",
    "ddflag.unexplained.recording": "{chars:,} characters appeared in a field without typing or a recorded paste ({arrivals} {arrivals|arrival|arrivals}; {typed:,} characters typed in the field).",
    "ddflag.retype.recording": "{chars:,} characters were deleted and typed back word for word.",
    "ddflag.fast_after_output.recording": "{entered:,} characters were entered {latency_s} {latency_s|second|seconds} after {output_chars:,} characters of model output appeared (a fast skim of that output takes {skim_s} seconds).",
    "ddflag.typed_roundtrip.recording": "{copied:,} characters of the worker's own text were copied out of a field and a different version ({shape}) was typed in their place {gap_s} {gap_s|second|seconds} later.",
    "ddnote.events_cut": "more than {max_events:,} events: the list is cut",
    "ddnote.paste_log_unread": "paste log not read for the text-arrival test",
    "ddnote.gated_unread": "gated inputs not read: the read-latency test was not run",
    "ddnote.copy_log_unread": "copy log not read: the typed round-trip test was not run",
    "ddnote.tools_not_loaded": "replay tools not loaded: {error}",
    "ddnote.time_budget": "{n} of {m} recordings read (time budget)",
    "ddnote.token_refused": "recordings not readable with this token ({error})",

    # ======================================================================
    # ADMIN ACTIONS
    # ======================================================================

    # --- Admin actions list ---
    "adminlist.title": "Admin actions",
    "adminlist.count": "{n} {n|entry|entries}",
    "adminlist.empty": "No blocks, bans, warnings, negative flags or notes of concern on record.",
    "adminlist.verb.soft_ban": "Soft-banned",
    "adminlist.verb.site_block": "Site blocked",
    "adminlist.verb.project_block": "Blocked from {project?<b>{project}</b>|{n?{n} projects|a project}}",
    "adminlist.verb.project_block_removed": "Project block removed from {project?<b>{project}</b>|{n?{n} projects|a project}}",
    "adminlist.verb.site_block_removed": "Site block removed",
    "adminlist.verb.system_warning": "System warning sent",
    "adminlist.verb.site_approval": "Approved for the site",
    "adminlist.flagged": "Flagged &ldquo;{flag}&rdquo;",
    "adminlist.note.pinned": "Pinned note",
    "adminlist.note.plain": "Note",
    "adminlist.event.for_reason": "{what} for {reason}{actor?, by {actor}}",
    "adminlist.event.by": "{what}, by {actor?{actor}|the rules engine}",
    "adminlist.event.reason": "{what}{actor?, by {actor}}: {reason}",
    "adminlist.line": "{event}{note?: &ldquo;{note}&rdquo;|.}",
    "adminlist.link.slack": "Slack thread &rarr;",
    "adminlist.link.other": "Link &rarr;",
    "adminlist.lower_priority": "Lower-priority entries ({n})",
    "adminlist.times_pt": "All times in Pacific time (PT).",

    # ======================================================================
    # RECENT WORK
    # ======================================================================

    # --- Recent work list ---
    "recent.title": "Recent work",
    "recent.count": "{n:,} {n|response|responses} in the last 30 days",
    "recent.empty": "No task responses submitted and no time reported in the last 30 days.",
    "recent.responses": "{n:,} {n|response|responses}",
    "recent.reported": "{h?{h} hr{m? {m} min}|{m} min} reported",
    "recent.time.am": "{h}:{m:02d} AM",
    "recent.time.pm": "{h}:{m:02d} PM",
    "recent.prev": "Previous",
    "recent.page.day": "Day {first} of {total}",
    "recent.page.days": "Days {first} to {last} of {total}",
    "recent.next": "Next",
    "recent.limit": "Showing the latest {n:,} responses.",
    "recent.footer": "Last 30 days. All times in Pacific time (PT). Reported time is shown on the day the report was filed.",
    "recent.not_shown": "Not shown: {n|1 platform copy or API submission|{n:,} platform copies and API submissions}.",

    # ======================================================================
    # TEAMS
    # ======================================================================

    # --- Teams panel ---
    "teams.title": "Teams",
    "teams.count": "{n} flagged {n|team|teams}",
    "teams.empty": "No flagged team memberships (0).",
    "teams.kind.confirmed": "Cheating teams ({n})",
    "teams.kind.detector_high": "LLM detector: High ({n})",
    "teams.kind.detector_mid": "LLM detector: Mid ({n})",
    "teams.kind.suspected": "Suspected or flagged ({n})",
    "teams.kind.cleared": "Cleared ({n})",
    "teams.added": "added {d}",

    # ======================================================================
    # LINKED ACCOUNTS
    # ======================================================================

    # --- Linked accounts panel ---
    "linkedpanel.section": "Linked accounts",
    "linkedpanel.section_count": "{n} linked{red?, {red} blocked or flagged}",
    "linkedpanel.title": "Linked accounts ({n})",
    "linkedpanel.red_count": "{n} blocked or flagged",
    "linkedpanel.intro": "Accounts sharing contact info or IP address with this worker.",
    "linkedpanel.shares": "shares {matched}",
    "linkedpanel.blocked": "blocked {date}",
    "linkedpanel.soft_banned": "soft-banned",
    "linkedpanel.cheating_teams": "{n} {n|cheating team|cheating teams}",
    "linkedpanel.suspected_teams": "{n} {n|suspected or flagged team|suspected or flagged teams}",
    "linkedpanel.none": "No linked accounts (0).",
    "linkedpanel.referrals": "Referrals",
    "linkedpanel.referred_by": "Referred by",
    "linkedpanel.referred": "Referred {n} {n|worker|workers}",
    "linkedpanel.referred_red": "{n} since blocked or flagged",
    "linkedpanel.ip.title": "IP addresses",
    "linkedpanel.ip.intro": "Signup and the last two sign-in IPs that the platform's IP lookup marks as VPN, Tor or proxy. Check: about 1 in 9 approved workers signs in from an IP marked VPN, and 1 in 4 from one marked proxy; iCloud Private Relay (Apple) and company gateways such as Zscaler are marked VPN too.",
    "linkedpanel.ip.tor": "Tor",
    "linkedpanel.ip.vpn_active": "VPN (active)",
    "linkedpanel.ip.vpn": "VPN",
    "linkedpanel.ip.proxy": "proxy",
    "linkedpanel.ip.fraud_score": "fraud score {n}",
    "linkedpanel.ip.looked_up": "looked up {date}",
    "linkedpanel.ip.shared": "{n:,} other accounts share one of this worker's IP addresses. IP matches are left out of the linked accounts above (more than 50: likely a VPN or a shared network).",

    # ======================================================================
    # TIMELINE
    # ======================================================================

    # --- Section heading ---
    "timeline.title": "Timeline",
    "timeline.note": "Times in worker-local time.",

    # --- Weekly claimed hours chart ---
    "weekly.chart_title": "Weekly claimed hours",
    "weekly.chart_legend": "(yellow 60 hr+, red 80 hr+)",
    "weekly.fulltime_line": "40 hr full-time",
    "weekly.hover": "Week of %{x|%b %d, %Y}<br><b>%{y:.1f} hr</b> claimed · %{customdata} entries",
    "weekly.empty": "No claimed hours for this worker.",

    # ======================================================================
    # LABELS
    # ======================================================================

    # --- Admin action reasons ---
    "admin.reason.hourly_rate_above_threshold": "Hourly rate above threshold",
    "admin.reason.gold_standard_above_threshold": "Gold-standard score above threshold",
    "admin.reason.pop_quiz_below_threshold": "Pop-quiz gold-standard score below threshold",
    "admin.reason.time_inflation": "time inflation",
    "admin.reason.llm_cheating": "LLM cheating",
    "admin.reason.low_quality": "low quality",
    "admin.reason.coding_cheater": "coding cheater",
    "admin.reason.starter_assessment_cheater": "starter assessment cheater",
    "admin.reason.poor_free_response": "poor free response",
    "admin.reason.failed_gold_standard_purgatory": "failed gold-standard purgatory",
    "admin.reason.low_review_scores": "low review scores",
    "admin.reason.multiple_accounts": "multiple accounts",
    "admin.reason.idv_declined": "Identity verification declined",
    "admin.reason.paypal_email_blocked": "PayPal email blocked",
    "admin.reason.avg_review_score_below_threshold": "Average review score below threshold",
    "admin.reason.fraudulent_phone": "Fraudulent phone number",
    "admin.reason.response_quality_threshold": "Task response quality metric threshold",
    "admin.reason.high_llm_proxy_spend": "High LLM proxy spend",
    "admin.reason.expert_starter_assessment_cheater": "expert starter assessment cheater",
    "admin.reason.referral_spamming": "referral spamming",
    "admin.reason.linkedin_blocked": "LinkedIn profile blocked",
    "admin.reason.disposable_email": "Disposable email domain",

    # --- How a linked account matched ---
    "linked.matched.email": "email",
    "linked.matched.phone": "phone",
    "linked.matched.linkedin": "LinkedIn",
    "linked.matched.ip": "IP address",
    "linked.matched.name": "name",
    "linked.matched.birthdate": "birthdate",

    # --- Which sign-in an IP is from ---
    "ips.used_for.current": "current sign-in",
    "ips.used_for.previous": "previous sign-in",
    "ips.used_for.signup": "signup",

    # ======================================================================
    # SUSPICIOUS WORKERS INVESTIGATION ONLY
    # (texts the many-worker app shows that the one-worker app does not have)
    # ======================================================================

    # --- the list ---
    "bulk.list.hot": "Showing the hot list: the {n} workers with the highest average AI-detection z-score. Paste worker IDs above to list those workers instead.",
    "bulk.list.pasted": "Showing {n} {n|worker|workers} from the pasted IDs.",
    "bulk.list.empty": "No worker was found for the pasted IDs.",
    "bulk.list.not_found": "No worker found for: {ids}.",
    "bulk.list.bad": "Not a worker ID: {ids}.",
    "bulk.list.cut": "Only the first {max} IDs are used; {n} more were left out.",
    "bulk.summary": "{analyzed} analyzed · {running} running · {queued} queued · {failed?{failed} failed · }{none} not analyzed",
    "bulk.as_of": "As of {when}. Press Refresh to check for finished analyses.",
    "bulk.when": "{day}, {clock} PT",
    "bulk.page.option": "Workers {a} to {b} of {n}",
    "bulk.page.size": "{n} per page",

    # --- Request analysis ---
    "bulk.msg.no_ids": "No request was made: paste worker IDs first. The hot list is analyzed automatically.",
    "bulk.msg.none_found": "No request was made: no worker was found for the pasted IDs.",
    "bulk.msg.made": "{n} {n|request|requests} made{started?; the analysis is starting| and waiting for the next scheduled run}.{skipped? {skipped} already waiting, running or analyzed in the last {recent} minutes.}",
    "bulk.msg.nothing_new": "No new request was made: every listed worker is already waiting, running or was analyzed in the last {recent} minutes.",
    "bulk.msg.write_failed": "The requests could not be written: {error}",

    # --- one worker ---
    "bulk.worker.rank": "#{rank} on the hot list",
    "bulk.worker.open": "Open in Worker Investigation",
    "bulk.status.running": "Analysis running since {when}",
    "bulk.status.queued": "Queued {when}",
    "bulk.status.failed": "Last request failed: {error}",
    "bulk.status.analyzed": "Analyzed {when} · covers {start} to {end}",
    "bulk.status.none": "Not analyzed yet",

    # --- key numbers ---
    "bulk.hits.scored": "Responses scored",
}


import re as _wi_re


def _wi_split(s, sep):
    """s split at sep characters that are outside any {...}."""
    out, depth, cur = [], 0, ''
    for c in s:
        if c == '{':
            depth += 1
        elif c == '}':
            depth -= 1
        if c == sep and depth == 0:
            out.append(cur); cur = ''
        else:
            cur += c
    return out + [cur]


def _wi_fill(s, kw):
    out, i = [], 0
    while i < len(s):
        c = s[i]
        if s.startswith('{{', i) or s.startswith('}}', i):
            out.append(c); i += 2; continue
        if c != '{':
            out.append(c); i += 1; continue
        depth, j = 0, i
        while True:
            if s.startswith('{{', j) and depth > 0:
                j += 2; continue
            if s[j] == '{':
                depth += 1
            elif s[j] == '}':
                depth -= 1
                if depth == 0:
                    break
            j += 1
        body = s[i + 1:j]
        m = _wi_re.match(r'(\w+)([|?])(.*)\Z', body, _wi_re.S)
        if m and m.group(2) == '|':                 # {n|one|many}
            one, many = _wi_split(m.group(3), '|')
            out.append(_wi_fill(one if kw[m.group(1)] == 1 else many, kw))
        elif m:                                      # {name?shown when name has a value|otherwise}
            parts = _wi_split(m.group(3), '|') + ['']
            out.append(_wi_fill(parts[0] if kw.get(m.group(1)) else parts[1], kw))
        else:
            out.append(('{' + body + '}').format(**kw))
        i = j + 1
    return ''.join(out)


def wi_t(key, **kw):
    """Text for key. {name} is filled from kw; {n|one|many} picks a form by the count n (one when n == 1);
    {name?text} shows text only when name has a value (not missing, empty or 0), {name?text|other} shows other instead."""
    s = WI_WORDING[key]
    return _wi_fill(s, kw) if kw else s



def _wi_args(a):
    """Raw values as the warehouse returns them (a JSON string, a dict or nothing) -> dict."""
    import json as _j
    if isinstance(a, dict):
        return dict(a)
    if isinstance(a, str) and a:
        try:
            v = _j.loads(a)
            return v if isinstance(v, dict) else {}
        except ValueError:
            return {}
    return {}


def wi_tk(key, args=None, more=(), **extra):
    """Text for a key the pipeline named, from its raw values; None when the key (or one it names) is not in this catalog or a value is
    missing, so the caller shows the pipeline's own text instead. Values: a whole-number float is passed as an int (2.0 shows as 2);
    a name ending in _at holds a UTC time and is passed as Pacific time (the entry gives its format: {filed_at:%H:%M}); a name ending
    in _key holds another key, whose text is passed under the name without _key. more: further sentence keys, joined with a space.
    extra: values the app adds."""
    import pandas as _p
    try:
        d = {}
        for k, v in _wi_args(args).items():
            if isinstance(v, float) and v.is_integer():
                v = int(v)
            elif k.endswith('_at') and isinstance(v, str) and v:
                t = _p.Timestamp(v)
                v = (t.tz_localize('UTC') if t.tzinfo is None else t).tz_convert('America/Los_Angeles').tz_localize(None)
            d[k] = v
        d.update(extra)
        for k in [k for k in d if k.endswith('_key')]:
            try:      # a key this catalog lacks is left out: only an entry that uses it falls back
                d[k[:-4]] = wi_t(d[k], **d)
            except Exception:
                pass
        return ' '.join((wi_t(k, **d) if d else WI_WORDING[k].format()) for k in [key] + list(more or []))
    except Exception:
        return None


def wi_ev_shown(df):
    """Evidence rows (EVIDENCE_T) with tier_label, why and quote from this catalog where the pipeline named a key (label_key, text_key,
    quote_key; values in text_args, further sentences in its why_more / quote_more). Elsewhere the pipeline's own text stays."""
    if df is None or not len(df) or 'text_args' not in df.columns:
        return df
    df = df.copy()
    for col, kc, mc in (('tier_label', 'label_key', None), ('why', 'text_key', 'why_more'), ('quote', 'quote_key', 'quote_more')):
        if kc not in df.columns or col not in df.columns:
            continue
        vals = []
        for _, r in df.iterrows():
            k, t = r[kc], None
            if isinstance(k, str) and k:
                a = _wi_args(r['text_args'])
                t = wi_tk(k, a, a.get(mc) or () if mc else ())
            vals.append(r[col] if t is None else t)
        df[col] = vals
    return df



def _wi_check():
    """Entries whose {...} syntax is malformed (unbalanced braces, a count form without two forms, a bad field)."""
    import string
    bad = []

    def walk(s):
        i = 0
        while i < len(s):
            if s.startswith('{{', i) or s.startswith('}}', i):
                i += 2
                continue
            if s[i] == '}':
                raise ValueError('a } without its {')
            if s[i] != '{':
                i += 1
                continue
            depth, j = 0, i
            while True:
                if j >= len(s):
                    raise ValueError('a { without its }')
                if s.startswith('{{', j) and depth > 0:
                    j += 2
                    continue
                if s[j] == '{':
                    depth += 1
                elif s[j] == '}':
                    depth -= 1
                    if depth == 0:
                        break
                j += 1
            body = s[i + 1:j]
            m = _wi_re.match(r'(\w+)([|?])(.*)\Z', body, _wi_re.S)
            if m and m.group(2) == '|':
                forms = _wi_split(m.group(3), '|')
                if len(forms) != 2:
                    raise ValueError('{%s|...} needs exactly two forms' % m.group(1))
                for f in forms:
                    walk(f)
            elif m:
                forms = _wi_split(m.group(3), '|')
                if len(forms) > 2:
                    raise ValueError('{%s?...} takes at most two parts' % m.group(1))
                for f in forms:
                    walk(f)
            else:
                parsed = list(string.Formatter().parse('{' + body + '}'))
                if len(parsed) != 1 or not parsed[0][1] or not _wi_re.match(r'\w+\Z', parsed[0][1]):
                    raise ValueError('{%s} is not a value name' % body)
            i = j + 1

    for k, s in WI_WORDING.items():
        if not isinstance(s, str):
            bad.append('%s: not text' % k)
            continue
        if '%{' in s:          # a chart hover template, filled by the chart, not by wi_t
            continue
        try:
            walk(s)
        except Exception as e:
            bad.append('%s: %s' % (k, e))
    return bad


_wi_bad = _wi_check()
if _wi_bad:
    raise ValueError('Malformed wording entries:\n' + '\n'.join(_wi_bad))
