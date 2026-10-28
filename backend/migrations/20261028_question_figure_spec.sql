-- A question's figure drawn live by the figure library (frontend/notes/figures*.js) instead of a stored picture.
-- NOT APPLIED YET: run it in the Supabase SQL editor. Adding a nullable column changes nothing for existing rows.
--
-- figure_spec = {"fig": "<tool>", "params": {...}, "caption": "..."}   the same shape as a solution's question.figure
--   fig      a tool of QXFigures.catalog() (see /notes/figures.html), e.g. "anatomy"
--   params   that tool's values, e.g. {"base": "plant_cell", "labels": ["nucleus", "vacuole"], "label_mode": "numbers"}
--   caption  optional, shown under the figure
-- Shown by frontend/shared/qfigure.js (and the page /solution/figure.html?q=<question id>), always on a white background.
-- media_url keeps a PNG of the same figure (made by intake.py figure --render) for screens that cannot run the tool.
-- Checked before it is written (experiments/solution_player/tools/intake.py check): the tool exists, the values are
-- valid, it draws, and it does not show the answer.

alter table public.questions add column if not exists figure_spec jsonb;

alter table public.questions drop constraint if exists questions_figure_spec_shape;
alter table public.questions add constraint questions_figure_spec_shape check (
    figure_spec is null
    or (jsonb_typeof(figure_spec) = 'object'
        and jsonb_typeof(figure_spec -> 'fig') = 'string'
        and (not figure_spec ? 'params' or jsonb_typeof(figure_spec -> 'params') = 'object'))
);

comment on column public.questions.figure_spec is
    'Live figure of the question: {fig, params, caption?} for the figure library (frontend/notes/figures.js). media_url holds a PNG of it.';
