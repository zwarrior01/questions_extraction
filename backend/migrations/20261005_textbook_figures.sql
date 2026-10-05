-- Textbook figures: one row per printed figure, cropped from the chapter PDF page, for the notes / SVG pipelines.
-- Applied 2026-10-05 to project xuzzwexknlfkifsjkyyy (migration "textbook_figures").
-- Additive only: a new table; nothing existing is changed. Crops live in the public storage bucket
-- "textbook-figures" (path <chapter_id>/<file>.png). textbook_chunks.figures holds the same labels ("Fig. 7.5"),
-- so a chunk joins its figures on (chapter_id, label).

begin;

create table if not exists public.textbook_figures (
    id              uuid primary key default gen_random_uuid(),
    chapter_id      uuid not null references public.chapters(id) on delete cascade,
    page            integer not null,                  -- page of the chapter PDF (1 = first page)
    section_number  text,                              -- "7.3"; null for summary / exercises
    topic_id        uuid references public.topics(id) on delete set null,
    label           text not null,                     -- "Fig. 7.5", "Fig. 7.8 (a)"
    caption         text,                              -- printed caption without the label
    inner_labels    jsonb not null default '[]'::jsonb, -- text written inside the drawing: ["S", "Sun", "ΔA"]
    box             jsonb,                             -- model's box [x0, y0, x1, y1], 0-1000 of the page image
    crop_box        jsonb,                             -- padded crop actually cut: {"px": [x0, y0, x1, y1], "page_px": [w, h]}
    storage_path    text,                              -- <chapter_id>/<file>.png in bucket textbook-figures
    image_url       text,                              -- public URL of the crop
    source_model    text,                              -- model that found the figure and its labels
    check_status    text not null default 'ok',        -- ok | needs-review (crop may be cut / box suspicious)
    check_notes     text,
    created_at      timestamptz not null default now(),
    unique (chapter_id, label)
);

create index if not exists textbook_figures_chapter_idx on public.textbook_figures (chapter_id, page);

alter table public.textbook_figures enable row level security;
drop policy if exists "textbook figures are readable" on public.textbook_figures;
create policy "textbook figures are readable" on public.textbook_figures for select to anon, authenticated using (true);

commit;

-- Rollback (if ever needed): drop table if exists public.textbook_figures;
