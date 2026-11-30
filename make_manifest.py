#!/usr/bin/env python3
"""Build manifest.json for the essentials catalog from the live blog feed.

Matches feed entries to curated metadata (category, official URL, brand color,
one-line Arabic description). Versions come from the blog post titles (real,
published data). Programs without a blog post can be added in EXTRA below.
"""
import re, html, json

FEED = "feed.xml"
OUT = "manifest.json"

CATS = {
    "browsers": "متصفحات",
    "office": "أدوات مكتبية و PDF",
    "system": "أدوات النظام",
    "media": "وسائط متعددة",
    "design": "رسوم وتصميم",
    "boot": "أدوات التشغيل والإقلاع",
    "dev": "مطورين وشبكات",
    "comms": "اتصالات وبريد",
    "security": "أمن وحماية",
}
CAT_ORDER = list(CATS.keys())

# key -> metadata. First word of the key is matched case-insensitively against
# the post title.
META = {
    "Google Chrome":      dict(cat="browsers", color="#4285F4", url="https://www.google.com/chrome/", desc="متصفح جوجل السريع مع مزامنة كاملة لحسابك"),
    "Mozilla Firefox":    dict(cat="browsers", color="#FF7139", url="https://www.mozilla.org/firefox/new/", desc="متصفح مفتوح المصدر يركز على الخصوصية"),
    "Microsoft Edge":     dict(cat="browsers", color="#0078D7", url="https://www.microsoft.com/edge", desc="متصفح مايكروسوفت المدمج مع ويندوز"),
    "Brave":              dict(cat="browsers", color="#FB542B", url="https://brave.com/download/", desc="متصفح بحاجب إعلانات وتتبع مدمج"),
    "Vivaldi":            dict(cat="browsers", color="#EF3939", url="https://vivaldi.com/download/", desc="متصفح قابل للتخصيص بالكامل"),
    "Yandex Browser":     dict(cat="browsers", color="#C4562E", url="https://browser.yandex.com/", desc="متصفح سريع مع ترجمة مدمجة"),
    "Tor Browser":        dict(cat="browsers", color="#7D4698", url="https://www.torproject.org/download/", desc="تصفح مجهول عبر شبكة تور"),
    "LibreOffice":        dict(cat="office", color="#18A303", url="https://www.libreoffice.org/download/download-libreoffice/", desc="حزمة أوفيس مجانية كاملة تدعم العربية"),
    "Adobe Acrobat Reader": dict(cat="office", color="#EC1C24", url="https://get.adobe.com/reader/", desc="قارئ PDF الرسمي المجاني من أدوبي"),
    "PDF24":              dict(cat="office", color="#D97B29", url="https://www.pdf24.org/en/download.html", desc="حزمة PDF مجانية: تحويل ودمج وضغط"),
    "SumatraPDF":         dict(cat="office", color="#F0A030", url="https://www.sumatrapdfreader.org/download-free-pdf-viewer", desc="قارئ PDF خفيف وسريع جدًا"),
    "calibre":            dict(cat="office", color="#5A3E85", url="https://calibre-ebook.com/download", desc="إدارة الكتب الإلكترونية وتحويلها"),
    "Zotero":             dict(cat="office", color="#CC2936", url="https://www.zotero.org/download/", desc="مدير المراجع والمصادر البحثية"),
    "Notepad++":          dict(cat="office", color="#4E9A4E", url="https://notepad-plus-plus.org/downloads/", desc="محرر نصوص وأكواد خفيف وسريع"),
    "7-Zip":              dict(cat="system", color="#3B6E3B", url="https://www.7-zip.org/download.html", desc="ضغط وفك ضغط الملفات مجانًا"),
    "WinRAR":             dict(cat="system", color="#6A4A8C", url="https://www.rarlab.com/download.htm", desc="ضغط الملفات الشهير بصيغ RAR وZIP", license="تجريبي يعمل بلا انتهاء مع تذكير بالشراء"),
    "Everything":         dict(cat="system", color="#D97B29", url="https://www.voidtools.com/downloads/", desc="بحث فوري عن أي ملف في ويندوز"),
    "CrystalDiskInfo":    dict(cat="system", color="#4E8DDE", url="https://crystalmark.info/en/software/crystaldiskinfo/", desc="فحص صحة القرص الصلب ودرجة حرارته"),
    "WinDirStat":         dict(cat="system", color="#3A9C6E", url="https://windirstat.net/download.html", desc="اكتشف ما يملأ قرصك بالرسوم"),
    "Process Explorer":   dict(cat="system", color="#0078D7", url="https://learn.microsoft.com/sysinternals/downloads/process-explorer", desc="مدير مهام متقدم من مايكروسوفت"),
    "PowerToys":          dict(cat="system", color="#0067B8", url="https://learn.microsoft.com/windows/powertoys/install", desc="مجموعة أدوات مايكروسوفت الرسمية لويندوز"),
    "BleachBit":          dict(cat="system", color="#555555", url="https://www.bleachbit.org/download", desc="تنظيف النظام وحماية الخصوصية"),
    "Bulk Rename Utility": dict(cat="system", color="#2E6DA4", url="https://www.bulkrenameutility.co.uk/Download.php", desc="إعادة تسمية آلاف الملفات دفعة واحدة"),
    "VeraCrypt":          dict(cat="security", color="#2F7D32", url="https://www.veracrypt.fr/en/Downloads.html", desc="تشفير الملفات والأقراص كاملًا"),
    ".NET Framework":     dict(cat="system", color="#512BD4", url="https://dotnet.microsoft.com/download", desc="حزم تشغيل مايكروسوفت المطلوبة لكثير من البرامج"),
    "VLC":                dict(cat="media", color="#FF7F00", url="https://www.videolan.org/vlc/", desc="مشغّل الوسائط الذي يشغّل كل الصيغ"),
    "Audacity":           dict(cat="media", color="#0000CC", url="https://www.audacityteam.org/download/", desc="تسجيل وتحرير الصوت مجانًا"),
    "OBS Studio":         dict(cat="media", color="#302E31", url="https://obsproject.com/download", desc="تسجيل الشاشة والبث المباشر"),
    "HandBrake":          dict(cat="media", color="#3D9970", url="https://handbrake.fr/downloads.php", desc="تحويل الفيديو وضغطه بجودة عالية"),
    "K-Lite Codec Pack":  dict(cat="media", color="#8C6D1F", url="https://codecguide.com/download_kl.htm", desc="حزمة ترميز لحل مشاكل تشغيل الصوت والفيديو"),
    "MPC-HC":             dict(cat="media", color="#A62B1F", url="https://mpc-hc.org/downloads/", desc="مشغّل فيديو كلاسيكي خفيف"),
    "KMPlayer":           dict(cat="media", color="#1F6FB2", url="https://www.kmplayer.com/pc64x", desc="مشغّل وسائط يدعم الدقات العالية"),
    "MKVToolNix":         dict(cat="media", color="#4A6B2A", url="https://mkvtoolnix.download/downloads.html", desc="دمج الفيديو والصوت والترجمات في MKV"),
    "GIMP":               dict(cat="design", color="#5C5543", url="https://www.gimp.org/downloads/", desc="محرر الصور المجاني البديل عن فوتوشوب"),
    "Inkscape":           dict(cat="design", color="#222222", url="https://inkscape.org/release/", desc="تصميم رسوميات متجهة احترافي"),
    "Krita":              dict(cat="design", color="#3BABE0", url="https://krita.org/en/download/", desc="الرسم الرقمي الحر بفرش احترافية"),
    "Paint.NET":          dict(cat="design", color="#6A5ACD", url="https://www.getpaint.net/download.html", desc="محرر صور ورسوم سريع وبسيط"),
    "FastStone Capture":  dict(cat="design", color="#B25E1E", url="https://www.faststone.org/FSCaptureDownload.htm", desc="تصوير الشاشة وتسجيل الشروحات", license="تجريبي 30 يومًا"),
    "Rufus":              dict(cat="boot", color="#C0392B", url="https://rufus.ie/", desc="إنشاء فلاشة USB إقلاعية من أي ملف ISO"),
    "Ventoy":             dict(cat="boot", color="#1E88E5", url="https://www.ventoy.net/en/download.html", desc="فلاشة إقلاع متعددة الأنظمة بنسخ الملفات فقط"),
    "VirtualBox":         dict(cat="boot", color="#183A61", url="https://www.virtualbox.org/wiki/Downloads", desc="أجهزة وهمية لتشغيل أنظمة متعددة"),
    "Visual Studio Code": dict(cat="dev", color="#007ACC", url="https://code.visualstudio.com/download", desc="محرر الأكواد الأشهر من مايكروسوفت"),
    "Python":             dict(cat="dev", color="#3776AB", url="https://www.python.org/downloads/", desc="لغة البرمجة الأشهر للمبتدئين والمحترفين"),
    "Git for Windows":    dict(cat="dev", color="#F05033", url="https://git-scm.com/download/win", desc="نظام التحكم بالإصدارات"),
    "Ollama":             dict(cat="dev", color="#333333", url="https://ollama.com/download", desc="تشغيل نماذج الذكاء الاصطناعي محليًا على جهازك"),
    "Wireshark":          dict(cat="dev", color="#1679A7", url="https://www.wireshark.org/download.html", desc="تحليل حركة الشبكات باحتراف"),
    "WinSCP":             dict(cat="dev", color="#3E7CB1", url="https://winscp.net/eng/download.php", desc="نقل الملفات عبر SFTP وFTP"),
    "WhatsApp":           dict(cat="comms", color="#25D366", url="https://www.whatsapp.com/download", desc="واتساب على ويندوز بالربط مع هاتفك"),
    "Telegram":           dict(cat="comms", color="#0088CC", url="https://desktop.telegram.org/", desc="مراسلة سريعة مفتوحة المصدر"),
    "Thunderbird":        dict(cat="comms", color="#0A84FF", url="https://www.thunderbird.net/download/", desc="برنامج بريد مجاني مفتوح المصدر"),
    "KeePassXC":          dict(cat="security", color="#66BB6A", url="https://keepassxc.org/download/", desc="مدير كلمات مرور مجاني يعمل دون إنترنت"),
}

