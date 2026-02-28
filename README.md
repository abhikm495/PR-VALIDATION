# PR Line Changes Filter API

Filter GitHub PRs by the number of line changes (additions + deletions).

## Setup

```bash
python3 -m venv venv
source venv/bin/activate
pip install -r requirements.txt
```

## Run

```bash
source venv/bin/activate
python main.py
```

The API will be available at `http://localhost:8000`.

## Endpoints

### 1. Filter PRs by Line Changes

**POST** `/filter-prs`

Filters PRs and returns only those with total changes >= min_lines.

Request:
```json
{
  "pr_urls": [
    "https://github.com/celery/celery/pull/5594",
    "https://github.com/celery/celery/pull/5613"
  ],
  "min_lines": 150,
  "github_token": "ghp_xxxx"
}
```

Response:
```json
{
  "filtered_prs": [
    {
      "url": "https://github.com/owner/repo/pull/123",
      "owner": "owner",
      "repo": "repo",
      "pr_number": 123,
      "title": "PR Title",
      "additions": 100,
      "deletions": 80,
      "total_changes": 180
    }
  ],
  "total_input": 2,
  "total_fetched": 2,
  "total_filtered": 1,
  "min_lines_threshold": 150
}
```

### 2. Get PR Details (No Filtering)

**POST** `/pr-details`

Returns details for all PRs without filtering.

Request:
```json
{
  "pr_urls": [
    "https://github.com/celery/celery/pull/5594"
  ],
  "github_token": "ghp_xxxx"
}
```

Response:
```json
{
  "prs": [
    {
      "url": "https://github.com/celery/celery/pull/5594",
      "owner": "celery",
      "repo": "celery",
      "pr_number": 5594,
      "title": "PR Title",
      "state": "closed",
      "additions": 1,
      "deletions": 1,
      "total_changes": 2,
      "merged": true
    }
  ],
  "total": 1
}
```

## GitHub Token

The GitHub API has rate limits:
- **Without token**: 60 requests/hour
- **With token**: 5,000 requests/hour

You can provide a token in three ways:
1. In the request body: `"github_token": "ghp_xxxx"`
2. As an environment variable: `export GITHUB_TOKEN=ghp_xxxx`
3. Create a `.env` file (requires python-dotenv)

## Example Usage with curl

```bash
# Filter PRs with >= 150 lines
curl -X POST http://localhost:8000/filter-prs \
  -H "Content-Type: application/json" \
  -d '{
    "pr_urls": [
      "https://github.com/celery/celery/pull/5594",
      "https://github.com/celery/celery/pull/5613"
    ],
    "min_lines": 150
  }'

# Get all PR details
curl -X POST http://localhost:8000/pr-details \
  -H "Content-Type: application/json" \
  -d '{
    "pr_urls": [
      "https://github.com/celery/celery/pull/5594"
    ]
  }'
```
