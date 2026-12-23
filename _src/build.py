#!/usr/bin/env python3
"""Build the public site.
Reads data.json (repo root) and _src/template.html; writes index.html, robots.txt,
sitemap.xml and one folder per page (/burry/, /berkshire/, /sp500-2027/ ...) to the repo root.
Edit data.json or the template, never the generated files.
Usage: python3 _src/build.py [SITE_URL]"""
import json, html, sys, pathlib, re
SRC = pathlib.Path(__file__).resolve().parent
ROOT = SRC.parent
URL = (sys.argv[1] if len(sys.argv) > 1 else "https://smartmoneyradar.github.io").rstrip("/")
src = (SRC / "template.html").read_text(encoding="utf-8")
d = json.loads((ROOT / "data.json").read_text(encoding="utf-8"))
e = lambda s: html.escape(str(s or ""), quote=True)
ko = lambda v: v.get("ko", "") if isinstance(v, dict) else (v or "")
ST = {"bull": "강세", "neutral": "중립", "bear": "경계", "none": "확인 대기"}

link = lambda i: e(ko(i["name"])) if i["stance"] == "none" else f'<a href="/{e(i["id"])}/">{e(ko(i["name"]))}</a>'

inv = []
for i in d["investors"]:
    src_links = " · ".join(f'<a href="{e(s["u"])}" rel="nofollow noopener">{e(s["t"])}</a>' for s in i.get("sources", []))
    inv.append(f'<article><h3>{link(i)} ({e(i["name"]["en"])}) · {e(i.get("org"))}</h3>'
               f'<p>{ST.get(i["stance"], "")} · {e(i.get("asof") or "")}</p>'
               f'<p>{e(ko(i.get("view")))}</p><p>{e(ko(i.get("summary")))}</p>'
               f'<p>{e(ko(i.get("bio")))}</p><p>{src_links}</p></article>')
feed = [f'<li><time>{e(f["d"])}</time> {e(f["w"])}: {e(ko(f["x"]))} <a href="{e(f["u"])}" rel="nofollow noopener">원문</a></li>'
        for f in sorted(d["feed"], key=lambda f: f["d"], reverse=True)]

names = ", ".join(i["name"]["ko"] for i in d["investors"][:12])
desc = (f"유명 투자자 {len(d['investors'])}명과 대형 기관, 월가 은행의 최신 포지션과 시장 관점을 한국어로 매일 두 번 정리합니다. "
        f"{names} 등의 X 글 요약, 개인 투자자 vs 스마트머니 관심 종목 TOP 5 비교.")
head = f'''<meta name="description" content="{e(desc)}">
<link rel="canonical" href="{URL}/">
<meta property="og:type" content="website"><meta property="og:url" content="{URL}/">
<meta property="og:title" content="스마트머니 레이더 · Smart Money Radar"><meta property="og:description" content="{e(desc)}">
<meta property="og:locale" content="ko_KR"><meta name="twitter:card" content="summary">
<script type="application/ld+json">{json.dumps({"@context":"https://schema.org","@type":"WebSite","name":"스마트머니 레이더","alternateName":"Smart Money Radar","url":URL+"/","inLanguage":["ko","en"],"description":desc}, ensure_ascii=False).replace("</", "<"+chr(92)+"/")}</script>
'''
out = re.sub(r'<meta name="claude:search"[^>]*>\n?', "", src)
out = out.replace("<title>스마트머니 레이더</title>", "<title>스마트머니 레이더 · 유명 투자자 포지션과 관점 한눈에</title>\n" + head, 1)
out = out.replace('<div class="grid" id="ig"></div>', '<div class="grid" id="ig">' + "".join(inv) + "</div>", 1)
out = out.replace('<ol class="feed" id="fl"></ol>', '<ol class="feed" id="fl">' + "".join(feed) + "</ol>", 1)
assert 'id="ig"><article>' in out and 'id="fl"><li>' in out, "template changed: containers not found"

site = ROOT
(site / "index.html").write_text(out, encoding="utf-8")

