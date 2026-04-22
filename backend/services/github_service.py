import httpx
from typing import List

async def fetch_repos_structure(github_urls: List[str]) -> str:
    """
    Given a list of GitHub repo URLs, fetches the file tree of the main branch 
    to provide the LLM with structural context of how similar code is organized.
    """
    if not github_urls:
        return ""
        
    combined_context = ""
    async with httpx.AsyncClient() as client:
        for url in github_urls:
            url = url.rstrip("/")
            parts = url.split("/")
            # Basic validation of github url format e.g: https://github.com/owner/repo
            if len(parts) >= 2:
                owner = parts[-2]
                repo = parts[-1]
                api_url = f"https://api.github.com/repos/{owner}/{repo}/git/trees/main?recursive=1"
                try:
                    response = await client.get(api_url)
                    if response.status_code == 200:
                        data = response.json()
                        files = [item["path"] for item in data.get("tree", []) if item["type"] == "blob"]
                        combined_context += f"\n--- GitHub Repo Context ({url}) ---\n"
                        # Limit to first 200 files so context window doesn't explode
                        combined_context += "Files Structure:\n" + "\n".join(files[:200]) + "\n"
                    else:
                        # Fallback for repos whose default branch is master
                        api_url_master = f"https://api.github.com/repos/{owner}/{repo}/git/trees/master?recursive=1"
                        response_master = await client.get(api_url_master)
                        if response_master.status_code == 200:
                            data = response_master.json()
                            files = [item["path"] for item in data.get("tree", []) if item["type"] == "blob"]
                            combined_context += f"\n--- GitHub Repo Context ({url}) ---\n"
                            combined_context += "Files Structure:\n" + "\n".join(files[:200]) + "\n"
                        else:
                            combined_context += f"Failed to fetch structure for {url} (status: {response.status_code})\n"
                except Exception as e:
                    combined_context += f"Error crawling {url}: {e}\n"
            else:
                combined_context += f"Invalid URL format: {url}\n"
    return combined_context
