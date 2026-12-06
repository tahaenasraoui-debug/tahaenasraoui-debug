#!/usr/bin/env python3
"""Generate theme-aware profile SVGs and sync live GitHub telemetry."""

from __future__ import annotations

import argparse
import datetime as dt
import json
import os
import re
import subprocess
import sys
import urllib.error
import urllib.request
from pathlib import Path
from xml.sax.saxutils import escape

DEFAULT_USERNAME = "tahaenasraoui-debug"
EXCLUDED_REPOS = {"tahaenasraoui-debug", "skills-introduction-to-github"}

SANS_FONT = (
    "'SF Pro Display', -apple-system, BlinkMacSystemFont, "
    "'Segoe UI', Helvetica, Arial, sans-serif"
)
MONO_FONT = (
    "'JetBrains Mono', 'SFMono-Regular', Consolas, "
    "'Liberation Mono', Menlo, monospace"
)

THEMES: dict[str, dict[str, object]] = {
    "light": {
        "bg": "#FFFFFF",
        "panel": "#F6F8FA",
        "panel_alt": "#F0F3F7",
        "border": "#D0D7DE",
        "grid": "#EAECEF",
        "dot": "#D8DEE6",
        "ink": "#0B0D12",
        "ink2": "#3B4351",
        "muted": "#57606A",
        "accent": "#2753E8",
        "accent_soft": "#EEF2FF",
        "accent_border": "#C7D6FE",
        "accent_ink": "#1D42C2",
        "green": "#1A7F37",
        "heatmap": ["#EBEDF0", "#C7D6FE", "#8CA8FC", "#4C74F4", "#2753E8"],
        "lang_palette": ["#2753E8", "#0F766E", "#D97706", "#C2410C", "#475569", "#94A3B8"],
    },
    "dark": {
        "bg": "#0D1117",
        "panel": "#161B22",
        "panel_alt": "#1C2129",
        "border": "#30363D",
        "grid": "#21262D",
        "dot": "#262C36",
        "ink": "#F0F6FC",
        "ink2": "#B1BAC4",
        "muted": "#8B949E",
        "accent": "#6B92FF",
        "accent_soft": "#13224A",
        "accent_border": "#26418A",
        "accent_ink": "#93B4FF",
        "green": "#3FB950",
        "heatmap": ["#161B22", "#15285A", "#1F419C", "#3B68F0", "#6B92FF"],
        "lang_palette": ["#6B92FF", "#2DD4BF", "#FBBF24", "#FB923C", "#94A3B8", "#475569"],
    },
}

GRAPHQL_QUERY = """
query($login: String!) {
  user(login: $login) {
    contributionsCollection {
      contributionCalendar {
        totalContributions
        weeks {
          contributionDays {
            date
            contributionCount
            contributionLevel
          }
        }
      }
    }
    repositories(
      first: 100
      ownerAffiliations: OWNER
      isFork: false
      privacy: PUBLIC
      orderBy: { field: PUSHED_AT, direction: DESC }
    ) {
      nodes {
        name
        description
        url
        homepageUrl
        stargazerCount
        pushedAt
        isArchived
        primaryLanguage {
          name
          color
        }
        languages(first: 8, orderBy: { field: SIZE, direction: DESC }) {
          edges {
            size
            node {
              name
              color
            }
          }
        }
      }
    }
  }
}
""".strip()

LEVEL_MAP = {
    "NONE": 0,
    "FIRST_QUARTILE": 1,
    "SECOND_QUARTILE": 2,
    "THIRD_QUARTILE": 3,
    "FOURTH_QUARTILE": 4,
}


def get_github_token() -> str:
    """Resolve a GitHub token from env vars or gh CLI."""
    for env_var in ("PROFILE_TOKEN", "GITHUB_TOKEN"):
        value = os.environ.get(env_var, "").strip()
        if value:
            return value
    try:
        token = subprocess.check_output(
            ["gh", "auth", "token"], text=True, stderr=subprocess.DEVNULL
        ).strip()
        if token:
            return token
    except (FileNotFoundError, subprocess.CalledProcessError):
        pass
    raise RuntimeError(
        "No GitHub token found. Set GITHUB_TOKEN / PROFILE_TOKEN or authenticate with gh."
    )