# ---------------------------------------------------------------- sub-pages
en = lambda v: v.get("en", v.get("ko", "")) if isinstance(v, dict) else (v or "")
def bi(k, n): return f'<span class="ko">{k}</span><span class="en">{n}</span>'
def b2(v): return e(v) if not isinstance(v, dict) else bi(e(ko(v)), e(en(v)))
STB = {"bull": ("강세", "Bullish"), "neutral": ("중립", "Neutral"), "bear": ("경계", "Cautious")}
KIND = {"x": ("X 글", "X post"), "talk": ("발언·인터뷰", "Remarks"), "trade": ("매매", "Trade"),
        "filing": ("공시", "Filing"), "ib": ("IB 리서치", "Bank research"), "research": ("IB 리서치", "Bank research")}
SIDE = {"long": ("롱·보유", "Long", "c-buy"), "cut": ("축소", "Cutting", "c-cut"), "short": ("숏", "Short", "c-short")}
styles = "".join(re.findall(r"<style>.*?</style>", src, re.S))
fonts = "\n".join(re.findall(r'<link [^>]*fonts\.[^>]*>', src))
header = re.search(r'<header class="top">.*?</header>', src, re.S).group(0).replace('href="#top"', 'href="/"').replace('href="#', 'href="/#')
footer = re.search(r"<footer>.*?</footer>", src, re.S).group(0)
CSS = """<style>
.pg{max-width:860px;margin:0 auto;padding:28px 20px 56px}
.crumb{font-size:13px;color:var(--mute);margin:0 0 20px}.crumb a{color:inherit}
.pg h1{font-size:clamp(28px,4vw,40px);line-height:1.2}
.pg .who1{color:var(--mute);font-size:14px;margin:8px 0 0}
.pg .lead{font:500 clamp(18px,2.2vw,22px)/1.5 var(--serif);margin:12px 0 0}
.pg .ln{display:flex;gap:12px;align-items:center;margin-top:24px;font-size:13px;color:var(--mute);flex-wrap:wrap}
.pg section{border-top:1px solid var(--ink);margin-top:32px;padding-top:14px}
.pg h2{font:600 15px/1.4 var(--sans);margin:0 0 10px}
.pg section p{margin:0 0 8px}.pg .bio{margin-top:20px}
.pg .kv{padding:7px 0;border-bottom:1px solid var(--line);display:grid;grid-template-columns:6em minmax(0,1fr);gap:8px}
.pg .srcs{margin:0;padding:0}.pg .sm{font-size:13px;color:var(--mute)}
.others{display:flex;flex-wrap:wrap;gap:6px 16px;font-size:14px}
.bt td,.bt th{padding:10px 6px}.bt td:first-child,.bt th:first-child{padding-left:0}
.num{font-variant-numeric:tabular-nums}
</style>"""
JS = """<script>{const H=document.documentElement,k=document.getElementById('lk'),n=document.getElementById('le'),T=document.title,E=document.body.dataset.en;
const set=l=>{H.classList.toggle('en',l==='en');H.lang=l;k.setAttribute('aria-pressed',l==='ko');n.setAttribute('aria-pressed',l==='en');document.title=l==='en'?E:T;try{localStorage.setItem('smr-lang',l)}catch(e){}};
k.addEventListener('click',()=>set('ko'));n.addEventListener('click',()=>set('en'));let s='ko';try{s=localStorage.getItem('smr-lang')||'ko'}catch(e){}if(s==='en')set('en')}</script>"""
upd = d["updated"][:16].replace("T", " ") + " KST"
paths = []

