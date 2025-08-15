# FastAPI Agentic Spring Project Analyzer (Dual RAG)

A FastAPI service that:
1) Ingests a Spring project (upload `.zip` or provide path).  
2) For each `.java`, `.xml`, `.yml/.yaml`, `.properties`: calls LLM with **your exact per-file prompt** to produce detailed JSON (methods, if/else, calls, comments, Mermaid).  
3) Calls LLM again to produce a **project-wide overview** (end-to-end flows + diagrams).  
4) Builds **two FAISS indexes**:
   - `file_index`: one chunk per file summary
   - `overview_index`: one chunk with the merged overview
5) `/query` searches both indexes and asks the LLM to answer, citing file paths and methods.

## Run
```bash
python -m venv .venv
source .venv/bin/activate  # Windows: .venv\Scripts\activate
pip install -r requirements.txt

cp .env.sample .env  # add your OPENAI_API_KEY if using OpenAI

# Start API
uvicorn app.main:app --reload

# Analyze (upload a zip)
curl -F "project_zip=@/path/to/spring-project.zip" -F "project_name=MySpring" http://127.0.0.1:8000/analyze-project

# Or analyze by local path (server must have access)
curl -X POST http://127.0.0.1:8000/analyze-project -H "Content-Type: application/json"   -d '{"project_path": "/absolute/path/to/spring-project", "project_name": "MySpring"}'

# Ask a question
curl -X POST http://127.0.0.1:8000/query -H "Content-Type: application/json"   -d '{"question": "Explain the complete flow of SuspiciousLogin alert"}'
```

## Layout
```
app/
  main.py                # FastAPI routes
  config.py              # configuration & paths
  models.py              # Pydantic schemas
  utils.py               # IO/globs/zip helpers
  prompts.py             # per-file and overview prompts (your exact text)
  services/
    llm.py               # OpenAI-compatible client + embeddings
    summarize.py         # per-file LLM calls
    merge_overview.py    # LLM call for project overview
    index_store.py       # FAISS indexing (files + overview)
    rag_query.py         # dual-index retrieval + answer
  agents/
    file_analyzer.py     # Orchestrates step 1
    project_summarizer.py# Orchestrates step 2
    rag_agent.py         # Orchestrates step 3
artifacts/               # summaries, overview, indexes
```

## Notes
- Works with OpenAI **or** any OpenAI-compatible base URL. Configure in `.env`.
- For offline embeddings, set `USE_OPENAI_EMBEDDINGS=false` to use `sentence-transformers`.
