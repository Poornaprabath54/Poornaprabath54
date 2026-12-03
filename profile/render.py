import json, os, html, urllib.request, base64
from pathlib import Path
from datetime import datetime, timezone

P = Path(__file__).resolve().parent
OUT = P / "cards"
OUT.mkdir(exist_ok=True)
C = json.loads((P / "config.json").read_text(encoding="utf-8"))
USER = C["username"]
BG = "#030712"
PANEL = "#07152B"
FG = "#EAF2FF"
MUTED = "#8298B8"
CYAN = "#3B82F6"
VIOLET = "#1D4ED8"
PINK = "#60A5FA"
MINT = "#2563EB"
GOLD = "#93C5FD"

CSS = """<style>
@keyframes drift{0%,100%{transform:translateY(0)}50%{transform:translateY(-7px)}}
@keyframes spin{to{transform:rotate(360deg)}}
@keyframes pulse{0%,100%{opacity:.55}50%{opacity:1}}
@keyframes shimmer{0%{stroke-dashoffset:500}100%{stroke-dashoffset:0}}
@keyframes scan{0%{transform:translateY(-140px);opacity:0}20%{opacity:.22}80%{opacity:.22}100%{transform:translateY(280px);opacity:0}}
.float{animation:drift 4.6s ease-in-out infinite}
.orbit{transform-box:fill-box;transform-origin:center;animation:spin 28s linear infinite}
.pulse{animation:pulse 2.8s ease-in-out infinite}
.scan{animation:scan 7s linear infinite}
</style>"""

DEFS = """<defs>
<linearGradient id="bg" x1="0" y1="0" x2="1" y2="1"><stop stop-color="#030712"/><stop offset=".55" stop-color="#061329"/><stop offset="1" stop-color="#0B1E3A"/></linearGradient>
<linearGradient id="accent" x1="0" y1="0" x2="1" y2="0"><stop stop-color="#3B82F6"/><stop offset=".52" stop-color="#1D4ED8"/><stop offset="1" stop-color="#60A5FA"/></linearGradient>
<linearGradient id="mint" x1="0" y1="0" x2="1" y2="0"><stop stop-color="#3B82F6"/><stop offset="1" stop-color="#2563EB"/></linearGradient>
<pattern id="grid" width="26" height="26" patternUnits="userSpaceOnUse"><path d="M26 0H0V26" fill="none" stroke="#28476F" stroke-opacity=".10" stroke-width="1"/></pattern>
<filter id="glow" x="-40%" y="-40%" width="180%" height="180%"><feGaussianBlur stdDeviation="4" result="b"/><feMerge><feMergeNode in="b"/><feMergeNode in="SourceGraphic"/></feMerge></filter>
</defs>"""

def avatar_data_uri():
    image_path = P / "assets" / "prabath-avatar.jpg"
    return "data:image/jpeg;base64," + base64.b64encode(image_path.read_bytes()).decode("ascii")

def esc(value):
    return html.escape(str(value), quote=True)

def txt(x, y, value, size=18, color=FG, weight=500, anchor="start"):
    return f'<text x="{x}" y="{y}" text-anchor="{anchor}" fill="{color}" font-family="Arial,sans-serif" font-size="{size}" font-weight="{weight}">{esc(value)}</text>'

def rect(x, y, w, h, color=PANEL, radius=16, stroke="#1B3558"):
    return f'<rect x="{x}" y="{y}" width="{w}" height="{h}" rx="{radius}" fill="{color}" stroke="{stroke}" stroke-width="1.2"/>'

