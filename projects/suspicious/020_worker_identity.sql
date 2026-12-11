-- Cell 20: Worker identity
-- type SQL, cellId 5f6d4600-b408-58d4-b80f-8eeefea6be58
-- output sw_identity

-- Identity strip of every worker on the page (the one-worker app's "Worker identity", for a list of workers).
select dw.id as "user_id", dw.euid as "euid", dw.first_name as "first_name", dw.last_name as "last_name", dw.approval_status as "approval_status", dw.soft_banned as "soft_banned",
       dw.cohort_group as "cohort_group", dw.cohort as "cohort", dw.approved_for_work_at as "approved_for_work_at", dw.site_blocked_at as "site_blocked_at",
       dw.signup_country_code as "signup_country", dw.idv_country_code as "idv_country", dw.last_signin_country_code as "last_signin_country"
from analytics.public.dim_workers dw
where dw.id in ({{ sw_user_ids | array }})
