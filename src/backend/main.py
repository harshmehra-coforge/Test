"""
Entry point for FastAPI backend application.
"""
from fastapi import FastAPI
from backend.api import fleets, vehicles, drivers, quotes, policies, endorsements, claims, fnol

app = FastAPI(title="Commercial Fleet Insurance API", version="1.0")

# Include routers
app.include_router(fleets.router)
app.include_router(vehicles.router)
app.include_router(drivers.router)
app.include_router(quotes.router)
app.include_router(policies.router)
app.include_router(endorsements.router)
app.include_router(claims.router)
app.include_router(fnol.router)

# TODO: Add middleware for rate limiting, error handling, audit logging

# TODO: Add OpenAPI customizations if needed
