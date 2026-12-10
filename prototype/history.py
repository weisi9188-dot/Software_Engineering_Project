"""在本地读取 Git 对象。路径按 NUL 分隔，提交时间来自 Git 元数据。"""
from __future__ import annotations

from pathlib import Path
import subprocess


def git(repo: str | Path, *args: str) -> bytes:
    return subprocess.run(["git", "-C", str(repo), *args], check=True,
                          capture_output=True).stdout


def resolve(repo: str | Path, ref: str) -> str:
    return git(repo, "rev-parse", "--verify", "--end-of-options",
               f"{ref}^{{commit}}").decode("ascii").strip()


def collect_git_history(repo: str | Path, *, limit: int = 300, ref: str = "HEAD") -> list[dict]:
    """固定版本，读取非合并提交。每个提交用额外的 NUL 标记，文件名原样保留。"""
    if limit < 1:
        raise ValueError("提交窗口必须为正数")
    tip = resolve(repo, ref)
    raw = git(repo, "log", "--no-merges", "--no-color", "--no-ext-diff",
              f"-n{limit}", "--format=%x00%H %ct", "--name-only", "-z",
              "--diff-filter=ACMR", tip, "--")
    return parse_history(raw)


def history_window(repo: str | Path, tip: str, limit: int) -> list[str]:
    if limit < 1:
        raise ValueError("提交窗口必须为正数")
    return git(repo, "log", "--no-merges", f"-n{limit}", "--format=%H",
               "--diff-filter=ACMR", tip, "--").decode("ascii").splitlines()


def read_commits(repo: str | Path, shas: list[str]) -> list[dict]:
    if not shas:
        return []
    raw = subprocess.run(["git", "-C", str(repo), "log", "--no-walk=unsorted",
                          "--format=%x00%H %ct", "--name-only", "-z", "--no-color",
                          "--no-ext-diff", "--diff-filter=ACMR", "--stdin"],
                         input="\n".join(shas).encode("ascii") + b"\n",
                         capture_output=True, check=True).stdout
    return parse_history(raw)


def parse_history(raw: bytes) -> list[dict]:
    if not raw:
        return []
    commits = []
    for record in raw.removeprefix(b"\0").removesuffix(b"\0").split(b"\0\0"):
        header, *paths = record.split(b"\0")
        sha, timestamp = header.decode("ascii").split()
        if paths:  # Git 在提交头和首个路径之间额外写入一个换行。
            paths[0] = paths[0].removeprefix(b"\n")
        commits.append({"sha": sha, "time": int(timestamp),
                        "files": [p.decode("utf-8", "surrogateescape") for p in paths if p]})
    return commits


def changed_files(repo: str | Path, base: str, head: str) -> list[str]:
    """与 PR 的三点比较一致。将重命名的旧、新路径都归为已涉及路径。"""
    left, right = resolve(repo, base), resolve(repo, head)
    raw = git(repo, "diff", "--no-ext-diff", "--no-renames", "--name-only", "-z",
              f"{left}...{right}", "--")
    return [p.decode("utf-8", "surrogateescape") for p in raw.split(b"\0") if p]