def fetch_github_data(username: str, token: str) -> dict[str, object]:
    """Query GitHub GraphQL API and compute profile telemetry."""
    payload = json.dumps({"query": GRAPHQL_QUERY, "variables": {"login": username}}).encode(
        "utf-8"
    )
    req = urllib.request.Request(
        "https://api.github.com/graphql",
        data=payload,
        headers={
            "Authorization": f"Bearer {token}",
            "Content-Type": "application/json",
            "User-Agent": "tahaenasraoui-profile-generator/1.0",
        },
        method="POST",
    )
    try:
        with urllib.request.urlopen(req, timeout=20) as resp:
            raw = json.loads(resp.read().decode("utf-8"))
    except urllib.error.HTTPError as exc:
        body = exc.read().decode("utf-8", errors="replace")
        raise RuntimeError(f"GitHub GraphQL HTTP {exc.code}: {body}") from exc

    if raw.get("errors"):
        raise RuntimeError(f"GitHub GraphQL errors: {raw['errors']}")

    user = raw["data"]["user"]
    cal = user["contributionsCollection"]["contributionCalendar"]
    weeks = cal["weeks"]
    recent_weeks = weeks[-26:] if len(weeks) >= 26 else weeks

    active_days = sum(
        1
        for week in weeks
        for day in week["contributionDays"]
        if day["contributionCount"] > 0
    )

    repos = [
        r
        for r in user["repositories"]["nodes"]
        if r["name"] not in EXCLUDED_REPOS and not r.get("isArchived")
    ]

    total_stars = sum(r["stargazerCount"] for r in repos)

    lang_bytes: dict[str, int] = {}
    for repo in repos:
        for edge in repo["languages"]["edges"]:
            lang_name = edge["node"]["name"]
            lang_bytes[lang_name] = lang_bytes.get(lang_name, 0) + int(edge["size"])

    total_bytes = sum(lang_bytes.values()) or 1
    sorted_langs = sorted(lang_bytes.items(), key=lambda kv: -kv[1])
    top_langs: list[dict[str, object]] = []
    shown_bytes = 0
    for name, size in sorted_langs[:5]:
        pct = (size / total_bytes) * 100.0
        top_langs.append({"name": name, "pct": pct, "bytes": size})
        shown_bytes += size
    if len(sorted_langs) > 5 and total_bytes > shown_bytes:
        other_pct = ((total_bytes - shown_bytes) / total_bytes) * 100.0
        if other_pct >= 0.5:
            top_langs.append(
                {"name": "Other", "pct": other_pct, "bytes": total_bytes - shown_bytes}
            )

    recent_repos = []
    for repo in repos[:5]:
        desc = (repo.get("description") or "").replace("\u2014", ":").strip()
        if len(desc) > 96:
            desc = desc[:93].rstrip() + "..."
        primary = repo.get("primaryLanguage")
        recent_repos.append(
            {
                "name": repo["name"],
                "url": repo["url"],
                "language": primary["name"] if primary else "Other",
                "pushed_date": (repo.get("pushedAt") or "")[:10],
                "description": desc or "Source repository.",
            }
        )

    synced_utc = dt.datetime.now(dt.timezone.utc).strftime("%Y-%m-%d")

    return {
        "username": username,
        "total_contributions": int(cal["totalContributions"]),
        "original_repos": len(repos),
        "total_stars": int(total_stars),
        "active_days": int(active_days),
        "weeks": recent_weeks,
        "top_languages": top_langs,
        "recent_repos": recent_repos,
        "synced_utc": synced_utc,
    }


