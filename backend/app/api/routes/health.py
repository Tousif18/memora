"""Health endpoint used by local development and deployment probes."""

from fastapi import APIRouter

router = APIRouter(tags=["health"])


@router.get("/health", summary="Check API health")
def health_check() -> dict[str, str]:
    """Return a lightweight liveness response; this does not check dependencies."""
    return {"status": "ok"}
