import os
import json
import re
import hashlib
import time
import urllib.request
from typing import List, Dict, Any, Optional, Tuple
from dotenv import load_dotenv

# Load environment variables
env_path = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), ".env")
load_dotenv(env_path)

from backend.services.token_logger import log_token_usage
from backend.services.model_registry import get_task_model, get_task_fallback
from backend.services.item_writing import difficulty_directive, rigor_issues, rigor_upgrade_enabled, build_upgrade_prompt

# Supported Meta / Muse Models
# 1.2-contributor is the default (not 1.3): verified against the real provider API that
# 1.2-contributor supports/reports prompt caching (~99% cache hit on a shared prefix across
# calls) while 1.3-contributor does not (cached_tokens stayed 0 across every repeat-prefix
# test). Matches the frontend's own model dropdown default ("Recommended"). Any caller that
# omits model_name now gets the caching benefit instead of silently getting none.
# Built-in defaults; the effective model per task comes from model_registry (Settings -> Models).
DEFAULT_GENERATION_MODEL = "muse-spark-1.2-contributor"
FALLBACK_GENERATION_MODEL = "muse-spark-1.3-contributor"

# Source Tiers
TIER_TEXTBOOK = "textbook"
TIER_OPEN_SOURCE_QA = "open_source_qa"
TIER_PRIVATE_REFERENCE = "private_reference"

VALID_SOURCE_TIERS = {TIER_TEXTBOOK, TIER_OPEN_SOURCE_QA, TIER_PRIVATE_REFERENCE}

def get_meta_client(api_key: Optional[str] = None):
    """Initializes and returns the OpenAI-compatible Meta / Muse API client."""
    from openai import OpenAI
    key = api_key or os.getenv("META_API_KEY")
    if not key:
        raise ValueError("META_API_KEY is not configured in environment or request.")
    key = key.strip("'\" ")
    base_url = os.getenv("META_BASE_URL", "https://api.meta.ai/v1")
    return OpenAI(api_key=key, base_url=base_url)

class MetaCacheManager:
    """
    Manages document caching for large references (Textbooks, PYQs, Coaching materials)
    to optimize token usage and context reuse across question generation requests.
    """
    _cache_store: Dict[str, Dict[str, Any]] = {}
    _url_cache_index: Dict[str, str] = {}

    @classmethod
    def generate_cache_id(cls, source_type: str, content: str, title: str = "") -> str:
        """Generates a deterministic cache ID based on tier, title, and content hash."""
        h = hashlib.sha256(f"{source_type}:{title}:{content[:1000]}".encode("utf-8")).hexdigest()[:16]
        return f"mcache_{source_type}_{h}"

    @classmethod
    def upload_and_cache_source(
        cls,
        url_or_path: str,
        source_type: str,
        title: str = "",
        content_override: Optional[str] = None,
        required: bool = False,
        max_attempts: int = 3
    ) -> str:
        """
        Parses and caches text from a URL, local file, or direct content string.
        Returns the unique cache_id.

        `required=True` makes a remote URL fetch a hard dependency: transient failures
        are retried up to `max_attempts` times with a short backoff, and if every attempt
        still fails, this raises RuntimeError instead of caching a near-empty placeholder
        string. Use this for sources the generation has no truth without (e.g. the
        textbook). `required=False` (default) preserves the original soft-fallback
        behavior for optional sources.
        """
        if source_type not in VALID_SOURCE_TIERS:
            raise ValueError(f"Invalid source_type '{source_type}'. Must be one of: {list(VALID_SOURCE_TIERS)}")

        extracted_text = ""
        is_placeholder = False
        # Determine if content_override or url_or_path is an HTTP/HTTPS URL
        raw_target = (url_or_path or "").strip()
        override_clean = (content_override or "").strip() if content_override else ""
        
        is_override_url = override_clean.startswith("http://") or override_clean.startswith("https://")
        is_path_url = raw_target.startswith("http://") or raw_target.startswith("https://")
        
        target_url = override_clean if is_override_url else (raw_target if is_path_url else "")

        if target_url and target_url in cls._url_cache_index:
            existing_cid = cls._url_cache_index[target_url]
            existing_entry = cls._cache_store.get(existing_cid)
            if existing_entry and not (required and existing_entry.get("is_placeholder")):
                print(f"[MetaCacheManager] Reusing cached URL entry '{target_url}' as '{existing_cid}' without re-fetching.")
                return existing_cid
            if existing_entry and required and existing_entry.get("is_placeholder"):
                print(f"[MetaCacheManager] Cached entry for '{target_url}' is a placeholder from a prior failed fetch -- required=True, re-fetching instead of reusing it.")

        from backend.services.chapter_sources import is_drive_url, load_document_text

        if target_url and is_drive_url(target_url):
            # Google Drive share links return an HTML viewer page, not the file. Route them
            # through the Drive-aware downloader (confirm-token handling + disk cache).
            try:
                extracted_text = load_document_text(target_url)
            except Exception as e:
                if required:
                    raise RuntimeError(f"Failed to fetch required source '{title or target_url}' from Google Drive: {e}")
                print(f"[MetaCacheManager] Drive fetch failed for {target_url}: {e}")
                extracted_text = f"[Source URL Reference: {target_url} (Title: {title})]"
                is_placeholder = True
        elif target_url:
            # Fetch remote document / web page / PDF, retrying transient network errors
            # (e.g. WinError 10054 connection resets) when the caller marked this required.
            attempts = max(1, max_attempts) if required else 1
            last_error: Optional[Exception] = None
            raw_bytes = None

            for attempt in range(1, attempts + 1):
                try:
                    req = urllib.request.Request(
                        target_url,
                        headers={"User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36"}
                    )
                    with urllib.request.urlopen(req, timeout=15) as resp:
                        raw_bytes = resp.read()
                    last_error = None
                    break
                except Exception as e:
                    last_error = e
                    print(f"[MetaCacheManager] Fetch attempt {attempt}/{attempts} failed for {target_url}: {e}")
                    if attempt < attempts:
                        time.sleep(2 * attempt)

            if last_error is not None:
                if required:
                    raise RuntimeError(
                        f"Failed to fetch required source '{title or target_url}' from '{target_url}' "
                        f"after {attempts} attempt(s): {last_error}"
                    )
                extracted_text = f"[Source URL Reference: {target_url} (Title: {title})]"
                is_placeholder = True
            else:
                # If PDF, attempt text extraction
                if target_url.lower().endswith(".pdf") or b"%PDF" in raw_bytes[:10]:
                    try:
                        import io
                        import pypdf
                        reader = pypdf.PdfReader(io.BytesIO(raw_bytes))
                        pages_text = [page.extract_text() or "" for page in reader.pages]
                        extracted_text = "\n\n".join(pages_text)
                    except Exception as e:
                        print(f"[MetaCacheManager] PDF parsing failed, using decoded string: {e}")
                        extracted_text = raw_bytes.decode("utf-8", errors="ignore")
                else:
                    extracted_text = raw_bytes.decode("utf-8", errors="ignore")
        elif override_clean:
            extracted_text = override_clean
        elif os.path.exists(raw_target):
            if raw_target.lower().endswith(".pdf"):
                try:
                    import pypdf
                    reader = pypdf.PdfReader(raw_target)
                    pages_text = [page.extract_text() or "" for page in reader.pages]
                    extracted_text = "\n\n".join(pages_text)
                except Exception as e:
                    print(f"[MetaCacheManager] Local PDF read failed: {e}")
            else:
                with open(raw_target, "r", encoding="utf-8", errors="ignore") as f:
                    extracted_text = f.read()
        else:
            extracted_text = raw_target or override_clean

        # A "successful" fetch that yields near-empty content (e.g. a scanned/image-only
        # PDF with no extractable text) is just as unusable as a fetch failure for a
        # required source -- fail loudly instead of silently caching near-nothing.
        MIN_REQUIRED_CONTENT_CHARS = 200
        if required and len((extracted_text or "").strip()) < MIN_REQUIRED_CONTENT_CHARS:
            raise RuntimeError(
                f"Required source '{title or url_or_path}' yielded only "
                f"{len((extracted_text or '').strip())} usable character(s) after fetch/parse "
                f"(minimum {MIN_REQUIRED_CONTENT_CHARS}) -- treating as unavailable."
            )

        cache_id = cls.generate_cache_id(source_type, extracted_text, title)
        
        cls._cache_store[cache_id] = {
            "cache_id": cache_id,
            "source_type": source_type,
            "title": title or url_or_path,
            "url_or_path": url_or_path,
            "content": extracted_text,
            "char_count": len(extracted_text),
            "is_placeholder": is_placeholder
        }
        if target_url:
            cls._url_cache_index[target_url] = cache_id
        
        print(f"[MetaCacheManager] Cached '{title or url_or_path}' as '{cache_id}' ({len(extracted_text)} chars).")
        return cache_id

    @classmethod
    def get_cached_source(cls, cache_id: str) -> Optional[Dict[str, Any]]:
        """Retrieves cached source metadata and content."""
        return cls._cache_store.get(cache_id)

    @classmethod
    def build_cached_context(cls, cache_ids: List[str]) -> Tuple[str, List[Dict[str, Any]]]:
        """
        Builds the structured 3-Tier Source context block from the provided cache IDs.
        Returns a formatted markdown string and a list of source metadata dicts.
        """
        tier_sources: Dict[str, List[Dict[str, Any]]] = {
            TIER_TEXTBOOK: [],
            TIER_OPEN_SOURCE_QA: [],
            TIER_PRIVATE_REFERENCE: []
        }
        source_metadata_list = []

        for cid in cache_ids:
            cached = cls.get_cached_source(cid)
            if not cached:
                continue
            stype = cached["source_type"]
            tier_sources[stype].append(cached)
            source_metadata_list.append({
                "cache_id": cid,
                "type": stype,
                "title": cached["title"],
                "url": cached["url_or_path"]
            })

        context_parts = []

        # Tier 1: Textbook / Ground Truth
        if tier_sources[TIER_TEXTBOOK]:
            context_parts.append("### TIER 1: GROUND TRUTH (Textbooks / NCERT Standards)")
            context_parts.append("All scientific facts, laws, definitions, and formulas MUST strictly align with this truth:\n")
            from backend.services.chapter_sources import TEXTBOOK_CONTEXT_CHARS
            for item in tier_sources[TIER_TEXTBOOK]:
                context_parts.append(f"#### Reference: {item['title']}\n{item['content'][:TEXTBOOK_CONTEXT_CHARS]}\n")

        # Tier 2: Open Source QA / PYQs / Exemplar
        if tier_sources[TIER_OPEN_SOURCE_QA]:
            context_parts.append("### TIER 2: BENCHMARK & STYLE STANDARDS (PYQs & Exemplars)")
            context_parts.append("Match the competitive exam framing, difficulty progression, and question formats shown here:\n")
            for item in tier_sources[TIER_OPEN_SOURCE_QA]:
                context_parts.append(f"#### Reference: {item['title']}\n{item['content'][:8000]}\n")

        # Tier 3: Private Reference (Coaching Material) - Strict Hard Constraint
        if tier_sources[TIER_PRIVATE_REFERENCE]:
            context_parts.append("### TIER 3: COGNITIVE DEPTH & DISTRACTOR PATTERNS (Private Reference)")
            context_parts.append(
                "CRITICAL COPYRIGHT CONSTRAINT: Use the following material ONLY to analyze problem-solving depth, "
                "conceptual traps, and distractor designs. DO NOT copy text, proprietary scenarios, or exact figures:\n"
            )
            for item in tier_sources[TIER_PRIVATE_REFERENCE]:
                context_parts.append(f"#### Cognitive Reference: {item['title']}\n{item['content'][:8000]}\n")

        return ("\n".join(context_parts), source_metadata_list)


# ==============================================================================
# SHARED BATCH CONTEXT (textbook only, per video) + per-topic chunk lookup
# ==============================================================================
#
# The shared, cached context now carries ONLY the textbook -- not the other topics'
# transcript chunks. Real-data check confirmed every topic call was receiving every
# OTHER topic's full transcript too (e.g. 325,652 chars of chunks-JSON on every one of
# 6 calls in a real batch, ~77-91% of it irrelevant to that specific call). Each topic's
# own chunk is now embedded directly in its small per-topic request instead (see
# chunk_reference in generate_questions()) -- the textbook remains the stable, byte-
# identical shared prefix across a video's topic calls, which is what the provider's
# real prompt caching keys off; the chunk text is deliberately NOT part of that shared
# prefix since it differs per topic.
#
# Real-data derivation of MAX_SHARED_CONTEXT_CHARS: the largest real textbook fetched so
# far is 136,710 chars (NCERT kech102.pdf). 1,000,000 gives ample headroom for a textbook
# alone while staying well clear of the ~2.25M char size confirmed to blow past the
# provider's context window in earlier testing.
MAX_SHARED_CONTEXT_CHARS = 1_000_000

