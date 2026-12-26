"""Draw a penguin eating the contribution graph, in a day and a night version.

Usage: GITHUB_TOKEN=... python3 munch.py <login> <output dir>
"""
import json, os, random, sys, urllib.request

T = 24                      # seconds per walk across the graph
X0, X1 = -100, 1300         # where the penguin enters and leaves
LEFT, TOP, PITCH, CELL = 44, 62, 21, 17
GROUND = TOP + 7 * PITCH + 10
MOUTH_X, MOUTH_Y = 54, GROUND - 96
LEVELS = ["NONE", "FIRST_QUARTILE", "SECOND_QUARTILE", "THIRD_QUARTILE", "FOURTH_QUARTILE"]
THEMES = {
    "munch.svg": dict(top="#c6e5f6", bottom="#b4daf0", ink="#2b2523", text="#2b2523", empty="#e3f2fa",
                      edge="#7fa9c2", levels=["#a8dba0", "#6cc070", "#3d9a50", "#24703a"], stars=False),
    "munch-night.svg": dict(top="#101a40", bottom="#34457f", ink="#1d1a22", text="#fff3d6", empty="#25346b",
                            edge="#5468ab", levels=["#b08a45", "#d9a545", "#f7c456", "#ffe79c"], stars=True),
}


def fetch(login):
    query = """query($login:String!){user(login:$login){contributionsCollection{contributionCalendar{
      totalContributions weeks{contributionDays{weekday contributionLevel}}}}}}"""
    request = urllib.request.Request(
        "https://api.github.com/graphql",
        json.dumps({"query": query, "variables": {"login": login}}).encode(),
        {"Authorization": "bearer " + os.environ["GITHUB_TOKEN"], "User-Agent": "profile-readme"},
    )
    with urllib.request.urlopen(request, timeout=30) as response:
        data = json.load(response)
    if data.get("errors"):
        sys.exit(f"GitHub API error: {data['errors']}")
    return data["data"]["user"]["contributionsCollection"]["contributionCalendar"]


def penguin(ink):
    line = f'stroke="{ink}" stroke-linecap="round" stroke-linejoin="round"'
    return f"""<g class="walk"><g class="waddle"><g filter="url(#w)">
<g class="foot"><path d="M-22-6Q-24 6 4 4Q10-4-6-8Z" fill="#f0a52e" {line} stroke-width="3"/></g>
<g class="foot b"><path d="M4-6Q2 6 30 4Q36-4 20-8Z" fill="#f7c22f" {line} stroke-width="3"/></g>
<path d="M-38-8C-52-8-58-14-62-22C-50-24-44-28-40-34Z" fill="#6b7078" {line} stroke-width="3.5"/>
<path d="M0-88C-34-88-46-58-44-32C-42-8-20-3 2-3S42-10 42-36C42-64 30-88 0-88Z" fill="#747a84" {line} stroke-width="4"/>
<path d="M14-82C38-72 42-50 40-32C38-12 24-5 8-5C-8-14-6-68 14-82Z" fill="#fdf3e4"/>
<path d="M4-152C36-152 50-130 48-106C46-80 26-70 4-70S-38-82-38-110C-38-136-22-152 4-152Z" fill="#747a84" {line} stroke-width="4"/>
<path d="M20-134C38-136 47-120 46-104C44-84 30-73 12-73C-2-78-4-96 2-108C6-118 4-130 20-134Z" fill="#fdf3e4"/>
<path d="M-2-151C-8-162-4-168 2-172C2-164 6-160 10-156C12-162 18-166 24-166C18-160 18-156 18-150Z" fill="#747a84" {line} stroke-width="3"/>
<path d="M-28-126l10-8M-30-114l8-6M-14-142l10-4M-34-40l6 14M-28-52l4 10" stroke="#454a53" stroke-width="3" stroke-linecap="round" fill="none"/>
<ellipse cx="22" cy="-88" rx="10" ry="6" fill="#f7b9aa"/><path d="M16-86l3-5M21-85l3-5M26-85l3-5" stroke="#e5796a" stroke-width="2" stroke-linecap="round"/>
<g class="jaw"><path d="M40-97Q56-92 60-90Q50-80 38-86Z" fill="#c9564c" {line} stroke-width="3"/></g>
<g class="beak"><path d="M38-110Q58-108 66-96Q50-92 38-96Z" fill="#f7c22f" {line} stroke-width="3"/></g>
<path d="M18-108Q26-119 34-108" fill="none" {line} stroke-width="5"/>
<path d="M17-129Q25-134 34-131" fill="none" {line} stroke-width="4"/>
<circle cx="26" cy="-111" r="16" fill="#fff" fill-opacity=".18" stroke="#5b4322" stroke-width="3"/><path d="M10-112L-6-114" stroke="#5b4322" stroke-width="3"/>
<path d="M-14-108C-22-146-6-160 6-159" fill="none" stroke="#303036" stroke-width="9" stroke-linecap="round"/>
<ellipse cx="-13" cy="-107" rx="13" ry="20" fill="#303036" {line} stroke-width="3"/><path d="M-19-116Q-22-107-19-98" fill="none" stroke="#7b7d87" stroke-width="3" stroke-linecap="round"/>
<g class="wing"><path d="M-8-74C-26-62-32-44-26-28C-12-32-2-48 2-66Z" fill="#666c76" {line} stroke-width="3.5"/></g>
</g></g></g>"""


