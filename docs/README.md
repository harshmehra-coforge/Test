# Multi-Agent Application Delivery Workflow

## Purpose

A FastAPI control-plane scaffold for the ordered five-step agent delivery workflow in TSD v1.0. It provides contracts for workflow status, handoffs, immutable deliverable metadata, and explicit Jira/GitHub publication outcomes. Business logic and vendor writes are intentionally TODOs.

## Stack

Python 3.11, FastAPI, PostgreSQL metadata boundary, Azure Blob Storage artifact boundary, Entra ID/Key Vault integration boundaries, pytest, Docker, and GitHub Actions. See `PLAN.md` for rationale and traceability.

## Architecture summary

Requests enter the API and delegate to orchestration, handoff, deliverable, and publication services. Repository interfaces isolate PostgreSQL and artifact storage. Jira and GitHub adapters are independent contracts. The fifth workflow step is represented as unresolved and blocked until assigned.

## Folder tree

- `.github/`: CI workflow stub.
- `src/workflow_control/`: application package, API routes, domain contracts, services, repositories, and integrations.
- `migrations/`: reviewed forward-only migration policy.
- `tests/`: unit and API test skeleton mirroring source modules.
- Root config files: packaging, container, environment template, and source-control exclusions.

## Prerequisites

- Python 3.11+
- PostgreSQL and Azure resources for deployed integrations
- Docker for container execution

## Setup

```bash
python -m venv .venv
source .venv/bin/activate
pip install -e '.[dev]'
cp .env.example .env
```

## Configuration

Use `.env.example` as the complete variable inventory. Do not commit `.env` or credentials. Deployed secrets belong in Azure Key Vault/managed identity or CI secret storage.

## Run

```bash
uvicorn workflow_control.main:create_app --factory --reload
```

The API listens on port 8000. Health routes are `GET /health/live` and `GET /health/ready`; application routes are under `/api/v1`.

## Test

```bash
pytest
ruff check .
mypy src
```

The current files are contracts and test skeletons; implementation and integration tests remain TODOs.

## Deploy

Build and run the image with the supplied `Dockerfile`. CI is a stub for lint, type check, tests, image build, secret scan, and image scan. Production deployment must use reviewed migrations, managed identity, private data endpoints, and blue/green Container Apps revisions as described in `PLAN.md`.

## Open questions

Production integration requires the fifth step owner, approval/retry policy, physical schema/migration tool, Jira project and issue type, GitHub repository/branch/path/PR policy, publication scope, and authentication tenant/scope configuration. No credentials or destinations are included.
