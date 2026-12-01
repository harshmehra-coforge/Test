"""
app.py
FastAPI entrypoint, API routes for Quote, Policy, Claim, and static/template serving.
"""
from fastapi import FastAPI, HTTPException
from fastapi.responses import HTMLResponse
from fastapi.staticfiles import StaticFiles
from fastapi.templating import Jinja2Templates
from fastapi import Request
from schemas import QuoteRequest, QuoteResponse, PolicyRequest, PolicyResponse, ClaimRequest, ClaimResponse, ErrorResponse
from services import quote_service, policy_service, claim_service

app = FastAPI()

# Mount static and templates
app.mount("/static", StaticFiles(directory="static"), name="static")
templates = Jinja2Templates(directory="templates")

@app.get("/", response_class=HTMLResponse)
def index(request: Request):
    """Serve the SPA index page."""
    return templates.TemplateResponse("index.html", {"request": request})

@app.post("/quote", response_model=QuoteResponse, responses={400: {"model": ErrorResponse}})
def create_quote(request: QuoteRequest):
    """Create a new insurance quote."""
    # TODO: Call quote_service.create_quote and handle errors
    pass

@app.post("/policy", response_model=PolicyResponse, responses={400: {"model": ErrorResponse}, 404: {"model": ErrorResponse}})
def issue_policy(request: PolicyRequest):
    """Issue a new policy from a quote."""
    # TODO: Call policy_service.issue_policy and handle errors
    pass

@app.get("/policy/{policy_id}", response_model=PolicyResponse, responses={404: {"model": ErrorResponse}})
def get_policy(policy_id: str):
    """Get policy details by ID."""
    # TODO: Implement policy retrieval
    pass

@app.post("/claim", response_model=ClaimResponse, responses={400: {"model": ErrorResponse}, 404: {"model": ErrorResponse}})
def submit_claim(request: ClaimRequest):
    """Submit a FNOL claim for a policy."""
    # TODO: Call claim_service.submit_claim and handle errors
    pass

@app.get("/claim/{claim_id}", response_model=ClaimResponse, responses={404: {"model": ErrorResponse}})
def get_claim(claim_id: str):
    """Get claim details by ID."""
    # TODO: Implement claim retrieval
    pass
