"""单用户、本地 SQLite 原型。缓存按仓库隔离，索引快照与文件核查报告均不可覆盖。"""
from __future__ import annotations

from datetime import datetime, timezone
import hashlib
import json
from pathlib import Path
import sqlite3

from .cochange import calculate_cochanges
from .history import changed_files, git, history_window, read_commits, resolve
from .recommend import recommend


def identity(*values) -> str:
    return hashlib.sha256(json.dumps(values, ensure_ascii=True, separators=(",", ":")).encode()).hexdigest()


def repo_id(repo) -> str:
    # 一个克隆的多个 worktree 共用历史，不同克隆隔离。
    common = git(repo, "rev-parse", "--path-format=absolute", "--git-common-dir").rstrip(b"\r\n")
    return identity(str(Path(common.decode("utf-8", "surrogateescape")).resolve()))


def now() -> str:
    return datetime.now(timezone.utc).isoformat(timespec="seconds")


def connect(path: str) -> sqlite3.Connection:
    db = sqlite3.connect(path)
    db.row_factory = sqlite3.Row
    db.executescript("""
        CREATE TABLE IF NOT EXISTS commits (
            repo TEXT, sha TEXT, payload TEXT NOT NULL, PRIMARY KEY(repo, sha));
        CREATE TABLE IF NOT EXISTS snapshots (
            id TEXT PRIMARY KEY, repo TEXT NOT NULL, base TEXT NOT NULL,
            min_support INTEGER NOT NULL, created TEXT NOT NULL, payload TEXT NOT NULL);
        CREATE TABLE IF NOT EXISTS reports (
            id TEXT PRIMARY KEY, repo TEXT NOT NULL, payload TEXT NOT NULL);
    """)
    return db


def sync(db, repo, base, *, limit=300, max_files=30, min_support=2):
    if min(limit, max_files, min_support) < 1:
        raise ValueError("窗口、文件上限和最小支持次数必须为正数")
    rid, base = repo_id(repo), resolve(repo, base)
    sid = identity("history-v1", rid, base, limit, max_files, min_support)
    if db.execute("SELECT 1 FROM snapshots WHERE id=?", (sid,)).fetchone():
        return sid, 0
    window = history_window(repo, base, limit)
    cached = {}
    for sha in window:
        row = db.execute("SELECT payload FROM commits WHERE repo=? AND sha=?", (rid, sha)).fetchone()
        if row:
            cached[sha] = json.loads(row[0])
    added = read_commits(repo, [s for s in window if s not in cached])
    cached.update((c["sha"], c) for c in added)
    index = calculate_cochanges((cached[s] for s in window), max_files_per_commit=max_files,
                                min_support=min_support)
    with db:
        db.executemany("INSERT OR IGNORE INTO commits VALUES(?,?,?)",
                       ((rid, c["sha"], json.dumps(c)) for c in added))
        db.execute("INSERT OR IGNORE INTO snapshots VALUES(?,?,?,?,?,?)",
                   (sid, rid, base, min_support, now(), json.dumps(index)))
    return sid, len(added)


def analyze(db, repo, pr, head, snapshot, *, top=5, min_score=0.0):
    if pr < 1:
        raise ValueError("PR 编号必须为正数")
    rid = repo_id(repo)
    row = db.execute("SELECT * FROM snapshots WHERE id=? AND repo=?", (snapshot, rid)).fetchone()
    if row is None:
        raise ValueError("本仓库没有这个索引快照，请先同步")
    base, head = row["base"], resolve(repo, head)
    rule = identity("file-review-v1", top, float(min_score), row["min_support"])
    report_id = identity(rid, pr, head, base, snapshot, rule)
    existing = db.execute("SELECT payload FROM reports WHERE id=?", (report_id,)).fetchone()
    if existing:
        return json.loads(existing[0])
    index = json.loads(row["payload"])
    paths = changed_files(repo, base, head)
    analysis = recommend(index, paths, top=top, min_score=min_score, min_support=row["min_support"])
    evidence = {s for r in analysis["candidates"] for e in r["sources"] for s in e["commits"]}
    report = {"id": report_id, "pr": pr, "head_sha": head, "base_sha": base,
              "snapshot_id": snapshot, "snapshot_time": row["created"], "rule_version": rule,
              "top": top, "min_score": min_score, "min_support": row["min_support"],
              "created": now(), "analysis": analysis,
              "commit_times": {s: index["commit_times"][s] for s in sorted(evidence)}}
    with db:
        db.execute("INSERT OR IGNORE INTO reports VALUES(?,?,?)", (report_id, rid, json.dumps(report)))
    return load_report(db, report_id)


def load_report(db, report_id):
    row = db.execute("SELECT payload FROM reports WHERE id=?", (report_id,)).fetchone()
    if not row:
        raise ValueError("找不到本地报告")
    return json.loads(row[0])


def freshness(db, report_id, repo, base, head):
    report = load_report(db, report_id)
    if not db.execute("SELECT 1 FROM reports WHERE id=? AND repo=?", (report_id, repo_id(repo))).fetchone():
        raise ValueError("报告不属于这个本地仓库")
    return [name for name, ref in [("base_sha", base), ("head_sha", head)]
            if report[name] != resolve(repo, ref)]
