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

## How to use the API
1) Start the service
```
python wsgi.py
# Service listens on http://localhost:5000
```

2) Generate a random vector space (server-side)
```
curl -X POST http://localhost:5000/vectors/generate \
  -H "Content-Type: application/json" \
  -d '{"num_vectors": 10000, "dim": 512, "seed": 42}'

# Response
{ "status": "ok", "shape": [10000, 512] }
```

Alternatively, load vectors (and optional IDs) from .npy files:
```
curl -X POST http://localhost:5000/vectors/load \
  -H "Content-Type: application/json" \
  -d '{"vectors_path": "C:/path/to/vectors.npy", "ids_path": "C:/path/to/ids.npy"}'

{ "status": "ok", "shape": [N, D] }
```

3) Perform a search (nearest neighbors for a query vector)
```
curl -X POST http://localhost:5000/search \
  -H "Content-Type: application/json" \
  -d '{"query": [1.0, 0.0, 0.0, ...], "k": 5}'

# Response
{ "ids": ["123", "87", "..."], "distances": [0.02, 0.05, "..."] }
```

Notes:
- The service stores state in-process; a new `load`/`generate` replaces the previous dataset.
- Similarity is cosine under the hood; distances are reported as `1 - cosine` (smaller is closer) and returned sorted ascending.

## Notes and tradeoffs
- Vector store state: This prototype keeps vectors, IDs, and the ANN index state in-process (and reserves a temp file). It is not multi-tenant or multi-user safe; concurrent loads overwrite prior state. For production you would persist data, shard by tenant, and isolate indexes per dataset.
- Annoy choice: I chose Annoy for simplicity and fast read performance with file-backed indexes. Tradeoffs include slower/expensive updates (best for mostly-static data), larger memory usage with many trees, and approximate recall (you tune `n_trees` and `search_k` to balance speed vs. accuracy). 
Works fine for given dimensions, but in order to scale, we would have to properly persist the index. HNSW would propbably scale better. If so consider FAISS (IVF/HNSW/PQ) or HNSW-based libraries.
- An actual production application should include monitoring, CI/CD support, lint rules, docker containerization, etc. But It seemed to me this all goes beyond the scope
- I Used cursor to aid in the implementation and discovery of the solution. I did make sure to understand how annoy works internally as best i could. This is part of how i approach my work.