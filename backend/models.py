from pydantic import BaseModel, Field
from typing import List, Optional, Dict, Any
from datetime import datetime

class RepoMergeConfig(BaseModel):
    useAuthFrom: Optional[str] = None
    useDbSchemaFrom: Optional[str] = None
    addFeatureFromPrompt: bool = True

class GenerationRequestForm(BaseModel):
    prompt: str = Field(..., description="User prompt describing the project")
    github_urls: str = Field("", description="Comma separated GitHub URLs")
    tech_stack: str = Field(..., description="Target tech stack")
    merge_config: str = Field("{}", description="JSON string of RepoMergeConfig")

class GenerationTask(BaseModel):
    task_id: str
    status: str = "pending" # pending, processing, completed, failed
    logs: List[Dict[str, str]] = [] # e.g. [{"step": "Parsing PDFs", "msg": "..."}, ...]
    created_at: datetime = Field(default_factory=datetime.utcnow)
    result_zip_path: Optional[str] = None