def render_hero_svg(theme: dict[str, object], mode: str) -> str:
    """Render theme-aware hero SVG with benchmark readout panel."""
    clip_id = f"hero-clip-{mode}"
    dot_id = f"dot-grid-{mode}"

    stack_tags = ["PyTorch", "C++ AVX2", "Safe Rust", "C99", "NumPy"]
    pill_x = 36
    stack_svg = []
    for tag in stack_tags:
        pill_w = len(tag) * 6.8 + 18
        stack_svg.append(
            f'<rect x="{pill_x:.1f}" y="200" width="{pill_w:.1f}" height="22" rx="5" '
            f'fill="{theme["panel"]}" stroke="{theme["border"]}" stroke-width="1"/>'
            f'<text x="{pill_x + pill_w / 2:.1f}" y="214.5" text-anchor="middle" '
            f'font-family="{MONO_FONT}" font-size="11" font-weight="500" '
            f'fill="{theme["accent_ink"]}">{escape(tag)}</text>'
        )
        pill_x += pill_w + 8

    benchmark_rows = [
        ("Hybrid-0.1-85M", "418.0x", "KV-cache rollback: 0.21 us vs 88.93 us"),
        ("micro-rag", "5,914 QPS", "384d HNSW at 100.0% Recall@10 (0.53 us L1)"),
        ("Hybrid C++ CPU", "1.000000", "Cosine match to PyTorch (17.4x cold load)"),
    ]
    rows_svg = []
    row_clips = []
    for idx, (title, metric, detail) in enumerate(benchmark_rows):
        ry = 58 + idx * 52
        r_clip = f"row-clip-{mode}-{idx}"
        row_clips.append(
            f'<clipPath id="{r_clip}">'
            f'<rect x="568" y="{ry}" width="306" height="44" rx="6"/>'
            f'</clipPath>'
        )
        rows_svg.append(
            f'<g>'
            f'<rect x="568" y="{ry}" width="306" height="44" rx="6" '
            f'fill="{theme["bg"]}" stroke="{theme["border"]}" stroke-width="1"/>'
            f'<rect x="568" y="{ry}" width="4" height="44" fill="{theme["accent"]}" clip-path="url(#{r_clip})"/>'
            f'<text x="582" y="{ry + 18}" font-family="{MONO_FONT}" font-size="11.5" '
            f'font-weight="600" fill="{theme["ink"]}">{escape(title)}</text>'
            f'<text x="862" y="{ry + 18}" text-anchor="end" font-family="{MONO_FONT}" '
            f'font-size="12.5" font-weight="700" fill="{theme["accent"]}">{escape(metric)}</text>'
            f'<text x="582" y="{ry + 34}" font-family="{SANS_FONT}" font-size="11" '
            f'fill="{theme["muted"]}">{escape(detail)}</text>'
            f'</g>'
        )

    return f'''<svg xmlns="http://www.w3.org/2000/svg" width="920" height="242" viewBox="0 0 920 242" role="img" aria-labelledby="hero-title-{mode}">
  <title id="hero-title-{mode}">Mohamed Taha Enasraoui - Language models, world models, and the engines that run them</title>
  <defs>
    <clipPath id="{clip_id}">
      <rect x="1" y="1" width="918" height="240" rx="12"/>
    </clipPath>
    <pattern id="{dot_id}" width="14" height="14" patternUnits="userSpaceOnUse">
      <circle cx="2" cy="2" r="0.9" fill="{theme["dot"]}"/>
    </pattern>
    {''.join(row_clips)}
  </defs>
  <style>
    @keyframes pulse-dot {{
      0%, 100% {{ opacity: 1; }}
      50% {{ opacity: 0.4; }}
    }}
    .status-dot {{
      animation: pulse-dot 2.4s ease-in-out infinite;
    }}
    @media (prefers-reduced-motion: reduce) {{
      .status-dot {{ animation: none; opacity: 1; }}
    }}
  </style>

  <rect x="1" y="1" width="918" height="240" rx="12" fill="{theme["bg"]}" stroke="{theme["border"]}" stroke-width="1"/>
  <rect x="0" y="0" width="920" height="4" fill="{theme["accent"]}" clip-path="url(#{clip_id})"/>

  <!-- Left identity column -->
  <rect x="36" y="28" width="368" height="26" rx="13" fill="{theme["accent_soft"]}" stroke="{theme["accent_border"]}" stroke-width="1"/>
  <circle class="status-dot" cx="53" cy="41" r="4" fill="{theme["green"]}"/>
  <text x="66" y="45" font-family="{SANS_FONT}" font-size="11.5" font-weight="600" fill="{theme["accent_ink"]}">Open for Summer 2027 ML Systems &amp; Quant Internships</text>

  <text x="36" y="96" font-family="{SANS_FONT}" font-size="30" font-weight="700" letter-spacing="-0.6" fill="{theme["ink"]}">Mohamed Taha Enasraoui</text>

  <text x="36" y="128" font-family="{SANS_FONT}" font-size="15" font-weight="400" fill="{theme["ink2"]}">I build language models, world models, and the</text>
  <text x="36" y="150" font-family="{SANS_FONT}" font-size="15" font-weight="400" fill="{theme["ink2"]}">low-level engines that run them.</text>

  <text x="36" y="184" font-family="{SANS_FONT}" font-size="12.5" font-weight="500" fill="{theme["muted"]}">B.Sc. Math &amp; Applications @ FSR Rabat  |  Rabat, Morocco</text>

  {''.join(stack_svg)}

  <!-- Right benchmark readout panel -->
  <rect x="552" y="24" width="338" height="196" rx="8" fill="{theme["panel"]}" stroke="{theme["border"]}" stroke-width="1"/>
  <rect x="553" y="25" width="336" height="194" rx="7" fill="url(#{dot_id})"/>
  <text x="568" y="45" font-family="{MONO_FONT}" font-size="10.5" font-weight="600" letter-spacing="0.8" fill="{theme["muted"]}">SYSTEM BENCHMARKS // VERIFIED</text>
  {''.join(rows_svg)}
</svg>
'''


