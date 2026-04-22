import os
import shutil
from pathlib import Path
from typing import Dict, Any, List
import zipfile

from services.pdf_service import extract_text_from_pdfs
from services.github_service import fetch_repos_structure
from services.ai_service import analyze_and_generate_code

async def update_log(db, task_id: str, step: str, msg: str):
    """Utility to continuously log the backend 'Thought Process'"""
    # Print to backend console as requested
    print(f"[{task_id}] {step}: {msg}")
    
    if db is not None:
        await db["tasks"].update_one(
            {"task_id": task_id},
            {"$push": {"logs": {"step": step, "msg": msg}}}
        )

async def update_status(db, task_id: str, status: str, zip_path: str = None):
    """Updates the overarching task status"""
    print(f"[{task_id}] Status -> {status}")
    if db is not None:
        update_data = {"status": status}
        if zip_path:
            update_data["result_zip_path"] = zip_path
        await db["tasks"].update_one(
            {"task_id": task_id},
            {"$set": update_data}
        )

async def process_generation_request(task_id: str, form_data: Dict[str, Any], pdf_paths: List[str], db: Any):
    try:
        await update_log(db, task_id, "Status", "Processing started.")
        await update_status(db, task_id, "processing")
        
        # 1. Parse PDFs for Literature Review
        await update_log(db, task_id, "Parsing PDFs", f"Extracting text from {len(pdf_paths)} papers.")
        pdf_text = extract_text_from_pdfs(pdf_paths)
        if pdf_text.strip():
            await update_log(db, task_id, "PDF Context", f"Successfully extracted ~{len(pdf_text)} characters from Literature Review.")
        
        # 2. Fetching GitHub Structue
        github_urls = form_data.get("github_urls", [])
        await update_log(db, task_id, "Fetching GitHub", f"Crawling code from {len(github_urls)} repositories.")
        github_context = await fetch_repos_structure(github_urls)
        
        # 3. AI Analysis & Generation (Gemini 2.0 Flash Lite)
        await update_log(db, task_id, "AI Analysis & Code Generation", "Merging contexts, resolving conflicts... This takes time.")
        
        project = analyze_and_generate_code(
            prompt=form_data.get("prompt", ""),
            tech_stack=form_data.get("tech_stack", ""),
            pdf_text=pdf_text,
            github_context=github_context,
            merge_config=form_data.get("merge_config", {})
        )
        
        # Log the internal AI resolution to backend console specifically (fulfills user request to see via backend)
        print(f"\n======== THOUGHT PROCESS FOR {task_id} ========\n")
        print(project.resolution_thoughts)
        print("\n=================================================\n")
        
        await update_log(db, task_id, "AI Resolution Thoughts", project.resolution_thoughts)
        
        # 4. Writing Output Files
        output_dir = Path(f"./output_{task_id}")
        output_dir.mkdir(parents=True, exist_ok=True)
        
        project_dir = output_dir / "generated_project"
        project_dir.mkdir(parents=True, exist_ok=True)
        
        for file in project.files:
            file_path = project_dir / file.filepath
            # Make sure parent directories exist
            file_path.parent.mkdir(parents=True, exist_ok=True)
            with open(file_path, "w", encoding="utf-8") as f:
                f.write(file.content)
                
        await update_log(db, task_id, "File Output", f"Successfully generated {len(project.files)} distinct source code files on disk.")
        
        # 5. Zip Results
        zip_path = str(output_dir / "project.zip")
        with zipfile.ZipFile(zip_path, "w", zipfile.ZIP_DEFLATED) as zipf:
            for root, dirs, files in os.walk(project_dir):
                for file in files:
                    file_path = os.path.join(root, file)
                    arcname = os.path.relpath(file_path, project_dir)
                    zipf.write(file_path, arcname)
                    
        await update_log(db, task_id, "Zipping", f"Project compressed successfully for download: {zip_path}.")
        await update_status(db, task_id, "completed", zip_path=zip_path)
        
        # Cleanup temporary PDFs
        try:
            temp_dir = Path(f"./temp_{task_id}")
            if temp_dir.exists():
                shutil.rmtree(temp_dir, ignore_errors=True)
        except Exception as e:
            print(f"Warning: Could not cleanup temp dir {temp_dir}: {e}")

    except Exception as e:
        await update_log(db, task_id, "Fatal Error", str(e))
        await update_status(db, task_id, "failed")
        print(f"Task {task_id} failed brutally: {e}")
