"""Regenerate the README use-case screenshots (macOS: Google Chrome + ImageMagick).
Run: python3 docs/images/make_screenshots.py   (writes the 6 PNGs next to this file)
"""
import os, subprocess, sys, tempfile, time

OUT = sys.argv[1] if len(sys.argv) > 1 else os.path.dirname(os.path.abspath(__file__))
HERE = tempfile.mkdtemp()  # scratch HTML stays out of the repo
CHROME = "/Applications/Google Chrome.app/Contents/MacOS/Google Chrome"

CSS = """body{margin:0;background:#f4f2ef;font-family:'PingFang TC','Noto Sans TC',-apple-system,sans-serif;color:#1a1a2e}
.wrap{padding:36px 44px}
.u{display:flex;justify-content:flex-end;margin-bottom:22px}
.u div{background:#c84b18;color:#fff;font-size:26px;padding:14px 22px;border-radius:18px 18px 4px 18px;max-width:70%}
.a{display:flex;gap:14px}
.av{width:44px;height:44px;border-radius:50%;background:#2d2420;color:#fff;font-weight:700;display:flex;align-items:center;justify-content:center;font-size:18px;flex:none}
.b{background:#fff;border:1px solid #e0dbd8;border-radius:4px 18px 18px 18px;padding:18px 24px;font-size:23px;line-height:1.6;max-width:86%;box-shadow:0 1px 3px rgba(0,0,0,.06)}
.tool{font-size:16px;color:#7a6f68;background:#f6f3f0;border-radius:6px;padding:4px 10px;display:inline-block;margin-bottom:10px;font-family:Menlo,monospace}
table{border-collapse:collapse;margin:8px 0;font-size:21px}
td{padding:7px 14px;border-bottom:1px solid #eee}
tr:last-child td{border-bottom:none}
td:not(.k){white-space:nowrap}
.k{color:#c84b18;font-weight:700}"""


def table(rows, kcol):
    out = []
    for r in rows:
        out.append("<tr>" + "".join(
            f'<td class=k>{c}</td>' if i == kcol else f"<td>{c}</td>" for i, c in enumerate(r)) + "</tr>")
    return "<table>" + "".join(out) + "</table>"


def page(q, tool, body):
    return (f"<!doctype html><meta charset=utf-8><style>{CSS}</style>"
            f"<div class=wrap><div class=u><div>{q}</div></div><div class=a><div class=av>AI</div>"
            f"<div class=b><div class=tool>{tool}</div><div>{body}</div></div></div></div>")


CASES = {
    "use-case-1-practitioner-zh": page(
        "我希望搜出有業師資源的課程", "search_all · 關鍵字：實務",
        "我用「實務」搜了全校 115-1 的課，一共 78 門<br>跟財金相關的有這 4 門："
        + table([["金控全方位人才實務", "週四 14:10", "財管碩一、碩二"],
                 ["壽險經營管理實務講座", "週二 13:10", "財管碩二"],
                 ["現代金融實務：資產管理的實戰與挑戰", "週二 14:10", "金融碩一、碩二"],
                 ["產業投資評析之方法與實務", "週五 09:10", "企研碩一、碩二"]], 0)
        + "要確認哪幾門真的有業師上課<br>我可以再幫你讀這 4 門的教學大綱"),
    "use-case-1-practitioner-en": page(
        "Find courses taught with industry practitioners", "search_all · keyword: 實務",
        "I searched all Fall 2026 courses for 實務, which means practice, and found 78.<br>These 4 are finance-related:"
        + table([["Practice of All-Round Talents in Financial Holding Company", "Thu 14:10", "Finance MS, years 1-2"],
                 ["Seminar on the Operation of Life Insurance Company", "Tue 13:10", "Finance MS, year 2"],
                 ["Modern Financial Practice: The Implementation and Challenges of Asset Management", "Tue 14:10", "Money &amp; Banking MS, years 1-2"],
                 ["Review on Industry Analysis-Methods &amp; Practice", "Fri 09:10", "MBA, years 1-2"]], 0)
        + "Want me to read their syllabi to confirm which ones bring in practitioners?"),
    "use-case-2-required-zh": page(
        "幫我排好必修課的時間", "search_courses · 財管所 → check_schedule",
        "財管所碩一這學期有 3 門必修<br>我檢查過了，<span class=k>完全不衝堂</span>："
        + table([["週一 14:10 到 17:00", "衍生性金融商品"],
                 ["週二 14:10 到 17:00", "計量經濟學"],
                 ["週四 09:10 到 12:00", "財務理論與政策"]], 1)
        + "週三、週五整天都空著，可以排選修或實習"),
    "use-case-2-required-en": page(
        "Schedule my required courses", "search_courses · Finance → check_schedule",
        "The Finance master's program has 3 required courses this term.<br>I checked them: <span class=k>no conflicts</span>."
        + table([["Mon 14:10 to 17:00", "Financial Derivatives"],
                 ["Tue 14:10 to 17:00", "Econometrics"],
                 ["Thu 09:10 to 12:00", "Financial Management: Theory and Policy"]], 1)
        + "Wednesday and Friday are completely free for electives or an internship."),
    "use-case-4-evening-zh": page(
        "我白天要實習，幫我篩出晚上時段的選修課", "search_courses · 財管所 → 篩 18:10 以後",
        "財管所這學期晚上的選修有 2 門："
        + table([["金融商品與交易策略", "週四 18:10 到 21:00", "3 學分"],
                 ["創業投資管理", "週四 18:10 到 21:00", "3 學分"]], 0)
        + "這兩門時間<span class=k>完全重疊</span>，只能二選一"),
    "use-case-4-evening-en": page(
        "I intern during the day. Find electives that meet in the evening.", "search_courses · Finance → filter after 18:10",
        "The Finance program has 2 evening electives this term:"
        + table([["Financial Instruments and Trading Strategies", "Thu 18:10 to 21:00", "3 credits"],
                 ["Venture Capital Investment Management", "Thu 18:10 to 21:00", "3 credits"]], 0)
        + "Both run Thu 18:10 to 21:00, so they <span class=k>fully overlap</span>: pick one."),
}

os.makedirs(OUT, exist_ok=True)
for name, html in CASES.items():
    h = os.path.join(HERE, name + ".html")
    png = os.path.join(OUT, name + ".png")
    open(h, "w").write(html)
    if os.path.exists(png):
        os.remove(png)
    p = subprocess.Popen([CHROME, "--headless=new", "--disable-gpu", "--hide-scrollbars",
                          "--window-size=1400,900", f"--screenshot={png}", f"file://{h}"],
                         stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
    for _ in range(60):  # Chrome doesn't exit by itself; wait for the file then kill
        if os.path.exists(png) and os.path.getsize(png) > 0:
            time.sleep(0.5)
            break
        time.sleep(0.5)
    p.kill()
    subprocess.run(["magick", png, "-trim", "+repage", "-bordercolor", "#f4f2ef", "-border", "28", png], check=True)
    print(name, subprocess.run(["magick", "identify", "-format", "%wx%h", png], capture_output=True, text=True).stdout)
