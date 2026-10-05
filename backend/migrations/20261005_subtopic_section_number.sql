-- The book's numbered sub-heading a subtopic is (e.g. "1.3.4"), set by the Terra textbook path's align step when
-- an LLM matches the chapter's subtopics to the book. Orders a topic's subtopics the way the book teaches them.
alter table public.subtopics add column if not exists section_number text;
