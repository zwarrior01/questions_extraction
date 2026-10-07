"""Code-only steps of the Terra textbook path (no model or database calls)."""

from backend.services import terra_textbook as tt

TAX = [("7.2", {"id": "t72", "name": "7.2 Kepler's laws"},
        [("7.2-S1", {"id": "s1", "name": "Law of Orbits"}), ("7.2-S2", {"id": "s2", "name": "Law of Areas"}),
         ("7.2-S3", {"id": "s3", "name": "Law of Periods"})])]


def pages():
    return [
        {"page": 1, "figures": [], "text": "<<<PAGE 1>>>\n@@T 7.2@@\n## 7.2 KEPLER'S LAWS\n\n@@S 7.2-S1@@\n"
                                         "1. **Law of orbits** : All planets move in elliptical orbits.\n\n"
                                         "@@S 7.2-S2@@\n2. **Law of areas** : The line that joins any planet"},
        {"page": 2, "figures": [], "text": "<<<PAGE 2>>>\nto the sun sweeps equal areas in equal intervals of time.\n\n"
                                         "$$\\frac{\\Delta A}{\\Delta t} = \\frac{L}{2m}$$ (7.2)\n\n"
                                         "3. Law of periods : The square of the time period of revolution of a planet "
                                         "is proportional to the cube of the semi-major axis (Fig. 7.1(a)).\n\n"
                                         "## SUMMARY\n\n1. Newton's law of gravitation."},
    ]


def test_text_before_first_marker_continues_previous_subtopic():
    segs = tt.walk(pages())
    s2 = next(g for g in segs if g["sub"] == "7.2-S2")
    assert "sweeps equal areas" in tt.body(s2["lines"])   # page 2 had no marker: still Law of Areas
    assert tt.line_pages(s2)[-1] == 2
    assert segs[-1]["topic"] == "END"                    # summary is chapter-level


def test_heading_joins_the_first_subtopic():
    segs = tt.walk(pages())
    assert all(g["sub"] or g["topic"] == "END" for g in segs)   # no heading-only chunk without a subtopic
    assert "KEPLER" in tt.body(segs[0]["lines"]) and segs[0]["sub"] == "7.2-S1"


def test_gap_fill_splits_mid_line_at_the_start_words(tmp_path, monkeypatch):
    segs = tt.walk(pages())
    cache = tmp_path / "fill.json"
    import json
    # what Terra would answer, served from the cache so no model is called
    prompt_holder = {}

    class Fake:
        class chat:
            class completions:
                @staticmethod
                def create(**kw):
                    prompt_holder["p"] = kw["messages"][0]["content"]

                    class R:
                        choices = [type("C", (), {"message": type("M", (), {"content": json.dumps(
                            {"starts": [{"key": "7.2-S3", "first_words": "The square of the time period of revolution"}]})})})]
                        usage = type("U", (), {"prompt_tokens": 10, "completion_tokens": 5})
                    return R

    monkeypatch.setattr("backend.services.llm_providers.get_chat_client", lambda provider: Fake)
    segs, report = tt.fill_missing("gpt-5.6-terra", "Gravitation", segs, TAX, str(cache))
    s3 = next(g for g in segs if g["sub"] == "7.2-S3")
    assert tt.body(s3["lines"]).lstrip().startswith("The square of the time period")
    s2 = next(g for g in segs if g["sub"] == "7.2-S2")
    assert "3. Law of periods :" in tt.body(s2["lines"]) and "square" not in tt.body(s2["lines"])
    assert report["7.2"]["result"]["7.2-S3"].startswith("split at")


def test_chunks_carry_subtopic_pages_formulas_terms_and_figures():
    segs = tt.walk(pages())
    chunks = tt.build_chunks(segs, TAX, [], {})
    areas = next(c for c in chunks if c["subtopic_key"] == "7.2-S2")
    assert areas["subtopic_id"] == "s2" and areas["topic_id"] == "t72"
    assert (areas["page_start"], areas["page_end"]) == (1, 2)
    assert {"latex": "\\frac{\\Delta A}{\\Delta t} = \\frac{L}{2m}", "number": "7.2"} in areas["formulas"]
    assert areas["key_terms"] == ["Law of areas"]
    assert areas["figures"] == ["Fig. 7.1 (a)"]


def test_page_gate_catches_short_pages_refusals_and_unknown_keys():
    keys = {"7.2", "7.2-S1"}
    assert tt.page_problems("x" * 900, [], 1000, keys) == []
    assert any(p.startswith("short") for p in tt.page_problems("x" * 500, [], 1000, keys))
    assert "refused" in tt.page_problems("Sorry, I can't provide a word-for-word transcription.", [], 0, keys)
    assert tt.page_problems("@@S 7.9-S1@@\ntext", [], 0, keys) == ["unknown marker key 7.9-S1"]
    assert tt.page_problems("@@S NEW: Something@@\ntext", [], 0, keys) == []