def card(title, body, height=250, subtitle="POORNAPRABATH54  /  UNDERGRADUATE PROFILE"):
    base = (
        f'<rect x="1" y="1" width="1278" height="{height-2}" rx="20" fill="url(#bg)" stroke="#1B3558" stroke-width="2"/>'
        f'<rect x="2" y="2" width="1276" height="{height-4}" rx="19" fill="url(#grid)"/>'
        f'<path d="M30 54H1250" stroke="url(#accent)" stroke-width="2" opacity=".8"/>'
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

    # 01 — Animated portrait with a self-contained image source for GitHub README rendering.
    linkedin_url = esc(C["links"].get("linkedin", ""))
    linkedin_logo = (
        '<circle cx="126" cy="157" r="87" fill="none" stroke="url(#accent)" stroke-width="3" stroke-dasharray="11 8" class="orbit"/>'
        '<circle cx="126" cy="157" r="72" fill="#07152B" stroke="#21416B" stroke-width="2"/>'
        '<rect x="78" y="109" width="96" height="96" rx="20" fill="#174A86" stroke="#3B82F6" stroke-width="2.5"/>'
        '<text x="126" y="178" text-anchor="middle" fill="#FFFFFF" font-family="Arial,sans-serif" font-size="62" font-weight="800" letter-spacing="-5">in</text>'
        '<circle cx="126" cy="157" r="66" fill="none" stroke="#3B82F6" stroke-width="2" class="pulse"/>'
        + txt(126, 239, "LINKEDIN", 10, CYAN, 800, "middle")
    )
    body = (
        '<circle cx="126" cy="157" r="87" fill="none" stroke="url(#accent)" stroke-width="4" stroke-dasharray="11 8" class="orbit"/>'
        '<circle cx="126" cy="157" r="76" fill="#050B18" stroke="#1D4ED8" stroke-width="2"/>'
        'f'<image x="60" y="91" width="132" height="132" href="{avatar_uri}" xlink:href="{avatar_uri}" clip-path="url(#avatar)" preserveAspectRatio="xMidYMid slice"/>''
        '<defs><clipPath id="avatar"><circle cx="126" cy="157" r="66"/></clipPath></defs>'
        '<circle cx="126" cy="157" r="66" fill="none" stroke="#38BDF8" stroke-width="3" class="pulse"/>'
        + txt(258, 107, "HELLO, WORLD  //  I AM", 14, CYAN, 800)
        + txt(255, 166, C["name"], 55, FG, 800)
        + txt(258, 202, "UNDERGRADUATE STUDENT  ·  CSE CORE", 18, VIOLET, 800)
        + txt(258, 236, "Exploring technology and building through learning.", 15, MUTED)
        + rect(855, 82, 370, 166, "#080D1A", 18, "#1D3B70")
        + txt(880, 112, "BASED IN", 11, MUTED, 800)
        + txt(880, 137, C["location"], 18, FG, 700)
        + txt(880, 174, "STUDYING", 11, MUTED, 800)
        + txt(880, 198, "B.Tech · CSE Core", 17, FG, 700)
        + txt(880, 228, "SRGEC  /  INDIA", 12, CYAN, 800)
        + '<rect x="258" y="253" width="965" height="3" rx="2" fill="url(#accent)"/>'
    )
    save("01-header.svg", card("01 / Profile", body, 285, "WELCOME TO MY DIGITAL SPACE"))

    # 02 — About panel.
    prompts = [
        ("01  WHAT I BUILD", "AI-powered tools and practical software."),
        ("02  WHAT I STUDY", "Computer Science and Engineering."),
        ("03  WHAT I LEARN", "Python, full-stack and computer vision."),
        ("04  MY APPROACH", "Learn by building. Improve every iteration.")
    ]
    body = ""
    for i, (question, answer) in enumerate(prompts):
        y = 83 + i * 43
        body += rect(38, y-20, 495, 34, "#091A32", 10, "#1B3A63") + txt(55, y+2, question, 13, CYAN, 800)
        body += rect(558, y-20, 680, 34, "#0C2242", 10, "#254D86") + txt(575, y+2, answer, 14, FG, 600)
    save("02-about.svg", card("02 / About me", body, 260))

    # 03 — Skill orbit / chips.
    skills = (C.get("skills", []) + C.get("learning", []) + ["Git", "GitHub", "Arduino", "Raspberry Pi Pico", "Flask", "Computer Vision"])[:20]
    body = ""
    colors = [CYAN, VIOLET, PINK, MINT]
    for i, skill in enumerate(skills):
        x = 38 + (i % 5) * 245
        y = 91 + (i // 5) * 48
        color = colors[i % len(colors)]
        body += f'<g class="float" style="animation-delay:{(i%5)*.18}s">{rect(x, y-24, 214, 32, "#091A32", 16, color)}{txt(x+107, y-3, skill, 13, color, 700, "middle")}</g>'
    body += txt(40, 235, "CURRENT TOOLKIT  ·  GROWING WITH EVERY PROJECT", 11, MUTED, 800)
    save("03-tech-stack.svg", card("03 / Skills & learning", body, 260))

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
        body += rect(x, 76, 278, 78, "#07152B", 14, "#1B3A63")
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
        body += f'<rect x="330" y="{y-12}" width="760" height="9" rx="5" fill="#122947"/>'
        width = max(0, 760 * count / maximum) if count else 0
        body += f'<rect x="330" y="{y-12}" width="{width}" height="9" rx="5" fill="url(#accent)"/>'
        body += txt(1120, y, count, 12, CYAN, 700)
    save("04-stats-languages.svg", card("04 / GitHub analytics", body, 320))

    # 05 — Contribution summary, accurately using annual contribution total.
    body = (
        '<circle cx="178" cy="158" r="71" fill="none" stroke="#122947" stroke-width="14"/>'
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
        color = "#0C1B30" if count == 0 else "#123A68" if count < 3 else "#1C4F8A" if count < 6 else "#2B6FC1" if count < 9 else "#8CBDFB"
        body += f'<rect x="{x}" y="{y}" width="12" height="12" rx="3" fill="{color}"/>'
    body += txt(38, 222, "LESS", 10, MUTED, 700) + txt(125, 222, "MORE", 10, CYAN, 700)
    for i, color in enumerate(["#0C1B30", "#123A68", "#1C4F8A", "#2B6FC1", "#8CBDFB"]):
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
        body += rect(x, 82, 278, 126, "#07152B", 16, "#1B3A63")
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
        body += rect(x, 88, 180, 82, "#07152B", 14, "#1B3A63")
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
        content = rect(x, 88, 278, 106, "#07152B", 16, color)
        content += txt(x+18, 127, name, 21, FG, 800)
        content += txt(x+18, 161, "OPEN PROFILE" if url else "PROFILE NOT LINKED", 11, color, 800)
        body += f'<a href="{esc(url)}" xlink:href="{esc(url)}">{content}</a>' if url else content
    body += txt(40, 222, "Add your coding-platform URLs in profile/config.json to activate these cards.", 12, MUTED)
    save("10-coding-platforms.svg", card("10 / Competitive coding", body, 250))

    # 11 — Project showcase.
    body = ""
    projects = C.get("projects", [])
    for i, project in enumerate(projects[:4]):
        x = 38 + (i % 2) * 615
        y = 78 + (i // 2) * 91
        name, description, language, url = project
        color = [CYAN, VIOLET, PINK, MINT][i % 4]
        content = rect(x, y, 586, 76, "#07152B", 14, "#1B3A63")
        content += f'<circle cx="{x+34}" cy="{y+37}" r="7" fill="{color}" filter="url(#glow)"/>'
        content += txt(x+58, y+29, name, 17, FG, 800)
        content += txt(x+58, y+53, description, 12, MUTED)
        content += txt(x+555, y+30, language, 10, color, 800, "end")
        body += f'<a href="{esc(url)}" xlink:href="{esc(url)}">{content}</a>' if url else content
    save("11-projects.svg", card("11 / Selected projects", body, 270))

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
        item = rect(x, 89, 310, 62, "#07152B", 14, color)
        item += txt(x+155, 127, label, 16, FG, 800, "middle")
        body += f'<a href="{esc(url)}" xlink:href="{esc(url)}">{item}</a>' if url else item
    body += txt(640, 207, "LET'S CONNECT  ·  BUILD SOMETHING MEANINGFUL", 17, CYAN, 800, "middle")
    body += txt(640, 234, C["name"] + "  /  " + C["role"], 13, MUTED, 600, "middle")
    save("12-links-footer.svg", card("12 / Connect", body, 260))

    print("Rendered 12 dark blue profile cards for", USER, "at", datetime.now(timezone.utc).isoformat())

if __name__ == "__main__":
    render(github_data())
