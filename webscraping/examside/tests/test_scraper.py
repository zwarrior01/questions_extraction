"""Synthetic regression fixtures, NOT HTML captured from ExamSIDE.

These exercise the semantic layouts observed through browser inspection.
They cannot establish that live HTML selectors work; see VALIDATION.md.
"""
import csv
import importlib.util
import json
from pathlib import Path
import tempfile
import unittest
from unittest.mock import patch

from lxml import html

SPEC = importlib.util.spec_from_file_location("examside_scraper", Path(__file__).resolve().parents[1] / "scraper.py")
s = importlib.util.module_from_spec(SPEC)
SPEC.loader.exec_module(s)
AUDIT_SPEC = importlib.util.spec_from_file_location("examside_audit", Path(__file__).resolve().parents[1] / "validate_csv.py")
a = importlib.util.module_from_spec(AUDIT_SPEC)
AUDIT_SPEC.loader.exec_module(a)

PAPER = s.BASE + "/past-years/year-wise/jee/jee-main/jee-main-2025"
CHAPTER = s.BASE + "/past-years/jee/jee-main/physics/units-and-measurements"
DETAIL = s.BASE + "/past-years/jee/question/sample-question-123"
MATH = '<span class="katex"><span class="katex-mathml"><math><semantics><mi>x</mi><annotation encoding="application/x-tex">x^2</annotation></semantics></math></span><span class="katex-html">DUPLICATE</span></span>'


def card(number=1, question=None, kind="MCQ (Single Correct Answer)", solution="The correct option is (B).", labels="ABCD", values=None, explicit=False):
    values = values or ["First", "Second", "Third", "Fourth"]
    options = "".join(
        f'<div class="option" {"data-correct=true" if explicit and i == 1 else ""}><span>{label}</span><div><p>{value}</p></div><span hidden>Correct</span><span hidden>Your answer</span></div>'
        for i, (label, value) in enumerate(zip(labels, values)))
    if "Numerical" in kind:
        options = '<input type="number" inputmode="decimal" />'
    return f'''<article><header-unused><span>{number}</span><span>JEE Main 2025</span><span>{kind}</span></header-unused>
      <a href="?lang=en">English</a><a href="?lang=hi">Hindi</a>
      <div class="question">{question or '<p>Find ' + MATH + '.</p><table><tr><td>A</td><td>Mass</td></tr><tr><td>B</td><td>Time</td></tr></table><img src="/diagram.png" alt="circuit"/>'}</div>
      <div class="options">{options}</div><button>Check answer</button>
      <section><h2>Explanation</h2><div><p>{solution}</p>{MATH}</div></section></article>'''


def page(cards="", links="", title=""):
    return f'<html><head><title>{title}</title></head><body><nav><a href="/past-years/gate/gate-cse">Other exam</a></nav><main><h1>Sample</h1>{cards}{links}</main><footer>Advertisements</footer></body></html>'.encode()


