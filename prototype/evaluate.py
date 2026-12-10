"""固定一次历史切分，比较共变更和热点文件在留出提交上的 Hit@K。"""
import argparse
import json
from random import Random

from .cochange import calculate_cochanges
from .history import collect_git_history, git, read_commits, resolve
from .recommend import recommend


def evaluate(repo, tip, *, train_limit=300, test_span=100, top=3, seed=42):
    if min(train_limit, test_span, top) < 1:
        raise ValueError("训练窗口、测试窗口和 top 必须为正数")
    tip = resolve(repo, tip)
    timeline = git(repo, "rev-list", "--first-parent", f"--max-count={test_span+1}", tip).decode().splitlines()
    if len(timeline) < 2:
        raise ValueError("历史不足以切分训练与测试")
    cutoff = timeline[-1]
    index = calculate_cochanges(collect_git_history(repo, ref=cutoff, limit=train_limit))
    popular = sorted(index["file_counts"], key=lambda p: (-index["file_counts"][p], p))
    test_shas = git(repo, "rev-list", "--reverse", "--first-parent", "--no-merges",
                    f"{cutoff}..{tip}").decode().splitlines()
    trials = []
    for commit in read_commits(repo, test_shas):
        files = sorted(set(commit["files"]))
        if not 2 <= len(files) <= 30:
            continue
        hidden = Random(f"{seed}/{commit['sha']}").choice(files)
        visible = [p for p in files if p != hidden]
        candidates = [r["target"] for r in recommend(index, visible, top=top)["candidates"]]
        baseline = [p for p in popular if p not in visible][:top]
        trials.append({"sha": commit["sha"], "hidden": hidden, "cochange": candidates,
                       "hot_files": baseline})
    return {"tip": tip, "train_cutoff": cutoff, "train_limit": train_limit, "test_span": test_span,
            "train_commits_counted": index["accepted_commits"], "test_non_merge_commits": len(test_shas),
            "eligible": len(trials), "top": top, "seed": seed,
            "cochange_hits": sum(t["hidden"] in t["cochange"] for t in trials),
            "hot_file_hits": sum(t["hidden"] in t["hot_files"] for t in trials),
            "empty_recommendations": sum(not t["cochange"] for t in trials), "trials": trials}


def main():
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("--repo", required=True)
    p.add_argument("--tip", required=True)
    p.add_argument("--train-limit", type=int, default=300)
    p.add_argument("--test-span", type=int, default=100)
    p.add_argument("--top", type=int, default=3)
    p.add_argument("--seed", type=int, default=42)
    p.add_argument("--details", action="store_true", help="输出逐次实验结果")
    a = p.parse_args()
    out = evaluate(a.repo, a.tip, train_limit=a.train_limit, test_span=a.test_span, top=a.top, seed=a.seed)
    if not a.details:
        del out["trials"]
    print(json.dumps(out, indent=2, ensure_ascii=True))


if __name__ == "__main__":
    main()
