import httpx
import os
from dotenv import load_dotenv

load_dotenv()

API_KEY        = os.getenv("PLANE_API_KEY")
WORKSPACE_SLUG = os.getenv("PLANE_WORKSPACE_SLUG")
PROJECT_ID     = os.getenv("PLANE_PROJECT_ID")
BASE_URL       = os.getenv("PLANE_BASE_URL")

HEADERS = {
    "X-Api-Key": API_KEY,
    "Content-Type": "application/json"
}


async def get_issues() -> list:
    url = f"{BASE_URL}/api/v1/workspaces/{WORKSPACE_SLUG}/projects/{PROJECT_ID}/issues/"
    async with httpx.AsyncClient(timeout=30) as client:
        r = await client.get(url, headers=HEADERS)
        r.raise_for_status()
        return r.json().get("results", [])


async def get_issue(issue_id: str) -> dict:
    url = f"{BASE_URL}/api/v1/workspaces/{WORKSPACE_SLUG}/projects/{PROJECT_ID}/issues/{issue_id}/"
    async with httpx.AsyncClient(timeout=30) as client:
        r = await client.get(url, headers=HEADERS)
        r.raise_for_status()
        return r.json()


async def post_comment(issue_id: str, comment: str) -> dict:
    url = f"{BASE_URL}/api/v1/workspaces/{WORKSPACE_SLUG}/projects/{PROJECT_ID}/issues/{issue_id}/comments/"
    async with httpx.AsyncClient(timeout=30) as client:
        r = await client.post(
            url,
            headers=HEADERS,
            json={"comment_html": f"<p>{comment}</p>"}
        )
        r.raise_for_status()
        return r.json()


async def update_status(issue_id: str, state_id: str) -> dict:
    url = f"{BASE_URL}/api/v1/workspaces/{WORKSPACE_SLUG}/projects/{PROJECT_ID}/issues/{issue_id}/"
    async with httpx.AsyncClient(timeout=30) as client:
        r = await client.patch(
            url,
            headers=HEADERS,
            json={"state": state_id}
        )
        r.raise_for_status()
        return r.json()


async def create_subtask(parent_id: str, title: str, description: str) -> dict:
    url = f"{BASE_URL}/api/v1/workspaces/{WORKSPACE_SLUG}/projects/{PROJECT_ID}/issues/"
    async with httpx.AsyncClient(timeout=30) as client:
        r = await client.post(
            url,
            headers=HEADERS,
            json={
                "name": title,
                "description_html": f"<p>{description}</p>",
                "parent": parent_id
            }
        )
        r.raise_for_status()
        return r.json()


async def get_states() -> list:
    url = f"{BASE_URL}/api/v1/workspaces/{WORKSPACE_SLUG}/projects/{PROJECT_ID}/states/"
    async with httpx.AsyncClient(timeout=30) as client:
        r = await client.get(url, headers=HEADERS)
        r.raise_for_status()
        return r.json().get("results", [])


async def get_comments(issue_id: str) -> list:
    url = f"{BASE_URL}/api/v1/workspaces/{WORKSPACE_SLUG}/projects/{PROJECT_ID}/issues/{issue_id}/comments/"
    async with httpx.AsyncClient(timeout=30) as client:
        r = await client.get(url, headers=HEADERS)
        r.raise_for_status()
        return r.json().get("results", [])