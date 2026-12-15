"""GitHub statistics for the authenticated account."""

import json
import os
import subprocess
import time
from collections import Counter
from concurrent.futures import ThreadPoolExecutor
from datetime import UTC, datetime, timedelta
from urllib.parse import urlencode

from network import fetch

API = "https://api.github.com"


def percentages(counts, excluded=(), limit=5):
    ignore = {x.strip().casefold() for x in excluded}
    kept = Counter({k: v for k, v in counts.items() if v > 0 and k.casefold() not in ignore})
    total = sum(kept.values())
    return [(k, round(100 * v / total, 1)) for k, v in kept.most_common(limit)]


def activity(days, today):
    cursor = today if days.get(str(today)) else today - timedelta(days=1)
    streak = 0
    while days.get(str(cursor)):
        streak += 1
        cursor -= timedelta(days=1)
    return streak


class GitHubStats:
    def __init__(self, username, token=None, *, cli=False):
        self.username = username
        token = token or os.getenv("GITHUB_ACCESS_TOKEN")
        self.cli = cli
        if not cli and not token:
            raise ValueError("Set GITHUB_ACCESS_TOKEN")
        self.headers = {"Authorization": f"Bearer {token}"}

    def read(self, endpoint, *, params=None, query=None):
        if not self.cli:
            options = {"json": {"query": query}} if query else {"params": params}
            return fetch(API + endpoint, headers=self.headers, **options).json()
        command = ["gh", "api", endpoint + ("?" + urlencode(params) if params else "")]
        if query:
            command.extend(["-f", "query=" + query])
        for attempt in range(4):
            try:
                result = subprocess.run(command, capture_output=True, timeout=35)
            except subprocess.TimeoutExpired:
                if attempt == 3:
                    raise
            else:
                if result.returncode == 0:
                    return json.loads(result.stdout)
                if attempt == 3 or not any(
                    code in result.stderr for code in (b"HTTP 5", b"HTTP 429", b"timeout")
                ):
                    raise ValueError(result.stderr.decode()[:200])
            time.sleep(2**attempt)

    def query(self, fields):
        result = self.read("/graphql", query="query { viewer { " + fields + " } }")
        if result.get("errors"):
            raise ValueError(result["errors"][0]["message"])
        return result["data"]["viewer"]

    def repositories(self):
        repos = []
        page = 1
        while True:
            batch = self.read(
                "/user/repos",
                params={"type": "owner", "page": page, "per_page": 100},
            )
            repos.extend(batch)
            if len(batch) < 100:
                return repos
            page += 1

    def languages(self, repo):
        return self.read("/repos/" + repo["full_name"] + "/languages")

    def get_all_stats(self, excluded_languages=()):
        now = datetime.now(UTC).replace(microsecond=0)
        today = now.date()
        year = today.year
        start = today - timedelta(days=364)
        viewer = self.query(f"""
          login databaseId createdAt pullRequests {{ totalCount }} issues {{ totalCount }}
          merged: pullRequests(states: MERGED) {{ totalCount }}
          current: contributionsCollection(from:"{year}-01-01T00:00:00Z",to:"{now.isoformat()}") {{
            totalCommitContributions
          }}
          recent: contributionsCollection(from:"{start}T00:00:00Z",to:"{now.isoformat()}") {{
            commitContributionsByRepository(maxRepositories:100) {{
              repository {{ primaryLanguage {{ name }} }}
              contributions {{ totalCount }}
            }}
          }}
        """)
        if viewer["login"].casefold() != self.username.casefold():
            raise ValueError("Token owner differs from github_username")
        since = int(viewer["createdAt"][:4])
        days = {}
        for y in range(since, year + 1):
            end = now.isoformat() if y == year else f"{y}-12-31T23:59:59Z"
            data = self.query(
                f'contributionsCollection(from:"{y}-01-01T00:00:00Z",to:"{end}")'
                "{ contributionCalendar { weeks { contributionDays { date contributionCount } } } }"
            )
            previous = len(days)
            for week in data["contributionsCollection"]["contributionCalendar"]["weeks"]:
                for day in week["contributionDays"]:
                    if day["date"].startswith(str(y)) and day["date"] <= str(today):
                        days[day["date"]] = day["contributionCount"]
            if previous == len(days):
                raise ValueError(f"Missing contribution history for {y}")
        favorites = Counter()
        for item in viewer["recent"]["commitContributionsByRepository"]:
            lang = item["repository"]["primaryLanguage"]
            if lang:
                favorites[lang["name"]] += item["contributions"]["totalCount"]
        repos = self.repositories()
        originals = [r for r in repos if not r["fork"]]
        counts = Counter()
        with ThreadPoolExecutor(max_workers=6) as workers:
            for result in workers.map(self.languages, originals):
                counts.update(result)
        commits = viewer["current"]["totalCommitContributions"]
        return {
            "generated_at": now.isoformat(),
            "since": since,
            "trainer_id": viewer["databaseId"],
            "total_commits": commits,
            "total_stars": sum(r["stargazers_count"] for r in repos),
            "total_prs": viewer["pullRequests"]["totalCount"],
            "merged": viewer["merged"]["totalCount"],
            "total_issues": viewer["issues"]["totalCount"],
            "career": sum(days.values()),
            "contributions": sum(v for d, v in days.items() if d >= str(start)),
            "streak": activity(days, today),
            "history": [days.get(str(today - timedelta(days=i)), 0) for i in reversed(range(126))],
            "favorite": max(favorites, key=favorites.get, default="—"),
            "projects": sum(
                not r["archived"] and bool(r["pushed_at"]) and r["pushed_at"][:10] >= str(start)
                for r in originals
            ),
            "languages": percentages(counts, excluded_languages),
        }