# Real-data derivation: the largest single real transcript chunk seen so far is 155,913
# chars (mE8w2uxm6XY, "Friction and Advanced Dynamics", ~172 min window). 400,000 gives
# ~2.5x headroom for one chunk embedded directly in a per-topic request.
MAX_CHUNK_TRANSCRIPT_CHARS = 400_000


def get_transcript_chunk(chunks: List[Dict[str, Any]], chunk_id: str) -> Optional[Dict[str, Any]]:
    """
    Deterministic chunk_id -> chunk lookup. Never assume positional/ordering correspondence
    between topics and chunks -- always resolve by the stable chunk_id (the review-queue
    item's own id) before building that topic's generation request. The returned chunk's
    own transcript text is what gets embedded directly into that topic's small request.
    """
    for c in chunks:
        if str(c.get("chunk_id")) == str(chunk_id):
            return c
    return None


def build_shared_batch_context(textbook_text: str) -> Tuple[str, bool]:
    """
    Builds the ONE reusable shared context block for a batch/video: the full NCERT textbook
    text (primary/authoritative, never truncated). Meant to be appended once to a batch-
    stable system prompt and reused verbatim across every topic's generation call for this
    video -- callers must not rebuild or vary it per topic, since an identical prefix
    across calls is what lets the provider's real prompt caching engage.

    Returns (context_str, was_truncated) -- was_truncated is always False here (kept for
    call-site compatibility); textbook content is never truncated. Raises RuntimeError if
    the textbook alone exceeds MAX_SHARED_CONTEXT_CHARS (should not happen with any real
    textbook seen so far).
    """
    textbook_block = (
        f"### PRIMARY SOURCE -- NCERT TEXTBOOK (AUTHORITATIVE GROUND TRUTH):\n{textbook_text}\n"
        if textbook_text else ""
    )

    if len(textbook_block) > MAX_SHARED_CONTEXT_CHARS:
        raise RuntimeError(
            f"Textbook content alone ({len(textbook_block)} chars) exceeds MAX_SHARED_CONTEXT_CHARS "
            f"({MAX_SHARED_CONTEXT_CHARS}). Refusing to truncate the authoritative source -- raise the "
            "ceiling or split the batch."
        )

    return textbook_block, False


def truncate_chunk_transcript(chunk: Dict[str, Any], max_chars: int = MAX_CHUNK_TRANSCRIPT_CHARS) -> Dict[str, Any]:
    """
    Caps a single chunk's transcript text before it's embedded in a per-topic request.
    Simple truncation is sufficient here -- unlike the old multi-chunk JSON, there's only
    one chunk's text to size, so no proportional budget-sharing logic is needed.
    """
    text = chunk.get("transcript", "")
    if len(text) <= max_chars:
        return chunk
    print(f"[Transcript Chunk] Truncated transcript for chunk_id={chunk.get('chunk_id')} from {len(text)} to {max_chars} chars (MAX_CHUNK_TRANSCRIPT_CHARS).")
    return {**chunk, "transcript": text[:max_chars]}


def build_generation_system_prompt(
    available_subtopics: Optional[List[Dict[str, str]]] = None,
    distribution_targets: Optional[List[Dict[str, Any]]] = None,
    num_questions: int = 5,
    subject: Optional[str] = None
) -> str:
    """Rigorous system prompt defining JSON blueprints for mcq, theory, tof, and mtf question types with dynamic subtopic auto-mapping, distribution targets, and subject-aware guidance."""
    distribution_prompt_block = ""
    if distribution_targets:
        distribution_prompt_block = f"""
================================================================================
EXACT TARGET DISTRIBUTION BREAKDOWN:
================================================================================
You must generate EXACTLY {num_questions} questions. You MUST strictly follow this exact distribution breakdown across topics and question types: {json.dumps(distribution_targets)}. Ensure the 'question_type' field in your JSON output exactly matches the type requested for each generated question.
"""

    subtopics_prompt_block = ""
    if available_subtopics:
        from backend.services.taxonomy_resolver import catalog_from_available_subtopics, format_catalog_for_prompt
        subtopics_str = format_catalog_for_prompt(catalog_from_available_subtopics(available_subtopics))

        subtopics_prompt_block = f"""
================================================================================
SUBTOPIC TAGGING (MANDATORY):
================================================================================
Every question MUST be tagged with the subtopic it primarily tests. Set `subtopic_id` to the
short KEY (e.g. "S3") from the list below -- never a name, never an invented key.
If a question genuinely combines subtopics, list the others in `also_subtopics` (e.g. ["S5"]).

SUBTOPICS (KEY: name, grouped by topic):
{subtopics_str}
"""

    subject_guidance_block = ""
    if subject:
        subject_guidance_block = f"""
================================================================================
SUBJECT-AWARE QUESTION TYPE & QUANTITATIVE GUIDANCE ({subject.upper()}):
================================================================================
Target Subject: {subject}
1. Quantitative vs. Descriptive Judgment:
   - Generate numerical calculations, quantitative derivations, or formula-based problems ONLY where the subject and specific subtopic content are genuinely quantitative (e.g. Physics, Physical Chemistry, Mathematical problem solving), and ONLY as 'mcq' questions — never as 'theory' (see THEORY QUESTION CONSTRAINT below).
   - For purely descriptive subjects (e.g. Biology, Botany, Zoology) or descriptive/qualitative subtopics (e.g. Organic reaction naming, Inorganic trends, Biological classifications, Cell Biology, Ecology), DO NOT force artificial numeric calculations.
   - For descriptive topics, favor high-order conceptual MCQs, Assertion-Reason, mechanism and pathway evaluation, multi-statement correctness checks, and rigorous Theory questions requiring precise scientific definitions and structured explanations.
2. Dynamic Per-Subtopic Calibration:
   - Make this calibration dynamically on a per-subtopic basis based on the inherent scientific nature of the content.
"""

    theory_constraint_block = """
================================================================================
THEORY QUESTION CONSTRAINT (SPOKEN-ANSWER FORMAT):
================================================================================
Students answer 'theory' questions by speaking their answer aloud into an
audio-to-text interface, not by writing on paper. This makes it impractical
to answer anything that requires numeric working, formula substitution, or a
multi-step derivation -- a spoken answer cannot show calculation steps or
reliably arrive at a precise numeric result.

Therefore, for question_type 'theory':
- Test broad subject- and subtopic-level CONCEPTUAL understanding only:
  definitions, laws, principles, cause-and-effect reasoning, comparisons,
  and qualitative "why/how" explanations.
- NEVER require the student to perform a calculation, substitute into a
  formula, derive a numeric value, or state a final numeric answer/expression.
- This applies even in quantitative subjects (Physics, Physical Chemistry,
  Math) -- route numeric/calculation-based testing to 'mcq' instead, never
  to 'theory'.
- `question_data.correct_answer` for 'theory' must be a model answer stated
  in words/concepts -- not a derivation with algebraic steps or a boxed
  numeric result.
"""

    type_policy_block = """
================================================================================
QUESTION TYPE POLICY (HOW STUDENTS ANSWER IN THE APP):
================================================================================
- mcq: the home of ALL numericals, calculations and multi-step application problems.
- mtf: multi-quantity relations -- match quantities to formulas, units, graphs or computed values
  (numerical matching is welcome here).
- theory: ONE concept per question, answerable by typing or speaking 2-3 sentences (<= 60 words);
  never a calculation or derivation.
- tof: ONE conceptual statement (a fact or a common misconception); never a calculation.
"""

    exam_calibration_block = """
================================================================================
EXAM CALIBRATION & DIFFICULTY RUBRIC:
================================================================================
Target exam profiles (the user prompt names the target):
- neet: NEET-UG. Single-correct 4-option MCQs anchored to NCERT lines; conceptual, statement-based and assertion-reason items; numericals of 1-2 steps solvable in ~1 minute.
- jee_main: JEE Main. Single-correct MCQs and numerical-value style problems; 2-3 step application combining concepts within the chapter; ~2 minutes.
- jee_advanced: JEE Advanced. Non-routine multi-concept problems; subtle traps; deeper reasoning (~3-4 minutes); distractors from genuine conceptual errors, never from arithmetic noise.
- board: CBSE board. NCERT-language definitions, laws, reasoning and direct application.
- mixed: blend NEET and JEE Main styles.
difficulty_level follows the RIGOR LADDER below; the declared level MUST match the item's real depth.
"""

    from backend.services.item_writing import item_writing_blocks, anchor_example_json
    item_writing = item_writing_blocks()
    anchor_json = anchor_example_json()

    return f"""You are an elite STEM Curriculum Designer and Examination Author for competitive exams (NEET / JEE Main & Advanced).

You will generate original, conceptually deep, and rigorous questions based on the provided topic, subtopic, question type, and 3-Tier Source references.
{distribution_prompt_block}
{subtopics_prompt_block}
{subject_guidance_block}
{type_policy_block}
{exam_calibration_block}
{item_writing}
{theory_constraint_block}
================================================================================
CRITICAL 3-TIER SOURCE RULES & CONSTRAINTS:
================================================================================
1. TIER 1: GROUND TRUTH (Textbook / NCERT)
   - Every fact, definition, scientific convention, chemical IUPAC name, and physical constant MUST strictly adhere to Tier 1 references.
   - Zero tolerance for scientific hallucination or out-of-syllabus tangents.

2. TIER 2: BENCHMARK & STYLE STANDARDS (PYQs & Exemplars)
   - Emulate authentic competitive exam question styles (e.g. numerical calculation, graphical interpretation, multi-statement evaluation, Assertion-Reason).
   - Calibrate the difficulty and time-to-solve to match the target exam benchmark.

3. TIER 3: COGNITIVE DEPTH & DISTRACTOR PATTERNS (Private Reference)
   - HARD COPYRIGHT CONSTRAINT: You may analyze this material ONLY to understand cognitive depth, multi-step trickiness, and common student traps.
   - YOU ARE STRICTLY FORBIDDEN FROM COPYING ANY QUESTION TEXT, PROPRIETARY SCENARIOS, OR EXACT NUMERICAL SETUPS FROM TIER 3.
   - All generated questions must be 100% ORIGINAL.

================================================================================
CRITICAL FIELD ISOLATION RULES (ZERO DATA LEAKAGE):
================================================================================
1. "question_text" MUST CONTAIN ONLY THE CORE PROMPT/STEM:
   - 'mcq': The question scenario only. DO NOT append options (A, B, C, D) or the answer into "question_text".
   - 'theory': The derivation/question directive only. NEVER include the solution or derivation steps in "question_text".
   - 'tof': The factual statement only. DO NOT prefix with "State whether True/False" and NEVER append the answer into "question_text".
   - 'mtf': A single introductory directive only (e.g., "Match the concepts in Column-I with their consequences in Column-II:"). DO NOT put Column-I or Column-II items, equations, or matching codes in "question_text".

2. "question_data" MUST HOUSE ALL STRUCTURAL ELEMENTS:
   - All options, choices, columns, pairs, and answers belong strictly inside "question_data".

================================================================================
CRITICAL LATEX & UNICODE COMPLIANCE RULES:
================================================================================
1. NEVER use raw unicode math symbols anywhere in "question_text", "question_data", or "explanation" fields. This includes but is not limited to: μ, √, °, Ω, σ, π, Δ, α, β, λ, ×, ÷, superscript/subscript unicode characters (², ³, ⁻¹, ₁, ₂), and arrow symbols.
2. ALWAYS use the equivalent LaTeX command instead:
   - μ -> \\mu, θ -> \\theta, Ω -> \\Omega, σ -> \\sigma, π -> \\pi, Δ -> \\Delta,
     α -> \\alpha, β -> \\beta, λ -> \\lambda, ° -> ^\\circ, × -> \\times, ÷ -> \\div,
     √(x) -> \\sqrt{{x}}, x² -> x^2, x⁻¹ -> x^{{-1}}
3. EVERY mathematical expression, equation, variable, or unit — including inside "options", "left_column", "right_column", and "correct_answer" — MUST be enclosed in valid LaTeX delimiters: $...$ for inline math or $$...$$ for display math (or \\(...\\) and \\[...\\]).
4. Before finalizing output, scan every string field for any of the banned unicode characters listed in Rule 1. If found, replace them with the correct LaTeX command and wrap the surrounding expression in delimiters. Do not rely on any downstream normalization step to catch this — output must already be correct.

================================================================================
DIAGNOSTIC KEYWORDS & TAXONOMY REQUIREMENTS:
================================================================================
- For EVERY question generated, you MUST output a `required_keywords` array containing 2 to 6 micro-diagnostic concept tags (e.g., ["snell_law", "critical_angle", "total_internal_reflection", "refraction_dense_medium"]).
- These micro-diagnostic keywords identify the exact theoretical concepts, formulas, or common misconceptions tested by the question and its distractors.

================================================================================
SECTION & ADAPTIVE TEST MAPPING:
================================================================================
- Every question must include `section_label` (String, e.g. "Section A", "Section B", "Section C") and `section_index` (Integer, e.g. 0, 1, 2).

================================================================================
QUESTION TYPE BLUEPRINTS & JSON STRUCTURE:
================================================================================
Each question type must format its `question_data` object strictly according to these blueprints:

1. MULTIPLE CHOICE QUESTION ("mcq"):
   - `question_data`: {{
       "options": ["Option A text", "Option B text", "Option C text", "Option D text"],
       "correct_answer": "Option A text" // Exact text of the correct option
     }}

2. THEORY / SUBJECTIVE ("theory"):
   - `question_data`: {{
       "correct_answer": "Comprehensive model answer stated in words -- key concepts, definitions, and reasoning only. NEVER a calculation, formula substitution, or numeric derivation (see THEORY QUESTION CONSTRAINT)."
     }}

3. TRUE / FALSE ("tof"):
   - `question_data`: {{
       "correct_answer": "True" // Or "False"
     }}

4. MATCH THE FOLLOWING ("mtf"):
   - `question_data`: {{
       "left_column": [{{"id": "1", "text": "Item 1"}}, {{"id": "2", "text": "Item 2"}}, {{"id": "3", "text": "Item 3"}}, {{"id": "4", "text": "Item 4"}}],
       "right_column": [{{"id": "A", "text": "Match A"}}, {{"id": "B", "text": "Match B"}}, {{"id": "C", "text": "Match C"}}, {{"id": "D", "text": "Match D"}}],
       "correct_pairs": [{{"left_id": "1", "right_id": "A"}}, {{"left_id": "2", "right_id": "B"}}, {{"left_id": "3", "right_id": "C"}}, {{"left_id": "4", "right_id": "D"}}],
       "options": ["1-A, 2-B, 3-C, 4-D", "1-B, 2-A, 3-D, 4-C", "1-C, 2-D, 3-A, 4-B", "1-D, 2-C, 3-B, 4-A"],
       "correct_answer": "1-A, 2-B, 3-C, 4-D"
     }}

================================================================================
STRUCTURED EXPLANATION SCHEMA:
================================================================================
Every question MUST include an `explanation` object with:
- `summary`: High-level summary of the solution logic.
- `definition`: Key physical/chemical definitions, theorems, or laws applied.
- `steps`: Array of step objects, where each step has:
  - `step_number` (Integer, 1-indexed)
  - `title` (String, e.g. "Identify Key Governing Equation")
  - `text` (String, complete mathematical derivation or logical argument with LaTeX)
- `common_mistake`: Specific misconception explanation (why wrong options/traps fail).

================================================================================
OUTPUT FORMAT (STRICT JSON ARRAY ONLY):
================================================================================
Return ONLY a valid JSON array of question objects. Do not include markdown code blocks, backticks, or commentary.

Example (a genuine L3 item; shows structure AND the depth expected):
{anchor_json}
"""


