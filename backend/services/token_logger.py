import os
import csv
from datetime import datetime
from typing import Any, Optional
from backend.database import log_token_usage_to_db

CSV_LOG_PATH = os.getenv("CSV_LOG_PATH", os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "token_usage_log.csv"))

def init_token_log_csv():
    """Ensures token_usage_log.csv exists with correct header."""
    if not os.path.exists(CSV_LOG_PATH):
        with open(CSV_LOG_PATH, "w", newline="", encoding="utf-8") as f:
            writer = csv.writer(f)
            writer.writerow([
                "Timestamp",
                "Action",
                "Model_Name",
                "Items_Count",
                "Prompt_Tokens",
                "Output_Tokens",
                "Total_Tokens",
                "Cached_Tokens",
                "Cache_Write_Tokens"
            ])

def log_token_usage(action: str, model_name: str, items_count: int, response_obj: Any):
    """
    Extracts usage from Gemini/OpenAI response object and logs to CSV and DB.
    Also captures cached_tokens/cache_write_tokens (OpenAI-style prompt_tokens_details)
    when the provider reports them, so real prompt-caching behavior on production batches
    is observable, not just inferred.
    """
    init_token_log_csv()

    prompt_tokens = 0
    output_tokens = 0
    total_tokens = 0
    cached_tokens = 0
    cache_write_tokens = None

    try:
        # Check for usage_metadata in Google GenAI SDK response object
        usage = getattr(response_obj, "usage_metadata", None)
        if usage:
            prompt_tokens = getattr(usage, "prompt_token_count", 0) or 0
            output_tokens = getattr(usage, "candidates_token_count", 0) or 0
            total_tokens = getattr(usage, "total_token_count", 0) or (prompt_tokens + output_tokens)
        else:
            # Check for standard OpenAI usage attribute (used by DeepSeek and Meta APIs)
            usage = getattr(response_obj, "usage", None)
            if usage:
                prompt_tokens = getattr(usage, "prompt_tokens", 0) or 0
                output_tokens = getattr(usage, "completion_tokens", 0) or 0
                total_tokens = getattr(usage, "total_tokens", 0) or (prompt_tokens + output_tokens)

                prompt_details = getattr(usage, "prompt_tokens_details", None)
                if prompt_details:
                    cached_tokens = getattr(prompt_details, "cached_tokens", 0) or 0
                    cache_write_tokens = getattr(prompt_details, "cache_write_tokens", None)
    except Exception as e:
        print(f"Warning: Could not parse usage_metadata or usage from response: {e}")

    timestamp_str = datetime.now().strftime("%Y-%m-%d %H:%M:%S")

    # 1. Log to CSV (for backward compatibility)
    try:
        with open(CSV_LOG_PATH, "a", newline="", encoding="utf-8") as f:
            writer = csv.writer(f)
            writer.writerow([
                timestamp_str,
                action,
                model_name,
                items_count,
                prompt_tokens,
                output_tokens,
                total_tokens,
                cached_tokens,
                cache_write_tokens if cache_write_tokens is not None else ""
            ])
    except Exception as e:
        print(f"Failed to write to token log CSV: {e}")

    # 2. Log to SQLite Database
    try:
        log_token_usage_to_db(
            timestamp=timestamp_str,
            action=action,
            model_name=model_name,
            items_count=items_count,
            prompt_tokens=prompt_tokens,
            output_tokens=output_tokens,
            total_tokens=total_tokens,
            cached_tokens=cached_tokens,
            cache_write_tokens=cache_write_tokens
        )
        cache_note = f" | Cached: {cached_tokens}/{prompt_tokens}" if prompt_tokens else ""
        print(f"[Token Logged DB/CSV] {action} | Model: {model_name} | Total Tokens: {total_tokens}{cache_note}")
    except Exception as e:
        print(f"Failed to log token usage to SQLite: {e}")

def get_token_log_csv_path() -> str:
    init_token_log_csv()
    return CSV_LOG_PATH
