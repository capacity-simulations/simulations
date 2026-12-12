#!/usr/bin/env python3
"""Finish article-sims/: thumbs into the catalog and meta files, then index.html (gallery by tree) and README.md.
usage: finish.py <article-sims dir>"""
import html, json, sys
from collections import defaultdict
from pathlib import Path

OUT = Path(sys.argv[1])
cat = json.load(open(OUT / "catalog.json"))
for r in cat["sims"]:
    d = OUT / r["path"]
    for t in ("thumb.jpg", "thumb.png"):
        if (d / t).exists() and not r.get("variant"):
            r["thumb"] = f"{r['path']}/{t}"
    if r.get("shared_with"):
        own = r["file"].rsplit("/", 1)[0]
        for t in ("thumb.jpg", "thumb.png"):
            if (OUT / own / t).exists():
                r["thumb"] = f"{own}/{t}"
    if (d / "meta.json").exists() and not r.get("variant"):
        (d / "meta.json").write_text(json.dumps(r, indent=2, ensure_ascii=False) + "\n")
json.dump(cat, open(OUT / "catalog.json", "w"), indent=1, ensure_ascii=False)

LEVEL_NAME = {"high-school": "High school", "undergraduate": "Undergraduate", "graduate": "Graduate", "wiki": "Wiki articles"}
groups = defaultdict(lambda: defaultdict(list))
for r in cat["sims"]:
    top = r["path"].split("/")[0]
    course = r["path"].split("/")[1]
    groups[top][course].append(r)


def card(r):
    t = html.escape(r.get("title") or r.get("article_title") or r["article"].replace("-", " "))
    sub = f"{r['number']} · {html.escape(r.get('article_title') or r['article'].replace('-', ' '))}"
    lvl = r["level"]
    badge = {"bar": "bar", "A": "A", "A-": "A−", "B+": "B+", "B": "B", "B-": "B−"}.get(r["quality"], r["quality"])
    img = f'<img loading="lazy" src="{html.escape(r["thumb"])}" alt="">' if r.get("thumb") else '<div class="noimg">no picture</div>'
    note = ""
    if r.get("shared_with"):
        note = f'<div class="note">same sim as {r["shared_with"].upper()}</div>'
    if r.get("variant"):
        note = '<div class="note">alternative version</div>'
    if r.get("article_match") == "probable":
        note += '<div class="note warn">article match not confirmed</div>'
    return (f'<a class="card" href="{html.escape(r["file"])}">{img}<div class="body"><div class="t">{t}</div>'
            f'<div class="s">{sub}</div><div class="tags"><span>{lvl}</span><span>{badge}</span>'
            f'<span>{html.escape(r["set"])}</span></div>{note}</div></a>')


parts = []
for top in ("high-school", "undergraduate", "graduate", "wiki"):
    if top not in groups:
        continue
    n = sum(len(v) for v in groups[top].values())
    parts.append(f'<h2>{LEVEL_NAME[top]} <small>{n}</small></h2>')
    for course in sorted(groups[top]):
        rows = sorted(groups[top][course], key=lambda r: ([int(x) for x in str(r["number"]).split(".")], r["level"]))
        parts.append(f'<h3>{html.escape(course.replace("-", " ").capitalize())}</h3><div class="grid">'
                     + "".join(card(r) for r in rows) + "</div>")

page = f"""<!DOCTYPE html><html lang="en"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1">
<title>Article simulations</title><style>
body{{font:15px/1.45 system-ui,-apple-system,sans-serif;margin:0;background:#f6f7f9;color:#1d2330}}
header{{padding:28px 32px 8px}}h1{{margin:0 0 4px;font-size:26px}}header p{{margin:0;color:#5b6475}}
main{{padding:0 32px 48px}}h2{{margin:32px 0 4px;font-size:21px}}h2 small{{color:#7a8396;font-weight:500}}
h3{{margin:18px 0 10px;font-size:15px;color:#3c4558;text-transform:none}}
.grid{{display:grid;grid-template-columns:repeat(auto-fill,minmax(250px,1fr));gap:14px}}
.card{{background:#fff;border:1px solid #e2e5ea;border-radius:10px;overflow:hidden;color:inherit;text-decoration:none;display:flex;flex-direction:column}}
.card:hover{{border-color:#8aa4e8}}.card img,.noimg{{width:100%;aspect-ratio:16/10;object-fit:cover;background:#e9ecf1;display:block}}
.noimg{{display:flex;align-items:center;justify-content:center;color:#8a93a5;font-size:13px}}
.body{{padding:10px 12px 12px}}.t{{font-weight:600}}.s{{color:#5b6475;font-size:13px;margin-top:2px}}
.tags{{margin-top:8px;display:flex;gap:6px;flex-wrap:wrap}}.tags span{{font-size:12px;background:#eef1f6;border-radius:5px;padding:1px 7px;color:#3c4558}}
.note{{font-size:12px;color:#5b6475;margin-top:6px}}.warn{{color:#a15c00}}
</style></head><body><header><h1>Article simulations</h1>
<p>{sum(1 for r in cat['sims'] if not r.get('shared_with'))} sims placed by the stage curriculum tree: level, course, module, article. Generated from catalog.json.</p></header>
<main>{''.join(parts)}</main></body></html>
"""
(OUT / "index.html").write_text(page)
print("index:", len(cat["sims"]), "rows")
