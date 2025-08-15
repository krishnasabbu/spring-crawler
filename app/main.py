from fastapi import FastAPI, UploadFile, File, Form, BackgroundTasks
from fastapi import HTTPException
from fastapi.middleware.cors import CORSMiddleware
from typing import Optional
import os, shutil, uuid, json

from .config import ARTIFACTS_DIR, UPLOADS_DIR, SUMMARIES_DIR, MERGED_DIR, INDEX_DIR
from .models import AnalyzeByPath, AnalyzeResponse, QueryRequest, QueryResponse
from .utils import ensure_dirs, extract_zip_to_dir
from .agents import file_analyzer, project_summarizer, rag as rag_agent
from .services.rag_query import answer as rag_answer

app = FastAPI(title="FastAPI Agentic Spring Analyzer", version="1.0.0")

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

ensure_dirs(ARTIFACTS_DIR, UPLOADS_DIR, SUMMARIES_DIR, MERGED_DIR, INDEX_DIR)


@app.get("/health")
def health():
    return {"ok": True}


@app.post("/analyze-project", response_model=AnalyzeResponse)
async def analyze_project(
        background_tasks: BackgroundTasks,
        project_zip: Optional[UploadFile] = File(default=None),
        project_name: Optional[str] = Form(default="Spring Project"),
        body: Optional[AnalyzeByPath] = None,
):
    # Determine project root
    if project_zip is None and body is None:
        raise HTTPException(status_code=400, detail="Provide either project_zip or JSON with project_path")

    if project_zip is not None:
        # Save upload and extract
        up_id = str(uuid.uuid4())
        zip_path = os.path.join(UPLOADS_DIR, f"{up_id}.zip")
        with open(zip_path, "wb") as out:
            shutil.copyfileobj(project_zip.file, out)
        project_root = extract_zip_to_dir(zip_path, os.path.join(UPLOADS_DIR, up_id))
    else:
        project_root = body.project_path
        project_name = body.project_name or project_name
        if not os.path.isdir(project_root):
            raise HTTPException(status_code=400, detail="project_path does not exist on server")

    # 1) File analyzer
    files_processed = await file_analyzer.run(project_root)

    # 2) Project overview
    overview_path = await project_summarizer.run(project_name, SUMMARIES_DIR)

    # 3) Dual indices
    idx_dir = rag_agent.build_indices(SUMMARIES_DIR, overview_path)

    return AnalyzeResponse(
        project_name=project_name,
        files_processed=files_processed,
        summaries_dir=SUMMARIES_DIR,
        overview_path=overview_path,
        index_dir=idx_dir,
    )


@app.post("/query", response_model=QueryResponse)
def query(req: QueryRequest):
    if not (os.path.exists(os.path.join(INDEX_DIR, "files.faiss")) and os.path.exists(
            os.path.join(INDEX_DIR, "overview.faiss"))):
        raise HTTPException(status_code=400, detail="Indexes not built. Run /analyze-project first.")
    res = rag_answer(INDEX_DIR, req.question, k=req.k)
    return QueryResponse(answer=res["answer"], files=res["files"], overview=res["overview"])
