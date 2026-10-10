"""Isolated owner preview. Avoids the extractor app's startup sync and write jobs.

python -m uvicorn backend.practice_preview:app --host 127.0.0.1 --port 8014
"""
from pathlib import Path
from fastapi import FastAPI
from fastapi.staticfiles import StaticFiles
from backend.routers.interactive_practice import router

app = FastAPI(title='Interactive question owner preview')
app.state.practice_preview = True
app.include_router(router)
app.mount('/', StaticFiles(directory=Path(__file__).resolve().parents[1] / 'frontend', html=True), name='preview')