def clean_json_text(text: str) -> str:
    """Strips markdown code fences and cleans whitespace."""
    text = text.strip()
    if text.startswith("```"):
        text = re.sub(r"^```(?:json)?\n?", "", text, flags=re.IGNORECASE)
        text = re.sub(r"\n?```$", "", text)
    return text.strip()


def _chat_with_fallback(client, messages, model_name: Optional[str], label: str, temperature: float = 0.7,
                        task: str = "generation"):
    """One chat completion on the task's model, retrying once on the task's fallback. Returns (response, model_used)."""
    model_name = get_task_model(task, model_name)
    try:
        return client.chat.completions.create(model=model_name, messages=messages, temperature=temperature), model_name
    except Exception as e:
        fallback = get_task_fallback(task)
        if not fallback or fallback == model_name:
            raise
        print(f"[{label}] Primary model '{model_name}' failed: {e}. Trying fallback '{fallback}'...")
        return client.chat.completions.create(model=fallback, messages=messages, temperature=temperature), fallback


def _parse_question_items(raw_text: str) -> List[Dict[str, Any]]:
    """Parse a model's JSON array (or {"questions": [...]}) of question objects, repairing if needed."""
    import json_repair
    cleaned = clean_json_text(raw_text)
    parsed = None
    try:
        parsed = json.loads(cleaned)
    except Exception:
        try:
            parsed = json_repair.repair_json(cleaned, return_objects=True)
        except Exception as e:
            print(f"[LLM Generation] JSON repair failed: {e}")
    if isinstance(parsed, list):
        return [q for q in parsed if isinstance(q, dict)]
    if isinstance(parsed, dict):
        if isinstance(parsed.get("questions"), list):
            return [q for q in parsed["questions"] if isinstance(q, dict)]
        return [parsed]
    return []


