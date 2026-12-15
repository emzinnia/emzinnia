"""One retry policy for read-only requests, including GraphQL queries."""

import time

import requests


def fetch(url, **kwargs):
    for attempt in range(4):
        try:
            response = requests.request(
                "POST" if "json" in kwargs else "GET", url, timeout=30, **kwargs
            )
            if response.status_code not in {429, 500, 502, 503, 504} or attempt == 3:
                response.raise_for_status()
                return response
        except (requests.ConnectionError, requests.Timeout):
            if attempt == 3:
                raise
        time.sleep(2**attempt)
