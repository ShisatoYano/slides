#!/usr/bin/env python3
"""リポジトリの月ごとの累計(スター・フォーク・コントリビューター)を data/repo_stats.json に書く。

使い方(リポジトリ直下から): python3 decks/public/2026-12-11-gotanda-sre/scripts/fetch_repo_stats.py
"""

import argparse
import json
import subprocess
import sys
import tempfile
from collections.abc import Callable
from datetime import date
from pathlib import Path

REPO = "ShisatoYano/AutonomousVehicleControlBeginnersGuide"
AS_OF = date(2026, 12, 10)
OUT = Path(__file__).resolve().parent.parent / "data" / "repo_stats.json"
PER_PAGE = 100
DEFAULT_CACHE = Path(tempfile.gettempdir()) / "fetch_repo_stats"


def gh(path: str, jq: str, accept: str | None = None) -> list[str]:
    cmd = ["gh", "api", path, "--jq", jq]
    if accept:
        cmd[2:2] = ["-H", f"Accept: {accept}"]
    result = subprocess.run(cmd, capture_output=True, text=True)
    if result.returncode != 0:
        sys.exit(f"gh が失敗しました: {' '.join(cmd)}\n{result.stderr.strip()}")
    return [line for line in result.stdout.splitlines() if line]


# --paginate を1回呼ぶ形では進み具合を出せないので、1ページずつ取る
def gh_pages(label: str, path: str, jq: str, accept: str | None = None) -> list[str]:
    lines: list[str] = []
    page = 1
    while True:
        got = gh(f"{path}?per_page={PER_PAGE}&page={page}", jq, accept)
        lines += got
        print(f"  {label}: {page}ページ目 累計{len(lines)}件", flush=True)
        if len(got) < PER_PAGE:
            return lines
        page += 1


def stage(cache: Path, name: str, label: str, get: Callable[[], list[str]]) -> list[str]:
    path = cache / f"{name}.json"
    if path.exists():
        data = json.loads(path.read_text())
        print(f"{label}: キャッシュを使う({path}、{len(data)}件)", flush=True)
        return data
    print(f"{label}: 取得中", flush=True)
    data = get()
    path.write_text(json.dumps(data))
    print(f"{label}: {len(data)}件を {path} に保存", flush=True)
    return data


def first_commit_dates() -> list[str]:
    # select で落とすとページの件数が減って終端の判定が狂うため、author が null でも行を出す
    rows = gh_pages(
        "コミット",
        f"repos/{REPO}/commits",
        '.[] | [(.author.login // ""), (.author.type // ""), .commit.author.date] | @tsv',
    )
    first: dict[str, str] = {}
    for row in rows:
        login, kind, when = row.split("\t")
        # author が null のコミットは人を特定できないので数えない
        if not login or kind == "Bot" or login.endswith("[bot]"):
            continue
        if login not in first or when < first[login]:
            first[login] = when
    # キャッシュにもログインを残さないよう、日付だけにする
    return list(first.values())


def fetch(cache: Path) -> dict:
    cache.mkdir(parents=True, exist_ok=True)
    created = stage(cache, "created", "[1/4] リポジトリ作成日", lambda: gh(f"repos/{REPO}", ".created_at"))
    stars = stage(
        cache, "stars", "[2/4] スター",
        lambda: gh_pages("スター", f"repos/{REPO}/stargazers", ".[].starred_at",
                         accept="application/vnd.github.star+json"),
    )
    forks = stage(cache, "forks", "[3/4] フォーク",
                  lambda: gh_pages("フォーク", f"repos/{REPO}/forks", ".[].created_at"))
    contributors = stage(cache, "contributors", "[4/4] コントリビューター", first_commit_dates)
    return {"created": created[0], "stars": stars, "forks": forks, "contributors": contributors}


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
    parser.add_argument("--cache-dir", type=Path, default=DEFAULT_CACHE,
                        help=f"段階ごとの取得結果の置き場(既定: {DEFAULT_CACHE})。取り直すときは消す")
    args = parser.parse_args()

    raw = json.loads(args.raw.read_text()) if args.raw else fetch(args.cache_dir)
    stats = aggregate(raw)
    OUT.parent.mkdir(exist_ok=True)
    OUT.write_text(json.dumps(stats, ensure_ascii=False, indent=2) + "\n")
    print(
        f"{OUT}: {stats['asOf']}時点 スター {stats['stars'][-1]:,} / "
        f"フォーク {stats['forks'][-1]:,} / コントリビューター {stats['contributors'][-1]}人"
    )


if __name__ == "__main__":
    main()
