import json, os, html, base64, urllib.request
from pathlib import Path
from datetime import datetime, timezone

P = Path(__file__).resolve().parent
OUT = P / "cards"
OUT.mkdir(exist_ok=True)
C = json.loads((P / "config.json").read_text(encoding="utf-8"))
USER = C["username"]
BG, FG, MUTED = "#0F1012", "#F3EEE6", "#A29C94"
ORANGE, GOLD, SAGE, BLUSH = "#FF8A3D", "#FFD45C", "#8FD694", "#FF9EB1"
CSS = '<style>@keyframes float{0%,100%{transform:translateY(0)}50%{transform:translateY(-6px)}}@keyframes spin{to{transform:rotate(360deg)}}.float{animation:float 4s ease-in-out infinite}.spin{transform-box:fill-box;transform-origin:center;animation:spin 18s linear infinite}</style>'

def esc(v):
    return html.escape(str(v), quote=True)

def txt(x, y, value, size=18, color=FG, weight=500, anchor="start"):
    return f'<text x="{x}" y="{y}" text-anchor="{anchor}" fill="{color}" font-family="Arial,sans-serif" font-size="{size}" font-weight="{weight}">{esc(value)}</text>'

def card(title, body, height=250):
    return f'<svg xmlns="http://www.w3.org/2000/svg" xmlns:xlink="http://www.w3.org/1999/xlink" width="1280" height="{height}" viewBox="0 0 1280 {height}">{CSS}<rect x="1" y="1" width="1278" height="{height-2}" rx="18" fill="{BG}" stroke="#292C31" stroke-width="2"/>{txt(32,38,title.upper(),14,MUTED,700)}{body}</svg>'

def save(name, content):
    (OUT / name).write_text(content, encoding="utf-8")

def github_data():
    token = os.getenv("GITHUB_TOKEN")
    if not token:
        print("GITHUB_TOKEN not available; rendering safe placeholders.")
        return None
    query = 'query($login:String!){user(login:$login){name avatarUrl followers{totalCount} repositories(first:100,ownerAffiliations:OWNER){totalCount nodes{name stargazerCount primaryLanguage{name}}} contributionsCollection{contributionCalendar{totalContributions weeks{contributionDays{contributionCount}}}}}}'
    payload = json.dumps({"query": query, "variables": {"login": USER}}).encode()
    request = urllib.request.Request(
        "https://api.github.com/graphql",
        data=payload,
        headers={"Authorization": "Bearer " + token, "Content-Type": "application/json", "User-Agent": "animated-profile-cards"}
    )
    try:
        with urllib.request.urlopen(request, timeout=25) as response:
            result = json.loads(response.read())
        if result.get("errors"):
            print("GitHub GraphQL returned errors:", result["errors"])
        return result.get("data", {}).get("user")
    except Exception as error:
        print("GitHub API unavailable; using placeholders:", error)
        return None

