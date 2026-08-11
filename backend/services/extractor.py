import os
import json
import re
import sys
from typing import List, Dict, Any, Optional, Tuple
from PIL import Image

# Reconfigure stdout/stderr to UTF-8 to prevent 'charmap' encoding crashes on Windows console output
if hasattr(sys.stdout, 'reconfigure'):
    try:
        sys.stdout.reconfigure(encoding='utf-8')
    except Exception:
        pass
if hasattr(sys.stderr, 'reconfigure'):
    try:
        sys.stderr.reconfigure(encoding='utf-8')
    except Exception:
        pass

from backend.services.cropper import crop_figure_from_image
from backend.services.token_logger import log_token_usage

def get_llm_client(api_key: str, model_name: str = "gemini"):
    """
    Initializes and returns an LLM client based on model name.
    Returns (provider, client_type, client)
    """
    if model_name.startswith("deepseek"):
        from openai import OpenAI
        return ("deepseek", "openai", OpenAI(api_key=api_key, base_url="https://api.deepseek.com"))
    
    if model_name.startswith("muse"):
        from openai import OpenAI
        return ("meta", "openai", OpenAI(api_key=api_key, base_url="https://api.meta.ai/v1"))
    
    # Default: Gemini
    try:
        from google import genai
        return ("gemini", "new", genai.Client(api_key=api_key))
    except Exception:
        try:
            import google.generativeai as genai_legacy
            genai_legacy.configure(api_key=api_key)
            return ("gemini", "legacy", genai_legacy)
        except Exception as e:
            raise RuntimeError(f"Failed to load Google GenAI SDK: {e}")

def build_extraction_prompt(num_pages: int) -> str:
    """Dynamically build the extraction prompt with explicit page count."""
    page_list = ", ".join([f"PAGE {i+1}" for i in range(num_pages)])
    return f"""You are an expert educational AI specialized in extracting questions from exam paper images.

MANDATORY COVERAGE RULE (CRITICAL):
You have been given EXACTLY {num_pages} page image(s): {page_list}.
You MUST extract ALL questions from EVERY single page. Do NOT skip any page. 
If a page has questions, they must appear in your output.

TASK INSTRUCTIONS:
1. Examine ALL {num_pages} page image(s) very carefully from top to bottom.
2. Extract EVERY question that appears on any of the pages provided.
3. MULTI-PAGE & BROKEN QUESTION CONTINUITY:
   - Treat all pages as one sequential exam paper.
   - If a question starts on PAGE N and continues onto PAGE N+1, STITCH them into ONE complete question object.
   - Do NOT create duplicate entries for the same question number.
4. QUESTION TYPE CLASSIFICATION:
   For every question, identify and set `question_type` as one of:
   - "mcq": Multiple Choice Question with options (A, B, C, D)
   - "tof": True or False question
   - "mtf": Match the Following / Column matching
   - "subjective": Short answer, long answer, or general non-MCQ stem
5. FORMULAE & MATH FORMATTING:
   - Convert ALL math expressions, symbols, equations, chemical formulas, fractions, square roots into standard LaTeX.
   - Use `\\( ... \\)` for inline math (e.g. `\\( f(x) = x^2 + \\sqrt{{y}} \\)`).
   - Use `\\[ ... \\]` for block/display equations.
6. JSON FIELDS REQUIRED FOR EACH QUESTION:
   - `question_number`: Question number as stated on the page (e.g., "1", "Q2", "3(a)").
   - `question_type`: One of "mcq", "tof", "mtf", "subjective".
   - `question_text`: Complete question text stem with LaTeX formatting.
   - `options`: List `[{{"label": "A", "text": "..."}}, ...]`. Empty list for non-MCQ types.
   - `explanation`: Any solution hint/explanation on the page (or empty string).
   - `has_figure`: true if the question references a diagram, figure, circuit, graph, or image. Otherwise false.
   - `figure_box`: If `has_figure` true, provide normalized bounding box `[ymin, xmin, ymax, xmax]` with values 0–1000.
   - `page_index`: 0-indexed page number where the question (or figure) appears. Must be between 0 and {num_pages - 1}.

OUTPUT REQUIREMENTS:
Return ONLY a valid JSON array. No markdown code fences, no commentary, no extra text.

EXAMPLE OUTPUT:
[
  {{
    "question_number": "1",
    "question_type": "mcq",
    "question_text": "What is the derivative of \\( f(x) = 3x^2 + 5x \\)?",
    "options": [
      {{"label": "A", "text": "\\( 6x + 5 \\)"}},
      {{"label": "B", "text": "\\( 3x + 5 \\)"}},
      {{"label": "C", "text": "\\( 6x^2 \\)"}},
      {{"label": "D", "text": "\\( 5x + 3 \\)"}}
    ],
    "explanation": "Apply power rule: d/dx(3x^2) = 6x, d/dx(5x) = 5.",
    "has_figure": false,
    "figure_box": null,
    "page_index": 0
  }}
]
"""