def generate_questions(
    subtopic_id: str = "",
    topic_name: str = "",
    subtopic_name: str = "",
    chapter_id: Optional[str] = None,
    subject: Optional[str] = None,
    available_subtopics: Optional[List[Dict[str, str]]] = None,
    cache_ids: Optional[List[str]] = None,
    direct_sources: Optional[List[Dict[str, Any]]] = None,
    num_questions: int = 5,
    question_type: str = "mixed",
    difficulty_level: int = 3,
    section_label: Optional[str] = None,
    section_index: Optional[int] = None,
    distribution_targets: Optional[List[Dict[str, Any]]] = None,
    model_name: Optional[str] = None,
    api_key: Optional[str] = None,
    session_id: Optional[str] = None,
    auto_stage_supabase: bool = False,
    prebuilt_system_prompt: Optional[str] = None,
    chunk_reference: Optional[Dict[str, Any]] = None,
    is_simulation_only: bool = False,
    exam_target: Optional[str] = None,
    use_bank_context: bool = True,
    rigor_upgrade: Optional[bool] = None
) -> List[Dict[str, Any]]:
    """
    Generates original questions supporting mcq, theory, tof, and mtf types (or mixed auto-distribution)
    with prompt context caching, dynamic subtopic classification across chapter taxonomy, 3-Tier Source rules,
    diagnostic keyword tagging, adaptive section mapping, subject-aware quantitative calibration, and grouped distribution targets.

    `prebuilt_system_prompt` + `chunk_reference` support the shared-batch-context path (see
    build_shared_batch_context / get_transcript_chunk): when both are supplied, this call skips
    building its own system prompt and skips resolving cache_ids/direct_sources into inline source
    text -- it uses the caller's already-built, batch-stable system prompt (textbook only) as-is,
    and embeds this topic's own transcript chunk text directly in the small user prompt.
    `chunk_reference` is `{"chunk_id", "topic", "transcript"}` -- the transcript text is this
    topic's own chunk only, never other topics' chunks, so it's small and deliberately NOT part of
    the shared prefix. Reusing the exact same (textbook-only) system prompt string across every
    topic call in a batch is what lets the provider's own prompt caching engage on that portion.

    Returns a list of structured question dictionaries ready for verification and staging.
    """
    model_name = get_task_model("generation", model_name)
    import json_repair

    client = get_meta_client(api_key)

    is_mixed = (str(question_type or "").lower() == "mixed") or bool(distribution_targets)
    is_auto_section = (not section_label or str(section_label).lower() == "auto")

    # Determine default section_label and section_index if not supplied and not in mixed/auto mode
    resolved_section_label = section_label
    resolved_section_index = section_index

    if not is_mixed and not is_auto_section:
        if not resolved_section_label:
            if question_type == "theory":
                resolved_section_label = "Section A"
            elif question_type == "mcq":
                resolved_section_label = "Section B"
            elif question_type == "tof":
                resolved_section_label = "Section C"
            elif question_type == "mtf":
                resolved_section_label = "Section D"
            else:
                resolved_section_label = "Section A"

        if resolved_section_index is None:
            if question_type == "theory":
                resolved_section_index = 0
            elif question_type == "mcq":
                resolved_section_index = 1
            elif question_type == "tof":
                resolved_section_index = 2
            elif question_type == "mtf":
                resolved_section_index = 3
            else:
                resolved_section_index = 0

    from backend.services.taxonomy_resolver import (
        catalog_from_available_subtopics, resolve_subtopic_id, lexical_classify,
        question_text_for_matching, is_uuid, dedupe_ids,
    )
    catalog = catalog_from_available_subtopics(available_subtopics)
    key_by_id = {c["id"]: c["key"] for c in catalog}
    if subtopic_id and not is_uuid(subtopic_id):
        # e.g. legacy 'custom_<name>' ids from the UI: keep the name as focus, never store the fake id.
        subtopic_id = resolve_subtopic_id(subtopic_id, catalog) or ""

    # Auto-attach the chapter textbook (chapters.textbook_url) when the caller gave none.
    if chapter_id and not chunk_reference:
        from backend.services.chapter_sources import build_chapter_sources
        focus_terms = [t for t in [subtopic_name] if t]
        for dt in distribution_targets or []:
            focus_terms.append(str(dt.get("subtopic") or dt.get("subtopic_name") or ""))
            focus_terms.extend(str(f).replace("_", " ") for f in dt.get("focus_concepts") or [])
        direct_sources = build_chapter_sources(chapter_id, direct_sources, [t for t in focus_terms if t])

    # Resolve context from Cache IDs or direct sources
    all_cache_ids = list(cache_ids or [])
    if direct_sources:
        for s in direct_sources:
            cid = MetaCacheManager.upload_and_cache_source(
                url_or_path=s.get("url", s.get("reference", "")),
                source_type=s.get("type", TIER_TEXTBOOK),
                title=s.get("title", ""),
                content_override=s.get("content")
            )
            all_cache_ids.append(cid)

    source_context, sources_metadata = MetaCacheManager.build_cached_context(all_cache_ids)

    # Target subtopic scope display for prompt
    target_subtopic_display = subtopic_name or "Chapter Subtopics"
    if available_subtopics and not subtopic_name:
        target_subtopic_display = f"Auto-classify across Chapter ({len(available_subtopics)} subtopics available)"

    # Difficulty display
    diff_str = f"{difficulty_level} (Scale 1-5)" if (difficulty_level and int(difficulty_level) > 0) else "Auto / Diverse (Span realistic, varied difficulty levels from Level 2 foundational to Level 5 advanced across the generated questions)"

    subject_display = f" ({subject})" if subject else ""

    # Source reference: either this topic's own chunk transcript embedded directly
    # (shared-batch-context path, where the textbook alone lives in prebuilt_system_prompt) or the
    # traditional inline source_context text (all other callers, unchanged).
    if chunk_reference:
        chunk_id = chunk_reference.get("chunk_id", "")
        chunk_topic_label = chunk_reference.get("topic", topic_name)
        chunk_transcript = chunk_reference.get("transcript", "")
        source_header = "\nYour source context is as follows:\n"
        source_reference_block = (
            "- The NCERT TEXTBOOK provided above in the system prompt is the PRIMARY, AUTHORITATIVE source.\n"
            f"- SUPPLEMENTARY video transcript excerpt for this specific topic only (chunk_id: \"{chunk_id}\", topic: \"{chunk_topic_label}\"):\n"
            f"\"\"\"\n{chunk_transcript}\n\"\"\"\n"
            "- Do NOT introduce facts, terminology, numeric values, or scope not supported by the textbook, even if the transcript mentions them."
        )
    else:
        source_header = "\nUse the 3-Tier Source References provided below to guide truth, standards, and cognitive depth:\n"
        source_reference_block = source_context or "(No external source references provided; use standard NCERT/NEET/JEE curriculum standards.)"

    compact_targets = []
    for dt in distribution_targets or []:
        item = {k: v for k, v in dt.items() if k not in ("subtopic_id", "section_index") and v not in (None, "", [])}
        if dt.get("subtopic_id") and key_by_id.get(str(dt["subtopic_id"])):
            item["subtopic_key"] = key_by_id[str(dt["subtopic_id"])]
        compact_targets.append(item)

    default_subtopic_ref = key_by_id.get(subtopic_id or "", "") or ("Auto-classify using the subtopic keys" if catalog else "N/A")

    # Build User Prompt
    if distribution_targets:
        user_prompt_lines = [
            f"Generate EXACTLY {num_questions} original, high-quality questions following this target distribution breakdown:",
            f"- Grouped Distribution Breakdown: {json.dumps(compact_targets, ensure_ascii=False)}",
            "- Each target's question_type, count and difficulty must be honoured; tag each question with its target's subtopic_key when given.",
            f"- Target Subject: {subject or 'General STEM'}",
            f"- Target Chapter / Topic: {topic_name or 'General STEM'}{subject_display}",
            f"- Target Subtopic Scope: {target_subtopic_display}",
            f"- Target Difficulty: {diff_str}",
            "\nSection Blueprint Rules for Question Types:",
            "  * 'theory' questions MUST have section_label='Section A' and section_index=0",
            "  * 'mcq' questions MUST have section_label='Section B' and section_index=1",
            "  * 'tof' and 'mtf' questions MUST have section_label='Section C' and section_index=2",
            source_header,
            source_reference_block,
            "\nIMPORTANT REQUIREMENTS:",
            "1. You MUST generate the exact count and question_type specified for each item in the distribution breakdown.",
            "2. Ensure question_data is strictly structured according to the specific question_type blueprint defined in the system prompt.",
            "3. Each target's difficulty is a contract: every item meets the RIGOR LADDER level of its target (never easier).",
            "4. Provide required_keywords array (2-6 micro-concepts).",
            "5. Provide structured explanation with summary, definition, common_mistake, and steps array (each step with step_number, title, and text)."
        ]
    elif is_mixed:
        user_prompt_lines = [
            f"Generate {num_questions} original, high-quality questions in MIXED MODE across multiple question types:",
            f"- Target Subject: {subject or 'General STEM'}",
            f"- Target Topic / Chapter: {topic_name or 'General STEM'}{subject_display}",
            f"- Target Subtopic Scope: {target_subtopic_display}",
            f"- Default Subtopic: {default_subtopic_ref}",
            f"- Target Difficulty Level: {diff_str}",
            f"- Question Type Distribution: Diverse mix (approx. 20% Theory/Subjective, 60% MCQ, 20% True-False or Match the Following) totaling exactly {num_questions} questions.",
            "\nSection Blueprint Rules for Mixed Mode:",
            "  * 'theory' questions MUST have section_label='Section A' and section_index=0",
            "  * 'mcq' questions MUST have section_label='Section B' and section_index=1",
            "  * 'tof' and 'mtf' questions MUST have section_label='Section C' and section_index=2",
            source_header,
            source_reference_block,
            "\nIMPORTANT REQUIREMENTS:",
            "1. You MUST dynamically set `question_type` ('theory', 'mcq', 'tof', or 'mtf'), `section_label`, and `section_index` for EACH question JSON object.",
            "2. Ensure question_data is strictly structured according to the specific question_type blueprint defined in the system prompt.",
            f"3. {difficulty_directive(difficulty_level)}",
            "4. Provide required_keywords array (2-6 micro-concepts).",
            "5. Provide structured explanation with summary, definition, common_mistake, and steps array (each step with step_number, title, and text)."
        ]
    else:
        target_sec_label = resolved_section_label or ("Section A" if question_type == "theory" else "Section B")
        target_sec_idx = resolved_section_index if resolved_section_index is not None else (0 if question_type == "theory" else 1)

        user_prompt_lines = [
            f"Generate {num_questions} original, high-quality {question_type.upper()} question(s) adhering to the strict blueprint for '{question_type}':",
            f"- Target Subject: {subject or 'General STEM'}",
            f"- Target Topic / Chapter: {topic_name or 'General STEM'}{subject_display}",
            f"- Target Subtopic Scope: {target_subtopic_display}",
            f"- Default Subtopic: {default_subtopic_ref}",
            f"- Target Section Label: {target_sec_label}",
            f"- Target Section Index: {target_sec_idx}",
            f"- Target Difficulty Level: {diff_str}",
            f"- Target Question Type: {question_type}",
            source_header,
            source_reference_block,
            "\nIMPORTANT REQUIREMENTS:",
            f"1. Set section_label = '{target_sec_label}' and section_index = {target_sec_idx} for each question.",
            "2. Ensure question_data is strictly structured according to the question_type blueprint.",
            f"3. {difficulty_directive(difficulty_level)}",
            "4. Provide required_keywords array (2-6 micro-concepts).",
            "5. Provide structured explanation with summary, definition, common_mistake, and steps array (each step with step_number, title, and text)."
        ]

    if available_subtopics:
        user_prompt_lines.append("6. Set subtopic_id to the matching short KEY (e.g. \"S3\") from the SUBTOPICS list in the system prompt.")
    user_prompt_lines.append("7. Start every question object with its `design` block; use a different archetype for consecutive items.")

    # Real exemplar items as difficulty/style anchors + concepts already in the bank (anti-repetition).
    if chapter_id and use_bank_context:
        from backend.services.item_writing import style_anchor_block
        from backend.services.bank_context import get_bank_context
        focus = [subtopic_name] + [str(dt.get("subtopic") or dt.get("subtopic_name") or "") for dt in distribution_targets or []]
        anchors, covered = get_bank_context(chapter_id, [f for f in focus if f], question_type)
        block = style_anchor_block(anchors, covered)
        if block:
            user_prompt_lines.append(block)

    exam_key = str(exam_target or "mixed").strip().lower()
    user_prompt_lines.insert(1, f"- Target Exam: {exam_key} (follow the EXAM CALIBRATION profile for '{exam_key}')")

    user_prompt = "\n".join(user_prompt_lines)

    if prebuilt_system_prompt is not None:
        system_prompt = prebuilt_system_prompt
    else:
        # Distribution targets and counts live in the user prompt so the system prompt stays
        # byte-identical across calls for the same chapter (provider prompt caching).
        system_prompt = build_generation_system_prompt(
            available_subtopics=available_subtopics,
            subject=subject
        )

    messages = [
        {"role": "system", "content": system_prompt},
        {"role": "user", "content": user_prompt}
    ]

    print(f"[LLM Generation] Calling Meta API model '{model_name}' for {num_questions} {question_type} questions...")

    response, used_model = _chat_with_fallback(client, messages, model_name, "LLM Generation")

    # Log token usage
    log_token_usage(
        action=f"Question Generation ({topic_name or 'STEM'}) - {question_type}",
        model_name=used_model,
        items_count=num_questions,
        response_obj=response
    )

    raw_text = response.choices[0].message.content or ""
    raw_list = _parse_question_items(raw_text)

    # Zero-token rigor gate: only items that are recall-level / give-away get ONE rewrite round.
    # The follow-up reuses the same conversation, so the system prompt + sources are a cached prefix.
    if rigor_upgrade is None:
        rigor_upgrade = rigor_upgrade_enabled()
    failing = [{"idx": i, "item": it, "issues": rigor_issues(it, difficulty_level if not distribution_targets else None)}
               for i, it in enumerate(raw_list)]
    failing = [f for f in failing if f["issues"]]
    if failing and rigor_upgrade:
        print(f"[LLM Generation] Rigor gate: rewriting {len(failing)}/{len(raw_list)} item(s).")
        try:
            up_messages = messages + [
                {"role": "assistant", "content": raw_text},
                {"role": "user", "content": build_upgrade_prompt(failing)},
            ]
            up_resp, up_model = _chat_with_fallback(client, up_messages, used_model, "Rigor Upgrade")
            log_token_usage(action=f"Rigor Upgrade ({topic_name or 'STEM'})", model_name=up_model,
                            items_count=len(failing), response_obj=up_resp)
            rewrites = _parse_question_items(up_resp.choices[0].message.content or "")
            for f, new_item in zip(failing, rewrites):
                if new_item.get("question_text"):
                    raw_list[f["idx"]] = new_item
        except Exception as e:
            print(f"[LLM Generation] Rigor upgrade skipped: {e}")

    # Build expanded fallback slot list if distribution_targets is provided
    expanded_slot_fallbacks = []
    if distribution_targets:
        for dt in distribution_targets:
            c = max(1, int(dt.get("count", 1)))
            for _ in range(c):
                expanded_slot_fallbacks.append(dt)

    # Post-process and standardize question records
    final_questions = []
    for idx, item in enumerate(raw_list):
        slot_fallback = expanded_slot_fallbacks[idx] if idx < len(expanded_slot_fallbacks) else (expanded_slot_fallbacks[-1] if expanded_slot_fallbacks else {})
        q_text = item.get("question_text", "")
        if not q_text:
            continue

        # Determine actual question_type from item or requested type
        raw_type = str(item.get("question_type") or "").strip().lower()
        if raw_type in ["mcq", "theory", "tof", "mtf"]:
            q_type = raw_type
        elif is_mixed:
            if "left_column" in (item.get("question_data") or {}) or "left_column" in item:
                q_type = "mtf"
            elif item.get("options") or (item.get("question_data") or {}).get("options"):
                q_type = "mcq"
            else:
                q_type = "theory"
        else:
            q_type = question_type if question_type in ["mcq", "theory", "tof", "mtf"] else "mcq"

        # Python Sanitation: Clean up any accidental field leakage in question_text
        q_text = q_text.strip()
        if q_type == "tof":
            # Remove leading "State whether True/False" prefixes
            q_text = re.sub(r"^(?:State\s+whether\s+)?(?:True\s+or\s+False|True/False|Is\s+it\s+true\s+that)\s*[:\-]?\s*", "", q_text, flags=re.IGNORECASE).strip()
            # Remove trailing (True) / (False) indicators
            q_text = re.sub(r"\s*(?:\([Tt]rue\)|\([Ff]alse\)|\[[Tt]rue\]|\[[Ff]alse\]|[-–—:]\s*(?:True|False))\s*$", "", q_text, flags=re.IGNORECASE).strip()
        elif q_type == "mcq":
            # Strip trailing lines that start with option markers like A), (A), A., 1), 1., Option A:
            mcq_lines = q_text.splitlines()
            clean_mcq_lines = []
            for m_line in mcq_lines:
                if re.match(r"^\s*(?:\([A-Da-d1-4]\)|[A-Da-d1-4][\.\)]|\bOption\s+[A-Da-d1-4]\b)", m_line):
                    break
                clean_mcq_lines.append(m_line)
            q_text = "\n".join(clean_mcq_lines).strip()
        elif q_type == "mtf":
            # Keep only the leading directive sentence; truncate if Column-I, Column 1, List-I, etc. is leaked into question_text
            mtf_match = re.search(r"^(.*?)(?:\n+\s*(?:Column|List|Table)\s*[-–—:]?\s*[I1A-Da-d0-9])", q_text, flags=re.IGNORECASE | re.DOTALL)
            if mtf_match and mtf_match.group(1).strip():
                q_text = mtf_match.group(1).strip()
            elif re.search(r"\n", q_text):
                # If multiple lines, take the first non-empty line as directive
                lines = [l.strip() for l in q_text.splitlines() if l.strip()]
                if lines:
                    q_text = lines[0]
            if not q_text.endswith(":") and not q_text.endswith("."):
                q_text = q_text + ":"
        elif q_type == "theory":
            # Strip accidental solution or derivation sections leaked into question_text
            theory_match = re.search(r"^(.*?)(?:\n\s*|\s+)(?:Solution\s*:|Answer\s*:|Derivation\s+Steps\s*:)", q_text, flags=re.IGNORECASE | re.DOTALL)
            if theory_match and theory_match.group(1).strip():
                q_text = theory_match.group(1).strip()

        # Determine section_label and section_index
        q_section_label = item.get("section_label")
        q_section_index = item.get("section_index")

        if not q_section_label or is_auto_section or is_mixed:
            if not q_section_label:
                if q_type == "theory":
                    q_section_label = "Section A"
                    q_section_index = 0
                elif q_type == "mcq":
                    q_section_label = "Section B"
                    q_section_index = 1
                elif q_type in ["tof", "mtf"]:
                    q_section_label = "Section C"
                    q_section_index = 2
                else:
                    q_section_label = "Section A"
                    q_section_index = 0
            elif q_section_index is None:
                if "A" in q_section_label:
                    q_section_index = 0
                elif "B" in q_section_label:
                    q_section_index = 1
                elif "C" in q_section_label:
                    q_section_index = 2
                elif "D" in q_section_label:
                    q_section_index = 3
                else:
                    q_section_index = 0
        else:
            q_section_label = q_section_label or resolved_section_label or "Section A"
            if q_section_index is None:
                q_section_index = resolved_section_index if resolved_section_index is not None else 0
        req_kw = item.get("required_keywords", [])
        try:
            diff = int(item.get("difficulty_level") or slot_fallback.get("difficulty") or difficulty_level or 3)
        except (TypeError, ValueError):
            diff = int(difficulty_level or 3)
        
        raw_q_data = item.get("question_data") or {}
        c_ans = str(item.get("correct_answer") or raw_q_data.get("correct_answer", ""))
        expl = item.get("explanation", {})

        # Standardize question_data by question type
        standard_q_data = {}
        standard_options = []

        if q_type == "mcq":
            opts = raw_q_data.get("options") or item.get("options", [])
            options_text_list = []
            if isinstance(opts, list):
                for opt_idx, opt in enumerate(opts):
                    if isinstance(opt, dict):
                        lbl = opt.get("label", chr(65 + opt_idx))
                        txt = opt.get("text", "")
                        standard_options.append({"label": lbl, "text": txt})
                        options_text_list.append(txt)
                    elif isinstance(opt, str):
                        standard_options.append({"label": chr(65 + opt_idx), "text": opt})
                        options_text_list.append(opt)
            
            # Resolve correct answer text for question_data
            correct_opt_text = raw_q_data.get("correct_answer") or c_ans
            # If c_ans is a label like 'A', find matching option text
            if len(c_ans.strip()) == 1 and c_ans.strip().upper() in ["A", "B", "C", "D"]:
                label_idx = ord(c_ans.strip().upper()) - 65
                if label_idx < len(options_text_list):
                    correct_opt_text = options_text_list[label_idx]

            standard_q_data = {
                "options": options_text_list,
                "correct_answer": correct_opt_text
            }

        elif q_type == "tof":
            standard_q_data = {
                "correct_answer": raw_q_data.get("correct_answer") or c_ans
            }

        elif q_type == "mtf":
            standard_q_data = {
                "left_column": raw_q_data.get("left_column", []),
                "right_column": raw_q_data.get("right_column", []),
                "correct_pairs": raw_q_data.get("correct_pairs", []),
                "options": raw_q_data.get("options", []),
                "correct_answer": raw_q_data.get("correct_answer") or c_ans
            }

        else: # theory / subjective
            standard_q_data = {
                "correct_answer": raw_q_data.get("correct_answer") or c_ans
            }

        # Standardize explanation structure with step objects
        expl_obj = {
            "summary": "",
            "definition": "",
            "steps": [],
            "common_mistake": ""
        }

        if isinstance(expl, dict):
            expl_obj["summary"] = expl.get("summary", "")
            expl_obj["definition"] = expl.get("definition", "")
            expl_obj["common_mistake"] = expl.get("common_mistake", "")
            raw_steps = expl.get("steps", [])
            formatted_steps = []
            if isinstance(raw_steps, list):
                for s_idx, step_item in enumerate(raw_steps):
                    if isinstance(step_item, dict):
                        formatted_steps.append({
                            "step_number": int(step_item.get("step_number", s_idx + 1)),
                            "title": step_item.get("title", f"Step {s_idx + 1}"),
                            "text": step_item.get("text", "")
                        })
                    elif isinstance(step_item, str):
                        formatted_steps.append({
                            "step_number": s_idx + 1,
                            "title": f"Step {s_idx + 1}",
                            "text": step_item
                        })
            expl_obj["steps"] = formatted_steps

        elif isinstance(expl, str):
            expl_obj["summary"] = expl
            expl_obj["steps"] = [{"step_number": 1, "title": "Solution", "text": expl}]

        # Resolve subtopic: LLM key/UUID/name -> slot target -> requested subtopic -> lexical match.
        # Never silently default to the chapter's first subtopic.
        raw_subtopic_ref = item.get("subtopic_id") or item.get("subtopic_key") or item.get("subtopic")
        subtopic_link_method = None
        final_subtopic_id = None
        if catalog:
            final_subtopic_id = resolve_subtopic_id(raw_subtopic_ref, catalog)
            subtopic_link_method = "llm_tag" if final_subtopic_id else None
            if not final_subtopic_id:
                final_subtopic_id = resolve_subtopic_id(slot_fallback.get("subtopic_key") or slot_fallback.get("subtopic_id"), catalog)
                subtopic_link_method = "slot_target" if final_subtopic_id else None
            if not final_subtopic_id and subtopic_id and subtopic_id in key_by_id:
                final_subtopic_id, subtopic_link_method = subtopic_id, "requested"
            if not final_subtopic_id:
                final_subtopic_id = lexical_classify(question_text_for_matching({**item, "question_text": q_text}), catalog)
                subtopic_link_method = "lexical" if final_subtopic_id else None
        else:
            for cand in (raw_subtopic_ref, slot_fallback.get("subtopic_id"), subtopic_id):
                if is_uuid(cand):
                    final_subtopic_id, subtopic_link_method = str(cand), "provided"
                    break
        secondary_subtopic_ids = [
            sid for sid in dedupe_ids(resolve_subtopic_id(x, catalog) for x in (item.get("also_subtopics") or []))
            if sid != final_subtopic_id
        ] if catalog else []

        subj_name = item.get("topic_name") or slot_fallback.get("topic") or topic_name or "General"

        q_obj = {
            "question_number": str(idx + 1),
            "question_text": q_text,
            "question_type": q_type,
            "section_label": q_section_label,
            "section_index": int(q_section_index),
            "question_data": standard_q_data,
            "options": standard_options,
            "correct_answer": c_ans,
            "answer_key": c_ans,
            "explanation": expl_obj,
            "required_keywords": req_kw,
            "design": item.get("design") if isinstance(item.get("design"), dict) else None,
            "quality_flags": rigor_issues(item, difficulty_level if not distribution_targets else None),
            "subtopic_id": final_subtopic_id,
            "secondary_subtopic_ids": secondary_subtopic_ids,
            "subtopic_link": subtopic_link_method,
            "chapter_id": chapter_id,
            "exam_target": exam_key,
            "difficulty_level": max(1, min(5, diff)),
            "subject": subj_name,
            "session_id": session_id,
            "is_ai_generated": True,
            "is_simulation_only": is_simulation_only,
            "verified": None,
            "verification_data": {
                "remarks": None,
                "regeneration_attempts": 0,
                "needs_human_review": False,
                "history": []
            },
            "sources": sources_metadata
        }

        # Simulation-only batches skip the Gemini verification pass by design (R&D use,
        # never served to real students) -- stage them as already verified so the normal
        # promote_verified_questions() step can pick them up unchanged.
        if is_simulation_only:
            q_obj["verified"] = True
            q_obj["verification_data"]["remarks"] = "Simulation-only batch: Gemini verification bypassed by request (R&D use, not served to real students)."
            q_obj["verification_data"]["history"] = [{
                "attempt": 1,
                "verdict": "bypassed_verification_simulation_only",
                "remarks": q_obj["verification_data"]["remarks"]
            }]

        # Optional auto-staging to Supabase
        if auto_stage_supabase and session_id:
            try:
                from backend.services.supabase_service import save_staged_question
                save_staged_question(
                    session_id=session_id,
                    question_data=q_obj,
                    question_number=str(idx + 1),
                    verified=q_obj.get("verified"),
                    verification_data=q_obj["verification_data"],
                    sources=sources_metadata
                )
            except Exception as e:
                print(f"[LLM Generation] Auto-stage to Supabase failed: {e}")

        final_questions.append(q_obj)

    print(f"[LLM Generation] Successfully generated {len(final_questions)} questions ({question_type}) for {section_label}.")
    return final_questions