def draw(calendar, theme):
    rng = random.Random(7)
    speed = (X1 - X0) / T
    css = ""
    for row in range(7):  # each row flies to the beak from its own height
        dy = MOUTH_Y - (TOP + row * PITCH + CELL / 2)
        css += (f"@keyframes e{row}{{0%{{transform:none;opacity:1}}1.6%{{transform:translate(14px,{dy:.0f}px) scale(.35);opacity:1}}"
                f"1.8%,46%{{transform:scale(0);opacity:0}}47.5%{{transform:scale(1.25);opacity:1}}49%,100%{{transform:none;opacity:1}}}}"
                f".r{row}{{animation-name:e{row}}}")
    cells = ""
    for col, week in enumerate(calendar["weeks"]):
        for day in week["contributionDays"]:
            row, level = day["weekday"], LEVELS.index(day["contributionLevel"])
            x, y = LEFT + col * PITCH, TOP + row * PITCH
            j = [rng.uniform(-1.4, 1.4) for _ in range(8)]
            square = (f"M{x+j[0]:.1f} {y+j[1]:.1f}L{x+CELL+j[2]:.1f} {y+j[3]:.1f}"
                      f"L{x+CELL+j[4]:.1f} {y+CELL+j[5]:.1f}L{x+j[6]:.1f} {y+CELL+j[7]:.1f}Z")
            cells += f'<path d="{square}" class="n"/>'
            if level:
                eaten = (x - 14 - MOUTH_X - X0) / speed - 0.016 * T
                cells += (f'<g class="c r{row}" style="animation-delay:{eaten - T:.2f}s"><path d="{square}" class="l{level}"/>'
                          f'<path d="M{x+4} {y+12}l5-7M{x+9} {y+13}l5-7" class="h"/></g>')
    stars = ""
    if theme["stars"]:
        for _ in range(38):
            stars += (f'<circle cx="{rng.randint(8,1192)}" cy="{rng.randint(6,246)}" r="{rng.uniform(1,2.4):.1f}" '
                      f'fill="#fff" opacity="{rng.uniform(.3,.85):.2f}"/>')
    levels = "".join(f".l{i+1}{{fill:{c}}}" for i, c in enumerate(theme["levels"]))
    total = f"{calendar['totalContributions']:,}"
    return f"""<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 1200 252" role="img" aria-label="A hand-drawn penguin walks along a contribution graph and eats the squares: {total} contributions in the last year">
<style>
.n{{fill:{theme['empty']};stroke:{theme['edge']};stroke-width:1.2;stroke-opacity:.55}}
[class^=l]{{stroke:{theme['ink']};stroke-width:2;stroke-linejoin:round}}{levels}
.h{{fill:none;stroke:{theme['ink']};stroke-opacity:.28;stroke-width:1.6;stroke-linecap:round}}
.c{{transform-box:fill-box;transform-origin:center;animation-duration:{T}s;animation-timing-function:linear;animation-iteration-count:infinite}}
{css}
.walk{{transform:translate(80px,{GROUND}px);animation:walk {T}s linear infinite}}
@keyframes walk{{from{{transform:translate({X0}px,{GROUND}px)}}to{{transform:translate({X1}px,{GROUND}px)}}}}
.waddle{{animation:wd .5s ease-in-out infinite alternate}}@keyframes wd{{from{{transform:rotate(-4deg)}}to{{transform:rotate(4deg)}}}}
.foot{{animation:ft .5s ease-in-out infinite alternate}}.b{{animation-delay:-.5s}}@keyframes ft{{from{{transform:translate(-5px,0)}}to{{transform:translate(6px,-7px)}}}}
.beak{{transform-origin:38px -97px;animation:bk .25s ease-in-out infinite alternate}}@keyframes bk{{to{{transform:rotate(-20deg)}}}}
.jaw{{transform-origin:38px -93px;animation:jw .25s ease-in-out infinite alternate}}@keyframes jw{{to{{transform:rotate(18deg)}}}}
.wing{{transform-origin:-4px -70px;animation:wg .5s ease-in-out infinite alternate}}@keyframes wg{{from{{transform:rotate(-6deg)}}to{{transform:rotate(22deg)}}}}
.t{{font-family:"Bradley Hand","Segoe Print","Comic Neue","Comic Sans MS",cursive;font-weight:700;font-size:27px;fill:{theme['text']}}}
@media (prefers-reduced-motion:reduce){{*{{animation:none!important}}}}
</style>
<defs><linearGradient id="s" x1="0" y1="0" x2="0" y2="1"><stop stop-color="{theme['top']}"/><stop offset="1" stop-color="{theme['bottom']}"/></linearGradient>
<clipPath id="k"><rect width="1200" height="252" rx="16"/></clipPath>
<filter id="w" x="-10%" y="-10%" width="120%" height="120%"><feTurbulence type="fractalNoise" baseFrequency=".04" numOctaves="2" seed="3"><animate attributeName="seed" values="3;8;14" dur=".75s" calcMode="discrete" repeatCount="indefinite"/></feTurbulence><feDisplacementMap in="SourceGraphic" scale="3.5" xChannelSelector="R" yChannelSelector="G"/></filter></defs>
<g clip-path="url(#k)"><rect width="1200" height="252" fill="url(#s)"/>{stars}
<text class="t" x="44" y="40">{total} contributions, one hungry penguin</text>
{cells}{penguin(theme['ink'])}</g></svg>
"""


if __name__ == "__main__":
    login, out = sys.argv[1], sys.argv[2]
    calendar = fetch(login)
    for name, theme in THEMES.items():
        with open(os.path.join(out, name), "w", encoding="utf-8") as f:
            f.write(draw(calendar, theme))
    print(f"{calendar['totalContributions']} contributions drawn")