ANSWER_KEY_PROMPT = """You are an expert AI parser for exam answer keys.
Examine the provided answer key image(s) or text carefully.

The answer key may be organized in SECTIONS (e.g., "Section A", "Section B", "Part I", "Part II").
Within each section, questions may be numbered from 1 again (relative numbering) or continue from the previous section (absolute numbering).

EXTRACT RULES:
1. Extract ALL answer key entries from every section visible.
2. For each section found, record the section name and the question range it covers (if stated).
3. For each question in each section, extract the question number and the correct answer option.
4. If there are NO sections (flat key), just extract all entries.

OUTPUT FORMAT — Return ONLY a valid JSON object with this exact structure:

{
  "sections": [
    {
      "section_name": "Section A",
      "question_range_start": 1,
      "question_range_end": 30,
      "answers": {
        "1": "A",
        "2": "C",
        "3": "B"
      }
    },
    {
      "section_name": "Section B",
      "question_range_start": 31,
      "question_range_end": 60,
      "answers": {
        "1": "D",
        "2": "A"
      }
    }
  ],
  "flat_answers": {
    "1": "A",
    "2": "C",
    "31": "D"
  }
}

NOTES:
- `question_range_start` / `question_range_end` should be the ABSOLUTE question numbers in the full paper (if stated).
  If not explicitly stated, use null.
- `answers` within a section uses the question number AS PRINTED in the key (may be relative like 1,2,3 or absolute).
- `flat_answers` should contain the ABSOLUTE question number mapping. If a section's key says "1": "A" but covers range 31-60, then flat_answers["31"] = "A".
  If you cannot determine absolute numbers, just use the printed numbers.
- Do NOT include any markdown formatting or extra commentary.
"""

def clean_json_response(text: str) -> str:
    """Removes markdown code blocks and trims whitespace."""
    text = text.strip()
    if text.startswith("```"):
        text = re.sub(r"^```(?:json)?\n?", "", text, flags=re.IGNORECASE)
        text = re.sub(r"\n?```$", "", text)
    return text.strip()

def format_contents_for_openai(contents: list, system_message: str = None) -> list:
    import base64
    from io import BytesIO
    messages = []

    if system_message:
        messages.append({"role": "system", "content": system_message})

    current_content = []
    
    for item in contents:
        if isinstance(item, str):
            current_content.append({"type": "text", "text": item})
        else:
            # Assume it's a PIL Image
            buffered = BytesIO()
            # Convert to RGB to avoid RGBA/JPEG conflicts
            if item.mode in ("RGBA", "P"):
                item = item.convert("RGB")
            item.save(buffered, format="JPEG")
            img_str = base64.b64encode(buffered.getvalue()).decode("utf-8")
            current_content.append({
                "type": "image_url",
                "image_url": {"url": f"data:image/jpeg;base64,{img_str}"}
            })
            
    if current_content:
        messages.append({"role": "user", "content": current_content})
    return messages

def call_llm_with_fallback(provider: str, client_type: str, client: Any, model_name: str, contents: list) -> Tuple[str, Any, str]:
    """
    Attempts to call the LLM. If Gemini, uses fallback logic. If DeepSeek, calls it directly.
    Returns tuple of (response_text, raw_response_object, used_model_name).
    """
    if provider == "deepseek":
        print(f"Calling DeepSeek API with model: '{model_name}'")
        messages = format_contents_for_openai(contents)
        response = client.chat.completions.create(
            model=model_name,
            messages=messages
        )
        return (response.choices[0].message.content or "", response, model_name)

    if provider == "meta":
        print(f"Calling Meta API with model: '{model_name}'")
        # Add a strong system message so the model always returns a JSON array
        system_msg = (
            "You are a precise JSON extraction assistant. "
            "You MUST always respond with a valid JSON ARRAY (starting with '[' and ending with ']') "
            "containing all extracted question objects. "
            "NEVER return a single object, NEVER return a dict keyed by question number. "
            "ALWAYS return a flat JSON array like: [{...}, {...}, {...}]."
        )
        messages = format_contents_for_openai(contents, system_message=system_msg)
        response = client.chat.completions.create(
            model=model_name,
            messages=messages
        )
        return (response.choices[0].message.content or "", response, model_name)

    # Gemini Fallback Logic
    candidates = [
        model_name,
        "gemini-2.5-flash",
        "gemini-2.0-flash-lite-preview-02-05",
        "gemini-1.5-flash"
    ]
    
    seen = set()
    ordered_candidates = []
    for c in candidates:
        if c and c not in seen:
            seen.add(c)
            ordered_candidates.append(c)

    last_error = None
    for candidate in ordered_candidates:
        try:
            print(f"Calling Gemini API with model: '{candidate}'")
            if client_type == "new":
                response = client.models.generate_content(
                    model=candidate,
                    contents=contents
                )
                return (response.text or "", response, candidate)
            else:
                model = client.GenerativeModel(candidate)
                response = model.generate_content(contents)
                return (response.text or "", response, candidate)
        except Exception as e:
            err_str = str(e)
            if "404" in err_str or "NOT_FOUND" in err_str or "no longer available" in err_str or "not found for API version" in err_str:
                print(f"Model '{candidate}' returned 404 / unavailable. Trying fallback...")
                last_error = e
                continue
            else:
                raise e
                
    if last_error:
        raise last_error
    raise RuntimeError("All Gemini model candidates failed.")

