"""Structured logging setup for correlation-aware application logs."""

import logging


def configure_logging(level: str) -> None:
    """Configure baseline logging; JSON formatter integration is a TODO."""
    logging.basicConfig(level=getattr(logging, level.upper(), logging.INFO))


def get_logger(module: str) -> logging.Logger:
    """Return a per-module logger."""
    return logging.getLogger(module)
