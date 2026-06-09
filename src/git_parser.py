"""
Git commit history parser.
"""

import subprocess
from dataclasses import dataclass, field
from typing import List, Optional


@dataclass
class Commit:
    """A single git commit."""
    hash: str
    author: str
    date: str
    message: str
    files_changed: List[str] = field(default_factory=list)


@dataclass
class CommitStats:
    """Summary statistics for a set of commits."""
    total_commits: int = 0
    total_files_changed: int = 0
    total_insertions: int = 0
    total_deletions: int = 0
    unique_authors: List[str] = field(default_factory=list)


def run_git(repo_path, args):
    result = subprocess.run(
        ["git"] + args,
        cwd=repo_path,
        capture_output=True,
        text=True,
        encoding="utf-8",
    )
    if result.returncode != 0:
        raise RuntimeError("git command failed: {}\n{}".format(" ".join(args), result.stderr))
    return result.stdout


def parse_commits(repo_path, since, until=None):
    args = [
        "log",
        "--since={}".format(since),
        "--date=short",
        "--format=%H||%an||%ad||%s",
        "--name-only",
    ]
    if until:
        args.append("--until={}".format(until))

    raw = run_git(repo_path, args)
    return _parse_log_output(raw)


def _parse_log_output(raw):
    commits = []
    current = None

    for line in raw.splitlines():
        line = line.strip()
        if not line:
            continue

        if "||" in line:
            if current:
                commits.append(current)
            parts = line.split("||", 3)
            if len(parts) == 4:
                current = Commit(hash=parts[0], author=parts[1], date=parts[2], message=parts[3])
            else:
                current = None
        elif current and not line.startswith("\\"):
            current.files_changed.append(line)

    if current:
        commits.append(current)

    return commits


def get_commit_stats(commits, repo_path):
    stats = CommitStats()
    stats.total_commits = len(commits)
    authors = set()
    changed_files = set()

    for c in commits:
        authors.add(c.author)
        changed_files.update(c.files_changed)

    stats.unique_authors = sorted(authors)
    stats.total_files_changed = len(changed_files)

    if commits:
        try:
            first_hash = commits[-1].hash
            last_hash = commits[0].hash
            diff_stat = run_git(repo_path, ["diff", "--shortstat", "{}~1..{}".format(first_hash, last_hash)])
            for token in diff_stat.split(","):
                token = token.strip()
                if "insertion" in token:
                    stats.total_insertions = int(token.split()[0])
                elif "deletion" in token:
                    stats.total_deletions = int(token.split()[0])
        except Exception:
            pass

    return stats
