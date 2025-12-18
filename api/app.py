from __future__ import annotations

from fastapi import FastAPI

from api.routes import router


app = FastAPI(title='Artifact Release Tool API', version='1.0.0')
app.include_router(router)



#python -m uvicorn api.app:app --app-dir . --host 127.0.0.1 --port 8000

# api → Python package (directory containing __init__.py)

# app → Python file app.py

# app → FastAPI instance variable inside app.py