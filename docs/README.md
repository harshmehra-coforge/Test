# Property & Casualty Insurance Broker Portal

FastAPI + SQLite scaffold for the broker lifecycle: customers, submissions, local quote options, comparison, policy binding, policy inquiry, and FNOL claims. It is intentionally unauthenticated and has no external integrations; deploy only in a trusted environment.

## Run locally

```bash
python -m venv .venv
. .venv/bin/activate
pip install -r requirements.txt
uvicorn app.main:app --reload
```

Open `http://localhost:8000/` or `/docs`. Set `DATABASE_PATH` to choose the SQLite file. The schema is initialized automatically and foreign keys are enabled.

## Test

```bash
pytest
```

## Docker

```bash
docker build -t pc-broker-portal .
docker run --rm -p 8000:8000 -v "$PWD/data:/data" pc-broker-portal
```

The `/data` volume preserves SQLite data across container restarts. Restrict network access because authentication, authorization, encryption, audit actors, carrier integrations, payment, document storage, and claims adjudication are out of scope. Product and rating rules are deterministic MVP placeholders and must be replaced with approved rules before production use.

## Implementation notes

`PLAN.md` is the canonical implementation plan. Routes expose the TSD contracts and return structured domain errors with `br_ref`. Binding uses a unique quote-to-policy constraint and claim writes verify policy existence. The SPA is a no-build entry shell; feature forms can be added without changing API boundaries.