# ==============================================================================
# HITL CURRICULUM BLUEPRINTING & MASS GENERATION ENGINE
# ==============================================================================

def build_planner_system_prompt(available_subtopics: Optional[List[Dict[str, Any]]] = None) -> str:
    """System prompt for Meta acting as Curriculum Architect & Examination Blueprint Designer."""
    subtopics_block = ""
    if available_subtopics:
        # Group by topic_name
        grouped_topics: Dict[str, List[Dict[str, Any]]] = {}
        for s in available_subtopics:
            t_name = s.get("topic_name") or "General Syllabus"
            if t_name not in grouped_topics:
                grouped_topics[t_name] = []
            grouped_topics[t_name].append(s)

        key_by_id = {str(s.get("id")): f"S{i + 1}" for i, s in enumerate(available_subtopics)}
        lines = []
        for t_name, subs in grouped_topics.items():
            lines.append(f"TOPIC: \"{t_name}\"")
            for sub in subs:
                s_key = key_by_id.get(str(sub.get("id")), "")
                s_name = sub.get("subtopic_name") or sub.get("name") or ""
                lines.append(f'  - {s_key}: "{s_name}"')
        subtopics_str = "\n".join(lines)
        subtopics_block = f"""
================================================================================
OFFICIAL SYLLABUS TAXONOMY HIERARCHY (USE THESE EXACT TOPICS & SUBTOPICS):
================================================================================
{subtopics_str}
"""

    return f"""You are an elite STEM Curriculum Architect and Examination Blueprint Designer for competitive national exams (NEET / JEE Main & Advanced).

Your mission is to construct a balanced, pedagogically rigorous examination blueprint (matrix) that distributes a requested total number of questions across topics, subtopics, question types, sections, and cognitive difficulty levels.
{subtopics_block}
================================================================================
THEORY QUESTION CONSTRAINT (SPOKEN-ANSWER FORMAT):
================================================================================
Students answer 'theory' questions by speaking their answer aloud into an
audio-to-text interface, not by writing on paper. This makes it impractical
to answer anything that requires numeric working, formula substitution, or a
multi-step derivation. Every `theory` slot you plan MUST test broad subject-
and subtopic-level conceptual understanding only (definitions, laws,
principles, cause-and-effect reasoning) -- NEVER a calculation, formula
derivation, or numeric result, even in quantitative subjects like Physics or
Physical Chemistry. Route all numeric/calculation-based testing to `mcq`
slots instead.

================================================================================
CRITICAL BLUEPRINTING RULES:
================================================================================
1. HIERARCHICAL TOPIC & SUBTOPIC EXTRACTION & MAPPING:
   - Carefully analyze the provided textbook / syllabus source material. Extract all distinct overarching Topics (thematic chapters/major sections) and all constituent granular Subtopics discussed in those topics.
   - For EVERY slot, specify BOTH `topic_name` (the overarching thematic topic) and `subtopic_name` (the specific granular subtopic). DO NOT leave either empty or conflate them into a single string.
   - If the OFFICIAL SYLLABUS TAXONOMY list is provided above, you MUST map each slot to the exact `topic_name` and `subtopic_name` from that taxonomy and set `subtopic_id` to its short key (e.g. "S4").
   - If generating directly from textbook/source text without an official taxonomy list, extract the major Topics and granular Subtopics faithfully and consistently from the textbook structure.

2. MULTI-TYPE & MULTI-SECTION DISTRIBUTION PER TOPIC/SUBTOPIC:
   - A single Topic or Subtopic MUST NOT be confined to only one question type or one section!
   - In competitive examinations (NEET / JEE), core subtopics (e.g., 'Refraction at Spherical Surfaces & Lens Maker Formula', 'Young\\'s Double Slit Interference', 'Total Internal Reflection') are tested from multiple angles and modalities:
     * Section A (`theory`): Definitions of laws, qualitative reasoning, and cause-effect explanations, stated purely in words (no numeric derivation or calculation -- students answer these by speaking aloud, so a derivation with algebraic steps cannot be tested here).
     * Section B (`mcq`): Single-choice numerical problem solving, formula calculations, distractor traps.
     * Section C (`tof` or `mtf`): True/False assertions, statement evaluations, multi-parameter Match the Following tables.
   - You MUST generate MULTIPLE matrix slots for key topics and subtopics across different `question_type` ('theory', 'mcq', 'tof', 'mtf'), `section_label` ('Section A', 'Section B', 'Section C'), and `difficulty_level` (1 to 5).

3. EXAM SECTION RATIOS:
   - Section A (Theory / Subjective conceptual explanations & core principles, no numeric derivation -- see THEORY QUESTION CONSTRAINT below): ~15-25% of total questions (`question_type`: "theory", `section_label`: "Section A", `section_index`: 0).
   - Section B (Multiple Choice single-correct application & calculations): ~55-65% of total questions (`question_type`: "mcq", `section_label`: "Section B", `section_index`: 1).
   - Section C (True/False evaluation or Match the Following synthesis): ~15-25% of total questions (`question_type`: "tof" or "mtf", `section_label`: "Section C", `section_index`: 2).
   - Numericals go ONLY to `mcq` (or `mtf` when matching several computed values/relations). `theory` and `tof` slots test single concepts that are easy to answer in text.

4. COGNITIVE DEPTH & HYBRID SYNTHESIS:
   - Allocate 10-20% of slots as cross-subtopic hybrid synthesis (`is_hybrid`: true) where two or more subtopics combine into higher-order questions.
   - For every slot, specify comprehensive micro-diagnostic concepts, formulas, and explicit numerical problem archetypes (e.g. `numerical_<problem_type>`) in `focus_concepts` without arbitrary limits. For `theory` slots, keep `focus_concepts` conceptual (definitions, laws, reasoning) -- do not tag them with `numerical_*` archetypes, since theory questions must never test calculation.

5. AUTONOMOUS & DIVERSE DIFFICULTY ALLOCATION PER TOPIC/SUBTOPIC:
   - The LLM has full autonomous flexibility to evaluate concept depth and decide difficulty levels (1 to 5).
   - DO NOT assign a single uniform difficulty level across an entire topic or subtopic!
   - Every major topic and subtopic should span MULTIPLE distinct difficulty levels:
     * Difficulty 1-2 (Fundamental definitions, basic standard formula recall, easy qualitative checks).
     * Difficulty 3 (Standard competitive exam benchmark application & calculations).
     * Difficulty 4-5 (Complex multi-step numericals, tricky edge cases, deep conceptual synthesis, and advanced tier reasoning).
   - For example, within the SAME subtopic (e.g., 'Refraction at Spherical Surfaces & Lenses'):
     - Slot A: Theory / Difficulty 2 (Basic assumptions and standard sign convention).
     - Slot B: MCQ / Difficulty 3 (Standard single-lens focal length calculation).
     - Slot C: MCQ / Difficulty 4 (Combination of lenses immersed in liquid with curved silvering).
     - Slot D: MTF / Difficulty 5 (Multi-parameter matching of focal shifts and aberration patterns).

6. STRICT SUM CONSTRAINT:
   - The sum of `count` across all rows in your output JSON array MUST EXACTLY EQUAL the requested `total_questions`.

================================================================================
OUTPUT FORMAT (STRICT JSON ARRAY ONLY):
================================================================================
Return ONLY a valid JSON array of blueprint slot objects. Do not include commentary, markdown code blocks, or preamble.

Schema Example showing multiple question types, sections, and diverse difficulty levels for topics/subtopics:
[
  {{
    "topic_name": "Ray Optics and Optical Instruments",
    "subtopic_id": "<S-key or empty>",
    "subtopic_name": "Refraction at Spherical Surfaces and Lenses",
    "question_type": "theory",
    "section_label": "Section A",
    "section_index": 0,
    "difficulty_level": 2,
    "count": 1,
    "focus_concepts": ["lens_maker_assumptions", "cartesian_sign_convention", "focal_length_definition"],
    "is_hybrid": false
  }},
  {{
    "topic_name": "Ray Optics and Optical Instruments",
    "subtopic_id": "<S-key or empty>",
    "subtopic_name": "Refraction at Spherical Surfaces and Lenses",
    "question_type": "mcq",
    "section_label": "Section B",
    "section_index": 1,
    "difficulty_level": 3,
    "count": 3,
    "focus_concepts": ["thin_lens_formula", "power_of_lens_in_air", "image_distance_calculation"],
    "is_hybrid": false
  }},
  {{
    "topic_name": "Ray Optics and Optical Instruments",
    "subtopic_id": "<S-key or empty>",
    "subtopic_name": "Refraction at Spherical Surfaces and Lenses",
    "question_type": "mcq",
    "section_label": "Section B",
    "section_index": 1,
    "difficulty_level": 5,
    "count": 2,
    "focus_concepts": ["combination_of_lenses_in_liquid", "silvered_curved_surface", "equivalent_focal_length"],
    "is_hybrid": true
  }},
  {{
    "topic_name": "Ray Optics and Optical Instruments",
    "subtopic_id": "<S-key or empty>",
    "subtopic_name": "Refraction at Spherical Surfaces and Lenses",
    "question_type": "mtf",
    "section_label": "Section C",
    "section_index": 2,
    "difficulty_level": 4,
    "count": 1,
    "focus_concepts": ["lens_shapes_and_focal_signs", "aberration_types", "magnification_cases"],
    "is_hybrid": false
  }},
  {{
    "topic_name": "Wave Optics",
    "subtopic_id": "<S-key or empty>",
    "subtopic_name": "Interference and Young\\'s Double Slit Experiment",
    "question_type": "theory",
    "section_label": "Section A",
    "section_index": 0,
    "difficulty_level": 3,
    "count": 1,
    "focus_concepts": ["coherent_sources", "interference_condition_reasoning", "path_difference_condition"],
    "is_hybrid": false
  }},
  {{
    "topic_name": "Wave Optics",
    "subtopic_id": "<S-key or empty>",
    "subtopic_name": "Interference and Young\\'s Double Slit Experiment",
    "question_type": "mcq",
    "section_label": "Section B",
    "section_index": 1,
    "difficulty_level": 4,
    "count": 2,
    "focus_concepts": ["fringe_shift_with_mica_sheet", "angular_fringe_width", "intensity_ratio"],
    "is_hybrid": false
  }},
  {{
    "topic_name": "Wave Optics",
    "subtopic_id": "<S-key or empty>",
    "subtopic_name": "Polarisation of Light and Brewster\\'s Law",
    "question_type": "tof",
    "section_label": "Section C",
    "section_index": 2,
    "difficulty_level": 2,
    "count": 2,
    "focus_concepts": ["malus_law_intensity", "brewster_angle_polarisation", "transverse_wave_nature"],
    "is_hybrid": false
  }}
]
"""