def render(data):
    d = data or {}
    repos = d.get("repositories", {}).get("nodes", [])
    stars = sum(r.get("stargazerCount", 0) for r in repos)
    cal = d.get("contributionsCollection", {}).get("contributionCalendar", {})
    total = cal.get("totalContributions", "—")
    avatar_url = d.get("avatarUrl", "")
    portrait_path = P / "assets" / "prabath-avatar.jpg"
    portrait_data = base64.b64encode(portrait_path.read_bytes()).decode("ascii") if portrait_path.exists() else ""

    if portrait_data:
        avatar = f'<image x="48" y="78" width="145" height="145" href="data:image/jpeg;base64,{portrait_data}" clip-path="url(#avatar)" preserveAspectRatio="xMidYMid slice"/>'
    elif avatar_url:
        avatar = f'<image x="48" y="78" width="145" height="145" href="{esc(avatar_url)}" clip-path="url(#avatar)"/>'
    else:
        avatar = f'<circle cx="120" cy="150" r="70" fill="#30343A"/>{txt(120,166,"P",46,GOLD,800,"middle")}'
    body = (
        '<defs><clipPath id="avatar"><circle cx="120" cy="150" r="70"/></clipPath>'
        '<linearGradient id="ring"><stop stop-color="#FF8A3D"/><stop offset=".5" stop-color="#FFD45C"/><stop offset="1" stop-color="#8FD694"/></linearGradient></defs>'
        '<circle cx="120" cy="150" r="80" fill="none" stroke="url(#ring)" stroke-width="5" class="spin"/>'
        + avatar + txt(245,105,"~/github $ whoami",16,MUTED)
        + txt(245,174,C["name"],56,FG,800)
        + txt(248,214,C["role"]+" · CSE Core",20,ORANGE,700)
        + txt(760,105,"📍 "+C["location"],18)
        + txt(760,145,C["college"],16,MUTED)
        + txt(760,180,"Learning: Python · Full-stack · AI",17,SAGE)
        + txt(760,218,f"Followers {d.get('followers',{}).get('totalCount','—')}   Stars {stars}   Repos {d.get('repositories',{}).get('totalCount','—')}   Contributions {total}",15,GOLD)
    )
    save("01-header.svg", card("01 · Profile", body, 270))

    body = ""
    prompts = [
        ("What are you building?", "AI-powered tools and practical software."),
        ("What are you studying?", "B.Tech CSE Core at SRGEC."),
        ("What are you learning?", "Python, full-stack and computer vision."),
        ("What drives you?", "Turning ideas into useful technology.")
    ]
    for i, (question, answer) in enumerate(prompts):
        y = 85 + i * 43
        body += f'<rect x="35" y="{y-24}" width="470" height="33" rx="12" fill="#26292E"/>{txt(52,y,question,15)}'
        body += f'<rect x="570" y="{y-24}" width="670" height="33" rx="12" fill="{ORANGE}"/>{txt(588,y,answer,15,BG,650)}'
    save("02-about.svg", card("02 · About me", body, 270))

    tags = (C["skills"] + C["learning"] + ["Git", "GitHub", "REST APIs", "Arduino", "Raspberry Pi Pico", "Flask", "Computer Vision", "Java"])[:24]
    body = ""
    for i, skill in enumerate(tags):
        x, y = 35 + (i % 6) * 205, 95 + (i // 6) * 55
        body += f'<rect x="{x}" y="{y-27}" width="178" height="38" rx="19" fill="#E9E1D5" class="float"/>{txt(x+89,y-2,skill,14,BG,700,"middle")}'
    save("03-tech-stack.svg", card("03 · Tech stack", body, 285))

    languages = {}
    for repo in repos:
        language = (repo.get("primaryLanguage") or {}).get("name")
        if language:
            languages[language] = languages.get(language, 0) + 1
    body = ""
    language_rows = sorted(languages.items(), key=lambda pair: pair[1], reverse=True)[:5]
    if not language_rows:
        language_rows = [("Waiting for GitHub data", 1)]
    for i, (language, count) in enumerate(language_rows):
        y = 100 + i * 32
        body += f'<rect x="48" y="{y-16}" width="{min(520,70+count*55)}" height="17" rx="8" fill="{[ORANGE,GOLD,SAGE,BLUSH][i%4]}"/>{txt(600,y,language+" · "+str(count),16)}'
    body += txt(850,115,"Live GitHub overview",21,GOLD,700) + txt(850,153,"Refreshes through GitHub Actions.",16,MUTED)
    save("04-stats-languages.svg", card("04 · GitHub stats & languages", body, 270))

    body = (
        f'<circle cx="180" cy="150" r="68" fill="none" stroke="#30343A" stroke-width="15"/>'
        f'<circle cx="180" cy="150" r="68" fill="none" stroke="{SAGE}" stroke-width="15" stroke-dasharray="290 430" transform="rotate(-90 180 150)"/>'
        + txt(180,148,str(total),32,FG,800,"middle")
        + txt(180,177,"total contributions",13,MUTED,500,"middle")
        + txt(360,140,"Contribution overview",24,GOLD,700)
        + txt(360,180,"Based on the GitHub contribution calendar.",16,MUTED)
    )
    save("05-streak.svg", card("05 · Contribution overview", body, 260))

    days = [day.get("contributionCount", 0) for week in cal.get("weeks", []) for day in week.get("contributionDays", [])]
    if not days:
        days = [0] * 371
    body = ""
    for i, count in enumerate(days[-371:]):
        x, y = 38 + (i // 7) * 17, 72 + (i % 7) * 19
        color = "#1C1E22" if count == 0 else "#2E4429" if count < 3 else "#4C7A38" if count < 6 else SAGE if count < 9 else GOLD
        body += f'<rect x="{x}" y="{y}" width="12" height="13" rx="3" fill="{color}"/>'
    save("06-contribution-grid.svg", card("06 · Contribution calendar", body, 245))

    body = ""
    for i, count in enumerate((days[-60:] or [0] * 60)[-60:]):
        height = 12 + min(count, 12) * 8
        body += f'<rect x="{40+i*19}" y="{210-height}" width="11" height="{height}" rx="3" fill="{ORANGE if count>6 else GOLD if count>3 else SAGE}"/>'
    save("07-activity.svg", card("07 · Recent contribution activity", body, 250))

    metrics = [
        ("REPOSITORIES", d.get("repositories", {}).get("totalCount", "—"), GOLD),
        ("STARS", stars, "#BFC4CC"),
        ("FOLLOWERS", d.get("followers", {}).get("totalCount", "—"), ORANGE),
        ("CONTRIBUTIONS", total, SAGE)
    ]
    body = ""
    for i, (label, value, color) in enumerate(metrics):
        x = 55 + i * 300
        body += f'<path d="M{x+35} 90h70v62q-35 28-70 0z" fill="{color}"/>'
        body += txt(x+70,205,str(value),24,FG,800,"middle") + txt(x+70,230,label,13,MUTED,600,"middle")
    save("08-trophies.svg", card("08 · Trophy cabinet", body, 260))

    body = ""
    for i, label in enumerate(["Pair Extraordinaire", "Pull Shark", "Quickdraw", "YOLO", "Galaxy Brain", "Starstruck"]):
        x = 55 + i * 200
        color = [GOLD, ORANGE, SAGE, BLUSH][i % 4]
        body += f'<polygon points="{x+50},72 {x+88},95 {x+88},139 {x+50},161 {x+12},139 {x+12},95" fill="{color}" class="float"/>'
        body += txt(x+50,124,str(i+1),23,BG,800,"middle") + txt(x+50,190,label,13,FG,600,"middle")
    body += txt(35,225,"Illustrative slots — replace with verified account achievements.",13,MUTED)
    save("09-achievements.svg", card("09 · GitHub achievements", body, 250))

    platforms = [
        ("LeetCode", "Add solved count", C["links"].get("leetcode", "")),
        ("CodeChef", "Add rating", C["links"].get("codechef", "")),
        ("GeeksforGeeks", "Add score", C["links"].get("geeksforgeeks", "")),
        ("HackerRank", "Add badges", C["links"].get("hackerrank", ""))
    ]
    body = ""
    for i, (name, detail, url) in enumerate(platforms):
        x = 35 + i * 310
        color = [ORANGE, BLUSH, SAGE, GOLD][i]
        content = f'<rect x="{x}" y="82" width="280" height="112" rx="16" fill="{color}"/>'
        content += txt(x+18,125,name,21,BG,800) + txt(x+18,163,detail,15,BG,600)
        body += f'<a href="{esc(url)}" xlink:href="{esc(url)}">{content}</a>' if url else content
    save("10-coding-platforms.svg", card("10 · Competitive programming", body, 235))

    body = ""
    for i, project in enumerate(C["projects"]):
        x, y = 35 + (i % 2) * 620, 65 + (i // 2) * 100
        color = [ORANGE, SAGE, GOLD, BLUSH][i % 4]
        name, description, language, url = project
        content = f'<rect x="{x}" y="{y}" width="590" height="82" rx="14" fill="{color}"/>'
        content += txt(x+17,y+29,name,18,BG,800) + txt(x+17,y+55,description,13,BG,600) + txt(x+520,y+29,language,12,BG,700)
        body += f'<a href="{esc(url)}" xlink:href="{esc(url)}">{content}</a>' if url else content
    save("11-projects.svg", card("11 · Selected projects", body, 270))

    social = [
        ("GitHub", "github", C["links"].get("github", "")),
        ("LinkedIn", "linkedin", C["links"].get("linkedin", "")),
        ("Email", "email", C["links"].get("email", "")),
        ("LeetCode", "leetcode", C["links"].get("leetcode", "")),
        ("CodeChef", "codechef", C["links"].get("codechef", "")),
        ("GeeksforGeeks", "geeksforgeeks", C["links"].get("geeksforgeeks", "")),
        ("HackerRank", "hackerrank", C["links"].get("hackerrank", ""))
    ]
    body = ""
    for i, (label, key, url) in enumerate(social):
        x = 28 + i * 178
        href = ("mailto:" + url) if key == "email" and url and not url.startswith("mailto:") else url
        shape = f'<rect x="{x}" y="75" width="160" height="48" rx="12" fill="#26292E" stroke="{ORANGE}"/>'
        item = shape + txt(x+80,105,label,14,FG,700,"middle")
        body += f'<a href="{esc(href)}" xlink:href="{esc(href)}">{item}</a>' if href else item
    body += txt(40,190,"Thanks for stopping by — let's build something that scales.",23,GOLD,700)
    save("12-links-footer.svg", card("12 · Find me online", body, 235))

    print("Rendered 12 profile SVG cards for", USER, "at", datetime.now(timezone.utc).isoformat())

if __name__ == "__main__":
    render(github_data())
