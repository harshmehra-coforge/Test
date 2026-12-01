"""
FastAPI entrypoint for P&C Insurance Web Application.
Wires up API routers, DB, and serves the SPA frontend.
"""
from fastapi import FastAPI
from fastapi.staticfiles import StaticFiles
from fastapi.templating import Jinja2Templates
from fastapi.middleware.cors import CORSMiddleware
from starlette.requests import Request
from starlette.responses import HTMLResponse
from api import quote, policy, claim, health
from database import init_db
import os

app = FastAPI(title="P&C Insurance Web App")

# CORS for local JS SPA
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Mount static and templates
app.mount("/static", StaticFiles(directory="static"), name="static")
templates = Jinja2Templates(directory="templates")

# Routers
app.include_router(quote.router, prefix="/quote", tags=["Quote"])
app.include_router(policy.router, prefix="/policy", tags=["Policy"])
app.include_router(claim.router, prefix="/claim", tags=["Claim"])
app.include_router(health.router, prefix="/health", tags=["Health"])

@app.on_event("startup")
def on_startup():
    init_db()

@app.get("/", response_class=HTMLResponse)
def serve_spa(request: Request):
    """Serve the SPA index.html."""
    return templates.TemplateResponse("index.html", {"request": request})
