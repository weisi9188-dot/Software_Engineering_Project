"""单用户、本地 SQLite 原型。缓存按仓库隔离，索引快照与文件核查报告均不可覆盖。"""
from __future__ import annotations

from datetime import datetime, timezone
import hashlib
import json
from pathlib import Path
import sqlite3

from .cochange import calculate_cochanges
from .history import changed_files, git, history_window, read_commits, resolve
from .recommend import for_revision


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
    db.execute("PRAGMA foreign_keys=ON")
    db.executescript("""
        CREATE TABLE IF NOT EXISTS commits (
            repo TEXT, sha TEXT, payload TEXT NOT NULL, PRIMARY KEY(repo, sha));
        CREATE TABLE IF NOT EXISTS snapshots (
            id TEXT PRIMARY KEY, repo TEXT NOT NULL, base TEXT NOT NULL,
            min_support INTEGER NOT NULL, created TEXT NOT NULL, payload TEXT NOT NULL);
        CREATE TABLE IF NOT EXISTS reports (
            id TEXT PRIMARY KEY, repo TEXT NOT NULL, payload TEXT NOT NULL);
        CREATE TABLE IF NOT EXISTS file_checks (
            id INTEGER PRIMARY KEY, report_id TEXT NOT NULL REFERENCES reports(id),
            path_json TEXT NOT NULL, reviewer TEXT NOT NULL, verdict TEXT NOT NULL,
            note TEXT NOT NULL, created TEXT NOT NULL);
        CREATE INDEX IF NOT EXISTS checks_by_candidate
            ON file_checks(report_id, path_json, reviewer, id);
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
    rule = identity("file-review-path-check-v2", top, float(min_score), row["min_support"])
    report_id = identity(rid, pr, head, base, snapshot, rule)
    existing = db.execute("SELECT payload FROM reports WHERE id=?", (report_id,)).fetchone()
    if existing:
        return json.loads(existing[0])
    index = json.loads(row["payload"])
    paths = changed_files(repo, base, head)
    analysis = for_revision(index, paths, repo, head, top=top, min_score=min_score,
                            min_support=row["min_support"])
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


VERDICTS = {"no-impact": "已查，无需改动", "needs-tests": "需要补测",
            "needs-change": "需要改动", "uncertain": "待确认"}


def _check_dict(row):
    return {"id": row["id"], "report_id": row["report_id"], "path": json.loads(row["path_json"]),
            "reviewer": row["reviewer"], "verdict": row["verdict"], "note": row["note"],
            "created": row["created"]}


def record_check(db, report_id, path, reviewer, verdict, note=""):
    reviewer, note = reviewer.strip(), note.strip()
    if not reviewer or verdict not in VERDICTS:
        raise ValueError("核查需要操作者和有效结论")
    report = load_report(db, report_id)
    if not report["analysis"].get("paths_verified"):
        raise ValueError("旧报告未验证路径，请重新分析后登记核查")
    if path not in {r["target"] for r in report["analysis"]["candidates"]}:
        raise ValueError("只能核查这份报告列出的候选文件")
    key = (report_id, json.dumps(path), reviewer)
    with db:
        db.execute("BEGIN IMMEDIATE")
        last = db.execute("""SELECT * FROM file_checks WHERE report_id=? AND path_json=? AND reviewer=?
                             ORDER BY id DESC LIMIT 1""", key).fetchone()
        if last and (last["verdict"], last["note"]) == (verdict, note):
            return _check_dict(last)
        cur = db.execute("""INSERT INTO file_checks(report_id,path_json,reviewer,verdict,note,created)
                            VALUES(?,?,?,?,?,?)""", (*key, verdict, note, now()))
        return _check_dict(db.execute("SELECT * FROM file_checks WHERE id=?", (cur.lastrowid,)).fetchone())


def file_checks(db, report_id, *, history=False):
    load_report(db, report_id)
    rows = [_check_dict(r) for r in db.execute(
        "SELECT * FROM file_checks WHERE report_id=? ORDER BY id", (report_id,))]
    if history:
        return rows
    latest = {(r["path"], r["reviewer"]): r for r in rows}
    return [latest[k] for k in sorted(latest)]
