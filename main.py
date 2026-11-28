"""
main.py
-------
Module 12 FastAPI app: user register/login + calculation BREAD,
built on the Module 10 user model and Module 8 calculator ops.
"""

import math
import os

from fastapi import FastAPI, HTTPException, Request
from fastapi.responses import FileResponse, HTMLResponse, JSONResponse
from fastapi.staticfiles import StaticFiles
from fastapi.templating import Jinja2Templates

from app.database import init_db
from app.logger import logger
from app.operations import add, divide, multiply, subtract
from app.routers import calculations, users

app = FastAPI(
    title="Module 12 – Users, Auth & Calculation CRUD",
    version="3.0.0",
    description=(
        "Register/login with bcrypt + JWT, and full BREAD for saved calculations. "
        "Open /docs to try the endpoints."
    ),
)

templates = Jinja2Templates(directory="templates")
app.mount("/static", StaticFiles(directory="static"), name="static")

app.include_router(users.router)
app.include_router(calculations.router)


def sanitize_result(value: float):
    """Ensure results are JSON-safe (finite numbers only)."""
    if not math.isfinite(value):
        return "Infinity or NaN (result too large)"
    return value


@app.on_event("startup")
def on_startup():
    init_db()
    logger.info("Module 12 startup – tables ready.")


@app.on_event("shutdown")
def on_shutdown():
    logger.info("Application shutdown.")


@app.get("/favicon.ico", include_in_schema=False)
async def favicon():
    return FileResponse(os.path.join("static", "favicon.ico"))


@app.get("/", response_class=HTMLResponse)
def read_root(request: Request):
    """Serve the simple calculator UI (legacy Module 8/10 page)."""
    return templates.TemplateResponse("index.html", {"request": request})


@app.get("/health")
def health():
    return {"status": "ok", "module": 12}


# ---------------------------------------------------------------------------
# Quick calculator endpoints (still useful for smoke checks / the UI)
# ---------------------------------------------------------------------------


@app.post("/add", tags=["quick-calc"])
async def perform_addition(payload: dict):
    try:
        a, b = payload.get("a"), payload.get("b")
        result = sanitize_result(add(a, b))
        return {"result": result}
    except Exception as e:
        raise HTTPException(status_code=400, detail=str(e)) from e


@app.post("/subtract", tags=["quick-calc"])
async def perform_subtraction(payload: dict):
    try:
        a, b = payload.get("a"), payload.get("b")
        result = sanitize_result(subtract(a, b))
        return {"result": result}
    except Exception as e:
        raise HTTPException(status_code=400, detail=str(e)) from e


@app.post("/multiply", tags=["quick-calc"])
async def perform_multiplication(payload: dict):
    try:
        a, b = payload.get("a"), payload.get("b")
        result = sanitize_result(multiply(a, b))
        return {"result": result}
    except Exception as e:
        raise HTTPException(status_code=400, detail=str(e)) from e


@app.post("/divide", tags=["quick-calc"])
async def perform_division(payload: dict):
    try:
        a, b = payload.get("a"), payload.get("b")
        result = sanitize_result(divide(a, b))
        return {"result": result}
    except ValueError as ve:
        return JSONResponse(status_code=400, content={"error": str(ve)})
    except Exception as e:
        raise HTTPException(status_code=400, detail=str(e)) from e


@app.exception_handler(HTTPException)
async def custom_http_exception_handler(request: Request, exc: HTTPException):
    logger.error(f"HTTPException: {exc.detail}")
    return JSONResponse(status_code=exc.status_code, content={"error": exc.detail})


@app.exception_handler(Exception)
async def custom_general_exception_handler(request: Request, exc: Exception):
    logger.error(f"Unexpected error: {exc}")
    return JSONResponse(status_code=500, content={"error": "Internal Server Error"})


if __name__ == "__main__":
    import uvicorn

    uvicorn.run("main:app", host="0.0.0.0", port=8000, reload=True)