def render_telemetry_svg(
    data: dict[str, object], theme: dict[str, object], mode: str
) -> str:
    """Render live GitHub telemetry and engineering spec sheet SVG."""
    bar_clip_id = f"lang-bar-clip-{mode}"
    head_clip_id = f"tele-head-clip-{mode}"

    specs = [
        ("degree", "B.Sc. Math & Applications, FSR '29"),
        ("focus", "LLM Inference, World Models, Safe Rust"),
        ("engines", "AVX2/OpenMP C++, HNSW/WAL, Autograd"),
        ("runtime", "Arch Linux, Neovim, PyTorch, Tauri v2"),
        ("weights", "huggingface.co/Tahary (85M / 230M)"),
        ("sprints", "Hacktoberfest '26, Codex x TwitchCon"),
    ]
    spec_svg = []
    for idx, (key, val) in enumerate(specs):
        ry = 89 + idx * 30
        spec_svg.append(
            f'<text x="28" y="{ry}" font-family="{MONO_FONT}" font-size="11.5" '
            f'font-weight="600" fill="{theme["accent"]}">{escape(key)}</text>'
            f'<text x="108" y="{ry}" font-family="{MONO_FONT}" font-size="11.5" '
            f'fill="{theme["ink2"]}">{escape(val)}</text>'
        )
        if idx < len(specs) - 1:
            spec_svg.append(
                f'<line x1="28" y1="{ry + 11}" x2="442" y2="{ry + 11}" '
                f'stroke="{theme["grid"]}" stroke-width="1"/>'
            )

    kpis = [
        ("Contributions", str(data["total_contributions"])),
        ("Original Repos", str(data["original_repos"])),
        ("Total Stars", str(data["total_stars"])),
        ("Active Days", str(data["active_days"])),
    ]
    kpi_svg = []
    for idx, (label, value) in enumerate(kpis):
        kx = 484 + idx * 105
        kpi_svg.append(
            f'<rect x="{kx}" y="54" width="95" height="54" rx="7" '
            f'fill="{theme["panel"]}" stroke="{theme["border"]}" stroke-width="1"/>'
            f'<text x="{kx + 12}" y="79" font-family="{MONO_FONT}" font-size="18" '
            f'font-weight="700" fill="{theme["ink"]}">{escape(value)}</text>'
            f'<text x="{kx + 12}" y="97" font-family="{SANS_FONT}" font-size="10.5" '
            f'font-weight="500" fill="{theme["muted"]}">{escape(label)}</text>'
        )

    langs: list[dict[str, object]] = list(data["top_languages"])  # type: ignore[arg-type]
    palette: list[str] = list(theme["lang_palette"])  # type: ignore[arg-type]
    bar_x = 484.0
    bar_total_w = 410.0
    bar_segments = []
    legend_svg = []
    for idx, lang in enumerate(langs):
        color = palette[idx % len(palette)]
        pct = float(lang["pct"])  # type: ignore[arg-type]
        seg_w = (pct / 100.0) * bar_total_w
        if idx == len(langs) - 1:
            seg_w = max(0.0, 484.0 + bar_total_w - bar_x)
        bar_segments.append(
            f'<rect x="{bar_x:.2f}" y="140" width="{seg_w:.2f}" height="8" fill="{color}"/>'
        )
        bar_x += seg_w

        col = idx % 3
        row = idx // 3
        lx = 484 + col * 138
        ly = 166 + row * 17
        legend_svg.append(
            f'<circle cx="{lx + 4}" cy="{ly - 3.5}" r="3.5" fill="{color}"/>'
            f'<text x="{lx + 13}" y="{ly}" font-family="{MONO_FONT}" font-size="10.5" '
            f'fill="{theme["ink2"]}">{escape(str(lang["name"]))} '
            f'<tspan fill="{theme["muted"]}">{pct:.1f}%</tspan></text>'
        )

    heatmap_colors: list[str] = list(theme["heatmap"])  # type: ignore[arg-type]
    legend_squares = []
    for lvl in range(5):
        sx = 800 + lvl * 13
        legend_squares.append(
            f'<rect x="{sx}" y="198" width="9" height="9" rx="2" fill="{heatmap_colors[lvl]}"/>'
        )

    weeks: list[dict[str, object]] = list(data["weeks"])  # type: ignore[arg-type]
    heat_cells = []
    num_weeks = len(weeks)
    cell_size = 12
    col_step = 15.9
    row_step = 15.5
    x_offset = 484 + (26 - num_weeks) * col_step
    for w_idx, week in enumerate(weeks):
        cx = x_offset + w_idx * col_step
        days: list[dict[str, object]] = list(week["contributionDays"])  # type: ignore[arg-type]
        for d_idx, day in enumerate(days[:7]):
            cy = 216 + d_idx * row_step
            level_key = str(day.get("contributionLevel", "NONE"))
            lvl = LEVEL_MAP.get(level_key, 0)
            fill = heatmap_colors[lvl]
            date_str = escape(str(day.get("date", "")))
            count = int(day.get("contributionCount", 0))  # type: ignore[arg-type]
            heat_cells.append(
                f'<rect x="{cx:.1f}" y="{cy:.1f}" width="{cell_size}" height="{cell_size}" rx="2.5" fill="{fill}">'
                f'<title>{date_str}: {count} contributions</title></rect>'
            )

    synced = escape(str(data["synced_utc"]))

    return f'''<svg xmlns="http://www.w3.org/2000/svg" width="920" height="342" viewBox="0 0 920 342" role="img" aria-labelledby="tele-title-{mode}">
  <title id="tele-title-{mode}">Engineering specifications and live GitHub telemetry</title>
  <defs>
    <clipPath id="{head_clip_id}">
      <rect x="1" y="1" width="918" height="340" rx="12"/>
    </clipPath>
    <clipPath id="{bar_clip_id}">
      <rect x="484" y="140" width="410" height="8" rx="4"/>
    </clipPath>
  </defs>

  <rect x="1" y="1" width="918" height="340" rx="12" fill="{theme["bg"]}" stroke="{theme["border"]}" stroke-width="1"/>
  <rect x="1" y="1" width="918" height="36" fill="{theme["panel"]}" clip-path="url(#{head_clip_id})"/>
  <line x1="1" y1="37" x2="919" y2="37" stroke="{theme["border"]}" stroke-width="1"/>

  <circle cx="24" cy="19" r="4" fill="{theme["border"]}"/>
  <circle cx="38" cy="19" r="4" fill="{theme["border"]}"/>
  <circle cx="52" cy="19" r="4" fill="{theme["border"]}"/>
  <text x="68" y="23" font-family="{MONO_FONT}" font-size="11.5" font-weight="500" fill="{theme["ink2"]}">taha@fsr-rabat ~ ./telemetry --live</text>
  <text x="894" y="23" text-anchor="end" font-family="{MONO_FONT}" font-size="11" fill="{theme["muted"]}">Synced {synced} UTC</text>

  <!-- Left engineering spec sheet -->
  <text x="28" y="61" font-family="{MONO_FONT}" font-size="10.5" font-weight="600" letter-spacing="0.8" fill="{theme["muted"]}">PROFILE SPEC</text>
  {''.join(spec_svg)}

  <rect x="28" y="274" width="414" height="44" rx="6" fill="{theme["panel"]}" stroke="{theme["border"]}" stroke-width="1"/>
  <circle cx="44" cy="296" r="3.5" fill="{theme["accent"]}"/>
  <text x="58" y="300" font-family="{MONO_FONT}" font-size="11" fill="{theme["muted"]}">Self-hosted telemetry via GitHub GraphQL Actions</text>

  <!-- Vertical divider -->
  <line x1="462" y1="52" x2="462" y2="318" stroke="{theme["border"]}" stroke-width="1"/>

  <!-- Right live GitHub telemetry -->
  {''.join(kpi_svg)}

  <text x="484" y="130" font-family="{MONO_FONT}" font-size="10.5" font-weight="600" letter-spacing="0.8" fill="{theme["muted"]}">LANGUAGE MIX (OWNED PUBLIC REPOS)</text>
  <rect x="484" y="140" width="410" height="8" rx="4" fill="{theme["grid"]}"/>
  <g clip-path="url(#{bar_clip_id})">
    {''.join(bar_segments)}
  </g>
  {''.join(legend_svg)}

  <text x="484" y="206" font-family="{MONO_FONT}" font-size="10.5" font-weight="600" letter-spacing="0.8" fill="{theme["muted"]}">CONTRIBUTION CADENCE (26 WEEKS)</text>
  <text x="792" y="206" text-anchor="end" font-family="{SANS_FONT}" font-size="10" fill="{theme["muted"]}">Less</text>
  {''.join(legend_squares)}
  <text x="870" y="206" font-family="{SANS_FONT}" font-size="10" fill="{theme["muted"]}">More</text>

  {''.join(heat_cells)}
</svg>
'''


