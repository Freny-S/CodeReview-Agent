import os
import re
from github import Github
from dotenv import load_dotenv

load_dotenv()  # reads your .env file into environment variables


def parse_pr_url(pr_url: str) -> tuple[str, str, int]:
    """
    Extracts owner, repo name, and PR number from a GitHub PR URL.

    Example:
        Input:  "https://github.com/langchain-ai/langchain/pull/21050"
        Output: ("langchain-ai", "langchain", 21050)
    """
    pattern = r"https://github\.com/([^/]+)/([^/]+)/pull/(\d+)"
    match = re.match(pattern, pr_url.strip())

    if not match:
        raise ValueError(
            f"Invalid GitHub PR URL: {pr_url}\n"
            "Expected format: https://github.com/owner/repo/pull/NUMBER"
        )

    owner = match.group(1)
    repo = match.group(2)
    pr_number = int(match.group(3))

    return owner, repo, pr_number


def fetch_pr_diff(pr_url: str) -> dict:
    """
    Fetches a PR's metadata and full diff from GitHub.

    Returns a dict with:
        - title: PR title
        - description: PR body text
        - files_changed: list of filenames that were modified
        - raw_diff: the full unified diff as a string
        - language_hints: programming languages guessed from file extensions
    """
    token = os.getenv("GITHUB_TOKEN")
    if not token:
        raise EnvironmentError("GITHUB_TOKEN not found in .env file")

    owner, repo_name, pr_number = parse_pr_url(pr_url)

    # Authenticate with GitHub
    g = Github(token)
    repo = g.get_repo(f"{owner}/{repo_name}")
    pr = repo.get_pull(pr_number)

    # Collect changed files
    files_changed = []
    diff_parts = []
    language_hints = set()

    for f in pr.get_files():
        files_changed.append(f.filename)

        # Build a readable diff chunk per file
        diff_parts.append(f"### {f.filename} ({f.status})")
        if f.patch:   # patch is None for binary files
            diff_parts.append(f.patch)
        diff_parts.append("")  # blank line between files

        # Guess language from file extension
        ext = f.filename.split(".")[-1].lower() if "." in f.filename else ""
        ext_to_lang = {
            "py": "python", "js": "javascript", "ts": "typescript",
            "java": "java", "go": "go", "rb": "ruby", "rs": "rust",
            "cpp": "cpp", "c": "c", "cs": "csharp", "yaml": "yaml",
            "yml": "yaml", "json": "json", "sh": "bash",
        }
        if ext in ext_to_lang:
            language_hints.add(ext_to_lang[ext])

    return {
        "title": pr.title,
        "description": pr.body or "",
        "files_changed": files_changed,
        "raw_diff": "\n".join(diff_parts),
        "language_hints": list(language_hints),
    }