def test_figure_labels_have_one_spelling():
    assert tt.label_key("Fig. 7.8(a)") == tt.label_key("Figure 7.8 (A)") == "Fig. 7.8 (a)"
    assert tt.label_key("Fig 6.10") == "Fig. 6.10"
    assert tt.SECTION_HEAD.match("## **6.10 KINEMATICS**").group(1) == "6.10"
    assert not tt.SECTION_HEAD.match("### 6.12.1 Conservation")


def test_new_numbered_subheading_is_a_subtopic_not_a_topic():
    recs = [{"page": 1, "figures": [], "text": "<<<PAGE 1>>>\n@@T NEW: 1.3 PROPERTIES OF MATTER@@\n## 1.3 PROPERTIES\n\nIntro.\n\n"
                                               "@@T NEW: 1.3.4 Mass and Weight@@\n### 1.3.4 Mass and Weight\n\nMass is..."}]
    segs = tt.walk(recs)
    last = segs[-1]
    assert last["topic"] == "NEW: 1.3 PROPERTIES OF MATTER" and last["sub"] == "NEW: 1.3.4 Mass and Weight"
    props = tt.collect_proposals(segs)
    assert [(p["kind"], p["section"]) for p in props] == [("topic", "1.3"), ("subtopic", "1.3")]


class _Q:
    """Just enough of the Supabase query builder for align_markers."""
    def __init__(self, db, table):
        self.db, self.table, self.filters, self.patch = db, table, [], None

    def select(self, *a, **k):
        return self

    def update(self, patch):
        self.patch = patch
        return self

    def eq(self, col, val):
        self.filters.append((col, val))
        return self

    def in_(self, col, vals):
        return self

    def execute(self):
        class R:
            pass
        r = R()
        rows = [row for row in self.db[self.table] if all(row.get(c) == v for c, v in self.filters)]
        if self.patch is not None:
            for row in rows:
                row.update(self.patch)
                for t in self.db["topics"]:   # nested subtopics mirror the subtopics table
                    for s in t["subtopics"]:
                        if s["id"] == row["id"]:
                            s.update(self.patch)
        r.data, r.count = rows, 0
        return r


class _SB:
    def __init__(self, db):
        self.db = db

    def table(self, name):
        return _Q(self.db, name)


def test_align_maps_unnumbered_topics_and_new_markers(tmp_path, monkeypatch):
    mass = {"id": "s-mass", "topic_id": "t-prop", "name": "Mass and Weight", "section_number": None}
    copy_mass = {"id": "s-mass2", "topic_id": "t-copy", "name": "Mass and weight", "section_number": None}
    db = {"topics": [{"id": "t-prop", "chapter_id": "c", "name": "Properties of Matter", "section_number": None, "source": "manual",
                      "subtopics": [mass]},
                     {"id": "t-copy", "chapter_id": "c", "name": "Properties of Matter", "section_number": None, "source": "manual",
                      "subtopics": [copy_mass]}],
          "subtopics": [dict(mass), dict(copy_mass)], "questions": [], "practice_sessions": []}
    monkeypatch.setattr(tt, "_ref_counts", lambda sb, ids: {"t-prop": 0, "t-copy": 9})   # the copy has the questions
    recs = [{"page": 6, "figures": [], "text": "<<<PAGE 6>>>\n@@T NEW: 1.3 PROPERTIES OF MATTER@@\n## 1.3 PROPERTIES OF MATTER\n\n"
                                               "Intro.\n\n@@T NEW: 1.3.4 Mass and Weight@@\n### 1.3.4 Mass and Weight\n\nMass is...\n\n"
                                               "@@T NEW: 1. Mass per cent@@\n1. Mass per cent"}]
    answer = {"topics": [{"ref": "T1", "section": "1.3"}, {"ref": "T2", "section": "1.3"}],
              "subtopics": [{"ref": "S1", "heading": "1.3.4"}, {"ref": "S2", "heading": "1.3.4"}],
              "markers": [{"id": "M1", "to": "T1"}, {"id": "M2", "to": "S1"}, {"id": "M3", "to": "NONE"}]}

    class _Resp:
        class usage:
            prompt_tokens = completion_tokens = 1
        choices = [type("C", (), {"message": type("M", (), {"content": __import__("json").dumps(answer)})})]

    class _Client:
        class chat:
            class completions:
                @staticmethod
                def create(**k):
                    return _Resp
    import backend.services.llm_providers as lp
    monkeypatch.setattr(lp, "get_chat_client", lambda *a, **k: _Client)
    tax, report = tt.align_markers(_SB(db), "terra", "c", "Ch", recs, [], str(tmp_path / "align.json"))
    copy = next(t for t in db["topics"] if t["id"] == "t-copy")
    assert copy["section_number"] == "1.3" and db["topics"][0]["section_number"] is None   # the copy with questions is kept
    assert report["duplicate_topics"][0]["duplicate"] == "t-prop"
    # M2 named the other copy's subtopic: it lands on the kept copy's same-named subtopic
    assert "@@T 1.3@@" in recs[0]["text"] and "@@S 1.3-S1@@" in recs[0]["text"] and "Mass per cent@@" not in recs[0]["text"]
    assert [sec for sec, _, _ in tax] == ["1.3"] and tax[0][2][0][1]["id"] == "s-mass2"


