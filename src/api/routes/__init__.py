"""API routes"""

from .scan import router as scan_router
from .report import router as report_router

__all__ = ["scan_router", "report_router"]
