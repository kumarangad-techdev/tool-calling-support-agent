import logging
import re
import sys

import structlog

PII_PATTERNS = (
    re.compile(r"\b[A-Z0-9._%+-]+@[A-Z0-9.-]+\.[A-Z]{2,}\b", re.IGNORECASE),
    re.compile(r"\b(?:\+?\d[\d -]{8,}\d)\b"),
    re.compile(r"\b(?:\d[ -]?){13,19}\b"),
)


def mask_pii(value: object) -> object:
    if not isinstance(value, str):
        return value
    masked = value
    for pattern in PII_PATTERNS:
        masked = pattern.sub("[REDACTED]", masked)
    return masked


def configure_logging() -> None:
    logging.basicConfig(format="%(message)s", stream=sys.stdout, level=logging.INFO)
    structlog.configure(
        processors=[
            structlog.processors.add_log_level,
            structlog.processors.TimeStamper(fmt="iso"),
            structlog.processors.JSONRenderer(),
        ],
        wrapper_class=structlog.make_filtering_bound_logger(logging.INFO),
        logger_factory=structlog.PrintLoggerFactory(),
    )
