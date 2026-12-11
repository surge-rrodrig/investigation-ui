-- Cell 38: IP lookups
-- type SQL, cellId 9c4e2a17-5d3b-4f8a-b6c1-7e0d9f8a6b01
-- output worker_ips

-- The worker's signup and sign-in IP addresses with the platform's own IP lookup (ip_infos, newest lookup per IP). One row per use of an IP.
with u as (
  select id, nullif(signup_ip, '') as signup_ip, nullif(current_sign_in_ip, '') as current_sign_in_ip, nullif(last_sign_in_ip, '') as last_sign_in_ip, current_sign_in_at, last_sign_in_at, created_at
  from fivetran_database.postgres_rds_public.users
  where id = (select coalesce(max(id), trim({{ worker_id }})) from fivetran_database.postgres_rds_public.users where id = trim({{ worker_id }}) or euid = upper(trim({{ worker_id }})))
),
ips as (
  select {{ WI_WORDING['ips.used_for.current'] }} as used_for, 1 as ord, current_sign_in_ip as ip, current_sign_in_at as used_at from u
  union all select {{ WI_WORDING['ips.used_for.previous'] }}, 2, last_sign_in_ip, last_sign_in_at from u
  union all select {{ WI_WORDING['ips.used_for.signup'] }}, 3, signup_ip, created_at from u
),
sh as (   -- other accounts that share any of the three IPs (the Linked accounts query ignores IP matches above 50)
  select count(*) as n from fivetran_database.postgres_rds_public.users o cross join u
  where o.id <> u.id and (o.signup_ip in (u.signup_ip, u.current_sign_in_ip, u.last_sign_in_ip) or o.current_sign_in_ip in (u.signup_ip, u.current_sign_in_ip, u.last_sign_in_ip) or o.last_sign_in_ip in (u.signup_ip, u.current_sign_in_ip, u.last_sign_in_ip))
),
i as (
  select ip, data, time from fivetran_database.postgres_rds_public.ip_infos
  where ip in (select ip from ips) and not coalesce(_fivetran_deleted, false)
  qualify row_number() over (partition by ip order by time desc) = 1
)
select listagg(ips.used_for, ', ') within group (order by ips.ord) as "used_for", min(ips.ord) as "ord", ips.ip as "ip", max(ips.used_at) as "used_at",
       any_value(i.time) as "looked_up_at",
       coalesce(any_value(i.data:vpn::boolean), false) as "vpn",
       coalesce(any_value(i.data:active_vpn::boolean), false) as "active_vpn",
       coalesce(any_value(i.data:proxy::boolean), false) as "proxy",
       coalesce(any_value(i.data:tor::boolean), false) or coalesce(any_value(i.data:active_tor::boolean), false) as "tor",
       any_value(i.data:connection_type::string) as "connection_type",
       any_value(i.data:ISP::string) as "isp",
       any_value(i.data:country_code::string) as "country",
       any_value(i.data:fraud_score::int) as "fraud_score",
       (select n from sh) as "shared_accounts"
from ips left join i on i.ip = ips.ip
where ips.ip is not null
group by ips.ip
order by 2
