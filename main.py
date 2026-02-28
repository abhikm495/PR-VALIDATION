import os
import re
import requests
from flask import Flask, request, jsonify

app = Flask(__name__)


def parse_github_pr_url(url: str) -> tuple | None:
    """Extract owner, repo, and PR number from a GitHub PR URL."""
    pattern = r"github\.com/([^/]+)/([^/]+)/pull/(\d+)"
    match = re.search(pattern, url)
    if match:
        return match.group(1), match.group(2), int(match.group(3))
    return None


def fetch_pr_details(owner: str, repo: str, pr_number: int, github_token: str = None) -> dict | None:
    """Fetch PR details from GitHub API."""
    url = f"https://api.github.com/repos/{owner}/{repo}/pulls/{pr_number}"
    headers = {
        "Accept": "application/vnd.github.v3+json",
        "User-Agent": "PR-Filter-API",
    }
    
    if github_token:
        headers["Authorization"] = f"token {github_token}"
    
    response = requests.get(url, headers=headers, timeout=30)
    if response.status_code == 200:
        return response.json()
    return None


@app.route("/filter-prs", methods=["POST"])
def filter_prs():
    """
    Filter GitHub PRs by number of line changes.
    
    Request body:
    {
        "pr_urls": ["https://github.com/owner/repo/pull/123", ...],
        "min_lines": 150  (optional, defaults to 150),
        "github_token": "your_token"  (optional, for higher rate limits)
    }
    
    Returns only PRs with total changes (additions + deletions) >= min_lines.
    """
    data = request.get_json()
    
    if not data or "pr_urls" not in data:
        return jsonify({"error": "pr_urls is required"}), 400
    
    pr_urls = data["pr_urls"]
    min_lines = data.get("min_lines", 150)
    github_token = data.get("github_token") or os.environ.get("GITHUB_TOKEN")
    
    if not isinstance(pr_urls, list):
        return jsonify({"error": "pr_urls must be a list"}), 400
    
    filtered_prs = []
    all_prs = []
    
    for url in pr_urls:
        parsed = parse_github_pr_url(url)
        if not parsed:
            continue
        
        owner, repo, pr_number = parsed
        pr_data = fetch_pr_details(owner, repo, pr_number, github_token)
        
        if pr_data:
            additions = pr_data.get("additions", 0)
            deletions = pr_data.get("deletions", 0)
            total_changes = additions + deletions
            
            pr_info = {
                "url": url,
                "owner": owner,
                "repo": repo,
                "pr_number": pr_number,
                "title": pr_data.get("title", ""),
                "additions": additions,
                "deletions": deletions,
                "total_changes": total_changes,
            }
            
            all_prs.append(pr_info)
            
            if total_changes >= min_lines:
                filtered_prs.append(pr_info)
    
    return jsonify({
        "filtered_prs": filtered_prs,
        "total_input": len(pr_urls),
        "total_fetched": len(all_prs),
        "total_filtered": len(filtered_prs),
        "min_lines_threshold": min_lines,
    })


@app.route("/pr-details", methods=["POST"])
def get_pr_details():
    """
    Get details for all PRs without filtering.
    
    Request body:
    {
        "pr_urls": ["https://github.com/owner/repo/pull/123", ...],
        "github_token": "your_token"  (optional)
    }
    """
    data = request.get_json()
    
    if not data or "pr_urls" not in data:
        return jsonify({"error": "pr_urls is required"}), 400
    
    pr_urls = data["pr_urls"]
    github_token = data.get("github_token") or os.environ.get("GITHUB_TOKEN")
    
    if not isinstance(pr_urls, list):
        return jsonify({"error": "pr_urls must be a list"}), 400
    
    prs = []
    
    for url in pr_urls:
        parsed = parse_github_pr_url(url)
        if not parsed:
            continue
        
        owner, repo, pr_number = parsed
        pr_data = fetch_pr_details(owner, repo, pr_number, github_token)
        
        if pr_data:
            additions = pr_data.get("additions", 0)
            deletions = pr_data.get("deletions", 0)
            total_changes = additions + deletions
            
            prs.append({
                "url": url,
                "owner": owner,
                "repo": repo,
                "pr_number": pr_number,
                "title": pr_data.get("title", ""),
                "state": pr_data.get("state", ""),
                "additions": additions,
                "deletions": deletions,
                "total_changes": total_changes,
                "merged": pr_data.get("merged", False),
            })
    
    return jsonify({
        "prs": prs,
        "total": len(prs),
    })


@app.route("/health", methods=["GET"])
def health_check():
    return jsonify({"status": "healthy"})


if __name__ == "__main__":
    app.run(host="0.0.0.0", port=8000, debug=True)
