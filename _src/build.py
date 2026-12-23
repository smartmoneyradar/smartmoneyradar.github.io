#!/usr/bin/env python3
"""Build the public site.
Reads data.json (repo root) and _src/template.html; writes index.html, robots.txt and
sitemap.xml to the repo root. Edit data.json or the template, never index.html.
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

inv = []
for i in d["investors"]:
    src_links = " · ".join(f'<a href="{e(s["u"])}" rel="nofollow noopener">{e(s["t"])}</a>' for s in i.get("sources", []))
    inv.append(f'<article><h3>{e(ko(i["name"]))} ({e(i["name"]["en"])}) · {e(i.get("org"))}</h3>'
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
<script type="application/ld+json">{json.dumps({"@context":"https://schema.org","@type":"WebSite","name":"스마트머니 레이더","alternateName":"Smart Money Radar","url":URL+"/","inLanguage":["ko","en"],"description":desc}, ensure_ascii=False)}</script>
'''
out = re.sub(r'<meta name="claude:search"[^>]*>\n?', "", src)
out = out.replace("<title>스마트머니 레이더</title>", "<title>스마트머니 레이더 · 유명 투자자 포지션과 관점 한눈에</title>\n" + head, 1)
out = out.replace('<div class="grid" id="ig"></div>', '<div class="grid" id="ig">' + "".join(inv) + "</div>", 1)
out = out.replace('<ol class="feed" id="fl"></ol>', '<ol class="feed" id="fl">' + "".join(feed) + "</ol>", 1)
assert 'id="ig"><article>' in out and 'id="fl"><li>' in out, "template changed: containers not found"

site = ROOT
(site / "index.html").write_text(out, encoding="utf-8")
(site / "robots.txt").write_text(f"User-agent: *\nAllow: /\nSitemap: {URL}/sitemap.xml\n", encoding="utf-8")
(site / "sitemap.xml").write_text(f'<?xml version="1.0" encoding="UTF-8"?>\n<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9"><url><loc>{URL}/</loc><lastmod>{d["updated"][:10]}</lastmod><changefreq>daily</changefreq></url></urlset>\n', encoding="utf-8")
print("built", site, "for", URL)
