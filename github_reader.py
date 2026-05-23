import os
import requests
from urllib.parse import urlparse
from dotenv import load_dotenv

load_dotenv()

GITHUB_TOKEN = os.getenv("GITHUB_TOKEN")

ALLOWED_EXTENSIONS = [
    ".py", ".js", ".ts", ".java", ".cpp", ".c",
    ".html", ".css", ".json", ".md", ".yml", ".yaml",
    ".txt", ".toml"
]

SKIP_FOLDERS = [
    ".git",
    "venv",
    "__pycache__",
    "node_modules",
    "dist",
    "build",
    "generated_docs",
    ".streamlit",
    ".idea",
    ".vscode"
]

SKIP_FILES = [
    ".env",
    ".DS_Store"
]

SKIP_FILE_PREFIXES = [
    "test_"
]


def get_headers():
    headers = {
        "Accept": "application/vnd.github+json"
    }

    if GITHUB_TOKEN:
        headers["Authorization"] = f"Bearer {GITHUB_TOKEN}"

    return headers


def parse_github_url(repo_url):
    """
    Supports:
    https://github.com/user/repo
    https://github.com/user/repo.git
    https://github.com/user/repo/tree/main
    """

    parsed = urlparse(repo_url.strip())
    parts = parsed.path.strip("/").split("/")

    if len(parts) < 2:
        raise ValueError("Invalid GitHub URL. Use format: https://github.com/owner/repo")

    owner = parts[0]
    repo = parts[1]

    if repo.endswith(".git"):
        repo = repo[:-4]

    return owner, repo


def get_default_branch(owner, repo):
    url = f"https://api.github.com/repos/{owner}/{repo}"
    response = requests.get(url, headers=get_headers())

    if response.status_code == 404:
        raise ValueError("Repository not found. Check if the repo is public or the URL is correct.")

    response.raise_for_status()

    data = response.json()
    return data.get("default_branch", "main")


def is_allowed_file(path):
    filename = path.split("/")[-1]

    if filename in SKIP_FILES:
        return False

    if any(filename.startswith(prefix) for prefix in SKIP_FILE_PREFIXES):
        return False

    return any(path.endswith(ext) for ext in ALLOWED_EXTENSIONS)


def should_skip(path):
    parts = path.split("/")
    return any(folder in parts for folder in SKIP_FOLDERS)


def fetch_repo_tree(owner, repo, branch):
    url = f"https://api.github.com/repos/{owner}/{repo}/git/trees/{branch}?recursive=1"
    response = requests.get(url, headers=get_headers())
    response.raise_for_status()
    return response.json()


def fetch_file_content(download_url):
    response = requests.get(download_url, headers=get_headers())
    response.raise_for_status()
    return response.text


def fetch_repo_files(repo_url):
    owner, repo = parse_github_url(repo_url)
    branch = get_default_branch(owner, repo)

    tree_data = fetch_repo_tree(owner, repo, branch)

    files = {}

    for item in tree_data.get("tree", []):
        path = item.get("path", "")

        if item.get("type") != "blob":
            continue

        if should_skip(path):
            continue

        if not is_allowed_file(path):
            continue

        # Skip very large files
        if item.get("size", 0) > 100000:
            continue

        raw_url = f"https://raw.githubusercontent.com/{owner}/{repo}/{branch}/{path}"

        try:
            content = fetch_file_content(raw_url)
            files[path] = content[:8000]
        except Exception:
            continue

        # Limit files so Gemini does not get overloaded
        if len(files) >= 40:
            break

    if not files:
        raise ValueError("No readable code files found in this repository.")

    return files