def update_readme_activity(
    readme_path: Path, recent_repos: list[dict[str, object]], synced_utc: str
) -> None:
    """Replace the RECENT_ACTIVITY marker block in README.md."""
    if not readme_path.exists():
        return
    content = readme_path.read_text(encoding="utf-8")
    start_marker = "<!-- RECENT_ACTIVITY_START -->"
    end_marker = "<!-- RECENT_ACTIVITY_END -->"
    if start_marker not in content or end_marker not in content:
        return

    rows = [
        "| Repository | Language | Updated | Summary |",
        "| :--- | :--- | :--- | :--- |",
    ]
    for repo in recent_repos:
        name = str(repo["name"]).replace("|", "\\|")
        url = str(repo["url"])
        lang = str(repo["language"]).replace("|", "\\|")
        pushed = str(repo["pushed_date"])
        desc = str(repo["description"]).replace("|", "\\|")
        rows.append(f"| [`{name}`]({url}) | `{lang}` | `{pushed}` | {desc} |")

    replacement = (
        f"{start_marker}\n\n"
        + "\n".join(rows)
        + f"\n\n<sub>Last synced {synced_utc} UTC via GitHub GraphQL.</sub>\n\n"
        + f"{end_marker}"
    )
    pattern = re.compile(
        re.escape(start_marker) + r".*?" + re.escape(end_marker),
        flags=re.DOTALL,
    )
    updated = pattern.sub(lambda _: replacement, content, count=1)
    readme_path.write_text(updated, encoding="utf-8")


