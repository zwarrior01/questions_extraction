from backend.services.textbook_outline import build_outline, completeness, outline_chunks, reconcile

BODY = "Motion is change in position of an object with time and we study it here in some detail. " * 12

PAGES = [
    "CHAPTER TWO\nMOTION IN A STRAIGHT LINE\n2.1 Introduction\n2.2 Instantaneous velocity and\nspeed\n"
    "2.3 Acceleration\n2.4 Relative velocity\nSummary\nExercises\n2.1 INTRODUCTION\n" + BODY,
    "2.2 INSTANTANEOUS VELOCITY AND\nSPEED\n" + BODY + "\nExample 2.1 A car moves ...\n" + BODY,
    "2.3 ACCELERATION\n" + BODY + "\nSUMMARY\n1. An object is in motion if its position changes.\nEXERCISES\n"
    "2.1 In which of the following examples of motion can the body be considered a point object?\n",
]
TAXONOMY = [
    {"id": "t21", "name": "2.1 Introduction", "subtopics": []},
    {"id": "t22", "name": "2.2 Instantaneous velocity and speed", "subtopics": []},
    {"id": "t23", "name": "2.3 Acceleration", "subtopics": []},
    {"id": "t24", "name": "2.4 Relative velocity", "subtopics": []},
    {"id": "tv", "name": "Graphical Analysis of Motion", "subtopics": [{"name": "acceleration and velocity graphs"}]},
]


def _outline():
    return build_outline("\n\n".join(PAGES), 2)


def test_contents_list_and_body_headings_agree():
    o = _outline()
    secs = {s["number"]: s for s in o["sections"]}
    assert [s["number"] for s in o["sections"]] == ["2.1", "2.2", "2.3", "2.4"]
    assert secs["2.2"]["title"] == "Instantaneous velocity and speed"
    assert secs["2.4"]["status"] == "heading-only"          # listed, but no text: removed from the syllabus
    assert all(secs[n]["status"] == "ok" for n in ("2.1", "2.2", "2.3"))
    c = completeness(o)
    assert c["complete"] and not c["blockers"]
    assert any("2.4" in w for w in c["warnings"])


def test_missing_heading_blocks():
    pages = list(PAGES)
    pages[2] = pages[2].replace("2.3 ACCELERATION", "2.3 ACCELERATION\n" + BODY + "\n2.5 A HIDDEN SECTION")
    c = completeness(build_outline("\n\n".join(pages), 2))
    assert not c["complete"] and any("2.5" in b for b in c["blockers"])


def test_reconcile_statuses():
    rows = {r["number"] or r["title"]: r for r in reconcile(_outline(), TAXONOMY)["rows"]}
    assert rows["2.1"]["status"] == rows["2.3"]["status"] == "matched"
    assert rows["2.4"]["status"] == "not-in-book"
    assert rows["Graphical Analysis of Motion"]["status"] == "custom"


def test_chunks_carry_their_section_topic_by_position():
    o = _outline()
    chunks = outline_chunks(PAGES, o, reconcile(o, TAXONOMY)["rows"], size=400, overlap=50)
    by_topic = {}
    for c in chunks:
        by_topic.setdefault(c["topic_id"], []).append(c)
    assert set(by_topic) == {"t21", "t22", "t23", None}      # every book section got chunks; nothing for 2.4
    assert all("SUMMARY" in c["chunk_text"] or "EXERCISES" in c["chunk_text"] or "position changes" in c["chunk_text"]
               or "point object" in c["chunk_text"] for c in by_topic[None])
    assert all(c["page_number"] == 2 for c in by_topic["t22"])
    assert by_topic["t23"][0]["chunk_text"].startswith("2.3 ACCELERATION")
    assert all(len(c["chunk_text"]) <= 400 for c in chunks)
