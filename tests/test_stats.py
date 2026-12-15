import unittest
from datetime import date
from unittest.mock import Mock, patch

from github_stats import GitHubStats, activity, percentages
from network import fetch


class Stats(unittest.TestCase):
    def test_filtered_denominator(self):
        self.assertEqual(percentages({"CSS": 20, "A": 3, "B": 1}, [" css "], 1), [("A", 75)])
        self.assertEqual(percentages({"A": 0}), [])

    def test_streak(self):
        self.assertEqual(activity({"2024-12-31": 1, "2024-12-30": 2}, date(2025, 1, 1)), 2)

    def test_owner(self):
        client = GitHubStats("a", "test")
        with (
            patch.object(client, "query", return_value={"login": "b"}),
            self.assertRaises(ValueError),
        ):
            client.get_all_stats()

    @patch("network.time.sleep")
    @patch("network.requests.request")
    def test_retry(self, request, sleep):
        request.side_effect = [Mock(status_code=503), Mock(status_code=200)]
        self.assertEqual(fetch("url").status_code, 200)
        sleep.assert_called_once_with(1)

    def test_aggregation(self):
        from datetime import UTC, datetime

        now = datetime.now(UTC)
        viewer = {
            "login": "A",
            "databaseId": 123456,
            "createdAt": now.isoformat(),
            "pullRequests": {"totalCount": 5},
            "issues": {"totalCount": 3},
            "merged": {"totalCount": 2},
            "current": {"totalCommitContributions": 7, "restrictedContributionsCount": 99},
            "recent": {
                "commitContributionsByRepository": [
                    {
                        "repository": {"primaryLanguage": {"name": "Python"}},
                        "contributions": {"totalCount": 7},
                    }
                ]
            },
        }
        calendar = {
            "contributionsCollection": {
                "contributionCalendar": {
                    "weeks": [
                        {"contributionDays": [{"date": str(now.date()), "contributionCount": 9}]}
                    ]
                }
            }
        }
        client = GitHubStats("a", "test")
        client.query = Mock(side_effect=[viewer, calendar])
        client.repositories = Mock(
            return_value=[
                {
                    "fork": False,
                    "archived": False,
                    "pushed_at": now.isoformat(),
                    "stargazers_count": 2,
                },
                {"fork": True, "stargazers_count": 1},
            ]
        )
        client.languages = Mock(return_value={"Python": 100})
        stats = client.get_all_stats()
        self.assertEqual(stats["trainer_id"], 123456)
        self.assertIn("databaseId", client.query.call_args_list[0].args[0])
        self.assertIn(f"{now.year}-01-01", client.query.call_args_list[0].args[0])
        self.assertEqual(
            [
                stats[k]
                for k in (
                    "total_commits",
                    "career",
                    "streak",
                    "projects",
                    "favorite",
                    "merged",
                    "total_stars",
                )
            ],
            [7, 9, 1, 1, "Python", 2, 3],
        )
        client.repositories.assert_called_once()
        client.languages.assert_called_once()

    @patch("github_stats.fetch")
    def test_token_transport(self, fetch):
        client = GitHubStats("trainer", "test")
        fetch.return_value.json.return_value = {"data": {"viewer": {"login": "trainer"}}}
        self.assertEqual(client.query("login"), {"login": "trainer"})
        fetch.assert_called_once_with(
            "https://api.github.com/graphql",
            headers={"Authorization": "Bearer test"},
            json={"query": "query { viewer { login } }"},
        )
        fetch.return_value.json.side_effect = [[{}] * 100, [{}]]
        self.assertEqual(len(client.repositories()), 101)
        self.assertEqual(fetch.call_args.kwargs["params"]["page"], 2)
        fetch.side_effect = OSError("missing language data")
        with self.assertRaises(OSError):
            client.languages({"full_name": "trainer/repo"})