def parse_questions_from_response(response_text: str) -> list:
    """Safely parse JSON array of questions from response text, handling LaTeX escape issues."""
    import json_repair
    print(f"RAW LLM RESPONSE: {response_text[:1000]}") # Debug logging
    cleaned = clean_json_response(response_text)
    
    # Try normal parse first
    parsed = None
    try:
        parsed = json.loads(cleaned)
    except Exception:
        try:
            parsed = json_repair.repair_json(cleaned, return_objects=True)
            print(f"[JSON] Parsed successfully using json-repair.")
        except Exception as e:
            print(f"JSON Parsing Error (json-repair): {e}\nRaw (first 400 chars):\n{response_text[:400]}")

    # Process parsed object
    if parsed is not None:
        if isinstance(parsed, list):
            # Ensure every element is a dictionary
            return [q for q in parsed if isinstance(q, dict)]
        if isinstance(parsed, dict):
            # Check if it has a 'questions' key
            if "questions" in parsed and isinstance(parsed["questions"], list):
                return [q for q in parsed["questions"] if isinstance(q, dict)]
            # Check if it looks like a single question dictionary
            if "question_text" in parsed or "question_number" in parsed:
                return [parsed]
            # Check if it's a dict-of-questions keyed by question number
            # e.g. {"19": {"question_number": "19", ...}, "20": {...}}
            values = list(parsed.values())
            if values and all(isinstance(v, dict) and ("question_number" in v or "question_text" in v) for v in values):
                # Sort by question number key to preserve order
                try:
                    sorted_items = sorted(parsed.items(), key=lambda kv: int(re.sub(r"[^\d]", "", str(kv[0])) or "0"))
                except Exception:
                    sorted_items = list(parsed.items())
                return [v for _, v in sorted_items if isinstance(v, dict)]

    # Last resort: find the outermost JSON array
    try:
        match = re.search(r"\[.*\]", cleaned, re.DOTALL)
        if match:
            result = json_repair.repair_json(match.group(0), return_objects=True)
            if isinstance(result, list):
                return [q for q in result if isinstance(q, dict)]
    except Exception:
        pass

    return []


def validate_page_coverage(questions: list, num_pages: int) -> set:
    """Returns set of page indices that have NO questions extracted."""
    covered = set()
    for q in questions:
        covered.add(int(q.get("page_index", 0)))
    missing = set(range(num_pages)) - covered
    return missing

def process_single_page_retry(
    image_path: str,
    page_idx: int,
    api_key: str,
    model_name: str,
    provider: str,
    client_type: str,
    client
) -> list:
    """Retry extraction for a single missed page."""
    print(f"[Retry] Extracting missed page {page_idx}: {os.path.basename(image_path)}")
    img = Image.open(image_path)
    contents = [
        f"--- PAGE {page_idx + 1} IMAGE ({os.path.basename(image_path)}) ---",
        img,
        build_extraction_prompt(1)
    ]
    try:
        response_text, raw_response, used_model = call_llm_with_fallback(provider, client_type, client, model_name, contents)
        log_token_usage(f"Question Extraction Retry (Page {page_idx+1})", used_model, 1, raw_response)
        page_questions = parse_questions_from_response(response_text)
        # Fix page_index to the correct absolute page
        for q in page_questions:
            q["page_index"] = page_idx
        return page_questions
    except Exception as e:
        print(f"[Retry] Failed for page {page_idx}: {e}")
        return []