def page(slug, title, title_en, desc, crumb, body):
    ld = json.dumps({"@context": "https://schema.org", "@type": "WebPage", "name": title, "description": desc,
                     "url": f"{URL}/{slug}/", "inLanguage": ["ko", "en"], "dateModified": d["updated"],
                     "isPartOf": {"@type": "WebSite", "name": "스마트머니 레이더", "url": URL + "/"}}, ensure_ascii=False).replace("</", "<\\/")
    doc = f"""<!DOCTYPE html>
<html lang="ko"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width, initial-scale=1">
<title>{e(title)} | 스마트머니 레이더</title>
<meta name="description" content="{e(desc)}"><link rel="canonical" href="{URL}/{slug}/">
<meta property="og:type" content="article"><meta property="og:url" content="{URL}/{slug}/"><meta property="og:title" content="{e(title)}">
<meta property="og:description" content="{e(desc)}"><meta property="og:site_name" content="스마트머니 레이더"><meta property="og:locale" content="ko_KR"><meta name="twitter:card" content="summary">
<script type="application/ld+json">{ld}</script>
{fonts}{styles}{CSS}</head><body data-en="{e(title_en)} | Smart Money Radar">
{header}
<main class="pg"><p class="crumb"><a href="/">{bi("스마트머니 레이더", "Smart Money Radar")}</a> › {crumb}</p>
{body}
<p class="sm" style="margin-top:32px">{bi("데이터 갱신", "Data updated")} {e(upd)}</p></main>
{footer}{JS}</body></html>
"""
    (site / slug).mkdir(exist_ok=True)
    (site / slug / "index.html").write_text(doc, encoding="utf-8")
    paths.append(slug)

def clip(t, n=150): return t if len(t) <= n else t[:n].rsplit(" ", 1)[0] + "…"
def srcs(l, extra=""): return '<div class="srcs">' + "".join(f'<a href="{e(x["u"])}" rel="nofollow noopener">{e(x["t"])} ↗</a>' for x in l) + extra + "</div>"
def chips(l, c): return ' <span class="sep">·</span> '.join(f'<span class="chip {c}">{b2(x)}</span>' for x in l)
def sec(k, n, inner): return f"<section><h2>{bi(k, n)}</h2>{inner}</section>" if inner else ""
sym = lambda x: ("GOOGL" if (t := en(x).split()[0]) == "GOOG" else t)

live = [i for i in d["investors"] if i["stance"] != "none"]
book = {}   # ticker -> [(id, name, side)]
for i in live:
    for side in SIDE:
        for t in i.get(side) or []: book.setdefault(sym(t), []).append((i["id"], i["name"], side))
for s in d["institutions"]:
    seen = set()
    for side, l in (("cut", s.get("cuts") or []), ("long", s.get("adds") or []), ("long", [t for t, _ in s["top"]])):
        for t in l:
            if sym(t) not in seen and sym(t) != "GOLD":  # in a 13F, GOLD is the miner Barrick, not the metal
                seen.add(sym(t)); book.setdefault(sym(t), []).append((s["id"], s["name"], side))

def overlap(pid):
    rows = []
    for t, l in book.items():
        if any(x[0] == pid for x in l) and any(x[0] != pid for x in l):
            who = ' <span class="sep">·</span> '.join(f'<a href="/{e(a)}/">{b2(n)}</a> <span class="{SIDE[s][2]}">{bi(*SIDE[s][:2])}</span>' for a, n, s in l if a != pid)
            rows.append(f'<div class="kv"><b>{e(t)}</b><span>{who}</span></div>')
    return "".join(rows)

def others(pid):
    return ('<div class="others">' + "".join(f'<a href="/{e(x["id"])}/">{b2(x["name"])}</a>' for x in live + d["institutions"] if x["id"] != pid)
            + (f'<a href="/sp500-2027/">{bi("2027년 S&amp;P 500 전망", "2027 S&amp;P 500 targets")}</a>' if pid else "") + "</div>")

