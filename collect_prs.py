import os
import time
import httpx
import pandas as pd
from dotenv import load_dotenv
from tqdm import tqdm

load_dotenv()
TOKEN = os.getenv("GITHUB_TOKEN")

if not TOKEN:
    raise ValueError("GITHUB_TOKEN nahi mila! Apni .env file check karo.")

REPOS = [
    ("fastapi", "fastapi"),
    ("pandas-dev", "pandas"),
    ("scikit-learn", "scikit-learn"),
    ("matplotlib", "matplotlib"),
]

PRS_PER_REPO = 500 
OUTPUT_PATH = "data/raw/prs_raw.parquet"

QUERY = """
query($owner: String!, $name: String!, $cursor: String) {
  rateLimit {
    remaining
    resetAt
  }
  repository(owner: $owner, name: $name) {
    pullRequests(first: 50, after: $cursor, orderBy: {field: CREATED_AT, direction: DESC}) {
      pageInfo {
        hasNextPage
        endCursor
      }
      nodes {
        number
        title
        body
        state
        isDraft
        createdAt
        closedAt
        mergedAt
        additions
        deletions
        changedFiles
        authorAssociation
        author {
          login
          __typename
        }
        closingIssuesReferences {
          totalCount
        }
        files(first: 25) {
          nodes {
            path
          }
        }
      }
    } }
}
"""

def is_bot(author):
    if not author:
        return True
    login = (author.get("login") or "").lower()
    if author.get("__typename") == "Bot":
        return True
    if login.endswith("[bot]") or "bot" in login or "dependabot" in login:
        return True
    return False

def fetch_repo_prs(client, owner, name, limit):
    rows = []
    cursor = None
    pbar = tqdm(total=limit, desc=f"{owner}/{name}")

    while len(rows) < limit:
        response = client.post(
            "https://api.github.com/graphql",
            json={
                "query": QUERY,
                "variables": {"owner": owner, "name": name, "cursor": cursor},
            },
            headers={"Authorization": f"bearer {TOKEN}"},
            timeout=30.0,
        )

        if response.status_code != 200:
            print(f"\nError {response.status_code} on {owner}/{name}: {response.text[:200]}")
            time.sleep(5)
            continue

        payload = response.json()
        if "errors" in payload:
            print(f"\nGraphQL error on {owner}/{name}: {payload['errors']}")
            break

        data = payload["data"]
        remaining = data["rateLimit"]["remaining"]
        pr_block = data["repository"]["pullRequests"]

        for pr in pr_block["nodes"]:
            if not pr or is_bot(pr.get("author")):
                continue

            file_paths = [f["path"] for f in pr["files"]["nodes"] if f]
            has_tests = any("test" in p.lower() for p in file_paths)
            has_docs = any(
                p.lower().endswith((".md", ".rst")) or "doc" in p.lower()
                for p in file_paths
            )

            rows.append({
                "repo": f"{owner}/{name}",
                "pr_number": pr["number"],
                "title": pr["title"] or "",
                "body": pr["body"] or "",
                "state": pr["state"],
                "is_draft": pr["isDraft"],
                "created_at": pr["createdAt"],
                "closed_at": pr["closedAt"],
                "merged_at": pr["mergedAt"],
                "additions": pr["additions"],
                "deletions": pr["deletions"],
                "changed_files": pr["changedFiles"],
                "author_login": pr["author"]["login"],
                "author_association": pr["authorAssociation"],
                "linked_issues": pr["closingIssuesReferences"]["totalCount"],
                "has_tests": has_tests,
                "has_docs": has_docs,
            })
            pbar.update(1)
            if len(rows) >= limit:
                break

        if remaining < 100:
            print(f"\nRate limit kam bachi hai ({remaining}). Abhi ruk rahe hain.")
            break

        if not pr_block["pageInfo"]["hasNextPage"]:
            break

        cursor = pr_block["pageInfo"]["endCursor"]
        time.sleep(0.5)  # GitHub ko spam na lage isliye chhota pause

    pbar.close()
    return rows

def main():
    os.makedirs("data/raw", exist_ok=True)
    all_rows = []

    with httpx.Client() as client:
        for owner, name in REPOS:
            repo_rows = fetch_repo_prs(client, owner, name, PRS_PER_REPO)
            all_rows.extend(repo_rows)

    df = pd.DataFrame(all_rows)
    df.to_parquet(OUTPUT_PATH, index=False)

    print(f"\nDone! Total {len(df)} PRs save ho gaye -> {OUTPUT_PATH}")
    print("\nRepo-wise count:")
    print(df["repo"].value_counts())
    print("\nState-wise count:")
    print(df["state"].value_counts())

if __name__ == "__main__":
    main()