def process_question_pages(
    image_paths: List[str],
    api_key: str,
    model_name: str = "gemini-2.0-flash-lite",
    paper_title: str = "Exam Paper"
) -> List[Dict[str, Any]]:
    """
    Processes single or multiple question page images in one multimodal call.
    Validates page coverage and retries any pages with 0 extracted questions.
    """
    if not image_paths:
        return []

    provider, client_type, client = get_llm_client(api_key, model_name)
    num_pages = len(image_paths)
    
    # Build contents for multi-page call
    contents = []
    opened_images = []
    
    for idx, path in enumerate(image_paths):
        img = Image.open(path)
        opened_images.append(img)
        contents.append(f"\n--- PAGE {idx + 1} IMAGE ({os.path.basename(path)}) ---")
        contents.append(img)

    contents.append(build_extraction_prompt(num_pages))
    
    try:
        response_text, raw_response, used_model = call_llm_with_fallback(provider, client_type, client, model_name, contents)
        log_token_usage("Question Extraction (All Pages)", used_model, num_pages, raw_response)
    except Exception as e:
        print(f"Failed to call Gemini/LLM API for questions: {e}")
        raise e

    raw_questions = parse_questions_from_response(response_text)
    
    print(f"[Extraction] Got {len(raw_questions)} questions from {num_pages} pages using {used_model}")

    # Validate page coverage — retry missing pages
    if num_pages > 1:
        missing_pages = validate_page_coverage(raw_questions, num_pages)
        if missing_pages:
            print(f"[Coverage] Pages with no questions extracted: {[p+1 for p in sorted(missing_pages)]}. Retrying...")
            for page_idx in sorted(missing_pages):
                retry_qs = process_single_page_retry(
                    image_paths[page_idx], page_idx, api_key, model_name, provider, client_type, client
                )
                if retry_qs:
                    print(f"[Retry] Got {len(retry_qs)} questions from page {page_idx+1}")
                    raw_questions.extend(retry_qs)
                else:
                    print(f"[Retry] Still no questions from page {page_idx+1}")

    # Sort by page_index then question_number for clean ordering
    def sort_key(q):
        pg = int(q.get("page_index", 0))
        qnum = re.sub(r"[^\d]", "", str(q.get("question_number", "")))
        return (pg, int(qnum) if qnum else 9999)
    
    raw_questions.sort(key=sort_key)

    # Build final processed question list
    processed_questions = []

    for q in raw_questions:
        # Flatten if nested under 'question_data'
        if "question_data" in q and isinstance(q["question_data"], dict):
            q.update(q["question_data"])

        page_idx = int(q.get("page_index", 0))
        if page_idx < 0 or page_idx >= len(image_paths):
            page_idx = 0
            
        target_image_path = image_paths[page_idx]
        source_filename = os.path.basename(target_image_path)

        q_type = str(q.get("question_type", "mcq")).lower()
        if q_type not in ["mcq", "tof", "mtf", "subjective"]:
            q_type = "mcq"

        q_item = {
            "paper_title": paper_title,
            "question_number": str(q.get("question_number", "")),
            "question_type": q_type,
            "question_text": q.get("question_text", ""),
            "options": q.get("options", []),
            "explanation": q.get("explanation", ""),
            "answer_key": "",
            "subtopic_id": q.get("subtopic_id", ""),
            "source_page": source_filename,
            "has_figure": bool(q.get("has_figure", False)),
            "figure_url": None,
            "figure_box": q.get("figure_box")
        }

        # Crop figure if figure_box provided
        if q_item["has_figure"] and q_item["figure_box"]:
            try:
                cropped_url = crop_figure_from_image(target_image_path, q_item["figure_box"])
                if cropped_url:
                    q_item["figure_url"] = cropped_url
            except Exception as e:
                print(f"Warning: Failed to crop figure during extraction: {e}")

        processed_questions.append(q_item)

    return processed_questions

def process_question_page(image_path: str, api_key: str, model_name: str = "gemini-3.5-flash-lite", paper_title: str = "Exam Paper") -> List[Dict[str, Any]]:
    """Single page convenience wrapper."""
    return process_question_pages([image_path], api_key, model_name, paper_title)