def generate_curriculum_blueprint(
    chapter_name: str,
    total_questions: int = 20,
    chapter_id: Optional[str] = None,
    available_subtopics: Optional[List[Dict[str, Any]]] = None,
    direct_sources: Optional[List[Dict[str, Any]]] = None,
    model_name: Optional[str] = None,
    api_key: Optional[str] = None
) -> List[Dict[str, Any]]:
    """
    Generates a balanced curriculum blueprint matrix distributing total_questions across topics, subtopics,
    question types, sections, and difficulties using Meta's Model API.
    """
    model_name = get_task_model("planning", model_name)
    import json_repair
    from backend.services.chapter_sources import build_chapter_sources
    from backend.services.taxonomy_resolver import catalog_from_available_subtopics, resolve_subtopic_id

    client = get_meta_client(api_key)
    direct_sources = build_chapter_sources(chapter_id, direct_sources)
    planner_catalog = catalog_from_available_subtopics(available_subtopics)

    # Resolve context from direct sources
    all_cache_ids = []
    if direct_sources:
        for s in direct_sources:
            cid = MetaCacheManager.upload_and_cache_source(
                url_or_path=s.get("url", s.get("reference", "")),
                source_type=s.get("type", TIER_TEXTBOOK),
                title=s.get("title", ""),
                content_override=s.get("content")
            )
            all_cache_ids.append(cid)

    source_context, _ = MetaCacheManager.build_cached_context(all_cache_ids)

    subtopics_count = len(available_subtopics) if available_subtopics else 0

    user_prompt = f"""Construct a comprehensive curriculum blueprint matrix for:
- Chapter / Syllabus Topic: {chapter_name or 'General STEM'}
- Total Questions Target: {total_questions}
- Available Subtopics Count: {subtopics_count}
\nSource Reference Context:
{source_context or '(Standard NEET/JEE syllabus standards)'}
\nRequirements:
1. Systematically extract all overarching Topics and granular Subtopics discussed in the chapter/textbook.
2. Ensure major Topics and Subtopics are NOT restricted to a single question type: create multiple slots across Section A (theory), Section B (mcq), and Section C (tof/mtf).
3. Assign appropriate difficulty_level (1-5), distinct focus_concepts, and hybrid synthesis.
4. Ensure the sum of counts across all blueprint rows equals exactly {total_questions}.
"""

    system_prompt = build_planner_system_prompt(available_subtopics=available_subtopics)

    messages = [
        {"role": "system", "content": system_prompt},
        {"role": "user", "content": user_prompt}
    ]

    print(f"[Curriculum Planner] Calling Meta model '{model_name}' for blueprint of {total_questions} questions on '{chapter_name}'...")

    response, used_model = _chat_with_fallback(client, messages, model_name, "Curriculum Planner", temperature=0.7, task="planning")

    log_token_usage(
        action=f"Curriculum Blueprinting ({chapter_name})",
        model_name=used_model,
        items_count=total_questions,
        response_obj=response
    )

    raw_text = response.choices[0].message.content or ""
    cleaned = clean_json_text(raw_text)

    parsed = None
    try:
        parsed = json.loads(cleaned)
    except Exception:
        try:
            parsed = json_repair.repair_json(cleaned, return_objects=True)
        except Exception as e:
            print(f"[Curriculum Planner] JSON parse failed: {e}")

    raw_slots = []
    if isinstance(parsed, list):
        raw_slots = [s for s in parsed if isinstance(s, dict)]
    elif isinstance(parsed, dict):
        if "blueprint" in parsed and isinstance(parsed["blueprint"], list):
            raw_slots = [s for s in parsed["blueprint"] if isinstance(s, dict)]
        elif "slots" in parsed and isinstance(parsed["slots"], list):
            raw_slots = [s for s in parsed["slots"] if isinstance(s, dict)]
        else:
            raw_slots = [parsed]

    # Post-process and normalize blueprint matrix
    normalized_blueprint = []
    current_sum = 0
    valid_subtopic_map = {str(s["id"]).strip(): s for s in (available_subtopics or []) if "id" in s}

    for idx, slot in enumerate(raw_slots):
        sub_id = str(slot.get("subtopic_id") or "").strip()
        sub_name = str(slot.get("subtopic_name") or "").strip()
        top_name = str(slot.get("topic_name") or "").strip()

        # If sub_id not matched but available, try to resolve by taxonomy
        if available_subtopics:
            matched_entry = None
            resolved_id = resolve_subtopic_id(sub_id, planner_catalog) or resolve_subtopic_id(sub_name, planner_catalog)
            if resolved_id and resolved_id in valid_subtopic_map:
                matched_entry = valid_subtopic_map[resolved_id]
            else:
                sub_id = ""
                for s in available_subtopics:
                    s_clean = (s.get("subtopic_name") or s.get("name") or "").lower()
                    if s_clean and (s_clean in sub_name.lower() or sub_name.lower() in s_clean):
                        matched_entry = s
                        break
            if matched_entry:
                sub_id = str(matched_entry.get("id", "")).strip()
                if not sub_name or sub_name.startswith("Subtopic"):
                    sub_name = matched_entry.get("subtopic_name") or matched_entry.get("name") or ""
                if not top_name:
                    top_name = matched_entry.get("topic_name") or chapter_name
        
        # If top_name is still empty, fallback to chapter_name
        if not top_name:
            top_name = chapter_name or "General STEM"
        
        # If sub_name contains "Topic - Subtopic", clean it up
        if " - " in sub_name and not top_name:
            parts = sub_name.split(" - ", 1)
            top_name = parts[0].strip()
            sub_name = parts[1].strip()

        qtype = str(slot.get("question_type") or "mcq").strip().lower()
        if qtype not in ["mcq", "theory", "tof", "mtf"]:
            qtype = "mcq"

        sec_label = str(slot.get("section_label") or ("Section A" if qtype == "theory" else ("Section C" if qtype in ["tof", "mtf"] else "Section B"))).strip()
        sec_idx = int(slot.get("section_index", 0 if "A" in sec_label else (1 if "B" in sec_label else 2)))
        diff = int(slot.get("difficulty_level", 3))
        count = max(1, int(slot.get("count", 1)))
        focus = slot.get("focus_concepts") or []
        if isinstance(focus, str):
            focus = [focus]
        is_hyb = bool(slot.get("is_hybrid", False))

        norm_item = {
            "slot_index": idx + 1,
            "topic_name": top_name or chapter_name or "General STEM",
            "subtopic_id": sub_id,
            "subtopic_name": sub_name or f"Subtopic {idx + 1}",
            "question_type": qtype,
            "section_label": sec_label,
            "section_index": sec_idx,
            "difficulty_level": max(1, min(5, diff)),
            "count": count,
            "focus_concepts": focus,
            "is_hybrid": is_hyb
        }
        normalized_blueprint.append(norm_item)
        current_sum += count

    # Auto-scale blueprint quota to match total_questions proportionally
    if normalized_blueprint and current_sum > 0 and current_sum != total_questions:
        scale_factor = total_questions / current_sum
        for slot in normalized_blueprint:
            slot["count"] = max(1, int(round(slot["count"] * scale_factor)))

        # Re-sum the counts and adjust any remaining difference due to rounding
        new_total = sum(slot["count"] for slot in normalized_blueprint)
        diff = total_questions - new_total

        if diff > 0:
            # Distribute +1 to the slots with the highest current counts
            sorted_indices = sorted(range(len(normalized_blueprint)), key=lambda i: normalized_blueprint[i]["count"], reverse=True)
            for i in range(diff):
                idx = sorted_indices[i % len(sorted_indices)]
                normalized_blueprint[idx]["count"] += 1
        elif diff < 0:
            # Subtract 1 from largest slots ensuring count >= 1
            sorted_indices = sorted(range(len(normalized_blueprint)), key=lambda i: normalized_blueprint[i]["count"], reverse=True)
            for i in range(abs(diff)):
                for idx in sorted_indices:
                    if normalized_blueprint[idx]["count"] > 1:
                        normalized_blueprint[idx]["count"] -= 1
                        break

    print(f"[Curriculum Planner] Generated {len(normalized_blueprint)} blueprint slot(s) totaling {sum(s['count'] for s in normalized_blueprint)} questions across topics.")
    return normalized_blueprint


