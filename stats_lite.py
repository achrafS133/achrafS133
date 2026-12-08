"""
Lightweight stats updater for profile SVG cards.
Skips heavy LOC/cache scanning (today.py). Works with a PAT that can read your public profile + repos.
"""
import datetime
import os

import requests
from dateutil import relativedelta
from lxml import etree

USER_NAME = (os.environ.get("USER_NAME") or "achrafS133").strip()
TOKEN = (
    os.environ.get("ACCESS_TOKEN", "").strip()
    or os.environ.get("GITHUB_TOKEN", "").strip()
)

HEADERS = {
    "Accept": "application/vnd.github+json",
    "User-Agent": "achrafS133-profile-stats",
}
if TOKEN:
    HEADERS["Authorization"] = f"Bearer {TOKEN}"


def gql(query: str, variables: dict | None = None, *, strict: bool = True) -> dict:
    resp = requests.post(
        "https://api.github.com/graphql",
        json={"query": query, "variables": variables or {}},
        headers=HEADERS,
        timeout=60,
    )
    if resp.status_code != 200:
        if strict:
            raise SystemExit(f"GraphQL HTTP {resp.status_code}: {resp.text[:500]}")
        return {}
    payload = resp.json()
    if payload.get("errors"):
        if strict:
            raise SystemExit(f"GraphQL errors: {payload['errors']}")
        return payload.get("data") or {}
    return payload["data"]


def contributions_in_window(login: str, start: str, end: str) -> int:
    data = gql(
        """
        query ($login: String!, $from: DateTime!, $to: DateTime!) {
          user(login: $login) {
            contributionsCollection(from: $from, to: $to) {
              contributionCalendar { totalContributions }
            }
          }
        }
        """,
        {"login": login, "from": start, "to": end},
    )
    return int(
        data["user"]["contributionsCollection"]["contributionCalendar"][
            "totalContributions"
        ]
    )


def total_contributions_all_time(login: str, created_at: str) -> int:
    """GitHub GraphQL allows at most ~1 year per contributionsCollection query."""
    start = datetime.datetime.fromisoformat(created_at.replace("Z", "+00:00"))
    end = datetime.datetime.now(datetime.timezone.utc)
    total = 0
    window_start = start
    max_span = datetime.timedelta(days=364)

    while window_start < end:
        window_end = min(window_start + max_span, end)
        total += contributions_in_window(
            login,
            window_start.strftime("%Y-%m-%dT%H:%M:%SZ"),
            window_end.strftime("%Y-%m-%dT%H:%M:%SZ"),
        )
        if window_end >= end:
            break
        window_start = window_end + datetime.timedelta(seconds=1)

    return total


def followers(login: str) -> int:
    data = gql(
        """
        query ($login: String!) {
          user(login: $login) { followers { totalCount } }
        }
        """,
        {"login": login},
    )
    return int(data["user"]["followers"]["totalCount"])


def repo_counts(login: str) -> tuple[int, int, int | str]:
    data = gql(
        """
        query ($login: String!) {
          user(login: $login) {
            owned: repositories(ownerAffiliations: OWNER) { totalCount }
            contributed: repositories(
              ownerAffiliations: [OWNER, COLLABORATOR, ORGANIZATION_MEMBER]
            ) { totalCount }
          }
        }
        """,
        {"login": login},
    )
    user = data["user"]
    owned = int(user["owned"]["totalCount"])
    contributed = int(user["contributed"]["totalCount"])
    stars = sum_owned_stars(login)
    return owned, contributed, stars


def sum_owned_stars(login: str) -> int | str:
    """Sum stargazerCount on owned repos. Fine-grained PATs may only see some repos."""
    total = 0
    cursor = None
    pages = 0
    while pages < 20:
        data = gql(
            """
            query ($login: String!, $after: String) {
              user(login: $login) {
                repositories(ownerAffiliations: OWNER, first: 50, after: $after) {
                  nodes { stargazerCount }
                  pageInfo { hasNextPage endCursor }
                }
              }
            }
            """,
            {"login": login, "after": cursor},
            strict=False,
        )
        repos = (data.get("user") or {}).get("repositories")
        if not repos:
            break
        nodes = repos.get("nodes") or []
        for node in nodes:
            if node and node.get("stargazerCount") is not None:
                total += int(node["stargazerCount"])
        page_info = repos.get("pageInfo") or {}
        if not page_info.get("hasNextPage"):
            return total
        cursor = page_info.get("endCursor")
        pages += 1
    return total if pages > 0 else "—"


def find_and_replace(root, element_id: str, new_text: str) -> None:
    element = root.find(f".//*[@id='{element_id}']")
    if element is not None:
        element.text = new_text


