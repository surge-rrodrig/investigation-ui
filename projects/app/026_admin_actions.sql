-- Cell 26: Admin actions
-- type SQL, cellId 01a22cac-9367-76fd-bc30-53cf9fea136f
-- output admin_actions

with enforcement as (
  select q.created_at as event_at,
         'Enforcement' as category,
         case q.action
           when 1 then 'project_block'
           when 2 then 'site_block'
           when 3 then 'project_block_removed'
           when 4 then 'site_block_removed'
           when 5 then 'site_approval'
           when 6 then 'system_warning'
           when 7 then 'soft_ban'
         end as action_code,
         iff(q.reason between 0 and 24, q.reason, null) as reason_code,      -- null: no reason recorded (none, or a code this list does not know)
         coalesce(q.reason in (6, 7, 8, 9, 10, 11, 12, 13, 14, 21, 22), false) as admin_reason,      -- a reason an admin picked ("Admin: ..." on the platform)
         case q.reason
           when 1 then {{ WI_WORDING['admin.reason.hourly_rate_above_threshold'] }}
           when 2 then {{ WI_WORDING['admin.reason.gold_standard_above_threshold'] }}
           when 5 then {{ WI_WORDING['admin.reason.pop_quiz_below_threshold'] }}
           when 6 then {{ WI_WORDING['admin.reason.time_inflation'] }}
           when 7 then {{ WI_WORDING['admin.reason.llm_cheating'] }}
           when 8 then {{ WI_WORDING['admin.reason.low_quality'] }}
           when 9 then {{ WI_WORDING['admin.reason.coding_cheater'] }}
           when 10 then {{ WI_WORDING['admin.reason.starter_assessment_cheater'] }}
           when 11 then {{ WI_WORDING['admin.reason.poor_free_response'] }}
           when 12 then {{ WI_WORDING['admin.reason.failed_gold_standard_purgatory'] }}
           when 13 then {{ WI_WORDING['admin.reason.low_review_scores'] }}
           when 14 then {{ WI_WORDING['admin.reason.multiple_accounts'] }}
           when 15 then {{ WI_WORDING['admin.reason.idv_declined'] }}
           when 16 then {{ WI_WORDING['admin.reason.paypal_email_blocked'] }}
           when 17 then {{ WI_WORDING['admin.reason.avg_review_score_below_threshold'] }}
           when 18 then {{ WI_WORDING['admin.reason.fraudulent_phone'] }}
           when 19 then {{ WI_WORDING['admin.reason.response_quality_threshold'] }}
           when 20 then {{ WI_WORDING['admin.reason.high_llm_proxy_spend'] }}
           when 21 then {{ WI_WORDING['admin.reason.expert_starter_assessment_cheater'] }}
           when 22 then {{ WI_WORDING['admin.reason.referral_spamming'] }}
           when 23 then {{ WI_WORDING['admin.reason.linkedin_blocked'] }}
           when 24 then {{ WI_WORDING['admin.reason.disposable_email'] }}
         end as reason,      -- shown; null for code 0 (admin action), code 4 (rules engine: the list says "by the rules engine") and no reason recorded
         null as flag_name,
         null as flag_polarity,
         null as flag_method,
         actor.euid as actor_euid,
         actor.first_name as actor_name,
         p.name as project_name,
         regexp_replace(q.text, '<[^>]+>', '') as detail
  from fivetran_database.postgres_rds_public.quality_control_logs q
  left join fivetran_database.postgres_rds_public.users actor on actor.id = q.by_user_id
  left join fivetran_database.postgres_rds_public.projects p on p.id = q.project_id
  where q.user_id = (select coalesce(max(id), trim({{ worker_id }})) from fivetran_database.postgres_rds_public.users where id = trim({{ worker_id }}) or euid = upper(trim({{ worker_id }})))
    and not q._fivetran_deleted
    and q.action in (1, 2, 3, 4, 5, 6, 7)
    and coalesce(q.reason, -1) <> 3
),
flags as (
  select a.created_at as event_at,
         'Flag' as category,
         'flag' as action_code,
         null as reason_code,
         false as admin_reason,
         null as reason,
         f.name as flag_name,
         f.polarity as flag_polarity,
         a.assignment_method as flag_method,
         assigner.euid as actor_euid,
         assigner.first_name as actor_name,
         null as project_name,
         regexp_replace(c.body, '<[^>]+>', '') as detail
  from fivetran_database.postgres_rds_public.worker_flag_assignments a
  join fivetran_database.postgres_rds_public.worker_flags f on f.id = a.worker_flag_id and not f._fivetran_deleted
  left join fivetran_database.postgres_rds_public.users assigner on assigner.id = a.assigned_by_id
  left join fivetran_database.postgres_rds_public.worker_profile_comments c
    on c.id = a.worker_profile_comment_id and c.deleted_at is null and not c._fivetran_deleted
  where a.worker_id = (select coalesce(max(id), trim({{ worker_id }})) from fivetran_database.postgres_rds_public.users where id = trim({{ worker_id }}) or euid = upper(trim({{ worker_id }}))) and not a._fivetran_deleted
),
notes as (
  select c.created_at as event_at,
         'Note' as category,
         iff(c.is_pinned, 'note_pinned', 'note') as action_code,
         null as reason_code,
         false as admin_reason,
         null as reason,
         null as flag_name,
         null as flag_polarity,
         null as flag_method,
         author.euid as actor_euid,
         author.first_name as actor_name,
         null as project_name,
         regexp_replace(c.body, '<[^>]+>', '') as detail
  from fivetran_database.postgres_rds_public.worker_profile_comments c
  left join fivetran_database.postgres_rds_public.users author on author.id = c.author_id
  where c.worker_id = (select coalesce(max(id), trim({{ worker_id }})) from fivetran_database.postgres_rds_public.users where id = trim({{ worker_id }}) or euid = upper(trim({{ worker_id }}))) and c.deleted_at is null and not c._fivetran_deleted
)
select event_at as "event_at", category as "category", action_code as "action_code", reason_code as "reason_code", admin_reason as "admin_reason", reason as "reason",
       flag_name as "flag_name", flag_polarity as "flag_polarity", flag_method as "flag_method",
       actor_euid as "actor_euid", actor_name as "actor_name", project_name as "project_name", detail as "detail"
from (
  select * from enforcement
  union all select * from flags
  union all select * from notes
)
order by event_at desc
limit {{ WIS_ADMIN_ACTIONS_MAX_ROWS }}
