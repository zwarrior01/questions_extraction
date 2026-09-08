import sys
import os

if hasattr(sys.stdout, 'reconfigure'):
    sys.stdout.reconfigure(encoding='utf-8')
if hasattr(sys.stderr, 'reconfigure'):
    sys.stderr.reconfigure(encoding='utf-8')

sys.path.insert(0, os.path.abspath(os.path.join(os.path.dirname(__file__), "..")))
sys.path.insert(0, os.path.abspath(os.path.join(os.path.dirname(__file__), "../..")))

from services.verification_batch_service import normalize_latex

test_cases = [
    ("μ_s = 1/√3", "question_text", "coefficient of friction with unicode mu and sqrt"),
    ("26.6° (tan⁻¹ 0.5)", "correct_answer", "degree symbol with superscript inverse"),
    ("The energy is Δ = 1/2 mv²", "question_text", "delta and superscript 2"),
    ("Resistance R = V/I in Ω", "options", "ohm symbol"),
    ("√(x^2 + y^2)", "question_text", "sqrt with parentheses and existing carets"),
    ("The fraction is 3/4 of the total", "question_text", "plain fraction, no LaTeX needed - should NOT be wrapped"),
    ("λ = h/p where h is Planck's constant", "definition", "lambda with plain text mixed in"),
    ("Already formatted: $\\theta_c = \\sin^{-1}(n_2/n_1)$", "question_text", "already has LaTeX delimiters - should NOT double-wrap"),
    ("Options: A) √2  B) √3  C) 2√2  D) 3√3", "options", "multiple sqrt symbols in one string"),
    ("θ increases as μ decreases, causing Δθ ≈ 5°", "explanation", "multiple unicode symbols in one sentence"),
]

print(f"{'='*80}")
print("normalize_latex() TEST RESULTS")
print(f"{'='*80}\n")

for i, (input_str, parent_key, description) in enumerate(test_cases, 1):
    try:
        result = normalize_latex(input_str, parent_key=parent_key)
        print(f"Test {i}: {description}")
        print(f"  parent_key: {parent_key}")
        print(f"  INPUT:  {input_str!r}")
        print(f"  OUTPUT: {result!r}")
        print()
    except Exception as e:
        print(f"Test {i}: {description}")
        print(f"  INPUT:  {input_str!r}")
        print(f"  ERROR:  {type(e).__name__}: {e}")
        print()

print(f"{'='*80}")
print("Also testing nested dict/list structures:")
print(f"{'='*80}\n")

nested_test = {
    "question_text": "What is μ for this surface?",
    "question_data": {
        "options": ["√2", "√3", "2√2", "3√3"],
        "correct_answer": "√2",
        "left_column": [{"id": "1", "text": "Angle θ = 30°"}],
        "subtopic_id": "abc-123-should-not-be-touched"
    }
}

try:
    result = normalize_latex(nested_test)
    import json
    print("INPUT:")
    print(json.dumps(nested_test, indent=2, ensure_ascii=False))
    print("\nOUTPUT:")
    print(json.dumps(result, indent=2, ensure_ascii=False))
except Exception as e:
    print(f"ERROR: {type(e).__name__}: {e}")
