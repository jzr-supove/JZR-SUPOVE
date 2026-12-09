"""Replace the commit count in the generated stats card with an all-time total that includes
private repositories.

The stats card can only count public commits across all years (via commit search) or one year of
commits. GitHub's contribution data has both parts for every year:
  - totalCommitContributions: commits in repositories the token can see
  - restrictedContributionsCount: contributions in private repositories it cannot see (shown
    only when "Include private contributions on my profile" is on). GitHub gives just a count,
    so this part also includes the few private issues, PRs and reviews.
The sum per year, added up since the account was created, is what this script writes into the card.

Usage: total_commits.py <username> <stats.svg> [<stats.svg> ...]   (token in GH_TOKEN)
"""

import datetime
import json
import os
import re
import sys
import urllib.request

API = "https://api.github.com/graphql"


def graphql(query: str, token: str) -> dict:
    request = urllib.request.Request(
        API,
        data=json.dumps({"query": query}).encode(),
        headers={"Authorization": f"bearer {token}", "Content-Type": "application/json"},
    )
    with urllib.request.urlopen(request, timeout=30) as response:
        payload = json.load(response)
    if payload.get("errors"):
        sys.exit(f"GraphQL errors: {payload['errors']}")
    return payload["data"]


def total_commits(username: str, token: str) -> int:
    created = graphql(f'{{ user(login: "{username}") {{ createdAt }} }}', token)["user"]["createdAt"]
    first_year = int(created[:4])
    this_year = datetime.date.today().year
    fields = "\n".join(
        f'y{year}: contributionsCollection(from: "{year}-01-01T00:00:00Z", to: "{year}-12-31T23:59:59Z")'
        " { totalCommitContributions restrictedContributionsCount }"
        for year in range(first_year, this_year + 1)
    )
    years = graphql(f'{{ user(login: "{username}") {{ {fields} }} }}', token)["user"]
    return sum(y["totalCommitContributions"] + y["restrictedContributionsCount"] for y in years.values())


def patch_card(card_path: str, total: int) -> None:
    with open(card_path, encoding="utf-8") as f:
        svg = f.read()
    svg, value_count = re.subn(
        r'(data-testid="commits"\s*>)[^<]*(</text>)', rf"\g<1>{total:,}\g<2>", svg
    )
    svg, desc_count = re.subn(r"(Total Commits\s*:\s*)[^,<]+", rf"\g<1>{total:,}", svg)
    if value_count != 1 or desc_count != 1:
        sys.exit(f"{card_path}: unexpected card layout (value: {value_count}, desc: {desc_count})")
    with open(card_path, "w", encoding="utf-8") as f:
        f.write(svg)


def main(username: str, card_paths: list[str]) -> None:
    token = os.environ.get("GH_TOKEN")
    if not token:
        sys.exit("GH_TOKEN is not set")
    total = total_commits(username, token)
    for card_path in card_paths:
        patch_card(card_path, total)
    print(f"Total commits (public + private, all years): {total:,}")


if __name__ == "__main__":
    if len(sys.argv) < 3:
        sys.exit(__doc__)
    main(sys.argv[1], sys.argv[2:])
