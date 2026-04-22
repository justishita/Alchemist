import os
import uvicorn
from fastapi import FastAPI, BackgroundTasks, UploadFile, File, Form, Depends
from fastapi.middleware.cors import CORSMiddleware
import json
import uuid
from typing import List, Optional

from core.config import settings
from models import GenerationRequestForm, RepoMergeConfig, GenerationTask

from services.generator_service import process_generation_request
from motor.motor_asyncio import AsyncIOMotorClient

app = FastAPI(title="AI SDE API")

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# MonogoDB Setup (can run locally without auth)
db_client = None

@app.on_event("startup")
async def startup_db_client():
    global db_client
    try:
        db_client = AsyncIOMotorClient(settings.MONGO_URI, serverSelectionTimeoutMS=5000)
        await db_client.admin.command('ping')
        print(f"Connected to MongoDB at {settings.MONGO_URI}")
        app.mongodb = db_client[settings.MONGO_DB_NAME]
    except Exception as e:
        print(f"Failed to connect to MongoDB: {e}")
        # Setting to None means we fallback to memory-only or skip DB, but user accepted MongoDB
        app.mongodb = None

@app.on_event("shutdown")
async def shutdown_db_client():
    if db_client:
        db_client.close()

@app.post("/api/generate")
async def generate_project(
    background_tasks: BackgroundTasks,
    prompt: str = Form(...),
    tech_stack: str = Form(...),
    github_urls: str = Form(""),
    merge_config: str = Form("{}"),
    pdfs: List[UploadFile] = File(default=[])
):
    task_id = str(uuid.uuid4())
    
    # Store initial task in DB
    task_doc = {
        "task_id": task_id,
        "status": "pending",
        "logs": [{"step": "Init", "msg": "Request received, adding to queue."}],
        "result_zip_path": None
    }
    if app.mongodb is not None:
        await app.mongodb["tasks"].insert_one(task_doc)

    # Save uploaded PDFs to a temp dir for processing
    import shutil
    from pathlib import Path
    temp_dir = Path(f"./temp_{task_id}")
    temp_dir.mkdir(parents=True, exist_ok=True)
    
    saved_pdf_paths = []
    for pdf in pdfs:
        if pdf.filename:
            file_path = temp_dir / pdf.filename
            with file_path.open("wb") as buffer:
                shutil.copyfileobj(pdf.file, buffer)
            saved_pdf_paths.append(str(file_path))

    # Parse JSON
    try:
        merge_config_dict = json.loads(merge_config)
    except Exception:
        merge_config_dict = {}

    form_data = {
        "prompt": prompt,
        "tech_stack": tech_stack,
        "github_urls": [url.strip() for url in github_urls.split(",") if url.strip()],
        "merge_config": merge_config_dict,
    }

    # Start generation in background
    background_tasks.add_task(
        process_generation_request, 
        task_id=task_id, 
        form_data=form_data, 
        pdf_paths=saved_pdf_paths,
        db=app.mongodb
    )

    return {"task_id": task_id, "message": "Generation started in the background."}

@app.get("/api/status/{task_id}")
async def get_status(task_id: str):
    if app.mongodb is not None:
        task = await app.mongodb["tasks"].find_one({"task_id": task_id}, {"_id": 0})
        if task:
            return task
    return {"status": "not_found", "message": "Task not found or MongoDB not connected."}

@app.get("/api/download/{task_id}")
async def download_zip(task_id: str):
    from fastapi.responses import FileResponse
    if app.mongodb is not None:
        task = await app.mongodb["tasks"].find_one({"task_id": task_id}, {"_id": 0})
        if task and task.get("result_zip_path"):
            path = task["result_zip_path"]
            if os.path.exists(path):
                return FileResponse(path, filename=os.path.basename(path), media_type="application/zip")
    
    # Fallback to check file system
    fallback_path = f"./output_{task_id}/project.zip"
    if os.path.exists(fallback_path):
        return FileResponse(fallback_path, filename=f"project.zip", media_type="application/zip")
        
    return {"error": "Zip file not found or not ready yet."}

if __name__ == "__main__":
    uvicorn.run("main:app", host="0.0.0.0", port=8000, reload=True)
