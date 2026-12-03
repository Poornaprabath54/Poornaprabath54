import json, os, html, urllib.request, base64
from pathlib import Path
from datetime import datetime, timezone

P = Path(__file__).resolve().parent
OUT = P / "cards"
OUT.mkdir(exist_ok=True)
C = json.loads((P / "config.json").read_text(encoding="utf-8"))
USER = C["username"]
BG = "#050914"
PANEL = "#0B1424"
FG = "#EAF1FC"
MUTED = "#91A2BB"
CYAN = "#60A5FA"
VIOLET = "#3B82F6"
PINK = "#38BDF8"
MINT = "#7DD3FC"
GOLD = "#BFDBFE"

CSS = """<style>
@keyframes drift{0%,100%{transform:translateY(0)}50%{transform:translateY(-4px)}}
@keyframes spin{to{transform:rotate(360deg)}}
@keyframes pulse{0%,100%{opacity:.68}50%{opacity:1}}
@keyframes shimmer{0%{stroke-dashoffset:500}100%{stroke-dashoffset:0}}
@keyframes scan{0%{transform:translateY(-140px);opacity:0}20%{opacity:.12}80%{opacity:.12}100%{transform:translateY(280px);opacity:0}}
@keyframes aura-left{0%{transform:translate(0,0) scale(1);opacity:.58}100%{transform:translate(34px,-12px) scale(1.08);opacity:.82}}
@keyframes aura-right{0%{transform:translate(0,0) scale(1);opacity:.48}100%{transform:translate(-28px,10px) scale(1.1);opacity:.72}}
@keyframes particle-glow{0%,100%{opacity:.18}50%{opacity:.72}}
.float{animation:drift 6.5s ease-in-out infinite}
.orbit{transform-box:fill-box;transform-origin:center;animation:spin 42s linear infinite}
.pulse{animation:pulse 5.5s ease-in-out infinite}
.scan{animation:scan 10s linear infinite}
.ambient-left{transform-box:fill-box;transform-origin:center;animation:aura-left 25s ease-in-out infinite alternate}
.ambient-right{transform-box:fill-box;transform-origin:center;animation:aura-right 29s ease-in-out infinite alternate}
.ambient-particle{animation:particle-glow 6.5s ease-in-out infinite}
.ambient-particle.delay-1{animation-delay:1.2s}
.ambient-particle.delay-2{animation-delay:2.8s}
.ambient-particle.delay-3{animation-delay:4.1s}
</style>"""

DEFS = """<defs>
<linearGradient id="bg" x1="0" y1="0" x2="1" y2="1"><stop stop-color="#050914"/><stop offset=".58" stop-color="#08162A"/><stop offset="1" stop-color="#0D203A"/></linearGradient>
<linearGradient id="accent" x1="0" y1="0" x2="1" y2="0"><stop stop-color="#60A5FA"/><stop offset=".52" stop-color="#3B82F6"/><stop offset="1" stop-color="#38BDF8"/></linearGradient>
<linearGradient id="mint" x1="0" y1="0" x2="1" y2="0"><stop stop-color="#60A5FA"/><stop offset="1" stop-color="#38BDF8"/></linearGradient>
<pattern id="grid" width="28" height="28" patternUnits="userSpaceOnUse"><path d="M28 0H0V28" fill="none" stroke="#3B82F6" stroke-opacity=".07" stroke-width="1"/></pattern>
<radialGradient id="ambientBlue"><stop offset="0" stop-color="#2563EB" stop-opacity=".30"/><stop offset=".52" stop-color="#2563EB" stop-opacity=".12"/><stop offset="1" stop-color="#2563EB" stop-opacity="0"/></radialGradient>
<radialGradient id="ambientCyan"><stop offset="0" stop-color="#0EA5E9" stop-opacity=".24"/><stop offset=".55" stop-color="#0EA5E9" stop-opacity=".09"/><stop offset="1" stop-color="#0EA5E9" stop-opacity="0"/></radialGradient>
<filter id="glow" x="-35%" y="-35%" width="170%" height="170%"><feGaussianBlur stdDeviation="2.5" result="b"/><feMerge><feMergeNode in="b"/><feMergeNode in="SourceGraphic"/></feMerge></filter>
</defs>"""

def avatar_data_uri():
    image_path = P / "assets" / "prabath-avatar.jpg"
    return "data:image/jpeg;base64," + base64.b64encode(image_path.read_bytes()).decode("ascii")

def esc(value):
    return html.escape(str(value), quote=True)

