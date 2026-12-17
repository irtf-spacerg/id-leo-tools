#!/usr/bin/env python3
"""Check the links and activity dates of data/tools/*.yaml.

Prints a Markdown report and changes nothing: the entries are updated by hand.
The "Registry check" workflow runs it every six months and opens an issue with
the report.

Usage:
    python scripts/check_registry.py > report.md

Set GITHUB_TOKEN to avoid the low rate limit of anonymous GitHub API calls.
"""
import concurrent.futures
import datetime
import json
import os
import re
import sys
import time
import urllib.error
import urllib.parse
import urllib.request
from pathlib import Path

import yaml

TOOLS_DIR = Path(__file__).resolve().parent.parent / "data" / "tools"
AGENT = "Mozilla/5.0 (compatible; registry-link-check)"
# Answers that usually mean "no automated clients", so a person has to look.
BLOCKED = {401, 403, 405, 406, 429, 503}


def fetch(url, token=None):
    """Return (status, body). The status is 0 if there was no HTTP answer."""
    req = urllib.request.Request(url, headers={"User-Agent": AGENT, "Accept": "text/html, */*"})
    if token:
        req.add_header("Authorization", f"Bearer {token}")
    status = 0
    for attempt in range(3):
        if attempt:
            time.sleep(5 * attempt)
        try:
            with urllib.request.urlopen(req, timeout=30) as r:
                return r.status, r.read(2_000_000)
        except urllib.error.HTTPError as e:
            status = e.code
            if status < 500 and status != 429:
                break
        except Exception:  # DNS, TLS, timeout, broken answer
            status = 0
    return status, b""


def api(url, token=None):
    status, body = fetch(url, token)
    return status, json.loads(body) if status == 200 else None


def check(path):
    rec = yaml.safe_load(path.read_text())
    url = rec["url"]
    out = {"file": path.name, "name": rec["name"], "url": url,
           "recorded": str(rec.get("last_activity") or ""), "found": "", "notes": []}
    parts = urllib.parse.urlparse(url)
    steps = [s for s in parts.path.split("/") if s]
    need_link = True

    if parts.netloc.lower() in ("github.com", "www.github.com") and len(steps) >= 2:
        repo = f"{steps[0]}/{steps[1].removesuffix('.git')}"
        status, data = api(f"https://api.github.com/repos/{repo}", os.environ.get("GITHUB_TOKEN"))
        if data:
            out["found"] = data["pushed_at"][:7]
            if data["full_name"].lower() != repo.lower():
                out["notes"].append(f"moved to `{data['full_name']}`")
            if data["archived"] and "archived" not in str(rec).lower():
                out["notes"].append("archived")
            need_link = len(steps) > 2
    elif parts.netloc.lower().startswith("gitlab."):
        project = urllib.parse.quote("/".join(steps).split("/-/")[0], safe="")
        base = f"https://{parts.netloc}/api/v4/projects/{project}"
        status, data = api(f"{base}/repository/commits?per_page=1")
        if data:
            out["found"] = data[0]["committed_date"][:7]

    out["status"] = fetch(url)[0] if need_link else 200
    return out


def newer(found, recorded):
    """True if the month found is later than the one in the entry."""
    if not found:
        return False
    if not re.match(r"\d{4}", recorded):
        return True
    n = min(len(recorded), 7)
    return found[:n] > recorded[:n]


def table(head, rows):
    cells = [head, ["---"] * len(head), *rows]
    return "\n".join("| " + " | ".join(str(c).replace("|", "\\|") for c in r) + " |" for r in cells)


def section(title, text, head, rows):
    return f"## {title} ({len(rows)})\n\n" + (f"{text}\n\n{table(head, rows)}\n" if rows else "None.\n")


def main():
    files = sorted(TOOLS_DIR.glob("*.yaml"))
    with concurrent.futures.ThreadPoolExecutor(8) as pool:
        res = list(pool.map(check, files))

    def entry(r):
        return f"[{r['name']}]({r['url']})"

    broken = [r for r in res if r["status"] != 200 and r["status"] not in BLOCKED]
    blocked = [r for r in res if r["status"] in BLOCKED]
    active = [r for r in res if newer(r["found"], r["recorded"])]
    noted = [r for r in res if r["notes"]]

    print(f"Automatic check of {len(res)} entries on {datetime.date.today().isoformat()}. "
          "No entry has been changed.\n")
    print(section("Links that do not work", "Find the new address, or correct the entry.",
                  ["Tool", "File", "Answer"],
                  [[entry(r), f"`{r['file']}`", r["status"] or "no answer"] for r in broken]))
    print(section("Links to open by hand", "These sites refused the automatic check.",
                  ["Tool", "File", "Answer"],
                  [[entry(r), f"`{r['file']}`", r["status"]] for r in blocked]))
    print(section("Repositories that moved or were archived", "Update `url` or `activity_detail`.",
                  ["Tool", "File", "Change"],
                  [[entry(r), f"`{r['file']}`", ", ".join(r["notes"])] for r in noted]))
    print(section("Newer activity than recorded", "Update `last_activity` and `activity_detail`.",
                  ["Tool", "File", "Recorded", "Found"],
                  [[entry(r), f"`{r['file']}`", r["recorded"] or "none", r["found"]] for r in active]))
    print("## To do by hand\n\n"
          "- [ ] Go through the lists above\n"
          "- [ ] Set `verified` in the entries that were checked\n"
          "- [ ] Search for new tools and add the relevant ones")

    print(f"{len(res)} checked: {len(broken)} broken, {len(blocked)} blocked, "
          f"{len(noted)} moved or archived, {len(active)} with newer activity", file=sys.stderr)


if __name__ == "__main__":
    main()
