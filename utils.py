from git import Repo
import os

def clone_repo(repo_url):
    if not repo_url or "/" not in repo_url:
        raise ValueError("Invalid GitHub URL")

    parts = repo_url.rstrip("/").split("/")

    if len(parts) < 2:
        raise ValueError("Invalid GitHub URL format")

    repo_name = parts[-1]
    path = os.path.join("repos", repo_name)

    if not os.path.exists("repos"):
        os.makedirs("repos")

    if not os.path.exists(path):
        Repo.clone_from(repo_url, path)

    return path