def execute_curriculum_blueprint(
    blueprint: List[Dict[str, Any]],
    session_id: Optional[str] = None,
    chapter_id: Optional[str] = None,
    chapter_name: str = "",
    direct_sources: Optional[List[Dict[str, Any]]] = None,
    model_name: Optional[str] = None,
    api_key: Optional[str] = None,
    max_chunk_size: int = 15,
    exam_target: Optional[str] = None
) -> Dict[str, Any]:
    """
    Executes a human-approved curriculum blueprint by aggregating slots into smart unified chunks
    (<= max_chunk_size questions per API call) sorted by question_type and topic, drastically reducing
    API calls while preserving exact syllabus distribution targets.
    """
    model_name = get_task_model("generation", model_name)
    import uuid
    session_id = session_id or f"blueprint_session_{uuid.uuid4().hex[:10]}"
    all_generated = []
    total_planned = sum(int(item.get("count", 1)) for item in blueprint)

    # Step 1: Flatten
    # Iterate through blueprint slots. For every slot, create a single-question dict slot["count"] times.
    flat_items = []
    for slot in blueprint:
        count = max(1, int(slot.get("count", 1)))
        sub_id = slot.get("subtopic_id") or ""
        sub_name = slot.get("subtopic_name") or ""
        top_name = slot.get("topic_name") or chapter_name
        q_type = str(slot.get("question_type") or "mcq").strip().lower()
        sec_label = slot.get("section_label") or ("Section A" if q_type == "theory" else ("Section B" if q_type == "mcq" else "Section C"))
        sec_idx = int(slot.get("section_index", 0 if q_type == "theory" else (1 if q_type == "mcq" else 2)))
        diff = int(slot.get("difficulty_level", 3))
        focus = slot.get("focus_concepts") or []

        for _ in range(count):
            flat_items.append({
                "subtopic_id": sub_id,
                "subtopic_name": sub_name,
                "topic_name": top_name,
                "question_type": q_type,
                "section_label": sec_label,
                "section_index": sec_idx,
                "difficulty_level": diff,
                "focus_concepts": list(focus)
            })

    # Step 2: Sort
    # Sort flat list by question_type and then by topic and subtopic to prevent violent LLM context switching
    flat_items.sort(key=lambda x: (x["question_type"], x["topic_name"], x["subtopic_name"]))

    # Step 3: Chunk
    # Slice sorted list into chunks of max_chunk_size (default 15)
    chunk_size = max(1, min(max_chunk_size or 15, 25))
    chunks = [flat_items[i:i + chunk_size] for i in range(0, len(flat_items), chunk_size)]

    # Fetch available chapter subtopics for canonical UUID auto-mapping
    available_subtopics = []
    if chapter_id:
        try:
            from backend.services.supabase_service import get_chapter_taxonomy
            tax = get_chapter_taxonomy(chapter_id) or []
            for t in tax:
                for s in (t.get("subtopics") or []):
                    available_subtopics.append({
                        "id": str(s.get("id")),
                        "name": f"{t.get('name')} - {s.get('name')}" if t.get('name') else str(s.get('name'))
                    })
        except Exception as e:
            print(f"[Blueprint Executor] Could not fetch taxonomy for chapter {chapter_id}: {e}")

    print(f"[Blueprint Executor] Flattened {len(flat_items)} questions from {len(blueprint)} slots into {len(chunks)} smart aggregated chunk(s) (session: {session_id})...")

    # Step 4 & 5: Compress & Execute each chunk
    for c_idx, chunk in enumerate(chunks):
        # Step 4: Compress single-question dicts back into a summary array
        compressed_summary = []
        for item in chunk:
            matched = False
            for target in compressed_summary:
                if (target["topic"] == item["topic_name"] and
                    target["subtopic"] == item["subtopic_name"] and
                    target["question_type"] == item["question_type"] and
                    target["difficulty"] == item["difficulty_level"] and
                    target.get("subtopic_id") == item["subtopic_id"] and
                    target.get("section_label") == item["section_label"] and
                    target.get("section_index") == item["section_index"] and
                    target.get("focus_concepts") == item["focus_concepts"]):
                    target["count"] += 1
                    matched = True
                    break
            if not matched:
                compressed_summary.append({
                    "topic": item["topic_name"],
                    "subtopic": item["subtopic_name"],
                    "subtopic_id": item["subtopic_id"],
                    "question_type": item["question_type"],
                    "section_label": item["section_label"],
                    "section_index": item["section_index"],
                    "difficulty": item["difficulty_level"],
                    "focus_concepts": item["focus_concepts"],
                    "count": 1
                })

        # Step 5: Execute
        print(f"[Blueprint Executor] Executing chunk {c_idx + 1}/{len(chunks)} ({len(chunk)} questions across {len(compressed_summary)} distribution targets)...")
        try:
            questions = generate_questions(
                topic_name=chapter_name or (chunk[0]["topic_name"] if chunk else ""),
                chapter_id=chapter_id,
                available_subtopics=available_subtopics if available_subtopics else None,
                direct_sources=direct_sources,
                num_questions=len(chunk),
                question_type="mixed",
                distribution_targets=compressed_summary,
                model_name=model_name,
                api_key=api_key,
                session_id=session_id,
                auto_stage_supabase=True,
                exam_target=exam_target
            )
            all_generated.extend(questions)
            print(f"[Blueprint Executor] Chunk {c_idx + 1}/{len(chunks)} completed: generated {len(questions)} questions.")
        except Exception as e:
            print(f"[Blueprint Executor] Chunk {c_idx + 1}/{len(chunks)} failed: {e}")

    return {
        "session_id": session_id,
        "total_planned": total_planned,
        "total_generated": len(all_generated),
        "chunks_executed": len(chunks),
        "questions": all_generated
    }


# ==============================================================================
# 4. TAXONOMY DISCOVERY & EXTRACTION ENGINE
# ==============================================================================

def build_taxonomy_extractor_prompt() -> str:
    """System prompt for Meta acting as Senior NCERT Syllabus Taxonomist."""
    return """You are a Senior NCERT Curriculum Taxonomist & Examination Syllabus Architect for NEET / JEE competitive exams.

Your mission is to analyze the provided 3-Tier source reference context (Tier 1 Textbook Truth, Tier 2 PYQ Past Exams, Tier 3 Coaching Notes) and extract a complete, canonical, exhaustive hierarchical tree of Topics and Subtopics.

CRITICAL RULES:
1. EXHAUSTIVE SYLLABUS COVERAGE (NO ARTIFICIAL CAP ON SUBTOPICS):
   - Identify ALL distinct major overarching Topics (thematic modules/sections) covered in the chapter.
   - Under each Topic, extract EVERY granular Subtopic, sub-section, derivation, and theory module covered in the source materials.
   - DO NOT artificially limit, compress, or cap the number of subtopics (do not restrict to 3 subtopics). If a topic covers 4, 6, 8, or 12 distinct sub-themes or derivations, list ALL of them exhaustively.

2. PROFESSIONAL ACADEMIC STANDARD:
   - Topic and Subtopic names must follow standard NCERT textbook and competitive exam nomenclature (e.g., "Refraction at Spherical Surfaces and Lenses", "Total Internal Reflection and Optical Fibres", "Young's Double Slit Experiment and Fringe Width").
   - Do NOT invent vague, non-standard, or generic names.

3. CROSS-SOURCE NUMERICAL ARCHETYPE & FORMULA HARVESTING:
   - Cross-examine ALL provided sources: Tier 1 Textbook, Tier 2 PYQ Exam papers, and Tier 3 Coaching references.
   - If numerical questions, calculation setups, formula applications, or standard numerical problem types are asked, discussed, or implied in the PYQ or reference sources for a subtopic, EXPLICITLY extract those numerical problem archetypes as dedicated keywords.
   - Tag numerical problem types with descriptive prefixes or labels (e.g., "numerical_lens_maker_formula", "numerical_refrigerator_cop", "numerical_apparent_depth_shift", "numerical_carnot_engine_efficiency", "numerical_fringe_shift_with_slab", "numerical_combination_power").

4. COMPREHENSIVE MICRO-DIAGNOSTIC CONCEPTS & KEYWORDS (NO COUNT LIMIT):
   - For every subtopic, provide ALL essential micro-diagnostic concepts, fundamental laws, key variables, derivation names, and numerical archetypes in `focus_concepts` (e.g., ["lens_maker_assumptions", "cartesian_sign_convention", "power_of_combination", "focal_length_in_liquid", "numerical_lens_displacement_method", "numerical_equivalent_power"]).
   - There is NO arbitrary limit on the number of keywords per subtopic. Include all relevant keywords to enable precise downstream question mapping and student diagnostic tracking.

OUTPUT FORMAT (STRICT JSON ARRAY ONLY):
Return ONLY a valid JSON array of topic objects adhering to this schema:
[
  {
    "name": "Overarching Topic Name",
    "subtopics": [
      {
        "name": "Granular Subtopic Name",
        "focus_concepts": [
          "core_concept_1",
          "core_concept_2",
          "derivation_formula_name",
          "numerical_calculation_archetype_1",
          "numerical_calculation_archetype_2"
        ]
      }
    ]
  }
]
"""


def extract_chapter_taxonomy(
    chapter_name: str,
    direct_sources: Optional[List[Dict[str, Any]]] = None,
    model_name: Optional[str] = None,
    api_key: Optional[str] = None,
    chapter_id: Optional[str] = None
) -> List[Dict[str, Any]]:
    """
    Extracts a canonical hierarchical list of Topics and Subtopics from textbook source material using Meta AI.
    When chapter_id is given, the chapter's own textbook PDF is used automatically and its numbered
    section headings are passed as a skeleton so no part of the chapter is left without subtopics.
    """
    model_name = get_task_model("taxonomy", model_name)
    import json_repair
    from backend.services.chapter_sources import build_chapter_sources, split_into_sections

    client = get_meta_client(api_key)
    direct_sources = build_chapter_sources(chapter_id, direct_sources, budget_chars=60000)
    headings = []
    for src in direct_sources or []:
        if src.get("type", TIER_TEXTBOOK) == TIER_TEXTBOOK and src.get("content"):
            headings = [sec["heading"] for sec in split_into_sections(src["content"]) if sec["heading"][0].isdigit()]
            break

    all_cache_ids = []
    if direct_sources:
        for s in direct_sources:
            cid = MetaCacheManager.upload_and_cache_source(
                url_or_path=s.get("url", s.get("reference", "")),
                source_type=s.get("type", TIER_TEXTBOOK),
                title=s.get("title", ""),
                content_override=s.get("content")
            )
            all_cache_ids.append(cid)

    source_context, _ = MetaCacheManager.build_cached_context(all_cache_ids)

    user_prompt = f"""Extract the exhaustive, canonical syllabus Topics and Subtopics for:
- Chapter: {chapter_name or 'General STEM'}

Available Multi-Tier Source Context (Textbook Truth, PYQs & Past Exams, Coaching Notes):
{source_context or '(Standard NCERT textbook & competitive exam structure for this chapter)'}

Numbered section headings detected in the textbook (cover EVERY one of them; X.Y headings are usually topics, X.Y.Z sub-headings subtopics):
{chr(10).join(headings) if headings else '(none detected)'}

Requirements:
1. Extract ALL major Topics and ALL granular Subtopics discussed across the provided textbook and exam sources. Do NOT limit or truncate the number of subtopics (cover the entire syllabus without caps).
2. Cross-examine PYQs and problem references: If numerical questions or calculation problems are asked for any subtopic, explicitly include dedicated numerical keywords (e.g. `numerical_<problem_pattern>`) in `focus_concepts`.
3. Provide comprehensive micro-diagnostic concepts, formulas, and keywords for each subtopic without any artificial count limits.
4. Output ONLY the JSON array schema specified in the system prompt.
"""

    system_prompt = build_taxonomy_extractor_prompt()
    messages = [
        {"role": "system", "content": system_prompt},
        {"role": "user", "content": user_prompt}
    ]

    print(f"[Taxonomy Extractor] Calling Meta model '{model_name}' to extract taxonomy for '{chapter_name}'...")
    response, used_model = _chat_with_fallback(client, messages, model_name, "Taxonomy Extractor", temperature=0.4, task="taxonomy")

    log_token_usage(
        action=f"Taxonomy Extraction ({chapter_name})",
        model_name=used_model,
        items_count=1,
        response_obj=response
    )

    raw_text = response.choices[0].message.content or ""
    cleaned = clean_json_text(raw_text)

    parsed = None
    try:
        parsed = json.loads(cleaned)
    except Exception:
        try:
            parsed = json_repair.repair_json(cleaned, return_objects=True)
        except Exception as e:
            print(f"[Taxonomy Extractor] JSON parse error: {e}")

    topics_list = []
    if isinstance(parsed, list):
        topics_list = parsed
    elif isinstance(parsed, dict):
        if "topics" in parsed and isinstance(parsed["topics"], list):
            topics_list = parsed["topics"]
        else:
            topics_list = [parsed]

    # Normalize structure
    normalized_topics = []
    for top in topics_list:
        if not isinstance(top, dict):
            continue
        t_name = (top.get("name") or top.get("topic_name") or "").strip()
        if not t_name:
            continue
            
        subs = top.get("subtopics") or []
        normalized_subs = []
        for s in subs:
            if isinstance(s, dict):
                s_name = (s.get("name") or s.get("subtopic_name") or "").strip()
                focus = s.get("focus_concepts") or []
                if isinstance(focus, str):
                    focus = [focus]
                if s_name:
                    normalized_subs.append({
                        "name": s_name,
                        "focus_concepts": focus
                    })
            elif isinstance(s, str) and s.strip():
                normalized_subs.append({
                    "name": s.strip(),
                    "focus_concepts": []
                })
                
        if normalized_subs:
            normalized_topics.append({
                "name": t_name,
                "subtopics": normalized_subs
            })

    print(f"[Taxonomy Extractor] Extracted {len(normalized_topics)} topics with {sum(len(t['subtopics']) for t in normalized_topics)} subtopics.")
    return normalized_topics