def main():
    x = open(FEED, encoding="utf-8").read()
    entries = re.findall(r"<entry>(.*?)</entry>", x, re.S)
    programs = []
    used = set()
    for e in entries:
        t = re.search(r"<title[^>]*>(.*?)</title>", e, re.S)
        title = html.unescape(t.group(1)).strip() if t else ""
        if "تحميل" not in title:
            continue
        links = re.findall(r"<link[^>]+rel='alternate'[^>]+href='([^']+)'", e)
        post = links[0] if links else ""
        pub = re.search(r"<published>([^<]+)</published>", e)
        pdate = pub.group(1)[:10] if pub else ""
        for name, meta in META.items():
            if name in used:
                continue
            if name.lower().split()[0] in title.lower():
                ver = None
                m = re.search(r"إصدار\s+([0-9][0-9A-Za-z\.\-]*)", title)
                if m:
                    ver = m.group(1)
                programs.append(dict(
                    id=re.sub(r"[^a-z0-9]+", "-", name.lower()).strip("-"),
                    name=name, desc=meta["desc"], cat=meta["cat"],
                    color=meta["color"], url=meta["url"],
                    version=ver, checked=pdate, post=post,
                    license=meta.get("license"),
                ))
                used.add(name)
                break
    programs.sort(key=lambda p: (CAT_ORDER.index(p["cat"]), p["name"].lower()))
    manifest = dict(
        title="البرامج الأساسية بعد الفورمات",
        generated="2026-11-30",
        source="interim: live blog feed titles/dates; official URLs pending blog-worker manifest",
        cats=[{"id": k, "name": CATS[k]} for k in CAT_ORDER],
        programs=programs,
    )
    json.dump(manifest, open(OUT, "w", encoding="utf-8"), ensure_ascii=False, indent=1)
    missing = [n for n in META if n not in used]
    print(f"{len(programs)} programs matched from feed")
    print("in META but no blog post:", missing)

if __name__ == "__main__":
    main()