class ParserTests(unittest.TestCase):
    def test_question_math_options_and_explanation_are_separate(self):
        rows, links, diag = s.parse_page(page(card()), PAPER + "/abc")
        self.assertEqual(diag["parsed"], 1)
        row = rows[0]
        self.assertIn("$x^2$", row["question_text"])
        self.assertNotIn("DUPLICATE", row["question_text"])
        self.assertNotIn("First", row["question_text"])
        self.assertNotIn("Your answer", row["question_text"])
        self.assertIn("<table", row["question_html"])
        self.assertEqual(row["question_latex_json"], ["x^2"])
        self.assertEqual(row["answer_json"], ["B"])
        self.assertEqual(row["option_a"], "First")
        self.assertEqual(len(row["options_json"]), 4)
        self.assertIn(s.BASE + "/diagram.png", row["image_urls_json"])
        self.assertEqual(row["paper"], "JEE Main 2025")
        self.assertEqual(row["year"], "2025")

    def test_generic_hidden_correct_badges_are_not_answer_keys(self):
        rows, _, _ = s.parse_page(page(card(solution="Use the formula and compare the values.")), PAPER + "/abc")
        self.assertIsNone(rows[0]["answer_json"])
        self.assertEqual(rows[0]["answer_status"], "unresolved")

    def test_numeric_option_labels_and_numeric_option_values(self):
        rows, _, _ = s.parse_page(page(card(labels="1234", values=["5", "4", "3", "2"], solution="The correct option is (3).")), CHAPTER)
        self.assertEqual(len(rows[0]["options_json"]), 4)
        self.assertEqual(rows[0]["answer_json"], ["3"])
        self.assertEqual(rows[0]["option_a"], "5")

    def test_multiple_cards_do_not_share_explanations(self):
        rows, _, _ = s.parse_page(page(card(1) + card(2, "<p>Another item</p>", solution="Answer: C")), PAPER + "/abc")
        self.assertEqual(len(rows), 2)
        self.assertEqual([r["answer_json"] for r in rows], [["B"], ["C"]])
        self.assertNotIn("Another item", rows[0]["explanation_text"])
        self.assertNotIn("Find", rows[1]["question_text"])

    def test_image_only_question_is_preserved(self):
        rows, _, _ = s.parse_page(page(card(question='<img src="https://cdn.example/diagram.png" alt=""/>')), PAPER + "/abc")
        self.assertNotIn("missing_question", rows[0]["quality_flags_json"])
        self.assertIn("diagram.png", rows[0]["question_html"])

    def test_numerical_does_not_guess_answer_from_explanation_numbers(self):
        rows, _, _ = s.parse_page(page(card(kind="Numerical", question="<p>Compute the current</p>", solution="Use 6 resistors; the result is 2.4 A.")), PAPER + "/abc")
        self.assertEqual(rows[0]["options_json"], [])
        self.assertIsNone(rows[0]["answer_json"])
        self.assertNotIn("missing_options", rows[0]["quality_flags_json"])

    def test_numerical_explicit_machine_key(self):
        body = page(card(kind="Numerical", question="<p>Compute</p>"))
        body = body.replace(b"<article>", b'<article data-correct-answer="2.4">')
        rows, _, _ = s.parse_page(body, PAPER + "/abc")
        self.assertEqual(rows[0]["answer_json"], "2.4")

    def test_explicit_machine_option_key(self):
        rows, _, _ = s.parse_page(page(card(explicit=True, solution="See computation.")), PAPER + "/abc")
        self.assertEqual(rows[0]["answer_json"], ["B"])

    def test_multiple_correct_requires_complete_key(self):
        rows, _, _ = s.parse_page(page(card(kind="MCQ (Multiple Correct Answer)")), PAPER + "/abc")
        self.assertEqual(rows[0]["answer_status"], "unresolved")

    def test_chapter_question_title_and_context(self):
        rows, _, _ = s.parse_page(page(card(), title="JEE Main 2025 | Units & Measurements Question 4 | Physics | JEE Main - ExamSIDE.com"), DETAIL, s.route_context(CHAPTER))
        self.assertEqual(rows[0]["chapter"], "Units & Measurements")
        self.assertEqual(rows[0]["subject"], "Physics")
        self.assertEqual(rows[0]["exam"], "jee-main")

    def test_hindi_is_separate_record(self):
        en, _, _ = s.parse_page(page(card()), PAPER + "/abc")
        hi, _, _ = s.parse_page(page(card(question="<p>विद्युत धारा के मान की गणना कीजिए</p>")), PAPER + "/abc?lang=hi")
        self.assertEqual(hi[0]["language"], "hi")
        self.assertNotEqual(en[0]["record_id"], hi[0]["record_id"])

    def test_cross_navigation_is_removed_and_pagination_kept(self):
        _, links, _ = s.parse_page(page(links='<a href="?page=2">Next</a><a href="https://evil.example/a">other</a>'), CHAPTER)
        self.assertEqual(set(links), {CHAPTER + "?page=2"})

    def test_written_key_with_option_word(self):
        rows, _, _ = s.parse_page(page(card(solution="The correct choice is Option C.")), PAPER + "/abc")
        self.assertEqual(rows[0]["answer_json"], ["C"])

    def test_canonicalization_and_scope(self):
        self.assertEqual(s.canonical(CHAPTER + "?utm_source=a&page=2#top"), CHAPTER + "?page=2")
        self.assertIsNone(s.canonical("https://questions.examside.com.evil.example/past-years/a"))
        self.assertIsNone(s.canonical("https://evil.example/past-years/a"))
        self.assertTrue(s.allowed(PAPER + "/qid", s.route_context(PAPER), [PAPER], []))
        self.assertTrue(s.allowed(CHAPTER + "?page=2", s.route_context(CHAPTER), [CHAPTER], []))
        self.assertTrue(s.allowed(PAPER + "?lang=hi", s.route_context(PAPER), [PAPER], []))
        self.assertFalse(s.allowed(CHAPTER, s.route_context(CHAPTER), [PAPER], []))
        self.assertFalse(s.allowed(CHAPTER, s.route_context(CHAPTER), [], ["neet"]))


