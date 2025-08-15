from pydantic import BaseModel, Field
from typing import Optional, List, Any, Dict

class AnalyzeByPath(BaseModel):
    project_path: str
    project_name: Optional[str] = "Spring Project"

class QueryRequest(BaseModel):
    question: str
    k: int = 6

class AnalyzeResponse(BaseModel):
    project_name: str
    files_processed: int
    summaries_dir: str
    overview_path: str
    index_dir: str

class QueryResponse(BaseModel):
    answer: Any
    files: List[Dict]
    overview: List[Dict]
