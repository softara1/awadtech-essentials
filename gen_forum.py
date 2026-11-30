#!/usr/bin/env python3
"""Generate BBCode forum versions of the essentials catalog (Sudan Net / Softara).
Imports build2 (runs its build) to reuse E (metadata), CATMAP, DL and manifest rows.
"""
import re, sys, io
sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding="utf-8")
import build2 as B

BLOG = "https://almoatn.blogspot.com/p/blog-page_68.html"

def best_dl(name):
    d = B.DL.get(name)
    if not d:
        return None
    arches = d.get("arches") or {}
    for k in ("x64", "arm64", "x86"):
        if k in arches and arches[k].get("url"):
            return arches[k]["url"]
    for v in arches.values():
        if v.get("url"):
            return v["url"]
    return None

def emit(forum, color, accent, signoff, out_path):
    L = []
    L.append("[center][size=20][b][color=%s]البرامج الأساسية بعد الفورمات[/color][/b][/size]" % color)
    L.append("[size=13][color=%s]مجموعة مختارة من البرامج المجانية الرسمية بروابطها وإصداراتها وتاريخ آخر فحص — تتحدث تلقائياً[/color][/size]" % accent)
    L.append("[size=13]النسخة التفاعلية (بحث وفلترة وأوامر تثبيت جماعي): [url=%s]%s[/url][/size][/center]" % (BLOG, BLOG))
    L.append("")
    for (order, car, cen), progs in B.ordered:
        progs = sorted(progs, key=lambda p: (B.PIN.get(p["name"], 1), p["name"].lower()))
        L.append("[size=16][b][color=%s]%s (%d)[/color][/b][/size]" % (color, car, len(progs)))
        L.append("")
        for p in progs:
            dar = B.E[p["name"]][0]
            ver = " [color=%s]v%s[/color]" % (accent, p["ver"]) if p["ver"] else ""
            L.append("[b]%s[/b]%s — %s" % (p["name"], ver, dar))
            links = []
            if p.get("official_download_url"):
                links.append("[url=%s]الموقع الرسمي[/url]" % p["official_download_url"])
            u = best_dl(p["name"])
            if u:
                links.append("[url=%s]تحميل مباشر[/url]" % u)
            if p.get("blog_post_url"):
                links.append("[url=%s]الشرح في المدونة[/url]" % p["blog_post_url"])
            sep = " [color=%s]•[/color] " % accent
            L.append(("[size=12]%s[/size]" % sep.join(links)) if links else "")
            L.append("")
        L.append("[size=12][color=%s]──────────────────────[/color][/size]" % accent)
        L.append("")
    L.append("[size=13][b]طريقة أسرع:[/b] كل هذه البرامج تثبَّت بأمر واحد لكل برنامج عبر winget (مدمج في ويندوز 11) — الأوامر الجاهزة للنسخ في النسخة التفاعلية على المدونة: [url=%s]%s[/url][/size]" % (BLOG, BLOG))
    L.append("")
    L.append("[size=12][color=%s]%s[/color][/size]" % (accent, signoff))
    txt = "\n".join(L)
    txt = re.sub(r"\n{3,}", "\n\n", txt)
    open(out_path, "w", encoding="utf-8").write(txt)
    print(out_path, len(txt), "chars")

emit("sudannet", "#1B2FA0", "#365B82", "فريق سودان نت — الدار داركم", "dist/forum_sudannet.txt")
emit("softara", "#D6001C", "#5D7290", "إدارة سوفتارا", "dist/forum_softara.txt")