def txt(x, y, value, size=18, color=FG, weight=500, anchor="start"):
    return f'<text x="{x}" y="{y}" text-anchor="{anchor}" fill="{color}" font-family="Inter,Segoe UI,Arial,sans-serif" font-size="{size}" font-weight="{weight}">{esc(value)}</text>'

def rect(x, y, w, h, color=PANEL, radius=16, stroke="#233B5A"):
    return f'<rect x="{x}" y="{y}" width="{w}" height="{h}" rx="{radius}" fill="{color}" stroke="{stroke}" stroke-width="1.2"/>'

def card(title, body, height=250, subtitle="PRABATH  /  COMPUTER SCIENCE UNDERGRADUATE"):
    backdrop = (
        f'<defs><clipPath id="cardClip"><rect x="1" y="1" width="1278" height="{height-2}" rx="20"/></clipPath></defs>'
        f'<g clip-path="url(#cardClip)">'
        f'<g class="ambient-left"><ellipse cx="190" cy="{height*0.48:.1f}" rx="260" ry="150" fill="url(#ambientBlue)"/></g>'
        f'<g class="ambient-right"><ellipse cx="1100" cy="{height*0.62:.1f}" rx="240" ry="150" fill="url(#ambientCyan)"/></g>'
        f'<circle class="ambient-particle" cx="430" cy="{height*0.27:.1f}" r="2" fill="#93C5FD"/>'
        f'<circle class="ambient-particle delay-1" cx="700" cy="{height*0.73:.1f}" r="1.6" fill="#60A5FA"/>'
        f'<circle class="ambient-particle delay-2" cx="930" cy="{height*0.32:.1f}" r="1.8" fill="#7DD3FC"/>'
        f'<circle class="ambient-particle delay-3" cx="570" cy="{height*0.58:.1f}" r="1.4" fill="#BFDBFE"/>'
        f'</g>'
    )
    base = (
        f'<rect x="1" y="1" width="1278" height="{height-2}" rx="20" fill="url(#bg)" stroke="#233B5A" stroke-width="2"/>'
        + backdrop
        + f'<rect x="2" y="2" width="1276" height="{height-4}" rx="19" fill="url(#grid)"/>'
        + f'<path d="M30 54H1250" stroke="url(#accent)" stroke-width="1.6" opacity=".76"/>'
        + txt(32, 32, title.upper(), 14, FG, 800)
        + txt(1245, 32, subtitle, 10, MUTED, 700, "end")
    )
    return f'<svg xmlns="http://www.w3.org/2000/svg" xmlns:xlink="http://www.w3.org/1999/xlink" width="1280" height="{height}" viewBox="0 0 1280 {height}">{CSS}{DEFS}{base}{body}</svg>'

def save(name, content):
    (OUT / name).write_text(content, encoding="utf-8")

def github_data():
    token = os.getenv("GITHUB_TOKEN")
    if not token:
        print("GITHUB_TOKEN unavailable; using placeholders.")
        return None
    query = 'query($login:String!){user(login:$login){name avatarUrl followers{totalCount} repositories(first:100,ownerAffiliations:OWNER){totalCount nodes{name stargazerCount primaryLanguage{name}}} contributionsCollection{contributionCalendar{totalContributions weeks{contributionDays{contributionCount}}}}}}'
    payload = json.dumps({"query": query, "variables": {"login": USER}}).encode()
    request = urllib.request.Request(
        "https://api.github.com/graphql", data=payload,
        headers={"Authorization": "Bearer " + token, "Content-Type": "application/json", "User-Agent": "animated-profile-cards"}
    )
    try:
        with urllib.request.urlopen(request, timeout=25) as response:
            result = json.loads(response.read())
        if result.get("errors"):
            print("GraphQL errors:", result["errors"])
        return result.get("data", {}).get("user")
    except Exception as error:
        print("GitHub API unavailable:", error)
        return None

