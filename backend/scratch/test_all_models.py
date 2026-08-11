import os
from dotenv import load_dotenv
from google import genai

# Load .env from backend/.env
env_path = os.path.abspath(os.path.join(os.path.dirname(__file__), "..", "..", "..", "..", "..", "Downloads", "projectAntigravity", "app2", "question_extract", "backend", ".env"))
load_dotenv(env_path)

api_key = os.environ.get("GEMINI_API_KEY", "").strip("'\" ")
if not api_key:
    proj_env = os.path.abspath("backend/.env")
    load_dotenv(proj_env)
    api_key = os.environ.get("GEMINI_API_KEY", "").strip("'\" ")

client = genai.Client(api_key=api_key)

models_to_test = [
    "gemini-3.5-flash-lite",
    "gemini-3.5-flash",
    "gemini-3.6-flash",
    "gemini-3.1-flash-lite",
    "gemini-3.1-flash-lite-image",
    "gemini-2.0-flash-lite",
    "gemini-2.0-flash",
    "gemini-2.5-flash-lite",
    "gemini-2.5-flash"
]

print("Starting generation test for candidate models:")
for model in models_to_test:
    print(f"\nTesting: {model} ...", end=" ", flush=True)
    try:
        response = client.models.generate_content(
            model=model,
            contents="Say: 'Hello, this is {model}'"
        )
        print("SUCCESS!")
        print("Response:", response.text.strip())
    except Exception as e:
        print("FAILED:", str(e).replace("\n", " "))