class StateTests(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.root = Path(self.tmp.name)
        self.store = s.Store(self.root / "state.sqlite3")

    def tearDown(self):
        self.store.db.close()
        self.tmp.cleanup()

    def test_dedup_merges_chapter_and_paper_provenance(self):
        a, _, _ = s.parse_page(page(card(1)), PAPER + "/abc")
        b, _, _ = s.parse_page(page(card(40)), DETAIL, {"exam":"jee-main", "subject":"physics", "chapter":"units"})
        self.assertEqual(a[0]["record_id"], b[0]["record_id"])
        self.store.add(a[0])
        self.store.add(b[0])
        data = self.store.db.execute("SELECT payload FROM questions").fetchall()
        self.assertEqual(len(data), 1)
        merged = json.loads(data[0][0])
        self.assertEqual(len(merged["source_urls_json"]), 2)
        self.assertEqual(len(merged["contexts_json"]), 2)

    def test_csv_round_trip_quotes_unicode_and_newlines(self):
        rows, _, _ = s.parse_page(page(card(question='<p>Say "hello", café.</p>')), PAPER + "/abc")
        self.store.add(rows[0])
        output = self.root / "all.csv"
        s.export(self.store, output)
        with output.open(encoding="utf-8-sig", newline="") as file:
            reader = csv.DictReader(file)
            decoded = list(reader)
        self.assertEqual(list(decoded[0]), s.FIELDS)
        self.assertEqual(decoded[0]["question_text"], 'Say "hello", café.')
        self.assertEqual(json.loads(decoded[0]["answer_json"]), ["B"])

    def test_empty_run_never_overwrites_populated_csv(self):
        output = self.root / "all.csv"
        output.write_text("original dataset\n", encoding="utf-8")
        report = s.export(self.store, output)
        self.assertFalse(report["csv_updated"])
        self.assertEqual(output.read_text(), "original dataset\n")

    def test_error_queue_cannot_report_complete(self):
        self.store.enqueue(PAPER, {})
        report = s.export(self.store, self.root / "all.csv")
        self.assertNotEqual(report["status"], "complete_discovery")
        self.assertEqual(report["pages"]["pending"], 1)

    def test_answer_conflicts_persist_across_later_views(self):
        row = s.parse_page(page(card()), PAPER + "/abc")[0][0]
        self.store.add(row)
        other = dict(row, answer_json=["C"])
        self.store.add(other)
        third = dict(row, answer_json=["B"])
        self.store.add(third)
        merged = json.loads(self.store.db.execute("SELECT payload FROM questions").fetchone()[0])
        self.assertEqual(merged["answer_status"], "conflict")
        self.assertIn("conflicting_answer_keys", merged["quality_flags_json"])

    def test_csv_auditor_rejects_zero_rows_and_validates_real_export(self):
        output = self.root / "all.csv"
        s.export(self.store, output)
        self.assertFalse(a.audit(output)["valid"])
        self.store.add(s.parse_page(page(card()), PAPER + "/abc")[0][0])
        s.export(self.store, output)
        report = a.audit(output)
        self.assertTrue(report["valid"], report)
        self.assertEqual(report["rows"], 1)

    def test_robots_denial_and_html_challenge(self):
        fetcher = s.Fetcher(self.root / "cache")
        with patch.object(fetcher, "raw", return_value=b"User-agent: *\nDisallow: /past-years/\n"):
            fetcher.load_robots()
        with self.assertRaises(s.Blocked):
            fetcher.get(PAPER)
        with patch.object(fetcher, "raw", return_value=b"<!doctype html><html>Challenge</html>"):
            with self.assertRaises(s.Blocked):
                fetcher.load_robots()

    def test_mocked_crawl_resume_dedup_and_robots(self):
        output = self.root / "all.csv"
        state = self.root / "crawl"
        single_language_card = card().replace('<a href="?lang=en">English</a><a href="?lang=hi">Hindi</a>', '')
        docs = {PAPER: page(links='<a href="' + PAPER + '/abc">Practice</a>'), PAPER + "/abc": page(single_language_card)}
        calls = []
        def raw(fetcher, url):
            calls.append(url)
            return b"User-agent: *\nDisallow:\n" if url.endswith("robots.txt") else docs[url]
        args = ["--seed", PAPER, "--state", str(state), "--output", str(output), "--max-pages", "1"]
        with patch.object(s.Fetcher, "raw", raw), patch("builtins.print"):
            self.assertEqual(s.main(args), 2)
            self.assertEqual(s.main(args), 0)
            self.assertEqual(s.main(args), 0)
        self.assertEqual(calls.count(PAPER), 1)
        self.assertEqual(calls.count(PAPER + "/abc"), 1)
        with output.open(encoding="utf-8-sig", newline="") as file:
            self.assertEqual(len(list(csv.DictReader(file))), 1)

    def test_network_denial_exits_nonzero_and_writes_report(self):
        output = self.root / "all.csv"
        with patch.object(s.Fetcher, "load_robots", side_effect=s.Blocked("Proxy 403")), patch("builtins.print"):
            code = s.main(["--seed", PAPER, "--state", str(self.root / "blocked"), "--output", str(output)])
        report = json.loads(output.with_suffix(".report.json").read_text())
        self.assertEqual(code, 2)
        self.assertEqual(report["status"], "blocked")
        self.assertEqual(report["rows"], 0)


if __name__ == "__main__":
    unittest.main()
