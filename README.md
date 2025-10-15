# Flask Hello World Service

Minimal Flask app with basic tests.

## Requirements
- Python 3.10+

## Setup
```
python -m venv .venv
# PowerShell: .venv\Scripts\Activate.ps1
# Git Bash: source .venv/bin/activate 2>/dev/null || source .venv/Scripts/activate
pip install -r requirements.txt
```

## Run
```
python wsgi.py
# Visit http://localhost:5000/
```

## Test
```
 python -m pytest
```

## Endpoints
- `/` → {"message": "Hello, World!"}
- `/health` → {"status": "ok"}

## Notes and tradeoffs
- Vector store state: This prototype keeps vectors, IDs, and the ANN index state in-process (and reserves a temp file). It is not multi-tenant or multi-user safe; concurrent loads overwrite prior state. For production you would persist data, shard by tenant, and isolate indexes per dataset.
- Annoy choice: I chose Annoy for simplicity and fast read performance with file-backed indexes. Tradeoffs include slower/expensive updates (best for mostly-static data), larger memory usage with many trees, and approximate recall (you tune `n_trees` and `search_k` to balance speed vs. accuracy). 
Works fine for given dimensions.
If you need dynamic updates or very large-scale/high recall, consider FAISS (IVF/HNSW/PQ) or HNSW-based libraries.
- I Used cursor to aid in the implementation and discovery of the solution. I did make sure to understand how annoy works internally as best i could. This is part of how i approach my work.