-- Agent → dashboard pipeline. Workers use service role (bypasses RLS).
-- Muhr Next.js uses anon key + RLS for SELECT where user_id matches auth.uid().

create table if not exists public.agent_events (
  id uuid primary key default gen_random_uuid(),
  user_id uuid,
  creator_id text not null,
  agent_name text not null default 'likeness-monitor-agent',
  event_type text not null,
  status text not null default 'queued',
  title text,
  source_url text,
  task_id text,
  payload jsonb not null default '{}'::jsonb,
  created_at timestamptz not null default now()
);

create index if not exists agent_events_user_id_created_at_idx
  on public.agent_events (user_id, created_at desc);

create index if not exists agent_events_creator_id_created_at_idx
  on public.agent_events (creator_id, created_at desc);

create index if not exists agent_events_task_id_idx
  on public.agent_events (task_id)
  where task_id is not null;

alter table public.agent_events enable row level security;

-- Dashboard: logged-in users see only their rows (set user_id when you know auth.users id).
create policy "agent_events_select_own"
  on public.agent_events
  for select
  to authenticated
  using (user_id is not null and user_id = auth.uid());

-- No insert/update/delete policies for authenticated: only service role / server writes.

comment on table public.agent_events is 'Agent worker events for Muhr dashboard (Realtime-friendly).';
