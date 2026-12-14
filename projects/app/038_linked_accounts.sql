-- Cell 38: Linked accounts
-- type SQL, cellId 01a22cac-5712-771c-b473-a3c7cbace70f
-- output linked_candidates

-- Linked accounts (2026-12-04, matching rules adopted from the "Duplicate Account Finder" Hex): other accounts that share an identifier with the selected worker.
-- Strong identifiers: email (lower-cased, "+alias" removed, dots removed for Gmail; the login email and the PayPal email are compared with each other),
-- phone (digits only, 8 or more), LinkedIn profile, and any of the three IPs (signup, current sign-in, last sign-in) against any of the other account's three.
-- Weak identifiers, shown only next to a strong one or when both match together: full name, birthdate.
-- An identifier that more than 50 accounts share (a placeholder, a VPN or campus address) is ignored.
-- Each linked account carries its standing (blocked, soft-banned) here; its team counts come from the next cell ("Linked accounts: teams") and the two are
-- joined in "Linked accounts: combine" (2026-12-08: the team lookup inside this query made Snowflake group all 164 million qualification rows first, 30 s of 42).
with me as (
  select id,
         nullif(case when length(regexp_replace(phone, '[^0-9]', '')) >= {{ WIS_LINK_PHONE_MIN_DIGITS }} then regexp_replace(phone, '[^0-9]', '') end, '') as phone_n,
         nullif(iff(split_part(lower(trim(email)), '@', 2) in ('gmail.com', 'googlemail.com'), replace(split_part(split_part(lower(trim(email)), '@', 1), '+', 1), '.', '') || '@gmail.com',
                    split_part(split_part(lower(trim(email)), '@', 1), '+', 1) || '@' || split_part(lower(trim(email)), '@', 2)), '@') as email_n,
         nullif(iff(split_part(lower(trim(paypal_email)), '@', 2) in ('gmail.com', 'googlemail.com'), replace(split_part(split_part(lower(trim(paypal_email)), '@', 1), '+', 1), '.', '') || '@gmail.com',
                    split_part(split_part(lower(trim(paypal_email)), '@', 1), '+', 1) || '@' || split_part(lower(trim(paypal_email)), '@', 2)), '@') as paypal_n,
         regexp_substr(lower(linkedin_url), 'linkedin\\.com/in/([^/?#]+)', 1, 1, 'e', 1) as linkedin_n,
         nullif(signup_ip, '') as ip1, nullif(current_sign_in_ip, '') as ip2, nullif(last_sign_in_ip, '') as ip3,
         iff(trim(coalesce(first_name, '')) <> '' and trim(coalesce(last_name, '')) <> '', lower(trim(first_name)) || ' ' || lower(trim(last_name)), null) as name_n,
         birthdate
  from fivetran_database.postgres_rds_public.users
  where id = {{ worker_user_id }}
),
o as (
  select u.id, u.euid, u.created_at, u.deleted_at,
         nullif(case when length(regexp_replace(u.phone, '[^0-9]', '')) >= {{ WIS_LINK_PHONE_MIN_DIGITS }} then regexp_replace(u.phone, '[^0-9]', '') end, '') as phone_n,
         nullif(iff(split_part(lower(trim(u.email)), '@', 2) in ('gmail.com', 'googlemail.com'), replace(split_part(split_part(lower(trim(u.email)), '@', 1), '+', 1), '.', '') || '@gmail.com',
                    split_part(split_part(lower(trim(u.email)), '@', 1), '+', 1) || '@' || split_part(lower(trim(u.email)), '@', 2)), '@') as email_n,
         nullif(iff(split_part(lower(trim(u.paypal_email)), '@', 2) in ('gmail.com', 'googlemail.com'), replace(split_part(split_part(lower(trim(u.paypal_email)), '@', 1), '+', 1), '.', '') || '@gmail.com',
                    split_part(split_part(lower(trim(u.paypal_email)), '@', 1), '+', 1) || '@' || split_part(lower(trim(u.paypal_email)), '@', 2)), '@') as paypal_n,
         regexp_substr(lower(u.linkedin_url), 'linkedin\\.com/in/([^/?#]+)', 1, 1, 'e', 1) as linkedin_n,
         nullif(u.signup_ip, '') as ip1, nullif(u.current_sign_in_ip, '') as ip2, nullif(u.last_sign_in_ip, '') as ip3,
         iff(trim(coalesce(u.first_name, '')) <> '' and trim(coalesce(u.last_name, '')) <> '', lower(trim(u.first_name)) || ' ' || lower(trim(u.last_name)), null) as name_n,
         u.birthdate
  from fivetran_database.postgres_rds_public.users u
  where u.id <> {{ worker_user_id }}
),
m as (
  select o.id, o.euid, o.created_at, o.deleted_at,
         coalesce(o.email_n in (me.email_n, me.paypal_n) or o.paypal_n in (me.email_n, me.paypal_n), false) as m_email,
         coalesce(o.phone_n = me.phone_n, false) as m_phone,
         coalesce(o.linkedin_n = me.linkedin_n, false) as m_linkedin,
         coalesce(o.ip1 in (me.ip1, me.ip2, me.ip3) or o.ip2 in (me.ip1, me.ip2, me.ip3) or o.ip3 in (me.ip1, me.ip2, me.ip3), false) as m_ip,
         coalesce(o.name_n = me.name_n, false) as m_name,
         coalesce(o.birthdate = me.birthdate, false) as m_birth
  from o cross join me
  where o.email_n in (me.email_n, me.paypal_n) or o.paypal_n in (me.email_n, me.paypal_n) or o.phone_n = me.phone_n or o.linkedin_n = me.linkedin_n
     or o.ip1 in (me.ip1, me.ip2, me.ip3) or o.ip2 in (me.ip1, me.ip2, me.ip3) or o.ip3 in (me.ip1, me.ip2, me.ip3)
     or (o.name_n = me.name_n and o.birthdate = me.birthdate)
),
k as (   -- drop identifiers shared by more than 50 accounts
  select m.*,
         m_email and count_if(m_email) over () <= {{ WIS_LINK_MAX_SHARED }} as s_email, m_phone and count_if(m_phone) over () <= {{ WIS_LINK_MAX_SHARED }} as s_phone,
         m_linkedin and count_if(m_linkedin) over () <= {{ WIS_LINK_MAX_SHARED }} as s_linkedin, m_ip and count_if(m_ip) over () <= {{ WIS_LINK_MAX_SHARED }} as s_ip,
         (m_name and m_birth) and count_if(m_name and m_birth) over () <= {{ WIS_LINK_MAX_SHARED }} as s_name_birth
  from m
),
c as (select * from k where s_email or s_phone or s_linkedin or s_ip or s_name_birth)
select c.euid as "euid",
       c.id as "user_id",
       c.created_at as "created_at",
       c.deleted_at is not null as "deleted",
       array_to_string(array_construct_compact(iff(s_email, {{ WI_WORDING['linked.matched.email'] }}, null), iff(s_phone, {{ WI_WORDING['linked.matched.phone'] }}, null), iff(s_linkedin, {{ WI_WORDING['linked.matched.linkedin'] }}, null), iff(s_ip, {{ WI_WORDING['linked.matched.ip'] }}, null),
                                               iff(m_name, {{ WI_WORDING['linked.matched.name'] }}, null), iff(m_birth, {{ WI_WORDING['linked.matched.birthdate'] }}, null)), ', ') as "matched",
       (s_email::int + s_phone::int + s_linkedin::int + s_ip::int + s_name_birth::int) as "signals"
from c