def render(data):
    d = data or {}
    avatar_uri = avatar_data_uri()
    repos = d.get("repositories", {}).get("nodes", [])
    stars = sum(repo.get("stargazerCount", 0) for repo in repos)
    calendar = d.get("contributionsCollection", {}).get("contributionCalendar", {})
    total = calendar.get("totalContributions", "—")
    follower_count = d.get("followers", {}).get("totalCount", "—")
    repo_count = d.get("repositories", {}).get("totalCount", "—")
    days = [day.get("contributionCount", 0) for week in calendar.get("weeks", []) for day in week.get("contributionDays", [])]
    if not days:
        days = [0] * 371

    # 01 — Clean editorial hero with a subtle animated portrait frame.
    body = (
        '<circle cx="145" cy="158" r="91" fill="none" stroke="url(#accent)" stroke-width="2.5" stroke-dasharray="4 11" class="orbit"/>'
        '<circle cx="145" cy="158" r="82" fill="#0B1424" stroke="#2C4B70" stroke-width="1.5"/>'
        '<defs><clipPath id="avatar"><circle cx="145" cy="158" r="74"/></clipPath></defs>'
        f'<image x="71" y="84" width="148" height="148" href="{avatar_uri}" xlink:href="{avatar_uri}" clip-path="url(#avatar)" preserveAspectRatio="xMidYMid slice"/>'
        '<circle cx="145" cy="158" r="74" fill="none" stroke="#60A5FA" stroke-width="2.5" class="pulse"/>'
        + txt(286, 101, "UNDERGRADUATE STUDENT", 12, CYAN, 800)
        + txt(280, 163, C["name"], 62, FG, 800)
        + txt(286, 200, "B.Tech  ·  Computer Science & Engineering", 19, VIOLET, 700)
        + txt(286, 235, "Building practical software through continuous learning.", 15, MUTED, 500)
        + rect(870, 76, 355, 184, "#0B1424", 18, "#274565")
        + txt(895, 106, "LOCATION", 10, MUTED, 800)
        + txt(895, 130, C["location"], 17, FG, 700)
        + txt(895, 165, "INSTITUTION", 10, MUTED, 800)
        + txt(895, 189, "SRGEC  ·  Gudlavalleru", 16, FG, 700)
        + txt(895, 222, "FOCUS", 10, MUTED, 800)
        + txt(895, 244, "Web  ·  AI  ·  Computer Vision", 13, CYAN, 700)
        + '<rect x="286" y="270" width="939" height="2.5" rx="2" fill="url(#accent)" opacity=".9"/>'
    )
    save("01-header.svg", card("01 / Profile", body, 300, "COMPUTER SCIENCE  /  CSE CORE"))

    # 02 — Focus areas.
    prompts = [
        ("CURRENT STUDIES", "B.Tech CSE Core at SRGEC."),
        ("BUILDING", "Web applications, AI-enabled tools and software prototypes."),
        ("EXPLORING", "Applied AI, computer vision and full-stack development."),
        ("APPROACH", "Practical experimentation, iteration and continuous learning.")
    ]
    body = ""
    for i, (heading, description) in enumerate(prompts):
        x = 38 + (i % 2) * 615
        y = 78 + (i // 2) * 88
        body += rect(x, y, 586, 68, "#0B1424", 14, "#274565")
        body += txt(x+20, y+26, heading, 11, CYAN, 800)
        body += txt(x+20, y+49, description, 14, FG, 600)
    save("02-about.svg", card("02 / Focus areas", body, 260))

    # 03 — Clear distinction between foundations, project stack and current learning.
    skill_groups = [
        ("WEB FOUNDATIONS", C.get("skills", [])),
        ("PROJECT TECHNOLOGIES", C.get("project_technologies", [])),
        ("CURRENTLY LEARNING", C.get("learning", [])),
        ("TOOLS & WORKFLOW", C.get("tools", []))
    ]
    body = ""
    for row, (label, items) in enumerate(skill_groups):
        y = 82 + row * 51
        body += txt(40, y+2, label, 11, MUTED, 800)
        x = 285
        for item in items:
            width = max(76, min(190, len(item) * 7.5 + 28))
            body += rect(x, y-19, width, 31, "#0B1424", 11, "#315276")
            body += txt(x+width/2, y+1, item, 11, CYAN, 700, "middle")
            x += width + 10
    body += txt(40, 286, "FOUNDATIONS  ·  PRACTICAL PROJECT WORK  ·  CONTINUOUS LEARNING", 10, MUTED, 800)
    save("03-tech-stack.svg", card("03 / Technical profile", body, 305))

    # 04 — Metrics and repository language distribution.
    metrics = [
        ("REPOSITORIES", repo_count, CYAN),
        ("STARS", stars, GOLD),
        ("FOLLOWERS", follower_count, VIOLET),
        ("CONTRIBUTIONS", total, MINT)
    ]
    body = ""
    for i, (label, value, color) in enumerate(metrics):
        x = 38 + i * 304
        body += rect(x, 76, 278, 78, "#0B1424", 14, "#274565")
        body += txt(x+18, 101, label, 11, MUTED, 800) + txt(x+18, 137, value, 27, color, 800)
    language_counts = {}
    for repo in repos:
        language = (repo.get("primaryLanguage") or {}).get("name")
        if language:
            language_counts[language] = language_counts.get(language, 0) + 1
    body += txt(40, 191, "REPOSITORY LANGUAGE MIX", 12, FG, 800)
    language_rows = sorted(language_counts.items(), key=lambda item: item[1], reverse=True)[:4]
    if not language_rows:
        language_rows = [("Language data appears after refresh", 0)]
    maximum = max([count for _, count in language_rows] + [1])
    for i, (language, count) in enumerate(language_rows):
        y = 216 + i * 24
        body += txt(40, y, language, 12, MUTED, 600)
        body += f'<rect x="330" y="{y-12}" width="760" height="9" rx="5" fill="#13263F"/>'
        width = max(0, 760 * count / maximum) if count else 0
        body += f'<rect x="330" y="{y-12}" width="{width}" height="9" rx="5" fill="url(#accent)"/>'
        body += txt(1120, y, count, 12, CYAN, 700)
    save("04-stats-languages.svg", card("04 / GitHub analytics", body, 320))

    # 05 — Contribution summary, accurately using annual contribution total.
    body = (
        '<circle cx="178" cy="158" r="71" fill="none" stroke="#13263F" stroke-width="14"/>'
        '<circle cx="178" cy="158" r="71" fill="none" stroke="url(#accent)" stroke-width="14" stroke-dasharray="300 446" transform="rotate(-90 178 158)" filter="url(#glow)"/>'
        + txt(178, 153, total, 31, FG, 800, "middle")
        + txt(178, 180, "THIS YEAR", 11, MUTED, 800, "middle")
        + txt(330, 127, "CONSISTENCY BUILDS MOMENTUM", 21, CYAN, 800)
        + txt(330, 168, "Your public contribution history, refreshed automatically.", 16, FG)
        + txt(330, 205, "Keep learning. Keep shipping. Keep improving.", 15, VIOLET, 700)
    )
    save("05-streak.svg", card("05 / Contribution summary", body, 260))

    # 06 — Annual contribution heatmap.
    body = ""
    for i, count in enumerate(days[-371:]):
        x = 35 + (i // 7) * 17
        y = 78 + (i % 7) * 18
        color = "#101E32" if count == 0 else "#183B64" if count < 3 else "#24558C" if count < 6 else "#3B82F6" if count < 9 else "#BFDBFE"
        body += f'<rect x="{x}" y="{y}" width="12" height="12" rx="3" fill="{color}"/>'
    body += txt(38, 222, "LESS", 10, MUTED, 700) + txt(125, 222, "MORE", 10, CYAN, 700)
    for i, color in enumerate(["#101E32", "#183B64", "#24558C", "#3B82F6", "#BFDBFE"]):
        body += f'<rect x="{75+i*12}" y="213" width="9" height="9" rx="2" fill="{color}"/>'
    save("06-contribution-grid.svg", card("06 / Contribution map", body, 245))

    # 07 — Last 60 days bars.
    body = ""
    recent = (days[-60:] or [0] * 60)[-60:]
    max_day = max(recent + [1])
    for i, count in enumerate(recent):
        height = 20 + (count / max_day) * 125
        x = 42 + i * 19
        y = 196 - height
        color = CYAN if count == 0 else VIOLET if count < max_day * .4 else PINK if count < max_day * .75 else MINT
        body += f'<rect x="{x}" y="{y}" width="11" height="{height}" rx="5" fill="{color}" opacity=".9"/>'
    body += txt(42, 225, "60 DAYS AGO", 11, MUTED, 700) + txt(1235, 225, "TODAY", 11, CYAN, 700, "end")
    save("07-activity.svg", card("07 / Recent activity", body, 250))

    # 08 — Achievement-style metric showcase; not fake GitHub trophies.
    labels = [
        ("OPEN SOURCE", "Repositories", repo_count, CYAN),
        ("COMMUNITY", "Followers", follower_count, VIOLET),
        ("APPRECIATION", "Stars", stars, PINK),
        ("CONSISTENCY", "Contributions", total, MINT)
    ]
    body = ""
    for i, (top, label, value, color) in enumerate(labels):
        x = 38 + i * 304
        body += rect(x, 82, 278, 126, "#0B1424", 16, "#274565")
        body += f'<circle cx="{x+55}" cy="125" r="24" fill="none" stroke="{color}" stroke-width="3" class="pulse"/>'
        body += txt(x+55, 132, "✦", 19, color, 800, "middle")
        body += txt(x+96, 112, top, 11, MUTED, 800)
        body += txt(x+96, 143, label, 15, FG, 700)
        body += txt(x+22, 187, value, 21, color, 800)
    save("08-trophies.svg", card("08 / Milestones", body, 250))

    # 09 — Keep this honest: achievement badges only after a user earns them.
    body = ""
    badges = ["PAIR EXTRAORDINAIRE", "PULL SHARK", "QUICKDRAW", "YOLO", "GALAXY BRAIN", "STARSTRUCK"]
    for i, label in enumerate(badges):
        x = 36 + i * 205
        color = [CYAN, VIOLET, PINK, MINT, GOLD, CYAN][i]
        body += rect(x, 88, 180, 82, "#0B1424", 14, "#274565")
        body += f'<circle cx="{x+34}" cy="129" r="18" fill="none" stroke="{color}" stroke-width="2" stroke-dasharray="5 3"/>'
        body += txt(x+34, 135, "?", 17, color, 800, "middle")
        body += txt(x+60, 124, "NOT YET", 11, MUTED, 800)
        body += txt(x+60, 146, label, 9, FG, 700)
    body += txt(40, 208, "Achievement placeholders are intentionally unclaimed. Earned badges can be displayed here.", 13, MUTED)
    save("09-achievements.svg", card("09 / GitHub achievements", body, 245))

    # 10 — Competitive programming profile links.
    platforms = [
        ("LeetCode", C["links"].get("leetcode", "")),
        ("CodeChef", C["links"].get("codechef", "")),
        ("GeeksforGeeks", C["links"].get("geeksforgeeks", "")),
        ("HackerRank", C["links"].get("hackerrank", ""))
    ]
    body = ""
    for i, (name, url) in enumerate(platforms):
        x = 38 + i * 304
        color = [GOLD, CYAN, VIOLET, MINT][i]
        content = rect(x, 88, 278, 106, "#0B1424", 16, color)
        content += txt(x+18, 127, name, 21, FG, 800)
        content += txt(x+18, 161, "OPEN PROFILE" if url else "PROFILE NOT LINKED", 11, color, 800)
        body += f'<a href="{esc(url)}" xlink:href="{esc(url)}">{content}</a>' if url else content
    body += txt(40, 222, "Add your coding-platform URLs in profile/config.json to activate these cards.", 12, MUTED)
    save("10-coding-platforms.svg", card("10 / Competitive coding", body, 250))

    # 11 — Three verified featured projects with explicit source/demo actions.
    body = ""
    projects = C.get("projects", [])
    for i, project in enumerate(projects[:3]):
        name, description, stack, url = project
        y = 76 + i * 66
        color = [CYAN, VIOLET, PINK][i % 3]
        content = rect(38, y, 1204, 54, "#0B1424", 12, "#274565")
        content += txt(58, y+22, f"{i+1:02d}", 11, color, 800)
        content += txt(96, y+22, name, 15, FG, 800)
        content += txt(96, y+42, description, 12, MUTED, 500)
        content += txt(930, y+23, stack, 11, color, 700, "end")
        action = "LIVE DEMO" if "clearbites.vercel.app" in url else "VIEW SOURCE"
        if url:
            content += txt(1208, y+23, action + "  ↗", 10, CYAN, 800, "end")
            body += f'<a href="{esc(url)}" xlink:href="{esc(url)}">{content}</a>'
        else:
            content += txt(1208, y+23, "DETAILS AVAILABLE", 10, MUTED, 700, "end")
            body += content
    save("11-projects.svg", card("11 / Featured work", body, 285))

    # 12 — Social links.
    social = [
        ("GITHUB", C["links"].get("github", "")),
        ("LINKEDIN", C["links"].get("linkedin", "")),
        ("EMAIL", "mailto:" + C["links"].get("email", "") if C["links"].get("email") else "")
    ]
    body = ""
    for i, (label, url) in enumerate(social):
        x = 110 + i * 365
        color = [CYAN, VIOLET, PINK][i]
        item = rect(x, 89, 310, 62, "#0B1424", 14, color)
        item += txt(x+155, 127, label, 16, FG, 800, "middle")
        body += f'<a href="{esc(url)}" xlink:href="{esc(url)}">{item}</a>' if url else item
    body += txt(640, 207, "LET'S CONNECT  ·  BUILD SOMETHING MEANINGFUL", 17, CYAN, 800, "middle")
    body += txt(640, 234, C["name"] + "  /  " + C["role"], 13, MUTED, 600, "middle")
    save("12-links-footer.svg", card("12 / Connect", body, 260))

    print("Rendered 12 dark blue profile cards for", USER, "at", datetime.now(timezone.utc).isoformat())

if __name__ == "__main__":
    render(github_data())