def process_answer_key(key_image_path: Optional[str], key_text: Optional[str], api_key: str, model_name: str = "gemini-3.5-flash-lite") -> Dict[str, Any]:
    """Extract answer key from image and/or text. Returns the full structured key object."""
    if not key_image_path and not key_text:
        return {}

    provider, client_type, client = get_llm_client(api_key, model_name)
    contents = [ANSWER_KEY_PROMPT]

    if key_image_path and os.path.exists(key_image_path):
        contents.append(Image.open(key_image_path))
    
    if key_text:
        contents.append(f"\nRaw Key Text Provided:\n{key_text}")

    try:
        response_text, raw_response, used_model = call_llm_with_fallback(provider, client_type, client, model_name, contents)
    except Exception as e:
        print(f"Failed to extract answer key: {e}")
        return {}
    
    # Log token usage
    log_token_usage("Answer Key Extraction", used_model, 1, raw_response)

    cleaned = clean_json_response(response_text)
    
    try:
        import json_repair
        parsed = json_repair.repair_json(cleaned, return_objects=True)
        if isinstance(parsed, dict):
            return parsed
        # If model returned a flat dict like {"1": "A"}, wrap it
        return {"sections": [], "flat_answers": parsed}
    except Exception as e:
        print(f"Error parsing Answer Key JSON: {e}\nRaw:\n{response_text[:300]}")
        return {}

def _normalize_num(s: str) -> str:
    """Strip non-digit characters from a question number string."""
    return re.sub(r"[^\d]", "", str(s))

def merge_questions_and_keys(questions: List[Dict[str, Any]], key_data: Dict[str, Any]) -> List[Dict[str, Any]]:
    """
    Section-aware answer key matching.
    
    key_data can be:
    - New format: {"sections": [...], "flat_answers": {...}}
    - Legacy flat format: {"1": "A", "2": "C", ...}
    """
    if not key_data or not questions:
        return questions

    # Detect format
    if "flat_answers" in key_data or "sections" in key_data:
        flat_answers = key_data.get("flat_answers", {}) or {}
        sections = key_data.get("sections", []) or []
    else:
        # Legacy flat dict
        flat_answers = key_data
        sections = []

    # Build normalized flat lookup from flat_answers
    normalized_flat = {}
    for k, v in flat_answers.items():
        nk = _normalize_num(k)
        if nk:
            normalized_flat[nk] = str(v).strip().upper()

    # Build section-based lookup:
    # For each section, map relative question numbers to absolute numbers using range offsets
    section_lookups = []
    for sec in sections:
        sec_answers = sec.get("answers", {}) or {}
        range_start = sec.get("question_range_start")
        range_end = sec.get("question_range_end")
        section_name = sec.get("section_name", "")

        # Build: {absolute_q_num_str -> answer}
        sec_absolute = {}

        if range_start is not None:
            # Section has a stated absolute range — compute offset
            # If answers are relative (1, 2, 3...) offset = range_start - 1
            try:
                range_start_int = int(range_start)
                printed_nums = []
                for k in sec_answers:
                    n = _normalize_num(k)
                    if n:
                        printed_nums.append(int(n))
                
                if printed_nums:
                    min_printed = min(printed_nums)
                    # If min printed num is 1, assume relative numbering
                    if min_printed == 1:
                        offset = range_start_int - 1
                    else:
                        # Numbers are likely absolute already
                        offset = 0
                else:
                    offset = 0
                    
                for k, v in sec_answers.items():
                    nk = _normalize_num(k)
                    if nk:
                        abs_num = str(int(nk) + offset)
                        sec_absolute[abs_num] = str(v).strip().upper()
            except Exception as e:
                print(f"[Key Merge] Section offset calc error for '{section_name}': {e}")
                # Fallback: use as-is
                for k, v in sec_answers.items():
                    nk = _normalize_num(k)
                    if nk:
                        sec_absolute[nk] = str(v).strip().upper()
        else:
            # No range given — use printed numbers directly
            for k, v in sec_answers.items():
                nk = _normalize_num(k)
                if nk:
                    sec_absolute[nk] = str(v).strip().upper()

        section_lookups.append({
            "section_name": section_name,
            "range_start": range_start,
            "range_end": range_end,
            "answers": sec_absolute
        })

    # Now match each question
    for q in questions:
        q_num = str(q.get("question_number", ""))
        clean_q_num = _normalize_num(q_num)
        
        matched_answer = None

        # 1. Try direct match in flat_answers (exact string key)
        if q_num in flat_answers:
            matched_answer = str(flat_answers[q_num]).strip().upper()
        # 2. Try normalized flat lookup
        elif clean_q_num and clean_q_num in normalized_flat:
            matched_answer = normalized_flat[clean_q_num]
        else:
            # 3. Try section-by-section lookup
            for sec in section_lookups:
                if clean_q_num and clean_q_num in sec["answers"]:
                    matched_answer = sec["answers"][clean_q_num]
                    print(f"[Key Merge] Q{q_num} matched in section '{sec['section_name']}' → {matched_answer}")
                    break
                
                # 4. Range-based positional fallback: if q_num is within section's absolute range
                if sec["range_start"] and sec["range_end"] and clean_q_num:
                    try:
                        abs_q = int(clean_q_num)
                        rs = int(sec["range_start"])
                        re_val = int(sec["range_end"])
                        if rs <= abs_q <= re_val:
                            # Try relative key inside this section
                            relative_key = str(abs_q - rs + 1)
                            if relative_key in sec["answers"]:
                                matched_answer = sec["answers"][relative_key]
                                print(f"[Key Merge] Q{q_num} range-matched in '{sec['section_name']}' (relative {relative_key}) → {matched_answer}")
                                break
                    except Exception:
                        pass

        if matched_answer:
            q["answer_key"] = matched_answer

    return questions


