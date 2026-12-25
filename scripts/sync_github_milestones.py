#!/usr/bin/env python3
"""Create/update ChangeScope iteration milestones on GitHub.

The milestone titles, descriptions, due dates and optional Issue mapping live in
`.github/milestones.json`. The script is idempotent by milestone title; it never
prints or stores the token.

Usage (from the repository root):
    python scripts/sync_github_milestones.py
    GITHUB_TOKEN=... python scripts/sync_github_milestones.py --apply --assign-issues

Requires a GitHub token with Issues read/write permission for the target
repository (classic `repo` scope or fine-grained "Issues: Read and write").
"""
from __future__ import annotations

import argparse
import json
import os
import sys
from pathlib import Path
from typing import Any
from urllib import error, request

API_VERSION = "2022-11-28"
ROOT = Path(__file__).resolve().parents[1]
DEFAULT_CONFIG = ROOT / ".github" / "milestones.json"


def load_config(path: Path) -> dict[str, Any]:
    with path.open(encoding="utf-8") as handle:
        config = json.load(handle)
    if not config.get("repository") or "/" not in config["repository"]:
        raise ValueError("milestones.json 必须包含 owner/name 形式的 repository")
    milestones = config.get("milestones")
    if not isinstance(milestones, list) or len(milestones) < 2:
        raise ValueError("milestones.json 至少需要 2 个 Milestone")
    titles = [item.get("title") for item in milestones]
    if any(not isinstance(title, str) or not title.strip() for title in titles):
        raise ValueError("每个 Milestone 都需要非空 title")
    if len(titles) != len(set(titles)):
        raise ValueError("Milestone title 不能重复")
    return config


def api_request(method: str, url: str, token: str, payload: dict[str, Any] | None = None) -> Any:
    data = None if payload is None else json.dumps(payload).encode("utf-8")
    req = request.Request(
        url,
        data=data,
        method=method,
        headers={
            "Accept": "application/vnd.github+json",
            "Authorization": f"Bearer {token}",
            "X-GitHub-Api-Version": API_VERSION,
            "User-Agent": "ChangeScope-milestone-sync",
        },
    )
    try:
        with request.urlopen(req, timeout=30) as response:
            body = response.read().decode("utf-8")
            return json.loads(body) if body else None
    except error.HTTPError as exc:
        detail = exc.read().decode("utf-8", "replace")[:500]
        raise RuntimeError(f"GitHub API {exc.code}: {detail}") from None


def list_milestones(api_url: str, repository: str, token: str) -> list[dict[str, Any]]:
    items: list[dict[str, Any]] = []
    page = 1
    while True:
        batch = api_request(
            "GET",
            f"{api_url}/repos/{repository}/milestones?state=all&per_page=100&page={page}",
            token,
        )
        if not isinstance(batch, list):
            raise RuntimeError("GitHub 返回的 Milestone 列表格式不符合预期")
        items.extend(batch)
        if len(batch) < 100:
            return items
        page += 1


def describe(config: dict[str, Any], assign_issues: bool) -> None:
    print(f"仓库：{config['repository']}")
    for item in config["milestones"]:
        due = item.get("due_on") or "未设置"
        print(f"  [{item['key']}] {item['title']}（截止：{due}）")
        if assign_issues:
            print(f"      关联 Issue：{', '.join(f'#{n}' for n in item.get('issues', [])) or '无'}")


def ensure_milestone(
    api_url: str, repository: str, token: str, item: dict[str, Any],
    existing: list[dict[str, Any]],
) -> int:
    match = next((row for row in existing if row.get("title") == item["title"]), None)
    payload: dict[str, Any] = {
        "title": item["title"],
        "description": item.get("description", ""),
    }
    if item.get("due_on"):
        payload["due_on"] = item["due_on"]

    if match is None:
        created = api_request("POST", f"{api_url}/repos/{repository}/milestones", token, payload)
        number = int(created["number"])
        print(f"已创建 Milestone #{number}: {item['title']}")
        return number

    number = int(match["number"])
    changes = {
        key: value for key, value in payload.items()
        if match.get(key) != value
    }
    if changes:
        api_request("PATCH", f"{api_url}/repos/{repository}/milestones/{number}", token, changes)
        print(f"已更新 Milestone #{number}: {item['title']}")
    else:
        print(f"已存在且无需更新 Milestone #{number}: {item['title']}")
    return number


def assign_issues(
    api_url: str, repository: str, token: str, issues: list[int], milestone_number: int,
) -> None:
    for number in issues:
        api_request(
            "PATCH",
            f"{api_url}/repos/{repository}/issues/{number}",
            token,
            {"milestone": milestone_number},
        )
        print(f"已将 Issue #{number} 关联到 Milestone #{milestone_number}")


def main() -> int:
    parser = argparse.ArgumentParser(description="创建/更新 ChangeScope 的 GitHub Milestones")
    parser.add_argument("--config", type=Path, default=DEFAULT_CONFIG, help="Milestone 配置文件")
    parser.add_argument("--apply", action="store_true", help="真正写入 GitHub；不传时只显示计划")
    parser.add_argument("--assign-issues", action="store_true", help="同时把配置文件中的 Issue 关联到 Milestone")
    parser.add_argument("--repository", help="覆盖配置文件中的 owner/name")
    parser.add_argument("--api-url", default="https://api.github.com", help="GitHub API 根地址")
    args = parser.parse_args()

    try:
        config = load_config(args.config)
        if args.repository:
            if "/" not in args.repository:
                raise ValueError("--repository 必须是 owner/name")
            config["repository"] = args.repository
        if args.apply and not (os.environ.get("GITHUB_TOKEN") or os.environ.get("GH_TOKEN")):
            print("需要环境变量 GITHUB_TOKEN 或 GH_TOKEN 才能写入 GitHub。", file=sys.stderr)
            return 2
        if not args.apply:
            print("[dry-run] 未写入 GitHub；加 --apply 执行。")
            describe(config, args.assign_issues)
            return 0

        token = os.environ.get("GITHUB_TOKEN") or os.environ.get("GH_TOKEN") or ""
        existing = list_milestones(args.api_url, config["repository"], token)
        for item in config["milestones"]:
            number = ensure_milestone(args.api_url, config["repository"], token, item, existing)
            if args.assign_issues:
                assign_issues(args.api_url, config["repository"], token, item.get("issues", []), number)
        print("完成。请在 GitHub Milestones 页面核对日期、描述和 Issue 关联。")
        return 0
    except (OSError, ValueError, RuntimeError) as exc:
        print(f"失败：{exc}", file=sys.stderr)
        return 1


if __name__ == "__main__":
    raise SystemExit(main())
