-- Run in the project's Supabase SQL editor.
-- Server-only research storage; no anonymous or authenticated client access.
create table if not exists public.research_batches (
  batch_id uuid primary key,
  collected_at timestamptz not null default now(),
  sample_count integer not null check (sample_count between 1 and 900),
  samples jsonb not null check (jsonb_typeof(samples) = 'array' and jsonb_array_length(samples) = sample_count)
);
alter table public.research_batches enable row level security;
revoke all on public.research_batches from anon, authenticated;
grant select, insert on public.research_batches to service_role;
create index if not exists research_batches_collected_at_idx on public.research_batches(collected_at);