# ====================================================
# HITL WIZARD — New focused extraction functions
# ====================================================

def build_single_page_prompt(section_config: List[Dict], page_number: int, taxonomy: List[Dict] = None) -> str:
    """Builds a focused extraction prompt for a single page."""
    sections_text = ""
    if section_config:
        for sec in section_config:
            sections_text += f"  - {sec.get('name', 'Section')}: {sec.get('question_count', '?')} questions\n"
    else:
        sections_text = "  - (No sections defined, extract all questions found)\n"

    taxonomy_context = ""
    if taxonomy:
        taxonomy_context = "SUBTOPIC CLASSIFICATION:\nYou must assign the most appropriate `subtopic_id` from the following list to each question:\n"
        for topic in taxonomy:
            taxonomy_context += f"- Topic ID: {topic.get('id')} ({topic.get('name')})\n"
            subtopics = topic.get("subtopics", [])
            if not subtopics:
                taxonomy_context += "    (No subtopics available, leave subtopic_id empty)\n"
            for sub in subtopics:
                taxonomy_context += f"    * Subtopic ID: {sub.get('id')} ({sub.get('name')})\n"
        taxonomy_context += "\nMatch the question content to the most relevant Subtopic ID.\n"

    return f"""You are an expert educational AI. You are processing PAGE {page_number} of an exam paper.

EXAM STRUCTURE (for your reference):
{sections_text}

{taxonomy_context}
TASK: Extract EVERY SINGLE question that is visible on THIS PAGE.
- Do NOT stop after extracting a certain number of questions. Even if the 'EXAM STRUCTURE' reference above lists section question counts, you MUST extract ALL questions that are visually present on the page image (typically 5 to 10 questions).
- Do NOT skip any questions on this page.
- Do NOT invent or include questions from other pages.
- QUESTION TYPE: classify each as "mcq", "tof", "mtf", or "subjective".
- MATH: use LaTeX \\( ... \\) for inline and \\[ ... \\] for block math.
- FIGURES: if a question has a diagram/graph/figure, set has_figure=true and provide figure_box=[ymin,xmin,ymax,xmax] in 0-1000 normalized coordinates.
- SUBTOPIC: include `subtopic_id` using the exact ID from the list provided above based on content. Use an empty string if no relevant subtopic exists.

OUTPUT: Return ONLY a valid JSON array. No markdown, no commentary.

FIELDS PER QUESTION:
- question_number (string, as printed)
- question_type ("mcq"/"tof"/"mtf"/"subjective")
- question_text (full stem with LaTeX)
- options (list of {{"label":"A","text":"..."}}, empty [] if not MCQ)
- explanation (string, empty if none)
- has_figure (boolean)
- figure_box ([ymin,xmin,ymax,xmax] or null)
- page_index (always 0 for single-page call)
- subtopic_id (string, exact ID from list)

EXAMPLE:
[
  {{
    "question_number": "5",
    "question_type": "mcq",
    "question_text": "What is \\( 2+2 \\)?",
    "options": [{{"label":"A","text":"3"}},{{"label":"B","text":"4"}},{{"label":"C","text":"5"}},{{"label":"D","text":"6"}}],
    "explanation": "",
    "has_figure": false,
    "figure_box": null,
    "page_index": 0,
    "subtopic_id": "subtopic-uuid-here"
  }}
]
"""

