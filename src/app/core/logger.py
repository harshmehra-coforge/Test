"""
Structured logger for app modules; uses LOG_LEVEL config.
"""
import logging
from app.core.config import settings

def setup_logger():
    logging.basicConfig(
        level=settings.LOG_LEVEL,
        format='%(asctime)s %(levelname)s %(module)s %(message)s',
    )
    # TODO: attach per-request correlation ID if needed
    pass