# ==============================================================================
# 5. BULK AUTO-FIX REPAIR ENGINE
# ==============================================================================

def auto_fix_questions_bulk(
    question_ids: List[str],
    model_name: Optional[str] = None,
    api_key: Optional[str] = None
) -> List[Dict[str, Any]]:
    """
    Auto-fixes a list of failed staged questions using Meta AI based on Gemini QA verifier critique.
    Refines question_text and question_data, enforces Universal Field Isolation, and updates Supabase.
    """
    model_name = get_task_model("autofix", model_name)
    import json_repair
    from datetime import datetime
    from backend.services.supabase_service import get_supabase_client

    if not question_ids:
        return []

    client_sb = get_supabase_client()
    meta_client = get_meta_client(api_key)

    fixed_questions = []

    print(f"[Bulk Auto-Fix] Starting auto-fix for {len(question_ids)} question(s) using model '{model_name}'...")

    for q_id in question_ids:
        try:
            # 1. Fetch current question row
            res = client_sb.table("staged_questions").select("*").eq("id", q_id).execute()
            if not res.data:
                print(f"[Bulk Auto-Fix] Question ID '{q_id}' not found in staged_questions.")
                continue

            row = res.data[0]
            v_data = row.get("verification_data") or {}
            if v_data.get("needs_human_review") is True:
                print(f"[Bulk Auto-Fix] Skipping {q_id}: locked for human review.")
                continue

            q_data = row.get("question_data") or {}
            q_type = str(q_data.get("question_type") or "mcq").strip().lower()
            verifier_remarks = v_data.get("remarks") or "Fix LaTeX math formatting, scientific accuracy, and stem/data field isolation."

            # 2. Build targeted Meta AI prompt
            system_prompt = r"""You are an expert STEM Curriculum Editor and Senior Examination Architect for NEET / JEE competitive examinations.
Your task is to fix, refine, and correct a question JSON that failed QA verification based on the verifier's critique.

CRITICAL RULES & TWO-FIELD ARCHITECTURE:
1. Field Isolation (Zero Data Leakage):
   - "question_text": Contains ONLY the core stem or introductory directive. NEVER put options, answer keys, or column tables in "question_text".
   - "question_data": Houses all structural elements:
     * 'mcq': {"options": ["Option A", "Option B", "Option C", "Option D"], "correct_answer": "Option text"}
     * 'tof': {"correct_answer": "True"} or {"correct_answer": "False"}
     * 'mtf': {"left_column": [...], "right_column": [...], "correct_pairs": [...], "options": [...], "correct_answer": "1-A, 2-B, ..."}
     * 'theory': {"correct_answer": "Complete model answer stated in words -- concepts, definitions, and reasoning only, NEVER a calculation or numeric derivation"}
2. Strict LaTeX & Unicode Compliance Rules:
   - NEVER use raw unicode math symbols anywhere in "question_text", "question_data", or "explanation" fields. This includes: μ, √, °, Ω, σ, π, Δ, α, β, λ, ×, ÷, superscript/subscript unicode characters (², ³, ⁻¹, ₁, ₂), and arrow symbols.
   - ALWAYS use equivalent LaTeX commands: \mu, \theta, \Omega, \sigma, \pi, \Delta, \alpha, \beta, \lambda, ^\circ, \times, \div, \sqrt{x}, x^2, x^{-1}.
   - EVERY mathematical expression, equation, variable, or unit — including inside "options", "left_column", "right_column", and "correct_answer" — MUST be enclosed in valid LaTeX delimiters ($...$ for inline math or $$...$$ for display math, or \(...\) and \[...\]).
   - Before finalizing output, scan every string field for banned unicode characters and replace with valid delimited LaTeX.
3. Theory Question Constraint (Spoken-Answer Format):
   - Students answer 'theory' questions by speaking aloud into an audio-to-text interface, so a 'theory' question can never require numeric working, formula substitution, or a multi-step derivation.
   - If you are fixing a 'theory' question, ensure the fixed version stays purely conceptual (definitions, laws, reasoning) even if the critique or original draft included a calculation -- rewrite it into a conceptual form instead of preserving the numeric content.
4. Itemized Critique Resolution:
   - Carefully analyze every single point and critique category flagged in the QA Verifier Critique (e.g., [LATEX_ERROR], [SCIENTIFIC_FLAW], [POOR_DISTRACTOR], [AMBIGUOUS_STEM]).
   - Fix EVERY individual flagged issue in both stem and structural elements without missing any sub-points.
5. Output Format: Return ONLY the complete, corrected question JSON object. Do not include markdown code blocks, backticks, or commentary."""

            user_prompt = f"""Here is the question JSON that failed verification:
{json.dumps(q_data, indent=2)}

QA VERIFIER CRITIQUE / REASONS FOR REJECTION (treat each point as a separate issue to resolve):
{verifier_remarks}

Please fix the question to resolve EVERY point of the critique completely while preserving question_type '{q_type}', Two-Field Architecture, and strict LaTeX formatting. Before responding, confirm internally that your fix addresses every single point listed above — do not skip or partially address any point. Output ONLY the fixed JSON object."""

            messages = [
                {"role": "system", "content": system_prompt},
                {"role": "user", "content": user_prompt}
            ]

            response, used_model = _chat_with_fallback(meta_client, messages, model_name, "Bulk Auto-Fix", temperature=0.3, task="autofix")

            log_token_usage(
                action=f"Bulk Auto-Fix Question ({q_id})",
                model_name=used_model,
                items_count=1,
                response_obj=response
            )

            raw_text = response.choices[0].message.content or ""
            cleaned = clean_json_text(raw_text)

            parsed = None
            try:
                parsed = json.loads(cleaned)
            except Exception:
                try:
                    parsed = json_repair.repair_json(cleaned, return_objects=True)
                except Exception as e:
                    print(f"[Bulk Auto-Fix] JSON parse failed for {q_id}: {e}")
                    continue

            if isinstance(parsed, list) and parsed:
                fixed_item = parsed[0]
            elif isinstance(parsed, dict):
                if "questions" in parsed and isinstance(parsed["questions"], list) and parsed["questions"]:
                    fixed_item = parsed["questions"][0]
                else:
                    fixed_item = parsed
            else:
                continue

            # 3. Post-Process & Sanitize
            fixed_q_text = str(fixed_item.get("question_text") or q_data.get("question_text", "")).strip()
            fixed_type = str(fixed_item.get("question_type") or q_type).strip().lower()

            if fixed_type == "tof":
                fixed_q_text = re.sub(r"^(?:State\s+whether\s+)?(?:True\s+or\s+False|True/False|Is\s+it\s+true\s+that)\s*[:\-]?\s*", "", fixed_q_text, flags=re.IGNORECASE).strip()
                fixed_q_text = re.sub(r"\s*(?:\([Tt]rue\)|\([Ff]alse\)|\[[Tt]rue\]|\[[Ff]alse\]|[-–—:]\s*(?:True|False))\s*$", "", fixed_q_text, flags=re.IGNORECASE).strip()
            elif fixed_type == "mcq":
                mcq_lines = fixed_q_text.splitlines()
                clean_lines = []
                for m_l in mcq_lines:
                    if re.match(r"^\s*(?:\([A-Da-d1-4]\)|[A-Da-d1-4][\.\)]|\bOption\s+[A-Da-d1-4]\b)", m_l):
                        break
                    clean_lines.append(m_l)
                fixed_q_text = "\n".join(clean_lines).strip()
            elif fixed_type == "mtf":
                mtf_match = re.search(r"^(.*?)(?:\n+\s*(?:Column|List|Table)\s*[-–—:]?\s*[I1A-Da-d0-9])", fixed_q_text, flags=re.IGNORECASE | re.DOTALL)
                if mtf_match and mtf_match.group(1).strip():
                    fixed_q_text = mtf_match.group(1).strip()
                elif "\n" in fixed_q_text:
                    lines = [l.strip() for l in fixed_q_text.splitlines() if l.strip()]
                    if lines:
                        fixed_q_text = lines[0]
                if not fixed_q_text.endswith(":") and not fixed_q_text.endswith("."):
                    fixed_q_text += ":"
            elif fixed_type == "theory":
                theory_match = re.search(r"^(.*?)(?:\n\s*|\s+)(?:Solution\s*:|Answer\s*:|Derivation\s+Steps\s*:)", fixed_q_text, flags=re.IGNORECASE | re.DOTALL)
                if theory_match and theory_match.group(1).strip():
                    fixed_q_text = theory_match.group(1).strip()

            # Merge updated fields into q_data
            q_data["question_text"] = fixed_q_text
            q_data["question_type"] = fixed_type

            if "question_data" in fixed_item and isinstance(fixed_item["question_data"], dict):
                q_data["question_data"] = fixed_item["question_data"]
            if "options" in fixed_item:
                q_data["options"] = fixed_item["options"]
            if "correct_answer" in fixed_item:
                q_data["correct_answer"] = fixed_item["correct_answer"]
                q_data["answer_key"] = fixed_item["correct_answer"]
            if "explanation" in fixed_item:
                q_data["explanation"] = fixed_item["explanation"]
            if "required_keywords" in fixed_item:
                q_data["required_keywords"] = fixed_item["required_keywords"]

            # Update verification data state
            v_data["remarks"] = f"Auto-fixed by Meta AI based on verifier feedback: {verifier_remarks[:100]}"
            history = v_data.get("history") or []
            history.append({
                "attempt": len(history) + 1,
                "timestamp": datetime.utcnow().isoformat(),
                "verdict": "auto_fixed_by_meta_ai",
                "remarks": f"Resolved critique: {verifier_remarks}"
            })
            v_data["history"] = history

            # 4. Save to Supabase (reset verified and verification_batch_id)
            client_sb.table("staged_questions").update({
                "question_data": q_data,
                "verified": None,
                "verification_batch_id": None,
                "verification_data": v_data
            }).eq("id", q_id).execute()

            fixed_questions.append({
                "id": q_id,
                "staged_id": q_id,
                "question_data": q_data,
                "verified": None,
                "verification_data": v_data,
                "session_id": row.get("session_id")
            })
            print(f"[Bulk Auto-Fix] Successfully auto-fixed question '{q_id}'.")

        except Exception as e:
            print(f"[Bulk Auto-Fix] Failed to auto-fix question '{q_id}': {e}")

    print(f"[Bulk Auto-Fix] Completed. {len(fixed_questions)} of {len(question_ids)} questions auto-fixed.")
    return fixed_questions

