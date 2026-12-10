from fastapi import APIRouter, Depends, HTTPException
from fastapi.security import HTTPBearer, HTTPAuthorizationCredentials
from pydantic import BaseModel, Field
import httpx

router = APIRouter(prefix="/settings", tags=["settings"])


class GitHubToken(BaseModel):
    token: str = Field(..., description="GitHub personal access token")


def _verify_github_token(token: str) -> dict:
    """Validate a GitHub personal access token by calling the GitHub API."""
    try:
        with httpx.Client(timeout=10) as client:
            resp = client.get(
                "https://api.github.com/user",
                headers={"Authorization": f"token {token}"},
            )
        if resp.status_code == 200:
            data = resp.json()
            return {"valid": True, "login": data.get("login"), "id": data.get("id")}
    except Exception as e:
        pass
    return {"valid": False}


@router.post("/github-token", response_model=dict)
def set_github_token(payload: GitHubToken, _: None = None) -> dict:
    result = _verify_github_token(payload.token)
    if result["valid"]:
        # In a real app you would persist the token securely (e.g., encrypted DB).
        # Here we just return success; the frontend can store it in localStorage.
        return {"valid": True, "login": result.get("login")}
    raise HTTPException(status_code=400, detail="Invalid GitHub token")

