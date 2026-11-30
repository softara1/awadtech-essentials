#!/usr/bin/env python3
"""Slim interactive essentials catalog for Forumotion h-pages (hard cap 127,999 chars).
Arabic-only, JS-rendered cards, search + category tabs, brand icons via cdn.simpleicons.org
(fallback: colored letter tile), official + direct-download + blog links.
Imports build2 as B (E metadata, ordered categories, DL)."""
import json, re, sys, io, os
sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding="utf-8")
PROTECT = "--protect" in sys.argv
if PROTECT: sys.argv.remove("--protect")
import build2 as B

BLOG = "https://almoatn.blogspot.com/p/blog-page_68.html"

def best_dl(name):
    d = B.DL.get(name)
    if not d: return None
    arches = d.get("arches") or {}
    for k in ("x64","arm64","x86"):
        if k in arches and arches[k].get("url"): return arches[k]["url"]
    for v in arches.values():
        if v.get("url"): return v["url"]
    return None

def icon_title(name):
    ic = B.ICONS.get(name) or {}
    data = ic.get("data","")
    m = re.search(r"<title>([^<]+)</title>", data)
    return m.group(1) if m else name

def slugify(t):
    s = t.lower()
    s = s.replace("&","and").replace(".","dot").replace("+","plus").replace("#","sharp")
    s = re.sub(r"[^a-z0-9]+","", s.replace("dot","").replace("sharp","sharp"))
    return s

# verified slugs cache
OK = {}
if os.path.exists("slugs_ok.json"):
    OK = json.load(open("slugs_ok.json", encoding="utf-8"))

rows = []
cand = {}
for (order, car, cen), progs in B.ordered:
    for p in sorted(progs, key=lambda p:(B.PIN.get(p["name"],1), p["name"].lower())):
        name = p["name"]
        e = B.E.get(name) or ("", "", "#5a6b8c", None, None, None)
        title = icon_title(name)
        slug = slugify(title)
        cand[name] = slug
        rows.append([name, cen, p.get("ver") or "", e[0], p.get("official_download_url") or "",
                     best_dl(name) or "", p.get("blog_post_url") or "", OK.get(name,""), e[2] or "#5a6b8c"])

if not OK:
    json.dump(cand, open("slugs_cand.json","w",encoding="utf-8"), ensure_ascii=False, indent=0)
    print("wrote slugs_cand.json - verify then rerun")
    sys.exit(0)

cats = [(cen, car) for (order, car, cen), _ in B.ordered]

CSS = """*{box-sizing:border-box;margin:0;padding:0}body{font-family:'Cairo',Tahoma,sans-serif;background:var(--bg);color:var(--tx);direction:rtl}
:root{--bg:#eef1f8;--tx:#1a2233;--mut:#5a6b8c;--card:#fff;--bd:#e3e8f2}
#bar{position:sticky;top:0;z-index:50;background:var(--pr);color:#fff;padding:10px 14px;display:flex;align-items:center;justify-content:space-between;gap:8px;box-shadow:0 2px 10px rgba(0,0,0,.18)}
#bar b{font-size:15px}#bar a{color:#fff;text-decoration:none;font-size:12px;font-weight:700;background:rgba(255,255,255,.16);padding:5px 11px;border-radius:20px}
#tools{position:sticky;top:44px;z-index:40;background:var(--bg);padding:10px 10px 6px}
#q{width:100%;padding:11px 14px;border:2px solid var(--bd);border-radius:12px;font:inherit;font-size:15px;background:var(--card);color:var(--tx);outline:none}
#q:focus{border-color:var(--pr)}
#chips{display:flex;gap:6px;overflow-x:auto;padding:8px 2px;scrollbar-width:none}
#chips::-webkit-scrollbar{display:none}
.chip{flex:0 0 auto;padding:6px 12px;border-radius:18px;border:1.5px solid var(--bd);background:var(--card);color:var(--mut);font:inherit;font-size:12.5px;font-weight:700;cursor:pointer;white-space:nowrap}
.chip.on{background:var(--pr);border-color:var(--pr);color:#fff}
#grid{display:grid;grid-template-columns:1fr;gap:10px;padding:6px 10px 20px}
@media(min-width:560px){#grid{grid-template-columns:repeat(auto-fill,minmax(250px,1fr))}}
.c{background:var(--card);border:1px solid var(--bd);border-radius:14px;padding:12px;display:flex;flex-direction:column;gap:6px}
.c .h{display:flex;align-items:center;gap:10px}
.ic{width:38px;height:38px;border-radius:9px;flex:0 0 auto;background:var(--c,#888);display:flex;align-items:center;justify-content:center;color:#fff;font-weight:800;font-size:17px}
.ic.m{-webkit-mask:var(--u) center/contain no-repeat;mask:var(--u) center/contain no-repeat}
.c .n{font-weight:800;font-size:14.5px;line-height:1.3}
.c .v{font-size:11px;color:var(--ac);font-weight:700;background:color-mix(in srgb,var(--ac) 12%,transparent);padding:1px 7px;border-radius:10px;margin-inline-start:6px;white-space:nowrap}
.c .d{font-size:12.5px;color:var(--mut);line-height:1.55;display:-webkit-box;-webkit-line-clamp:2;-webkit-box-orient:vertical;overflow:hidden}
.c .b{display:flex;gap:6px;flex-wrap:wrap;margin-top:auto;padding-top:4px}
.c .b a{font-size:11.5px;font-weight:700;text-decoration:none;padding:5px 10px;border-radius:9px;border:1.5px solid var(--bd);color:var(--pr)}
.c .b a.dl{background:var(--pr);border-color:var(--pr);color:#fff}
.c .b a.bl{color:var(--ac)}
#none{display:none;text-align:center;color:var(--mut);padding:30px;font-size:14px}
#ft{padding:16px 14px 26px;text-align:center;font-size:12px;color:var(--mut);line-height:1.9}
#ft a{color:var(--pr);font-weight:700;text-decoration:none}"""