for i in live:
    k, n = ko(i["name"]), en(i["name"])
    pos = "".join(f'<div class="kv"><b>{bi(*SIDE[s][:2])}</b><span>{chips(i[s], SIDE[s][2])}</span></div>' for s in SIDE if i.get(s))
    if i.get("holdings"): pos += f'<div class="kv"><b>{bi("보유 메모", "Holdings")}</b><span>{b2(i["holdings"])}</span></div>'
    tl = "".join(f'<li><time datetime="{e(f["d"])}">{e(f["d"][5:].replace("-", "."))}</time><div><span class="tag" style="margin:0">{bi(*KIND.get(f["k"], (f["k"], f["k"])))}</span><p>{b2(f["x"])}</p><a href="{e(f["u"])}" rel="nofollow noopener">{bi("원문", "Source")} ↗</a></div></li>'
                 for f in sorted(d["feed"], key=lambda f: f["d"], reverse=True) if f["w"] == n)
    body = (f'<h1>{bi(e(k) + " 포지션과 최근 발언", e(n) + ": positions and recent views")}</h1>'
            f'<p class="who1">{bi(e(n), e(k))} · {b2(i["org"])} · {b2(i["style"])}</p>'
            f'<div class="ln"><span class="st {e(i["stance"])}">{bi(*STB[i["stance"]])}</span><span>{e(i["asof"])} {bi("기준", "as of")}</span></div>'
            f'<p class="lead">{b2(i["view"])}</p>' + (f'<p class="bio">{b2(i["bio"])}</p>' if i.get("bio") else "")
            + sec("공개된 포지션", "Disclosed positions", pos)
            + sec("최근 내용", "Latest", f'<p>{b2(i["summary"])}</p>' + srcs(i["sources"], f'<a href="https://x.com/{e(i["handle"])}" rel="nofollow noopener">@{e(i["handle"])} · {bi("X에서 보기", "View on X")} ↗</a>'))
            + sec("날짜별 기록", "Timeline", f'<ol class="feed">{tl}</ol>' if tl else "")
            + sec("같은 종목을 보는 투자자", "Others in the same names", overlap(i["id"]))
            + sec("다른 투자자와 기관", "More investors and institutions", others(i["id"])))
    page(i["id"], f"{k}({n}) 포지션과 최근 발언", f"{n}: positions and recent views",
         clip(f'{k} {STB[i["stance"]][0]} 관점, {i["asof"]} 기준. {ko(i["view"])}'), b2(i["name"]), body)

for s in d["institutions"]:
    k, n = ko(s["name"]), en(s["name"])
    y, mo = int(s["filed"][:4]), int(s["filed"][5:7])
    q = (mo - 1) // 3 or 4
    if q == 4: y -= 1
    mw = max(w for _, w in s["top"])
    bars = "".join(f'<div class="hb"><b>{e(t)}</b><div class="t"><div class="f" style="width:{w/mw*100:.1f}%"></div></div><span>{w:.1f}%</span></div>' for t, w in s["top"])
    chg = (f'<div class="kv"><b>{bi("늘림", "Added")}</b><span>{chips(s["adds"], "c-buy")}</span></div>' if s.get("adds") else "") + \
          (f'<div class="kv"><b>{bi("줄임", "Cut")}</b><span>{chips(s["cuts"], "c-cut")}</span></div>' if s.get("cuts") else "")
    body = (f'<h1>{bi(f"{e(k)} 13F 포트폴리오", f"{e(n)} 13F portfolio")}</h1><p class="who1">{bi(e(n), e(k))} · {b2(s["who"])}</p>'
            f'<div class="ln"><span>{bi(f"{y}년 {q}분기", f"Q{q} {y}")}</span><span>{bi("제출", "Filed")} {e(s["filed"])}</span><span>{e(s["value"])}</span><span>{s["count"]:,} {bi("종목", "positions")}</span></div>'
            f'<p class="lead">{b2(s["note"])}</p>'
            + sec("비중 상위 종목", "Largest holdings", bars) + sec("이번 분기에 바뀐 것", "Changes this quarter", chg)
            + sec("같은 종목을 보는 투자자", "Others in the same names", overlap(s["id"]))
            + sec("출처와 한계", "Sources and limits", f'<p class="sm">{bi("13F는 미국 상장 롱 포지션만 보여주고, 분기 말 기준이라 최대 45일 늦습니다.", "13Fs show only US-listed long positions and lag by up to 45 days after quarter-end.")}</p>' + srcs(s["sources"]))
            + sec("다른 투자자와 기관", "More investors and institutions", others(s["id"])))
    page(s["id"], f"{k} 13F 포트폴리오 ({y}년 {q}분기)", f"{n} 13F portfolio (Q{q} {y})",
         clip(f'{k} {y}년 {q}분기 13F. 상위 종목 {", ".join(t for t, _ in s["top"][:4])}. {ko(s["note"])}'), b2(s["name"]), body)