def main() -> int:
    parser = argparse.ArgumentParser(description="Generate GitHub profile SVGs and activity.")
    parser.add_argument("--username", default=DEFAULT_USERNAME)
    parser.add_argument("--root", default=".")
    parser.add_argument("--skip-readme", action="store_true")
    args = parser.parse_args()

    root = Path(args.root).resolve()
    assets_dir = root / "assets"
    assets_dir.mkdir(parents=True, exist_ok=True)

    token = get_github_token()
    data = fetch_github_data(args.username, token)

    for mode, theme in THEMES.items():
        hero_svg = render_hero_svg(theme, mode)
        tele_svg = render_telemetry_svg(data, theme, mode)
        (assets_dir / f"hero-{mode}.svg").write_text(hero_svg, encoding="utf-8")
        (assets_dir / f"telemetry-{mode}.svg").write_text(tele_svg, encoding="utf-8")

    if not args.skip_readme:
        update_readme_activity(
            root / "README.md",
            data["recent_repos"],  # type: ignore[arg-type]
            str(data["synced_utc"]),
        )

    print(
        f"Generated 4 SVGs for @{args.username}: "
        f"{data['total_contributions']} contributions, "
        f"{data['original_repos']} original repos, "
        f"{data['total_stars']} stars, "
        f"{data['active_days']} active days."
    )
    return 0


if __name__ == "__main__":
    sys.exit(main())
