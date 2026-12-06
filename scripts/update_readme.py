#!/usr/bin/env python3
"""Update the recent_pushes block in README.md from GitHub REST API."""

from __future__ import annotations

import json
import os
import re
import subprocess
import sys
import urllib.request
from pathlib import Path

USERNAME = "tahaenasraoui-debug"
EXCLUDED = {USERNAME, "skills-introduction-to-github"}
START_MARKER = "<!-- recent_pushes starts -->"
END_MARKER = "<!-- recent_pushes ends -->"


def resolve_token() -> str | None:
    token = os.environ.get("GITHUB_TOKEN", "").strip()
    if token:
        return token
    try:
        out = subprocess.check_output(
            ["gh", "auth", "token"], text=True, stderr=subprocess.DEVNULL
        ).strip()
        return out or None
    except (FileNotFoundError, subprocess.CalledProcessError):
        return None


def fetch_recent_repos() -> list[dict[str, object]]:
    url = f"https://api.github.com/users/{USERNAME}/repos?type=owner&sort=pushed&per_page=30"
    headers = {
        "Accept": "application/vnd.github+json",
        "User-Agent": "tahaenasraoui-readme-updater/1.0",
    }
    token = resolve_token()
    if token:
        headers["Authorization"] = f"Bearer {token}"

    req = urllib.request.Request(url, headers=headers)
    with urllib.request.urlopen(req, timeout=15) as resp:
        repos = json.loads(resp.read().decode("utf-8"))

    filtered = [
        r
        for r in repos
        if not r.get("fork")
        and not r.get("archived")
        and r.get("name") not in EXCLUDED
    ]
    filtered.sort(key=lambda r: r.get("pushed_at") or "", reverse=True)
    return filtered[:5]


def update_readme(readme_path: Path, repos: list[dict[str, object]]) -> None:
    content = readme_path.read_text(encoding="utf-8")
    if START_MARKER not in content or END_MARKER not in content:
        raise RuntimeError("Missing recent_pushes markers in README.md")

    lines = [
        f"- [{r['name']}]({r['html_url']}) - {(r.get('pushed_at') or '')[:10]}"
        for r in repos
    ]
    replacement = f"{START_MARKER}\n" + "\n".join(lines) + f"\n{END_MARKER}"
    pattern = re.compile(
        re.escape(START_MARKER) + r".*?" + re.escape(END_MARKER),
        flags=re.DOTALL,
    )
    readme_path.write_text(
        pattern.sub(lambda _: replacement, content, count=1), encoding="utf-8"
    )


def main() -> int:
    readme_path = Path(__file__).resolve().parent.parent / "README.md"
    repos = fetch_recent_repos()
    update_readme(readme_path, repos)
    print(f"Updated {readme_path.name} with {len(repos)} recent repos.")
    return 0


if __name__ == "__main__":
    sys.exit(main())
