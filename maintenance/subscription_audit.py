"""Read-only checks for public subscription paths. Never publish or change rules."""
import concurrent.futures
from datetime import datetime, timezone
import json
import os
from pathlib import Path, PurePosixPath
import re
import sys
import time
from urllib.error import HTTPError, URLError
from urllib.parse import quote
from urllib.request import Request, urlopen

REGISTRY = Path(__file__).with_name("subscription-registry.json")
RAW = "https://raw.githubusercontent.com"
API = "https://api.github.com"
MAX_SIZE = 8 * 1024 * 1024
NAME = re.compile(r"[A-Za-z0-9_.-]+\Z")


def load_registry(path=REGISTRY):
    data = json.loads(Path(path).read_text(encoding="utf-8"))
    if data["version"] != 1 or not NAME.fullmatch(data["owner"]):
        raise ValueError("Invalid registry")
    seen = set()
    entries = []
    for group in data["groups"]:
        repo, branch = group["repository"], group["branch"]
        if not NAME.fullmatch(repo) or not NAME.fullmatch(branch):
            raise ValueError("Invalid repository or branch")
        for path in group["paths"]:
            parts = path.split("/")
            if any(not NAME.fullmatch(part) or part in (".", "..") for part in parts):
                raise ValueError("Invalid public path: " + path)
            key = (repo, branch, path)
            if key in seen:
                raise ValueError("Duplicate path: " + "/".join(key))
            seen.add(key)
            entries.append(key)
    if not entries:
        raise ValueError("Empty registry")
    return data, entries


def raw_url(owner, entry):
    return RAW + "/" + "/".join(quote(part, safe="/") for part in (owner, *entry))


def download(url, timeout=15):
    for attempt in range(3):
        try:
            request = Request(url, headers={
                "User-Agent": "public-subscription-audit/1.0",
                "Cache-Control": "no-cache",
                "Accept": "application/vnd.github+json" if url.startswith(API) else "*/*",
            })
            with urlopen(request, timeout=timeout) as response:
                if response.status != 200:
                    raise ValueError("Unexpected HTTP status " + str(response.status))
                content = response.read(MAX_SIZE + 1)
                if len(content) > MAX_SIZE:
                    raise ValueError("File exceeds audit size limit")
                return content
        except (HTTPError, URLError, TimeoutError, OSError) as exc:
            if attempt == 2:
                raise
            time.sleep(2 ** attempt)


def validate_payload(path, content):
    if not content:
        raise ValueError("Empty file")
    if path.endswith(".png"):
        if not content.startswith(b"\x89PNG\r\n\x1a\n"):
            raise ValueError("Invalid PNG header")
        return
    text = content.decode("utf-8-sig")
    if not text.strip():
        raise ValueError("Blank file")
    lower = text.lstrip().lower()
    if not path.endswith(".html") and (lower.startswith("<!doctype html") or lower.startswith("<html")):
        raise ValueError("Unexpected HTML page")
    if path.endswith((".sgmodule", ".srmodule")) and "[Rule]" not in text:
        raise ValueError("Module missing [Rule]")
    if path.endswith(".stoverride") and not any(
        line.startswith(key + ":") for line in text.splitlines()
        for key in ("rules", "rule-providers", "proxy-groups", "http", "script", "tiles")
    ):
        raise ValueError("Override missing recognized section")
    if path.endswith(".svg") and "<svg" not in text:
        raise ValueError("Invalid SVG")
    if path.endswith(".list") and not any(
        line.strip() and not line.lstrip().startswith("#") for line in text.splitlines()
    ):
        raise ValueError("List has no rules")


def check_entry(owner, entry):
    try:
        data = download(raw_url(owner, entry))
        validate_payload(entry[2], data)
        return entry, len(data), None
    except (ValueError, UnicodeError, HTTPError, URLError, TimeoutError, OSError) as exc:
        return entry, 0, str(exc).replace("\n", " ")[:180]


def workflow_summary(owner, workflow, now):
    repo = workflow["repository"]
    file = workflow["file"]
    if not NAME.fullmatch(repo) or not NAME.fullmatch(file):
        raise ValueError("Invalid workflow registry")
    base = API + "/repos/" + quote(owner) + "/" + quote(repo)
    link = "https://github.com/" + owner + "/" + repo + "/actions/workflows/" + file
    try:
        status = json.loads(download(base + "/actions/workflows/" + quote(file)))
        runs = json.loads(download(base + "/actions/workflows/" + quote(file) + "/runs?per_page=10"))["workflow_runs"]
        runs = [run for run in runs if run.get("name") == workflow["name"]]
        completed = [run for run in runs if run.get("status") == "completed"]
        last = completed[0] if completed else {}
        successful = next((run for run in completed if run.get("conclusion") == "success"), None)
        age = None
        if successful:
            date = datetime.fromisoformat(successful["updated_at"].replace("Z", "+00:00"))
            age = max(0, (now - date).total_seconds() / 3600)
        # Scheduled jobs can be delayed. Report rather than block publishing.
        stale = age is None or age > max(12, 2 * workflow["interval_hours"])
        warning = status.get("state") != "active" or last.get("conclusion") != "success" or stale
        detail = "最新完成: " + str(last.get("conclusion", "无"))
        detail += "；最近成功: " + ("未知" if age is None else f"{age:.1f} 小时前")
        if status.get("state") != "active":
            detail += "；状态: " + str(status.get("state"))
        return link, ("⚠️ " if warning else "✅ ") + detail
    except (ValueError, KeyError, HTTPError, URLError, TimeoutError, OSError) as exc:
        return link, "⚠️ 无法取得 Actions 状态: " + str(exc).replace("\n", " ")[:120]


def audit():
    data, entries = load_registry()
    owner = data["owner"]
    with concurrent.futures.ThreadPoolExecutor(max_workers=8) as pool:
        rows = list(pool.map(lambda entry: check_entry(owner, entry), entries))
    failure = [row for row in rows if row[2]]
    lines = ["# 旧订阅链接巡检", "",
             f"通过 **{len(rows)-len(failure)} / {len(rows)}** 个公开路径。只读检查，无订阅写入。", "",
             "| 仓库 / 分支 | 通过 | 总数 |", "| --- | ---: | ---: |"]
    for group in data["groups"]:
        key = (group["repository"], group["branch"])
        own = [row for row in rows if row[0][:2] == key]
        lines.append(f"| {' / '.join(key)} | {sum(not row[2] for row in own)} | {len(own)} |")
    if failure:
        lines += ["", "## 需要修复的链接", ""]
        for entry, _, error in failure:
            lines.append(f"- [{'/'.join(entry)}]({raw_url(owner, entry)}): {error}")
    lines += ["", "## 同步工作流（只读状态）", "",
              "GitHub 定时运行可能延迟；状态警告不改变规则。", ""]
    now = datetime.now(timezone.utc)
    with concurrent.futures.ThreadPoolExecutor(max_workers=4) as pool:
        states = list(pool.map(lambda workflow: workflow_summary(owner, workflow, now), data["workflows"]))
    for workflow, (link, detail) in zip(data["workflows"], states):
        lines.append(f"- [{workflow['repository']}]({link}) · {workflow['interval_hours']} 小时计划 · {detail}")
    report = "\n".join(lines) + "\n"
    print(report)
    if os.environ.get("GITHUB_STEP_SUMMARY"):
        with open(os.environ["GITHUB_STEP_SUMMARY"], "a", encoding="utf-8") as summary:
            summary.write(report)
    return int(bool(failure))


if __name__ == "__main__":
    sys.exit(audit())
