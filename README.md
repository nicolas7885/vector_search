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