def justify(root, element_id: str, new_text: str, length: int = 0) -> None:
    if isinstance(new_text, int):
        new_text = f"{new_text:,}"
    new_text = str(new_text)
    find_and_replace(root, element_id, new_text)
    just_len = max(0, length - len(new_text))
    dots = "" if just_len <= 2 else " " + ("." * just_len) + " "
    if just_len == 1:
        dots = " "
    if just_len == 2:
        dots = ". "
    find_and_replace(root, f"{element_id}_dots", dots)


def format_age(birthday: datetime.datetime) -> str:
    diff = relativedelta.relativedelta(datetime.datetime.now(), birthday)
    return (
        f"{diff.years} yrs, {diff.months} mo, {diff.days} d"
    )


def write_svg(path: str, metrics: dict) -> None:
    tree = etree.parse(path)
    root = tree.getroot()
    if metrics.get("age"):
        justify(root, "age_data", metrics["age"], 22)
    justify(root, "commit_data", metrics["commits"], 22)
    justify(root, "star_data", metrics["stars"], 14)
    justify(root, "repo_data", metrics["repos"], 6)
    justify(root, "contrib_data", metrics["contributed"])
    justify(root, "follower_data", metrics["followers"], 10)
    justify(root, "loc_data", metrics["loc_total"], 9)
    justify(root, "loc_add", metrics["loc_add"])
    justify(root, "loc_del", metrics["loc_del"], 7)
    find_and_replace(
        root, "last_updated", datetime.datetime.now().strftime("%Y-%m-%d %H:%M:%S UTC")
    )
    tree.write(path, encoding="utf-8", xml_declaration=True)


def public_metrics(login: str) -> dict:
    """No PAT: public REST + contribution API (for local refresh and CI fallback)."""
    user = requests.get(f"https://api.github.com/users/{login}", headers=HEADERS, timeout=60).json()
    owned = int(user.get("public_repos", 0))
    followers_count = int(user.get("followers", 0))
    created = user.get("created_at", "2023-11-08T19:47:33Z")
    start_year = int(created[:4])

    stars = 0
    page = 1
    while page <= 10:
        resp = requests.get(
            f"https://api.github.com/users/{login}/repos",
            params={"per_page": 100, "page": page, "type": "owner"},
            headers=HEADERS,
            timeout=60,
        )
        batch = resp.json()
        if not isinstance(batch, list) or not batch:
            break
        stars += sum(int(r.get("stargazers_count", 0)) for r in batch)
        if len(batch) < 100:
            break
        page += 1

    commits = 0
    end_year = datetime.datetime.now().year
    for year in range(start_year, end_year + 1):
        payload = requests.get(
            f"https://github-contributions-api.jogruber.de/v4/{login}?y={year}",
            timeout=60,
        ).json()
        total = payload.get("total") or {}
        commits += int(total.get(str(year), total.get("lastYear", 0)))

    bday_env = os.environ.get("BIRTHDAY", "")
    age = "—"
    if bday_env:
        try:
            birthday = datetime.datetime.fromisoformat(bday_env)
            age = format_age(birthday)
        except ValueError:
            pass

    return {
        "age": age,
        "commits": commits,
        "stars": stars,
        "repos": owned,
        "contributed": owned,
        "followers": followers_count,
        "loc_total": "—",
        "loc_add": "—",
        "loc_del": "—",
    }


def main() -> None:
    def apply(metrics: dict, label: str) -> None:
        for name in ("dark_mode.svg", "light_mode.svg"):
            write_svg(name, metrics)
        print(f"Updated SVG metrics ({label}):", metrics)

    if not TOKEN:
        apply(public_metrics(USER_NAME), "public API")
        return

    try:
        acc = gql(
            """
            query ($login: String!) { user(login: $login) { createdAt } }
            """,
            {"login": USER_NAME},
        )["user"]["createdAt"]

        commits = total_contributions_all_time(USER_NAME, acc)
        owned, contributed, stars = repo_counts(USER_NAME)
        fol = followers(USER_NAME)

        bday_env = os.environ.get("BIRTHDAY", "2000-01-01")
        try:
            birthday = datetime.datetime.fromisoformat(bday_env)
        except ValueError:
            birthday = datetime.datetime(2000, 1, 1)
        age = format_age(birthday)

        metrics = {
            "age": age,
            "commits": commits,
            "stars": stars,
            "repos": owned,
            "contributed": contributed,
            "followers": fol,
            "loc_total": "—",
            "loc_add": "—",
            "loc_del": "—",
        }
        apply(metrics, "GraphQL")
    except SystemExit:
        apply(public_metrics(USER_NAME), "public API fallback")


if __name__ == "__main__":
    main()