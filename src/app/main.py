"""FastAPI application factory and startup wiring for the broker portal."""
from contextlib import asynccontextmanager
from fastapi import FastAPI
from fastapi.responses import FileResponse
from fastapi.staticfiles import StaticFiles
from app.core.config import get_settings
from app.core.database import connect, initialize_database
from app.core.errors import DomainError, domain_error_handler
from app.repositories.sqlite import SQLiteRepository
from app.services.workflows import WorkflowService
from app.api.routes import customers, submissions, quotes, policies, claims


def create_app() -> FastAPI:
    """Build the application and wire the layered workflow service."""
    settings = get_settings()
    @asynccontextmanager
    async def lifespan(application: FastAPI):
        connection = connect(settings)
        initialize_database(connection)
        application.state.connection = connection
        application.state.service = WorkflowService(SQLiteRepository(connection))
        yield
        connection.close()
    application = FastAPI(title=settings.app_name, version="0.1.0", lifespan=lifespan)
    application.add_exception_handler(DomainError, domain_error_handler)
    application.include_router(customers.router)
    application.include_router(submissions.router)
    application.include_router(quotes.router)
    application.include_router(policies.router)
    application.include_router(claims.router)
    static_dir = __import__("pathlib").Path(__file__).parent / "static"
    application.mount("/static", StaticFiles(directory=static_dir), name="static")
    @application.get("/", include_in_schema=False)
    def index() -> FileResponse:
        return FileResponse(static_dir / "index.html")
    @application.get("/health")
    def health() -> dict[str, str]:
        return {"status": "ok"}
    return application

app = create_app()
