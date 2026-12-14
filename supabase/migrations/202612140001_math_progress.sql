-- Per-user field records, optimistic revisions, and recoverable edit history.
create table public.math_progress_entries (
 user_id uuid not null references auth.users(id) on delete cascade,
 path text not null check (length(path) between 3 and 1024),
 value jsonb, deleted boolean not null default false,
 revision bigint not null default 1,
 updated_at timestamptz not null default now(),
 primary key(user_id,path)
);
create table public.math_progress_history (
 id bigint generated always as identity primary key,
 user_id uuid not null references auth.users(id) on delete cascade,
 path text not null, value jsonb, deleted boolean not null,
 revision bigint not null, updated_at timestamptz not null default now()
);
alter table public.math_progress_entries enable row level security;
alter table public.math_progress_history enable row level security;
create policy own_entries on public.math_progress_entries for select to authenticated using ((select auth.uid())=user_id);
create policy own_history on public.math_progress_history for select to authenticated using ((select auth.uid())=user_id);
revoke all on public.math_progress_entries,public.math_progress_history from anon,authenticated;
grant select on public.math_progress_entries,public.math_progress_history to authenticated;
create function public.math_progress_commit(p_path text,p_value jsonb,p_deleted boolean,p_expected bigint)
returns jsonb language plpgsql security definer set search_path='' as $$
declare u uuid:=auth.uid(); r public.math_progress_entries; n bigint;
begin
 if u is null then raise exception 'Authentication required'; end if;
 if length(p_path)>1024 or jsonb_typeof(p_path::jsonb)<>'array' or jsonb_array_length(p_path::jsonb)=0 or octet_length(p_value::text)>1048576 then raise exception 'Invalid progress entry'; end if;
 if exists(select 1 from jsonb_array_elements(p_path::jsonb) x where jsonb_typeof(x)<>'string' or x#>>'{}' in ('__proto__','constructor','prototype')) then raise exception 'Invalid path'; end if;
 perform pg_catalog.pg_advisory_xact_lock(pg_catalog.hashtextextended(u::text||p_path,0));
 select * into r from public.math_progress_entries where user_id=u and path=p_path for update;
 if coalesce(r.revision,0)<>p_expected then
  return jsonb_build_object('applied',false,'revision',coalesce(r.revision,0),'value',r.value,'deleted',coalesce(r.deleted,false));
 end if;
 n:=coalesce(r.revision,0)+1;
 insert into public.math_progress_entries(user_id,path,value,deleted,revision) values(u,p_path,p_value,p_deleted,n)
 on conflict(user_id,path) do update set value=excluded.value,deleted=excluded.deleted,revision=excluded.revision,updated_at=now();
 insert into public.math_progress_history(user_id,path,value,deleted,revision) values(u,p_path,p_value,p_deleted,n);
 return jsonb_build_object('applied',true,'revision',n,'value',p_value,'deleted',p_deleted);
end $$;
revoke all on function public.math_progress_commit(text,jsonb,boolean,bigint) from public,anon;
grant execute on function public.math_progress_commit(text,jsonb,boolean,bigint) to authenticated;