def extract_key_only(
    key_image_paths: List[str],
    key_text: Optional[str],
    section_config: List[Dict],
    api_key: str,
    model_name: str = "gemini-3.5-flash-lite"
) -> Dict[str, Any]:
    """
    HITL Step 3: Extract answer key from one or more key images and/or text.
    Returns flat key map + full structured key data.
    """
    if not key_image_paths and not key_text:
        return {"key_map": {}, "sections": [], "flat_answers": {}, "total_extracted": 0}

    # Build section context for the prompt
    sections_text = ""
    total_expected = 0
    if section_config:
        for sec in section_config:
            cnt = sec.get("question_count", 0)
            total_expected += int(cnt or 0)
            sections_text += f"  - {sec.get('name', 'Section')}: {cnt} questions\n"

    enhanced_key_prompt = ANSWER_KEY_PROMPT + f"""

ADDITIONAL CONTEXT — EXAM SECTIONS:
The exam has the following sections:
{sections_text if sections_text else "  (No sections defined)"}
Total expected questions: {total_expected}

Use this section information to correctly map answer key entries to absolute question numbers.
"""

    contents = [enhanced_key_prompt]
    for path in key_image_paths:
        if path and os.path.exists(path):
            contents.append(Image.open(path))

    if key_text:
        contents.append(f"\nRaw Key Text:\n{key_text}")

    provider, client_type, client = get_llm_client(api_key, model_name)
    response_text, raw_response, used_model = call_llm_with_fallback(provider, client_type, client, model_name, contents)
    log_token_usage("HITL Key Extraction", used_model, len(key_image_paths), raw_response)

    cleaned = clean_json_response(response_text)

    parsed = {}
    try:
        import json_repair
        parsed = json_repair.repair_json(cleaned, return_objects=True)
        if not isinstance(parsed, dict):
            parsed = {"flat_answers": parsed}
    except Exception as e:
        print(f"Key parse error: {e}\nRaw:\n{response_text[:300]}")
        parsed = {}

    flat_answers = parsed.get("flat_answers", {}) or {}
    # If nothing in flat_answers, try treating the whole object as flat
    if not flat_answers and not parsed.get("sections"):
        flat_answers = {k: v for k, v in parsed.items() if k not in ("sections", "flat_answers")}

    # Build clean normalized key_map
    key_map = {}
    for k, v in flat_answers.items():
        nk = re.sub(r"[^\d]", "", str(k))
        if nk:
            key_map[nk] = str(v).strip().upper()

    return {
        "key_map": key_map,
        "sections": parsed.get("sections", []),
        "flat_answers": flat_answers,
        "total_extracted": len(key_map),
        "total_expected": total_expected,
        "model_used": used_model
    }


