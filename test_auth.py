import os
import httpx
from dotenv import load_dotenv

load_dotenv()
token = os.getenv("GITHUB_TOKEN")

query = """
{
  viewer { login }
  rateLimit { limit remaining resetAt }
  repository(owner: "fastapi", name: "fastapi") {
    name
    pullRequests { totalCount }
  }
}
"""

response = httpx.post(
    "https://api.github.com/graphql",
    json={"query": query},
    headers={"Authorization": f"bearer {token}"},
    timeout=15.0,
)

print("Status:", response.status_code)
print(response.json())