"""PR 修改范围之外的关联文件，按最强单条关系排序，保留所有来源。"""
from __future__ import annotations

import re
from math import sqrt

from .paths import Target, verified_targets


def wilson_lower(row: dict) -> float:
    """Wilson 95% 下界，用于与原有排序做离线对照。"""
    n, z = row["source_change_count"], 1.96
    p = row["support"] / n
    return (p + z*z/(2*n) - z*sqrt(p*(1-p)/n + z*z/(4*n*n))) / (1 + z*z/n)


def for_revision(index, changed, repo, head, **options):
    sources = set(changed)
    targets = {r["target"] for r in index["relations"] if r["source"] in sources}
    return recommend(index, changed, verified=verified_targets(repo, head, targets), **options)


def recommend(index: dict, changed: list[str], *, top: int = 5, min_score: float = 0.0,
              min_support: int = 2, verified: dict[str, Target] | None = None,
              ranking: str = "frequency") -> dict:
    if top < 1 or not 0 <= min_score <= 1 or min_support < 1:
        raise ValueError("top、min_support 必须为正数，min_score 应在 0 到 1 之间")
    changed_set = set(changed)
    if ranking not in {"frequency", "wilson"}:
        raise ValueError("未知的推荐排序")
    if any(not isinstance(p, str) or not p for p in changed_set):
        raise ValueError("修改路径必须是非空字符串")
    groups: dict[str, list] = {}
    for row in index["relations"]:
        if (row["source"] in changed_set and row["target"] not in changed_set
                and row["support"] >= min_support
                and row["support"] / row["source_change_count"] >= min_score):
            target = Target(row["target"]) if verified is None else verified.get(row["target"])
            if target is None or target.path in changed_set:
                continue
            detail = dict(row, rename_commits=list(target.renames)) if target.renames else row
            groups.setdefault(target.path, []).append(detail)
    def rank(row):
        score = (wilson_lower(row) if ranking == "wilson"
                 else row["support"] / row["source_change_count"])
        return (-score, -row["support"])
    items = []
    for target, sources in groups.items():
        sources.sort(key=lambda r: (*rank(r), r["source"], r["target"]))
        items.append({"target": target, "sources": sources})
    items.sort(key=lambda item: (*rank(item["sources"][0]), item["target"]))
    low_history = sorted(p for p in changed_set if index["file_counts"].get(p, 0) < min_support)
    if not changed_set:
        status = "no_changes"
    elif len(low_history) == len(changed_set):
        status = "insufficient_history"
    else:
        status = "ok" if items else "no_match"
    return {"status": status, "paths_verified": verified is not None, "changed_files": sorted(changed_set),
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
    if not report.get("paths_verified"):
        print("未核对固定版本的文件树。")
    if report["low_history"]:
        print("历史样本不足的修改文件：" + "、".join(report["low_history"]))
    for item in report["candidates"]:
        print(f"建议检查 {item['target']}")
        for source in item["sources"]:
            print(f"  根据 {source['source']}：共同修改 {source['support']}/{source['source_change_count']} 次")
            if source["source_change_count"] < 5:
                print(f"  仅有 {source['source_change_count']} 次源文件修改记录，比例受小样本影响。")
            if source.get("rename_commits"):
                print("  历史路径 " + source["target"] + "，改名依据：" +
                      " ".join(evidence_ref(s, github_repo) for s in source["rename_commits"]))
            print("  证据：" + " ".join(evidence_ref(s, github_repo) for s in source["commits"]))
