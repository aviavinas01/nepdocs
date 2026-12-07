import os
import secrets

from fastapi import Header, HTTPException


def require_admin_key(x_admin_key: str | None = Header(default=None)) -> None:
    configured = os.getenv("ADMIN_API_KEY")
    if configured and not secrets.compare_digest(x_admin_key or "", configured):
        raise HTTPException(status_code=401, detail="Invalid administrator API key.")