def extract_single_page(
    image_path: str,
    page_number: int,
    section_config: List[Dict],
    key_map: Dict[str, str],
    api_key: str,
    model_name: str = "gemini-3.5-flash-lite",
    crop_model_name: str = "gemini-3.5-flash-lite",
    paper_title: str = "Exam Paper",
    taxonomy: List[Dict] = None
) -> Dict[str, Any]:
    """
    HITL Step 4: Extract questions from a single page image.
    Matches questions to the confirmed key_map.
    Returns structured question list for this page.
    """
    provider, client_type, client = get_llm_client(api_key, model_name)

    img = Image.open(image_path)
    prompt = build_single_page_prompt(section_config, page_number, taxonomy)
    contents = [f"--- PAGE {page_number} ---", img, prompt]

    response_text, raw_response, used_model = call_llm_with_fallback(provider, client_type, client, model_name, contents)
    log_token_usage(f"HITL Page {page_number} Extraction", used_model, 1, raw_response)

    raw_questions = parse_questions_from_response(response_text)
    print(f"[HITL Page {page_number}] Extracted {len(raw_questions)} questions using {used_model}")

    # --- Automated Bounding Box Extraction for Figures ---
    figure_questions = [q for q in raw_questions if q.get("has_figure")]
    if figure_questions:
        try:
            print(f"[HITL Page {page_number}] Automated cropping enabled for {len(figure_questions)} figures using {crop_model_name}.")
            
            # Resolve appropriate API key for the cropping model
            crop_api_key = api_key
            if crop_model_name.startswith("gemini") or not (crop_model_name.startswith("deepseek") or crop_model_name.startswith("muse")):
                if api_key.startswith("sk-") or api_key.startswith("LLM_") or "meta" in model_name or "deepseek" in model_name:
                    crop_api_key = os.getenv("GEMINI_API_KEY") or api_key
            elif crop_model_name.startswith("deepseek"):
                crop_api_key = os.getenv("DEEPSEEK_API_KEY") or api_key
            elif crop_model_name.startswith("muse"):
                crop_api_key = os.getenv("META_API_KEY") or api_key

            crop_provider, crop_client_type, crop_client = get_llm_client(crop_api_key, crop_model_name)
            
            q_numbers = [str(q.get("question_number", "unknown")) for q in figure_questions]
            q_nums_str = ", ".join(q_numbers)
            
            crop_prompt = f"""You are an expert bounding box extractor.
Look at the provided exam page image. Find the figures/diagrams associated with the following question numbers: {q_nums_str}.
Return ONLY a valid JSON object mapping each question number to its normalized bounding box [ymin, xmin, ymax, xmax] (values 0-1000).
Example:
{{
  "{q_numbers[0] if q_numbers else '1'}": [100, 200, 300, 400]
}}
"""
            crop_contents = [crop_prompt, img]
            crop_resp, raw_crop, crop_used_model = call_llm_with_fallback(crop_provider, crop_client_type, crop_client, crop_model_name, crop_contents)
            log_token_usage(f"HITL Page {page_number} Cropping", crop_used_model, 1, raw_crop)
            
            import json_repair
            crop_boxes = json_repair.repair_json(clean_json_response(crop_resp), return_objects=True)
            if isinstance(crop_boxes, dict):
                for q in raw_questions:
                    if q.get("has_figure"):
                        q_num = str(q.get("question_number", "unknown"))
                        if q_num in crop_boxes and isinstance(crop_boxes[q_num], list) and len(crop_boxes[q_num]) == 4:
                            q["figure_box"] = crop_boxes[q_num]
                            print(f"[HITL Page {page_number}] Found valid crop box for Q{q_num}: {crop_boxes[q_num]}")
        except Exception as e:
            print(f"[HITL Page {page_number}] Figure automated cropping failed: {e}")
    # -----------------------------------------------------

    source_filename = os.path.basename(image_path)
    processed = []

    for q in raw_questions:
        q_type = str(q.get("question_type", "mcq")).lower()
        if q_type not in ["mcq", "tof", "mtf", "subjective"]:
            q_type = "mcq"

        # Match answer key
        q_num_raw = str(q.get("question_number", ""))
        q_num_clean = re.sub(r"[^\d]", "", q_num_raw)
        answer_key = key_map.get(q_num_clean, "") or key_map.get(q_num_raw, "")

        q_item = {
            "paper_title": paper_title,
            "question_number": q_num_raw,
            "question_type": q_type,
            "question_text": q.get("question_text", ""),
            "options": q.get("options", []),
            "explanation": q.get("explanation", ""),
            "answer_key": "",  # Skipped matching during extraction phase; handled in final review
            "subtopic_id": q.get("subtopic_id", ""),
            "source_page": source_filename,
            "has_figure": bool(q.get("has_figure", False)),
            "figure_url": None,
            "figure_box": q.get("figure_box")
        }

        # Crop figure if box provided
        if q_item["has_figure"] and q_item["figure_box"]:
            try:
                cropped_url = crop_figure_from_image(image_path, q_item["figure_box"])
                if cropped_url:
                    q_item["figure_url"] = cropped_url
            except Exception as e:
                print(f"Warning: Failed to crop figure during extraction: {e}")

        processed.append(q_item)

    return {
        "questions": processed,
        "page_number": page_number,
        "total_questions": len(processed),
        "model_used": used_model,
        "raw_response": response_text
    }

def fix_latex_format(question_text: str, options: List[Dict], api_key: str, model_name: str) -> Dict[str, Any]:
    """Uses LLM to fix LaTeX formatting of question text and options."""
    provider, client_type, client = get_llm_client(api_key, model_name)
    
    prompt = f"""You are a LaTeX formatting expert. Fix the mathematical formatting in the following question text and its options.
Convert inline math to \\( ... \\) and block math to \\[ ... \\]. Do NOT alter the meaning of the text.
Only fix the formatting.
If the text is fine, just return it exactly as is.

Return ONLY a valid JSON object matching this structure:
{{
  "question_text": "Fixed text",
  "options": [
    {{"label": "A", "text": "Fixed option text"}}
  ]
}}

Input Question Text:
{question_text}

Input Options:
{json.dumps(options)}
"""
    contents = [prompt]
    try:
        response_text, raw_response, used_model = call_llm_with_fallback(provider, client_type, client, model_name, contents)
        cleaned = clean_json_response(response_text)
        
        import json_repair
        parsed = json_repair.repair_json(cleaned, return_objects=True)
        return {
            "question_text": parsed.get("question_text", question_text),
            "options": parsed.get("options", options),
            "model_used": used_model
        }
    except Exception as e:
        print(f"LaTeX fix parse error: {e}")
        return {"question_text": question_text, "options": options, "model_used": model_name}
