"""
FastAPI backend-only service:
 - POST /upload -> saves CSV and launches automation job
 - GET /jobs/{job_id} -> job status
 - WS /ws/{job_id} -> streams logs from the job in real time

No HTML served. This is clean decoupled backend for use with any frontend (React, Vue, etc.).

To integrate:
 - Build a frontend app that POSTs CSV to /upload, gets job_id back
 - Use WebSocket to /ws/{job_id} to stream logs
 - Poll /jobs/{job_id} for job status if needed
"""

import asyncio
import sys
from typing import Optional
from pathlib import Path
import uuid
from fastapi import FastAPI, Query, UploadFile, File, WebSocket, WebSocketDisconnect, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from fastapi.params import Form
from fastapi import FastAPI, UploadFile, Form
import shutil
import tempfile
import json
from repository.event_repository import EventRepository
from utils.config_manager import get_config
from utils.logger import Logger

config = get_config("resources/config.yaml")

logger = Logger.get_logger(__name__)
repo = EventRepository()
app = FastAPI()



# Allow CORS for all origins (adjust in production)
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# In-memory job registry (job_id -> dict)
jobs = {}


def _parse_form_list(raw: str) -> list[str]:
    """
    Accepts multiple formats for compatibility:
    - JSON array string: '["en-GB","en-IE"]'
    - JSON scalar string: '"en-GB"'
    - Comma-separated values: 'en-GB,en-IE'
    - Empty values
    """
    if raw is None:
        return []

    text = str(raw).strip()
    if not text:
        return []

    try:
        parsed = json.loads(text)
        if isinstance(parsed, list):
            return [str(v).strip() for v in parsed if str(v).strip()]
        if isinstance(parsed, str):
            text = parsed.strip()
            if not text:
                return []
            return [text]
        if parsed is None:
            return []
        return [str(parsed).strip()]
    except json.JSONDecodeError:
        parts = [p.strip().strip('"').strip("'") for p in text.split(",")]
        return [p for p in parts if p]


async def run_automation(job_id: str, cmd_override=None):

    """Run automation as subprocess, stream stdout lines into queue."""
    queue = jobs[job_id]['queue']
    cmd = cmd_override 
    logger.info(f"Running command: {' '.join(cmd)}")
    try:
        proc = await asyncio.create_subprocess_exec(*cmd, stdout=asyncio.subprocess.PIPE, stderr=asyncio.subprocess.STDOUT)
    except Exception as e:
        jobs[job_id]['status'] = 'failed_to_start'
        await queue.put(f"ERROR: failed to start process: {e}\n")
        await queue.put(None)
        return

    jobs[job_id]['pid'] = proc.pid
    jobs[job_id]['status'] = 'running'

    try:
        assert proc.stdout is not None
        while True:
            line = await proc.stdout.readline()
            if not line:
                break
            await queue.put(line.decode(errors='replace'))
    except Exception as e:
        await queue.put(f"ERROR reading process output: {e}\n")

    rc = await proc.wait()
    jobs[job_id]['status'] = 'finished'
    jobs[job_id]['returncode'] = rc
    await queue.put(f"\nPROCESS EXITED with code {rc}\n")
    await queue.put(None)


@app.post("/upload")
async def upload_csv(
    file: UploadFile = File(...),
    languages: str = Form("[]"),       # JSON array or CSV string
    ids: str = Form("[]")              # JSON array or CSV string
):
    # Save the uploaded file to a temp location
    with tempfile.NamedTemporaryFile(delete=False, suffix=".csv") as tmp:
        shutil.copyfileobj(file.file, tmp)
        tmp_path = tmp.name  # path to pass to automation

    # Parse the JSON arrays
    selected_languages = _parse_form_list(languages)
    selected_ids = _parse_form_list(ids)
    logger.info(f"Upload filters received - IDs: {selected_ids}, Languages: {selected_languages}")

    # Create job entry and queue
    job_id = str(uuid.uuid4())
    queue = asyncio.Queue()
    jobs[job_id] = {
        "queue": queue,
        "status": "queued",
        "pid": None,
        "returncode": None,
        "filename": tmp_path,
        "filters": {"ids": selected_ids, "languages": selected_languages},
    }

    cmd = [
        sys.executable,  # python executable
        "main.py",
        "--csv_file", tmp_path,
    ]

    for id_ in selected_languages:
        cmd.extend(["--languages", id_])

    for id_ in selected_ids:
        cmd.extend(["--ids", id_])

    # Run automation in background, streaming stdout to queue
    asyncio.create_task(run_automation(job_id, cmd_override=cmd))

    return {"status": "started", "job_id": job_id, "languages": selected_languages}




@app.websocket('/ws/{job_id}')
async def websocket_logs(websocket: WebSocket, job_id: str):
    await websocket.accept()
    if job_id not in jobs:
        await websocket.send_text('ERROR: unknown job id')
        await websocket.close()
        return

    queue = jobs[job_id]['queue']

    try:
        while True:
            line = await queue.get()
            if line is None:
                await websocket.send_text('[STREAM ENDED]')
                await websocket.close()
                break
            try:
                await websocket.send_text(line)
            except Exception:
                break
    except WebSocketDisconnect:
        return


@app.get('/jobs/{job_id}')
async def job_status(job_id: str):
    if job_id not in jobs:
        raise HTTPException(status_code=404, detail='job not found')
    j = jobs[job_id].copy()
    j.pop('queue', None)
    return j


@app.get("/events")
def fetch_all_events(limit: int = Query(100, description="Max number of events to return")):
    """
    Fetch all events, ordered by timestamp descending.
    Returns list of dicts for easier JSON consumption.
    """
    return repo.get_events(limit=limit)


@app.get("/events/{delivery_id}")
def fetch_all_events(delivery_id: str):
    """
    Fetch all events, ordered by timestamp descending.
    Returns list of dicts for easier JSON consumption.
    """
    return repo.get_events_by_delivery_id(delivery_id)
