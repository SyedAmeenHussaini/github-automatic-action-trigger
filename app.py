import os
from fastapi import FastAPI, HTTPException, Header
from pydantic import BaseModel, Field
import httpx
from dotenv import load_dotenv
from mangum import Mangum

# Load environment variables
load_dotenv()

# --- Detect if running on AWS Lambda ---
IS_LAMBDA = os.environ.get("AWS_LAMBDA_FUNCTION_NAME") is not None
ROOT_PATH = "/prod" if IS_LAMBDA else ""

# --- App Configuration ---
app = FastAPI(
    title="GitHub Multi-Repo Staging Trigger API",
    description=(
        "Trigger the `deploy-staging.yml` workflow for one or multiple repositories in the `AZTRA-Inc` organization.\n\n"
        "👉 **Hint:** repository names should be like:\n"
        "- `xyz-Frontend`\n"
        "- `xyz-Backend`\n\n"
        "You can pass multiple repos like:\n"
        "```json\n"
        "{ \"repositories\": [\"xyz-Frontend\", \"xyz-Backend\"] }\n"
        "```"
    ),
    version="2.2.0",
    root_path=ROOT_PATH
)

# --- Configuration ---
GITHUB_TOKEN = os.getenv("GITHUB_TOKEN")
ORG = "AZTRA-Inc"
API_KEY = os.getenv("VALIDATION_KEY")
DEFAULT_WORKFLOW = "deploy-staging.yml"
DEFAULT_BRANCH = "main"


# --- Request Schema ---
class MultiRepoRequest(BaseModel):
    repositories: list[str] = Field(
        ...,
        example=["xyz-Frontend", "xyz-Backend"],
        description="List of repositories to trigger staging workflows for."
    )


@app.post("/trigger-staging")
async def trigger_staging(payload: MultiRepoRequest, x_api_key: str = Header(None)):
    """
    Trigger deploy-staging.yml for multiple repositories.
    Only requires an array of repository names as input.
    """

    # ✅ Step 1: Validate API Key presence
    if not x_api_key:
        raise HTTPException(status_code=400, detail="❌ Missing 'x-api-key' header.")
    if not API_KEY:
        raise HTTPException(status_code=500, detail="❌ Server misconfiguration: VALIDATION_KEY not set.")
    if x_api_key.strip() == "":
        raise HTTPException(status_code=400, detail="❌ API key cannot be empty or whitespace-only.")
    if x_api_key != API_KEY:
        raise HTTPException(status_code=401, detail="❌ Invalid API key. Access denied.")
    
    # ✅ Step 1.5: Validate GitHub Token
    if not GITHUB_TOKEN:
        raise HTTPException(status_code=500, detail="❌ Server misconfiguration: GITHUB_TOKEN not set.")

    # ✅ Step 2: Validate repository list
    if not payload.repositories or len(payload.repositories) == 0:
        raise HTTPException(status_code=400, detail="❌ At least one repository name must be provided.")

    headers = {
        "Authorization": f"Bearer {GITHUB_TOKEN}",
        "Accept": "application/vnd.github+json"
    }

    results = []

    async with httpx.AsyncClient() as client:
        for repo_name in payload.repositories:
            repo_name = repo_name.strip()

            # Skip empty strings in repo list
            if not repo_name:
                results.append({
                    "repository": "(empty)",
                    "status": "❌ Invalid input: repository name cannot be empty"
                })
                continue

            # ✅ Step 3: Validate repository existence in GitHub org
            repo_url = f"https://api.github.com/repos/{ORG}/{repo_name}"
            repo_response = await client.get(repo_url, headers=headers)

            if repo_response.status_code != 200:
                results.append({
                    "repository": repo_name,
                    "status": f"❌ Repository '{repo_name}' not found in organization '{ORG}'. "
                              f"Hint: It should be like 'xyz-Frontend' or 'xyz-Backend'."
                })
                continue

            # ✅ Step 4: Trigger the workflow
            trigger_url = f"https://api.github.com/repos/{ORG}/{repo_name}/actions/workflows/{DEFAULT_WORKFLOW}/dispatches"
            payload_data = {"ref": DEFAULT_BRANCH}
            trigger_response = await client.post(trigger_url, headers=headers, json=payload_data)

            if trigger_response.status_code == 204:
                results.append({
                    "repository": repo_name,
                    "status": "✅ Staging workflow triggered successfully",
                    "workflow": DEFAULT_WORKFLOW,
                    "branch": DEFAULT_BRANCH
                })
            else:
                results.append({
                    "repository": repo_name,
                    "status": f"❌ Failed to trigger ({trigger_response.status_code})",
                    "error": trigger_response.text
                })

    # ✅ Step 5: Return results summary
    return {"results": results}


# --- Health Check Route ---
@app.get("/")
def health():
    return {
        "message": "✅ GitHub Multi-Repo Trigger API is up and running!",
        "lambda": IS_LAMBDA,
        "root_path": ROOT_PATH
    }


# --- AWS Lambda Handler ---
handler = Mangum(app)
