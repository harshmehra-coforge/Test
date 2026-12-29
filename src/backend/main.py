from fastapi import FastAPI
from backend.api import deps
from backend.api.routes import employers, employees, payroll, premiums, policies, claims, users, auditlogs, admin

app = FastAPI(title="Workers' Comp Insurance Management Web App")
# TODO: include routers below
# app.include_router(...)