JS = """var grid=document.getElementById('grid'),chips=document.getElementById('chips'),q=document.getElementById('q'),none=document.getElementById('none');
var cur='*',term='';
var SI='https://cdn.jsdelivr.net/npm/simple-icons@16.39.0/icons/';
function tile(r){var s=document.createElement('span');s.className='ic';s.style.setProperty('--c',r[8]);s.textContent=r[0].trim().charAt(0);return s}
function card(r){var c=document.createElement('div');c.className='c';
var h=document.createElement('div');h.className='h';
if(r[7]){var s=document.createElement('span');s.className='ic m';s.style.setProperty('--c',r[8]);s.style.setProperty('--u','url('+SI+r[7]+'.svg)');h.appendChild(s)}else h.appendChild(tile(r));
var n=document.createElement('div');n.className='n';n.textContent=r[0];
if(r[2]){var v=document.createElement('span');v.className='v';v.textContent='v'+r[2];n.appendChild(v)}
h.appendChild(n);c.appendChild(h);
var d=document.createElement('div');d.className='d';d.textContent=r[3];c.appendChild(d);
var b=document.createElement('div');b.className='b';
function a(u,t,cl){if(!u)return;var x=document.createElement('a');x.href=u;x.target='_blank';x.rel='noopener';x.textContent=t;if(cl)x.className=cl;b.appendChild(x)}
a(r[4],'الموقع الرسمي');a(r[5],'تحميل مباشر','dl');a(r[6],'الشرح في المدونة','bl');
c.appendChild(b);return c}
var all=DATA.map(function(r){var el=card(r);return{r:r,el:el}});
function draw(){grid.innerHTML='';var n=0;
all.forEach(function(o){var r=o.r;
var ok=(cur==='*'||r[1]===cur)&&(!term||((r[0]+' '+r[3]).toLowerCase().indexOf(term)>-1));
if(ok){grid.appendChild(o.el);n++}});
none.style.display=n?'none':'block'}
chips.innerHTML='';
CATS.forEach(function(c){var k=c[0],t=c[1];
var cnt=k==='*'?DATA.length:DATA.filter(function(r){return r[1]===k}).length;
var b=document.createElement('button');b.className='chip'+(k===cur?' on':'');b.textContent=t+' ('+cnt+')';
b.onclick=function(){cur=k;[...chips.children].forEach(function(x){x.classList.remove('on')});b.classList.add('on');draw()};
chips.appendChild(b)});
q.addEventListener('input',function(){term=q.value.trim().toLowerCase();draw()});
draw();"""

def emit(site, home, primary, primary_h, accent, signoff, rights, out):
    style = ":root{--pr:%s;--prh:%s;--ac:%s}" % (primary, primary_h, accent)
    data = json.dumps(rows, ensure_ascii=False, separators=(',',':'))
    catsj = json.dumps([["*","الكل"]]+[[cen,car] for cen,car in cats], ensure_ascii=False, separators=(',',':'))
    last = max((p.get("last_checked") or "" for (o,car,cen),ps in B.ordered for p in ps), default="")
    html = """<!DOCTYPE html>
<html lang="ar" dir="rtl"><head><meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>البرامج الأساسية بعد الفورمات | %s</title>
<meta name="description" content="مجموعة مختارة من البرامج المجانية الرسمية بعد الفورمات مع روابط التحميل المباشر — %s">
<link rel="stylesheet" href="https://fonts.googleapis.com/css2?family=Cairo:wght@400;700;800&display=swap">
<style>%s
%s</style></head><body>
<div id="bar"><b>%s — البرامج الأساسية بعد الفورمات</b><a href="%s">← الرئيسية</a></div>
<div id="tools"><input id="q" type="search" placeholder="ابحث عن برنامج…"><div id="chips"></div></div>
<div id="grid"></div><div id="none">لا نتائج مطابقة</div>
<div id="ft">%d برنامجاً مجانياً بروابط رسمية — آخر فحص: %s<br>
النسخة الكاملة (أوامر التثبيت الجماعي والفلترة المتقدمة): <a href="%s">صفحة البرامج الأساسية على المدونة</a><br>%s<br>
<span style="opacity:.85">جميع الحقوق محفوظة ل%s © 2026 — <a id="awad-credit" href="https://almoatn.blogspot.com">تصميم وتكويد عوض السوداني</a></span></div>
__DATABLOCK__
<script>%s</script>
</body></html>""" % (site, site, CSS, style, site, home, len(rows), last.split(" ")[0], BLOG, signoff, rights, JS)
    if PROTECT:
        datablock = "<!--AWAD:ENCODE name=DATA-->%s<!--/AWAD:ENCODE-->\n<!--AWAD:ENCODE name=CATS-->%s<!--/AWAD:ENCODE-->" % (data, catsj)
    else:
        datablock = "<script>var DATA=%s;var CATS=%s;</script>" % (data, catsj)
    html = html.replace("__DATABLOCK__", datablock)
    open(out,"w",encoding="utf-8").write(html)
    print(out, len(html), "chars")

emit("سودان نت","https://almoatn.yoo7.com/","#1B2FA0","#152678","#365B82","فريق سودان نت — الدار داركم","سودان نت","dist/hpage_slim_sudannet.html")
emit("منتديات سوفتارا","https://softara.yoo7.com/","#D6001C","#a80016","#5D7290","إدارة سوفتارا","منتديات سوفتارا","dist/hpage_slim_softara.html")