import statistics
base, bk = d["market"]["spx"], sorted(d["banks"], key=lambda b: -b["t"])
med = statistics.median(b["t"] for b in bk)
sg = lambda v: ("+" if v > 0 else "−" if v < 0 else "") + f"{abs(v):.1f}%"
row = "".join(f'<tr><td><a href="{e(b["u"])}" rel="nofollow noopener">{e(b["n"])} ↗</a></td><td class="num">{b["t"]:,}</td><td class="num {"up" if b["t"] >= base else "dn"}">{sg((b["t"]/base-1)*100)}</td>'
              f'<td class="num">{(f"{b["p"]:,}" + (f" ({e(b["d"])})" if b.get("d") else "")) if b.get("p") else "—"}</td></tr>' for b in bk)
tbl = (f'<table class="bt"><thead><tr><th>{bi("은행", "Bank")}</th><th>{bi("목표치", "Target")}</th><th>{bi("현재 대비", "vs latest close")}</th><th>{bi("이전 목표", "Previous")}</th></tr></thead><tbody>{row}</tbody></table>')
sd = d["market"]["spxDate"]
body = (f'<h1>{bi("2027년 S&amp;P 500 전망: 월가 목표치 비교", "2027 S&amp;P 500 targets from Wall Street")}</h1>'
        f'<div class="ln"><span>{bi(f"은행·증권사 {len(bk)}곳", f"{len(bk)} firms")}</span><span>{bi("S&amp;P 500 종가", "S&amp;P 500 close")} {base:,.2f} ({e(sd)})</span></div>'
        f'<p class="lead">{bi(f"중간값은 {med:,.0f}로, 현재보다 {abs(med/base-1)*100:.1f}% {"높습니다" if med >= base else "낮습니다"}. 가장 높은 곳은 {e(bk[0]["n"])}({bk[0]["t"]:,}), 가장 낮은 곳은 {e(bk[-1]["n"])}({bk[-1]["t"]:,})입니다.", f"The median is {med:,.0f}, {sg((med/base-1)*100)} from the latest close. Highest: {e(bk[0]["n"])} ({bk[0]["t"]:,}). Lowest: {e(bk[-1]["n"])} ({bk[-1]["t"]:,}).")}</p>'
        + sec("은행별 목표치", "Targets by firm", tbl) + sec("투자자와 기관", "Investors and institutions", others("")))
page("sp500-2027", "2027년 S&P 500 전망: 월가 은행별 목표치 비교", "2027 S&P 500 targets from Wall Street",
     f"월가 {len(bk)}곳의 2027년 말 S&P 500 목표치. 중간값 {med:,.0f}, 최고 {bk[0]['n']} {bk[0]['t']:,}, 최저 {bk[-1]['n']} {bk[-1]['t']:,}. 현재 지수 대비 상승 여력과 목표 변경 내역.",
     bi("2027년 S&amp;P 500 전망", "2027 S&amp;P 500 targets"), body)

# an investor who went back to "none" loses the page
for i in d["investors"]:
    f = site / i["id"] / "index.html"
    if i["id"] not in paths and f.exists(): f.unlink()

(site / "robots.txt").write_text(f"User-agent: *\nAllow: /\nSitemap: {URL}/sitemap.xml\n", encoding="utf-8")
(site / "sitemap.xml").write_text('<?xml version="1.0" encoding="UTF-8"?>\n<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">'
    + "".join(f'<url><loc>{URL}/{p + "/" if p else ""}</loc><lastmod>{d["updated"][:10]}</lastmod></url>' for p in [""] + paths) + "</urlset>\n", encoding="utf-8")
print("built", site, "for", URL, "-", len(paths), "sub-pages")
