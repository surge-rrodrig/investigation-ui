-- Cell 12: Worker ids
-- type SQL, cellId 37575124-b075-432b-975c-2cda6737d4e5
-- output wi_worker_ids

-- The selected worker's user id and EUID, resolved once (2026-12-08). Queries that used to look the id up themselves (a scan of the users table each time) read
-- worker_user_id. Not found: the typed text itself as the id, which matches no row, and an empty EUID, as before.
select coalesce(max(id), trim({{ worker_id }})) as "user_id", max_by(euid, id) as "euid"
from fivetran_database.postgres_rds_public.users
where id = trim({{ worker_id }}) or euid = upper(trim({{ worker_id }}))