def test_figure_finds_the_section_of_its_caption():
    recs = [{"page": 3, "figures": [], "text": "## 2.1 DISCOVERY\n\n[Figure Fig.2.2: e/m apparatus]\n\n## 2.2 ATOMIC MODELS\n\n"
                                               "[Figure 2.3: Millikan]"}]
    at = tt.sections_by_page(recs)
    assert at[(3, tt.fig_key("Fig.2.2"))] == "2.1" and at[(3, tt.fig_key("Fig. 2.3"))] == "2.2"
    assert tt.fig_key("Figure 2.1 (a)") == tt.fig_key("Fig. 2.1(a)")


def test_numbered_or_lettered_subheadings_are_never_merged():
    assert not tt.same_proposal("3.6.1 The s-Block Elements", "3.6.2 The p-Block Elements")
    assert not tt.same_proposal("The s-Block Elements", "The d-Block Elements (Transition Elements)")
    assert not tt.same_proposal("(a) Atomic Radius", "(b) Ionic Radius")
    assert tt.same_proposal("Ionization Enthalpy", "Ionization enthalpy trends")   # Terra renaming one idea
    recs = [{"page": 1, "figures": [], "text": "<<<PAGE 1>>>\n@@T NEW: 3.6 TYPES OF ELEMENTS@@\n## 3.6 TYPES\n\n"
                                               "@@S NEW: 3.6.1 The s-Block Elements@@\nGroup 1 and 2.\n\n"
                                               "@@S NEW: 3.6.2 The p-Block Elements@@\nGroups 13 to 18."}]
    props = tt.collect_proposals(tt.walk(recs))
    assert [p["name"] for p in props if p["kind"] == "subtopic"] == ["3.6.1 The s-Block Elements", "3.6.2 The p-Block Elements"]


def test_created_names_follow_the_app_style():
    assert tt.clean_name("3.6 Electronic Configurations And Types Of Elements: S-, P-, D-, F- Blocks") == \
        "Electronic Configurations and Types of Elements: s-, p-, d-, f- Blocks"
    assert tt.clean_name("3.1 Why Do We Need To Classify Elements?") == "Why Do We Need to Classify Elements?"
    assert tt.clean_name("S-Block Elements") == "s-Block Elements"
    assert tt.clean_name("GENESIS OF PERIODIC CLASSIFICATION", "3.2") == "3.2 Genesis of Periodic Classification"
    assert tt.clean_name("X-Ray Diffraction") == "X-Ray Diffraction"


class _Insert:
    def __init__(self, db, table):
        self.db, self.table_name, self.row = db, table, None

    def insert(self, row):
        self.row = {"id": f"new{len(self.db)}", **row}
        return self

    def execute(self):
        self.db.append((self.table_name, self.row))
        return type("R", (), {"data": [self.row]})


def test_every_topic_chunk_gets_a_subtopic():
    tax = [("3.2", {"id": "t32", "name": "Genesis of Periodic Classification"}, []),
           ("3.7", {"id": "t37", "name": "Periodic Trends"}, [("3.7-S1", {"id": "rad", "name": "Atomic Radius"}),
                                                            ("3.7-S2", {"id": "val", "name": "Valence"})])]
    c = lambda t, s, text="x": {"topic_id": t, "subtopic_id": s, "chunk_text": text}   # noqa: E731
    chunks = [c("t32", None, "## 3.2 GENESIS\nClassification of elements into groups"), c("t32", None),
              c("t37", None), c("t37", "rad"), c("t37", None), c("t37", "val"), c(None, None)]
    created = []
    sb = type("SB", (), {"table": lambda self, name: _Insert(created, name)})()
    rep = tt.attach_orphans(sb, "ch", chunks, tax)
    assert [r["name"] for _, r in created] == ["Genesis of Periodic Classification"]
    assert created[0][1]["anchor_text"].startswith("Classification of elements")
    assert [x["subtopic_id"] for x in chunks] == ["new0", "new0", "rad", "rad", "val", "val", None]
    assert rep == {"created": ["Genesis of Periodic Classification"], "attached": 4}


def test_segment_keys_resolve_to_the_subtopics_they_were_written_for():
    before = [("3.6", {"id": "t36", "name": "Types"}, [("3.6-S1", {"id": "sblock", "name": "s-Block"}),
                                                       ("3.6-S2", {"id": "metals", "name": "Metals"})])]
    after = [("3.6", {"id": "t36", "name": "Types"}, [("3.6-S1", {"id": "sblock", "name": "s-Block"}),
                                                      ("3.6-S2", {"id": "pblock", "name": "p-Block"}),   # created
                                                      ("3.6-S3", {"id": "metals", "name": "Metals"})])]
    segs = [{"topic": "3.6", "sub": "3.6-S2", "pages": [12], "lines": ["<<<PAGE 12>>>", "### 3.6.5 Metals"], "start_page": 12}]
    keys = {k: s["id"] for _, _, subs in before for k, s in subs}
    assert tt.build_chunks(segs, after, [], {}, keys)[0]["subtopic_id"] == "metals"
