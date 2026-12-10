"""在固定提交的文件树中验证候选路径，只沿唯一、内容未变的 Git 重命名记录追溯。"""
from __future__ import annotations

from collections import Counter, defaultdict
from dataclasses import dataclass
from pathlib import Path

from .history import git, resolve

RENAME_WINDOW = 300


@dataclass(frozen=True)
class Target:
    path: str
    renames: tuple[str, ...] = ()


def _decode(path):
    return path.decode("utf-8", "surrogateescape")


def _rename_edges(repo, head):
    # 每个提交内同时统计删除端、添加端的 blob 数，放弃内容相同的多对多匹配。
    raw = git(repo, "log", "--first-parent", "--diff-merges=first-parent",
              f"-n{RENAME_WINDOW}", "--format=%x00%H", "--raw", "--no-abbrev",
              "--no-color", "--no-ext-diff", "-M100%", "-z", head, "--")
    ends, births = defaultdict(list), Counter()
    for block in raw.removeprefix(b"\0").removesuffix(b"\0").split(b"\0\0"):
        if not block:
            continue
        header, *fields = block.split(b"\0")
        sha = header.decode("ascii")
        it = iter(fields)
        added, removed, moves = Counter(), Counter(), []
        for field in it:
            if not field:
                continue
            before, after, old, new, change = field.lstrip(b"\n").split()
            src = _decode(next(it))
            dst = _decode(next(it)) if change.startswith((b"R", b"C")) else src
            if change.startswith((b"A", b"R", b"C")) or change == b"T":
                births[dst] += 1
                added[new] += 1
            if change == b"D" or change.startswith(b"R") or change == b"T":
                removed[old] += 1
                ends[src].append(None)
            if change == b"R100" and old == new and before[1:] == after:
                moves.append((src, dst, old))
        for src, dst, blob in moves:
            if added[blob] == removed[blob] == 1:
                ends[src][-1] = (dst, sha)
    return {src: events[0] for src, events in ends.items()
            if len(events) == 1 and events[0] is not None
            and births[src] <= 1 and births[events[0][0]] == 1}


def verified_targets(repo: str | Path, head: str, targets: set[str]) -> dict[str, Target]:
    if not targets:
        return {}
    head = resolve(repo, head)
    raw = git(repo, "ls-tree", "--full-tree", "-rz", head)
    live = set()
    for record in raw.split(b"\0"):
        if record:
            meta, path = record.split(b"\t", 1)
            if meta.split()[1] == b"blob":
                live.add(_decode(path))
    result = {p: Target(p) for p in targets & live}
    missing = targets - live
    if missing:
        edges = _rename_edges(repo, head)
        for historical in missing:
            seen, shas, p = set(), [], historical
            while p not in seen and p in edges:
                seen.add(p)
                p, sha = edges[p]
                shas.append(sha)
                if p in live:
                    result[historical] = Target(p, tuple(shas))
                    break
    return result
