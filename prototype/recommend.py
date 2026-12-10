"""PR 修改范围之外的关联文件，按最强单条关系排序，保留所有来源。"""
from __future__ import annotations

import re


def recommend(index: dict, changed: list[str], *, top: int = 5, min_score: float = 0.0,
              min_support: int = 2) -> dict:
    if top < 1 or not 0 <= min_score <= 1 or min_support < 1:
        raise ValueError("top、min_support 必须为正数，min_score 应在 0 到 1 之间")
    changed_set = set(changed)
    if any(not isinstance(p, str) or not p for p in changed_set):
        raise ValueError("修改路径必须是非空字符串")
    groups: dict[str, list] = {}
    for row in index["relations"]:
        if (row["source"] in changed_set and row["target"] not in changed_set
                and row["support"] >= min_support
                and row["support"] / row["source_change_count"] >= min_score):
            groups.setdefault(row["target"], []).append(row)
    def rank(row):
        return (-row["support"] / row["source_change_count"], -row["support"])
    items = []
    for target, sources in groups.items():
        sources.sort(key=lambda r: (*rank(r), r["source"]))
        items.append({"target": target, "sources": sources})
    items.sort(key=lambda item: (*rank(item["sources"][0]), item["target"]))
    low_history = sorted(p for p in changed_set if index["file_counts"].get(p, 0) < min_support)
    if not changed_set:
        status = "no_changes"
    elif len(low_history) == len(changed_set):
        status = "insufficient_history"
    else:
        status = "ok" if items else "no_match"
    return {"status": status, "changed_files": sorted(changed_set),
            "low_history": low_history, "candidates": items[:top]}


def evidence_ref(sha: str, github_repo: str | None) -> str:
    if github_repo and not re.fullmatch(r"[\w.-]+/[\w.-]+", github_repo, re.ASCII):
        raise ValueError("GitHub 仓库名须为 owner/name")
    if github_repo and re.fullmatch(r"(?:[a-fA-F0-9]{40}|[a-fA-F0-9]{64})", sha):
        return f"https://github.com/{github_repo}/commit/{sha}"
    return sha


def display(report: dict, github_repo: str | None = None) -> None:
    evidence_ref("", github_repo)
    status = {"ok": "有历史依据的待检查文件", "no_changes": "本次没有文件变更",
              "insufficient_history": "历史证据不足", "no_match": "没有符合阈值的关联"}
    print(status[report["status"]])
    if report["low_history"]:
        print("历史样本不足的修改文件：" + "、".join(report["low_history"]))
    for item in report["candidates"]:
        print(f"建议检查 {item['target']}")
        for source in item["sources"]:
            print(f"  根据 {source['source']}：共同修改 {source['support']}/{source['source_change_count']} 次")
            print("  证据：" + " ".join(evidence_ref(s, github_repo) for s in source["commits"]))
