#!/usr/bin/env python3
"""リポジトリの月ごとの累計(スター・フォーク・コントリビューター)を data/repo_stats.json に書く。

使い方(リポジトリ直下から): python3 decks/public/2026-12-11-gotanda-sre/scripts/fetch_repo_stats.py
"""

import argparse
import json
import subprocess
from datetime import date
from pathlib import Path

REPO = "ShisatoYano/AutonomousVehicleControlBeginnersGuide"
AS_OF = date(2026, 12, 10)
OUT = Path(__file__).resolve().parent.parent / "data" / "repo_stats.json"


def gh_lines(path: str, jq: str, accept: str | None = None) -> list[str]:
    cmd = ["gh", "api", "--paginate", path, "--jq", jq]
    if accept:
        cmd[2:2] = ["-H", f"Accept: {accept}"]
    out = subprocess.run(cmd, check=True, capture_output=True, text=True).stdout
    return [line for line in out.splitlines() if line]


def fetch() -> dict:
    created = gh_lines(f"repos/{REPO}", ".created_at")[0]
    stars = gh_lines(
        f"repos/{REPO}/stargazers?per_page=100",
        ".[].starred_at",
        accept="application/vnd.github.star+json",
    )
    forks = gh_lines(f"repos/{REPO}/forks?per_page=100", ".[].created_at")
    # GitHub アカウントに紐づかないコミット(author が null)は人を特定できないので数えない
    commits = gh_lines(
        f"repos/{REPO}/commits?per_page=100",
        '.[] | select(.author != null) | [.author.login, .author.type, .commit.author.date] | @tsv',
    )
    first_commit: dict[str, str] = {}
    for line in commits:
        login, kind, when = line.split("\t")
        if kind == "Bot" or login.endswith("[bot]"):
            continue
        if login not in first_commit or when < first_commit[login]:
            first_commit[login] = when
    return {
        "created": created,
        "stars": stars,
        "forks": forks,
        "contributors": list(first_commit.values()),
    }


def months_between(start: date, end: date) -> list[str]:
    months, y, m = [], start.year, start.month
    while (y, m) <= (end.year, end.month):
        months.append(f"{y:04d}-{m:02d}")
        y, m = (y + 1, 1) if m == 12 else (y, m + 1)
    return months


def cumulative(dates: list[str], months: list[str]) -> list[int]:
    cutoff = AS_OF.isoformat()
    kept = sorted(d[:7] for d in dates if d[:10] <= cutoff)
    counts, i = [], 0
    for month in months:
        while i < len(kept) and kept[i] <= month:
            i += 1
        counts.append(i)
    return counts


def aggregate(raw: dict) -> dict:
    months = months_between(date.fromisoformat(raw["created"][:10]), AS_OF)
    keys = ("stars", "forks", "contributors")
    series = {k: cumulative(raw[k], months) for k in keys}
    return {
        "asOf": AS_OF.isoformat(),
        "months": months,
        **series,
    }


def main() -> None:
    parser = argparse.ArgumentParser(description="リポジトリの月ごとの累計を作る")
    parser.add_argument("--raw", type=Path, help="取得済みの生データ(JSON)を使い、API を呼ばない")
    args = parser.parse_args()

    raw = json.loads(args.raw.read_text()) if args.raw else fetch()
    stats = aggregate(raw)
    OUT.parent.mkdir(exist_ok=True)
    OUT.write_text(json.dumps(stats, ensure_ascii=False, indent=2) + "\n")
    print(
        f"{OUT}: {stats['asOf']}時点 スター {stats['stars'][-1]:,} / "
        f"フォーク {stats['forks'][-1]:,} / コントリビューター {stats['contributors'][-1]}人"
    )


if __name__ == "__main__":
    main()
