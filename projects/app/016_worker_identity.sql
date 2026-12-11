-- Cell 16: Worker identity
-- type SQL, cellId 5d0f6f0a-7c1e-4b52-9a61-3e2a1c9b7d13
-- output worker_identity

-- Identity strip (2026-12-08): the few columns the case header shows, read on their own before the page's other queries start (under a second alone).
select dw.euid as "euid", dw.first_name as "first_name", dw.last_name as "last_name", dw.approval_status as "approval_status", dw.soft_banned as "soft_banned",
       dw.cohort_group as "cohort_group", dw.cohort as "cohort", dw.approved_for_work_at as "approved_for_work_at", dw.site_blocked_at as "site_blocked_at",
       dw.signup_country_code as "signup_country", dw.idv_country_code as "idv_country", dw.last_signin_country_code as "last_signin_country"
from analytics.public.dim_workers dw
where dw.id = {{ worker_user_id }}
