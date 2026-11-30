import base64
#!/usr/bin/env python3
"""Awad Tech essentials catalog v2 - ar/en, dark mode, cards/list view, winget box.

python3 build2.py [worker_manifest.json] [out.html]
All numbers computed from the manifest. Winget IDs verified against
microsoft/winget-pkgs (see winget_ids.json).
"""
import json, re, sys, datetime, html as H

SRC = sys.argv[1] if len(sys.argv) > 1 else "worker_manifest.json"

# --- deterrent-grade hiding for bulk-install data (same codec as protect.py)
def _h32(s):
    h = 0
    for ch in s:
        h = ((h << 5) - h + ord(ch)) & 0xFFFFFFFF
    return h

def key_bytes(s):
    h1, h2 = _h32(s), _h32(s[::-1])
    return [(((h1 >> ((i % 4) * 8)) ^ (h2 >> (((i + 1) % 4) * 8)) ^ (i * 37)) & 255)
            for i in range(32)]

def codec_encode(plain, key_text):
    data = plain.encode("utf-8")
    kb = key_bytes(key_text)
    return base64.b64encode(bytes(b ^ kb[i % 32] for i, b in enumerate(data))).decode("ascii")

WG_KEY = "تصميم وتكويد عوض السوداني"

OUT = sys.argv[2] if len(sys.argv) > 2 else "dist/catalog2.html"
TODAY = datetime.date(2026, 11, 30)

MONTHS_AR = ["يناير","فبراير","مارس","أبريل","مايو","يونيو","يوليو","أغسطس","سبتمبر","أكتوبر","نوفمبر","ديسمبر"]
def ar_date(iso):
    m = re.match(r"(\d{4})-(\d{2})-(\d{2})", iso or "")
    if not m: return ""
    y, mo, d = int(m.group(1)), int(m.group(2)), int(m.group(3))
    return f"{d} {MONTHS_AR[mo-1]} {y}"

CATMAP = {
    "browsers": (1, "متصفحات", "Browsers"),
    "documents": (2, "أدوات مكتبية و PDF", "Office & PDF"),
    "compression": (3, "ضغط وأرشفة", "Compression"),
    "system tools": (4, "أدوات النظام", "System tools"),
    "media": (5, "وسائط متعددة", "Media"),
    "graphics": (6, "رسوم وتصميم", "Graphics & design"),
    "developer tools": (7, "مطورين", "Developer tools"),
    "internet": (8, "إنترنت وشبكات", "Internet & networks"),
    "communication": (9, "اتصالات وبريد", "Communication & mail"),
    "security": (10, "أمن وحماية", "Security"),
    "ai": (11, "الذكاء الاصطناعي", "AI"),
    "virtualization": (12, "أنظمة وهمية", "Virtualization"),
}

# name -> (desc_ar, desc_en, color, license_ar, license_en, winget_id)
E = {
 "Brave": ("متصفح بحاجب إعلانات وتتبع مدمج","Browser with a built-in ad and tracker blocker","#FB542B",None,None,"Brave.Brave"),
 "Microsoft Edge": ("متصفح مايكروسوفت المدمج مع ويندوز","Microsoft's browser, built into Windows","#0078D7",None,None,"Microsoft.Edge"),
 "Mozilla Firefox": ("متصفح مفتوح المصدر يركز على الخصوصية","Open-source browser focused on privacy","#FF7139",None,None,"Mozilla.Firefox"),
 "Adobe Acrobat Reader": ("قارئ PDF الرسمي المجاني من أدوبي","Adobe's official free PDF reader","#EC1C24",None,None,"Adobe.Acrobat.Reader.64-bit"),
 "calibre": ("إدارة الكتب الإلكترونية وتحويلها","E-book management and conversion","#5A3E85",None,None,"calibre.calibre"),
 "LibreOffice": ("حزمة أوفيس مجانية كاملة تدعم العربية","Full free office suite with Arabic support","#18A303",None,None,"TheDocumentFoundation.LibreOffice"),
 "PDF24 Creator": ("حزمة PDF مجانية: تحويل ودمج وضغط","Free PDF toolbox: convert, merge, compress","#D97B29",None,None,"geeksoftwareGmbH.PDF24Creator"),
 "SumatraPDF": ("قارئ PDF خفيف وسريع جدًا","Very light and fast PDF reader","#F0A030",None,None,"SumatraPDF.SumatraPDF"),
 "Zotero": ("مدير المراجع والمصادر البحثية","Research reference manager","#CC2936",None,None,"DigitalScholar.Zotero"),
 "7-Zip": ("ضغط وفك ضغط الملفات مجانًا","Free file compression and extraction","#3B6E3B",None,None,"7zip.7zip"),
 "WinRAR": ("ضغط الملفات الشهير بصيغ RAR وZIP","The well-known RAR and ZIP archiver","#6A4A8C","تجريبي يعمل بلا انتهاء مع تذكير بالشراء","Trial that keeps working with a purchase reminder","RARLab.WinRAR"),
 "BleachBit": ("تنظيف النظام وحماية الخصوصية","System cleaning and privacy protection","#555555",None,None,"BleachBit.BleachBit"),
 "Bulk Rename Utility": ("إعادة تسمية آلاف الملفات دفعة واحدة","Rename thousands of files in one pass","#2E6DA4",None,None,"TGRMNSoftware.BulkRenameUtility"),
 "CrystalDiskInfo": ("فحص صحة القرص الصلب ودرجة حرارته","Disk health and temperature check","#4E8DDE",None,None,"CrystalDewWorld.CrystalDiskInfo"),
 "Everything": ("بحث فوري عن أي ملف في ويندوز","Instant search for any file in Windows","#D97B29",None,None,"voidtools.Everything"),
 "Microsoft PowerToys": ("مجموعة أدوات مايكروسوفت الرسمية لويندوز","Microsoft's official Windows power tools","#0067B8",None,None,"Microsoft.PowerToys"),
 "Process Explorer": ("مدير مهام متقدم من مايكروسوفت","Advanced task manager from Microsoft","#0078D7",None,None,"Microsoft.Sysinternals.ProcessExplorer"),
 "Rufus": ("إنشاء فلاشة USB إقلاعية من أي ملف ISO","Create a bootable USB from any ISO file","#C0392B",None,None,"Rufus.Rufus"),
 "Ventoy": ("فلاشة إقلاع متعددة الأنظمة بنسخ الملفات فقط","Multi-system boot USB by copying files only","#1E88E5",None,None,"Ventoy.Ventoy"),
 "WinDirStat": ("اكتشف ما يملأ قرصك بالرسوم","See what fills your disk, visually","#3A9C6E",None,None,"WinDirStat.WinDirStat"),
 "Audacity": ("تسجيل وتحرير الصوت مجانًا","Free audio recording and editing","#0000CC",None,None,"Audacity.Audacity"),
 "HandBrake": ("تحويل الفيديو وضغطه بجودة عالية","High-quality video conversion and compression","#3D9970",None,None,"HandBrake.HandBrake"),
 "K-Lite Codec Pack": ("حزمة ترميز لحل مشاكل تشغيل الصوت والفيديو","Codec pack that fixes audio/video playback","#8C6D1F",None,None,"CodecGuide.K-LiteCodecPack.Standard"),
 "MPC-HC": ("مشغّل فيديو كلاسيكي خفيف","Lightweight classic video player","#A62B1F",None,None,"clsid2.mpc-hc"),
 "OBS Studio": ("تسجيل الشاشة والبث المباشر","Screen recording and live streaming","#302E31",None,None,"OBSProject.OBSStudio"),
 "VLC media player": ("مشغّل الوسائط الذي يشغّل كل الصيغ","The media player that plays everything","#FF7F00",None,None,"VideoLAN.VLC"),
 "GIMP": ("محرر الصور المجاني البديل عن فوتوشوب","Free image editor, the Photoshop alternative","#5C5543",None,None,"GIMP.GIMP"),
 "Inkscape": ("تصميم رسوميات متجهة احترافي","Professional vector graphics design","#222222",None,None,"Inkscape.Inkscape"),
 "Krita": ("الرسم الرقمي الحر بفرش احترافية","Free digital painting with pro brushes","#3BABE0",None,None,"KDE.Krita"),
 "Paint.NET": ("محرر صور ورسوم سريع وبسيط","Fast and simple image editor","#6A5ACD",None,None,"dotPDN.PaintDotNet"),
 "Git for Windows": ("نظام التحكم بالإصدارات","Version control system","#F05033",None,None,"Git.Git"),
 "Notepad++": ("محرر نصوص وأكواد خفيف وسريع","Light and fast text and code editor","#4E9A4E",None,None,"Notepad++.Notepad++"),
 "Python": ("لغة البرمجة الأشهر للمبتدئين والمحترفين","The most popular language for beginners and pros","#3776AB",None,None,"Python.Python.3"),
 "Visual Studio Code": ("محرر الأكواد الأشهر من مايكروسوفت","Microsoft's most popular code editor","#007ACC",None,None,"Microsoft.VisualStudioCode"),
 "qBittorrent": ("عميل تورنت مجاني ومفتوح المصدر بلا إعلانات","Free open-source torrent client, no ads","#2F67BA",None,None,"qBittorrent.qBittorrent"),
 "WinSCP": ("نقل الملفات عبر SFTP وFTP","File transfer over SFTP and FTP","#3E7CB1",None,None,"WinSCP.WinSCP"),
 "Wireshark": ("تحليل حركة الشبكات باحتراف","Professional network traffic analysis","#1679A7",None,None,"WiresharkFoundation.Wireshark"),
 "Telegram Desktop": ("مراسلة سريعة مفتوحة المصدر","Fast open-source messaging","#0088CC",None,None,"Telegram.TelegramDesktop"),
 "Thunderbird": ("برنامج بريد مجاني مفتوح المصدر","Free open-source email client","#0A84FF",None,None,"Mozilla.Thunderbird"),
 "KeePassXC": ("مدير كلمات مرور مجاني يعمل دون إنترنت","Free offline password manager","#66BB6A",None,None,"KeePassXCTeam.KeePassXC"),
 "VeraCrypt": ("تشفير الملفات والأقراص كاملًا","Full file and disk encryption","#2F7D32",None,None,"IDRIX.VeraCrypt"),
 "Ollama": ("تشغيل نماذج الذكاء الاصطناعي محليًا على جهازك","Run open AI models locally on your machine","#333333",None,None,"Ollama.Ollama"),
 "VirtualBox": ("أجهزة وهمية لتشغيل أنظمة متعددة","Virtual machines to run multiple systems","#183A61",None,None,"Oracle.VirtualBox"),

 # --- expansion 2026-11-30 (comprehensive) ---
 "Google Chrome": ("المتصفح الأكثر انتشارًا مع مزامنة كاملة لحساب جوجل","The most-used browser, fully synced with your Google account","#4285F4",None,None,"Google.Chrome"),
 "Tor Browser": ("تصفح مجهول الهوية عبر شبكة تور","Anonymous browsing over the Tor network","#7D4698",None,None,"TorProject.TorBrowser"),
 "Opera": ("متصفح سريع بشريط جانبي و VPN مجاني مدمج","Fast browser with a sidebar and free built-in VPN","#FF1B2D",None,None,"Opera.Opera"),
 "Opera GX": ("نسخة اللاعبين من أوبرا مع التحكم في استهلاك الموارد","Opera's gaming edition with resource limiters","#FA1E4E",None,None,"Opera.OperaGX"),
 "Vivaldi": ("متصفح قابل للتخصيص بدرجة كبيرة للمحترفين","Highly customizable browser for power users","#EF3939",None,None,"Vivaldi.Vivaldi"),
 "LibreWolf": ("نسخة فايرفوكس بخصوصية مشددة وبدون تتبع","Hardened Firefox fork with no telemetry","#00ACFF",None,None,"LibreWolf.LibreWolf"),
 "Waterfox": ("متصفح مبني على فايرفوكس يركز على الخصوصية","Firefox-based browser focused on privacy","#0B87DA",None,None,"Waterfox.Waterfox"),
 "Kiwi Browser": ("متصفح أندرويد يدعم إضافات كروم","Android browser with Chrome extension support","#7CB342",None,None,None),
 "PotPlayer": ("مشغل فيديو خفيف يشغل كل الصيغ","Lightweight video player that plays everything","#F7C325",None,None,"Daum.PotPlayer"),
 "SMPlayer": ("مشغل وسائط بسيط بمحرك mpv القوي","Simple media player powered by the mpv engine","#1C6EA4",None,None,"SMPlayer.SMPlayer"),
 "foobar2000": ("مشغل صوتيات احترافي خفيف وقابل للتخصيص","Light, highly customizable audio player","#444444",None,None,"PeterPawlowski.foobar2000"),
 "AIMP": ("مشغل موسيقى أنيق مع محول صيغ ومسجل","Elegant music player with converter and recorder","#F2682A",None,None,"AIMP.AIMP"),
 "MusicBee": ("مدير موسيقى متكامل للمكتبات الكبيرة","Full-featured manager for large music libraries","#F5A623",None,None,"MusicBee.MusicBee"),
 "Mp3tag": ("محرر وسوم ملفات الصوت دفعة واحدة","Batch tag editor for audio files","#D9534F",None,None,"Mp3tag.Mp3tag"),
 "Shotcut": ("محرر فيديو مفتوح المصدر كامل المزايا","Full-featured open-source video editor","#115E77",None,None,"Meltytech.Shotcut"),
 "MediaInfo": ("عرض التفاصيل التقنية لملفات الصوت والفيديو","Technical details of audio and video files","#0176C6",None,None,"MediaArea.MediaInfo"),
 "PeaZip": ("أرشيف مجاني يدعم أكثر من 200 صيغة","Free archiver supporting over 200 formats","#5B9BD5",None,None,"Giorgiotani.Peazip"),
 "NanaZip": ("نسخة حديثة من 7-Zip مصممة لويندوز 11","Modern 7-Zip fork built for Windows 11","#0063B1",None,None,"M2Team.NanaZip"),
 "Bandizip": ("ضغط سريع بواجهة عصرية","Fast archiver with a modern interface","#3D9AE8","مجاني مع إعلانات داخلية","Free with in-app ads","Bandisoft.Bandizip"),
 "Foxit PDF Reader": ("قارئ PDF سريع مع تعليق وتعبئة نماذج","Fast PDF reader with comments and form filling","#FF6500",None,None,"Foxit.FoxitReader"),
 "ONLYOFFICE": ("حزمة أوفيس بتوافق عالٍ مع ملفات مايكروسوفت","Office suite with high MS Office compatibility","#FF6F3D",None,None,"ONLYOFFICE.DesktopEditors"),
 "WPS Office": ("حزمة أوفيس خفيفة بواجهة مألوفة","Light office suite with a familiar interface","#EA3E23","مجاني مع إعلانات داخلية","Free with in-app ads","Kingsoft.WPSOffice"),
 "CPU-Z": ("معلومات تفصيلية عن المعالج واللوحة والذاكرة","Detailed CPU, motherboard and RAM info","#2B579A",None,None,"CPUID.CPU-Z"),
 "GPU-Z": ("معلومات تفصيلية عن كرت الشاشة وحساساته","Detailed graphics card info and sensors","#C1272D",None,None,"TechPowerUp.GPU-Z"),
 "HWiNFO": ("تقرير شامل عن كل قطع الجهاز وحرارتها","Complete hardware report with live sensors","#0E6EB8",None,None,"REALiX.HWiNFO"),
 "Speccy": ("ملخص سريع لمواصفات جهازك","Quick summary of your PC specs","#6DB33F",None,None,"Piriform.Speccy"),
 "WizTree": ("الأسرع في كشف ما يملأ القرص","The fastest disk space analyzer","#1F8AC0",None,None,"AntibodySoftware.WizTree"),
 "TreeSize Free": ("معرفة أحجام المجلدات وما يملأ القرص","Find which folders fill your disk","#E87722",None,None,"JAMSoftware.TreeSize.Free"),
 "Autoruns": ("تحكم كامل بما يعمل مع بدء تشغيل ويندوز","Full control over everything that starts with Windows","#0078D7",None,None,"Microsoft.Sysinternals.Autoruns"),
 "DDU": ("إزالة تعريفات كروت الشاشة من جذورها","Deep-clean removal of graphics drivers","#333333",None,None,"Wagnardsoft.DisplayDriverUninstaller"),
 "Blender": ("تصميم ثلاثي الأبعاد وتحريك احترافي مجاني","Professional free 3D modeling and animation","#EA7600",None,None,"BlenderFoundation.Blender"),
 "ShareX": ("لقطات شاشة وتسجيل مع مشاركة فورية","Screenshots and recording with instant sharing","#2885C7",None,None,"ShareX.ShareX"),
 "ScreenToGif": ("تسجيل الشاشة كصور متحركة GIF","Record your screen as animated GIFs","#7B1FA2",None,None,"NickeManarin.ScreenToGif"),
 "IrfanView": ("عارض صور سريع مع تحويل دفعات","Fast image viewer with batch conversion","#B03A2E","مجاني للاستخدام الشخصي","Free for personal use","IrfanSkiljan.IrfanView"),
 "darktable": ("معالجة صور RAW للمصورين","RAW photo workflow for photographers","#444444",None,None,"darktable.darktable"),
 "XnView MP": ("عارض ومنظم صور يدعم أكثر من 500 صيغة","Image viewer and organizer for 500+ formats","#4A90D9","مجاني للاستخدام الشخصي","Free for personal use","XnSoft.XnViewMP"),
 "Windows Terminal": ("طرفية ويندوز الحديثة بتبويبات متعددة","Modern multi-tab terminal for Windows","#4D4D4D",None,None,"Microsoft.WindowsTerminal"),
 "Node.js LTS": ("بيئة تشغيل جافاسكريبت للخوادم والأدوات","JavaScript runtime for servers and tools","#339933",None,None,"OpenJS.NodeJS.LTS"),
 "WinMerge": ("مقارنة الملفات والمجلدات ودمجها","Compare and merge files and folders","#9B59B6",None,None,"WinMerge.WinMerge"),
 "PuTTY": ("عميل SSH الشهير للاتصال بالخوادم","The classic SSH client for servers","#2C3E50",None,None,"PuTTY.PuTTY"),
 "VSCodium": ("VS Code ببناء مفتوح المصدر بدون تتبع","Open-source VS Code build without telemetry","#2F80ED",None,None,"VSCodium.VSCodium"),
 "Sublime Text": ("محرر نصوص سريع وأنيق للمبرمجين","Fast, elegant programmer's editor","#FF9800","نسخة تجريبية تعمل بلا انتهاء مع تذكير بالشراء","Unlimited trial with a purchase reminder","SublimeHQ.SublimeText.4"),
 "IntelliJ IDEA Community": ("بيئة تطوير جافا وكوتلن المجانية من JetBrains","Free Java and Kotlin IDE from JetBrains","#FE2857",None,None,"JetBrains.IntelliJIDEA.Community"),
 "PyCharm Community": ("بيئة تطوير بايثون المجانية من JetBrains","Free Python IDE from JetBrains","#21D789",None,None,"JetBrains.PyCharm.Community"),
 "Android Studio": ("البيئة الرسمية لتطوير تطبيقات أندرويد","The official IDE for Android apps","#3DDC84",None,None,"Google.AndroidStudio"),
 "Free Download Manager": ("مدير تحميلات يسرع الملفات ويكمل المتوقف","Download accelerator with resume and torrents","#E67E22",None,None,"SoftDeluxe.FreeDownloadManager"),

 # --- expansion round 2 (2026-11-30) ---
 "Deluge": ("عميل تورنت خفيف مفتوح المصدر","Light open-source torrent client","#2F70A8",None,None,"DelugeTeam.Deluge"),
 "Nmap": ("فحص الشبكات والمنافذ للمحترفين","Network and port scanning for pros","#7B1FA2",None,None,"Insecure.Nmap"),
 "Angry IP Scanner": ("فحص سريع لأجهزة الشبكة المحلية","Fast scanner for local network devices","#C62828",None,None,"angryziber.AngryIPScanner"),
 "RustDesk": ("سطح مكتب عن بعد مفتوح المصدر ويعمل بخادم ذاتي","Open-source remote desktop you can self-host","#1E88E5",None,None,None),
 "AnyDesk": ("سطح مكتب عن بعد سريع وخفيف","Fast, lightweight remote desktop","#EF4438","مجاني للاستخدام الشخصي","Free for personal use",None),
 "FileZilla": ("عميل FTP الشهير لنقل الملفات","The classic FTP client for file transfers","#B71C1C",None,None,None),
 "WhatsApp": ("واتساب الرسمي لسطح المكتب","The official WhatsApp desktop app","#25D366",None,None,None),
 "Discord": ("دردشة صوتية ونصية للمجتمعات واللاعبين","Voice and text chat for communities","#5865F2",None,None,"Discord.Discord"),
 "Signal": ("مراسلة مشفرة تركز على الخصوصية","Privacy-first encrypted messaging","#3A76F0",None,None,"OpenWhisperSystems.Signal"),
 "Zoom": ("اجتماعات فيديو للعمل والتعليم","Video meetings for work and school","#2D8CFF",None,None,"Zoom.Zoom"),
 "Bitwarden": ("مدير كلمات مرور مفتوح المصدر مع مزامنة","Open-source password manager with sync","#175DDC",None,None,"Bitwarden.Bitwarden"),
 "Malwarebytes": ("فحص وإزالة البرمجيات الخبيثة عند الطلب","On-demand malware scanner and remover","#0D72B9","النسخة المجانية فحص يدوي فقط","Free tier is manual scanning only","Malwarebytes.Malwarebytes"),
 "Cryptomator": ("تشفير ملفاتك قبل رفعها للسحابة","Encrypt your files before uploading to the cloud","#49C04D",None,None,"Cryptomator.Cryptomator"),
 "LM Studio": ("واجهة سهلة لتشغيل نماذج الذكاء الاصطناعي محليًا","Friendly app for running local AI models","#7C3AED",None,None,None),
 "GPT4All": ("تشغيل نماذج لغوية محليًا بدون إنترنت","Run language models fully offline","#0F9D58",None,None,None),
 "VMware Workstation Pro": ("محاكاة افتراضية احترافية أصبحت مجانية للجميع","Pro virtualization, now free for everyone","#3D4A9E",None,None,None),
 "MusicBee": ("مدير موسيقى متكامل للمكتبات الكبيرة","Full-featured manager for large music libraries","#F5A623",None,None,None),
 "Mp3tag": ("محرر وسوم ملفات الصوت دفعة واحدة","Batch tag editor for audio files","#D9534F",None,None,None),
 "Revo Uninstaller": ("إزالة البرامج من جذورها مع بقاياها","Uninstall programs with leftover cleanup","#F37021","نسخة مجانية أساسية","Free basic edition","RevoUninstaller.RevoUninstaller"),
 "DBeaver": ("مدير قواعد بيانات شامل يدعم كل الأنواع","Universal database manager for all engines","#6B4F3B",None,None,None),

 # --- missing batch 2026-11-30 (22:20) ---
 "UniGetUI": ("واجهة رسومية لتثبيت البرامج وتحديثها عبر winget وغيره","Graphical interface to install and update apps via winget and more","#0F6CBD",None,None,None),
 "Kodi": ("مركز وسائط متكامل لتشغيل وتنظيم الأفلام والمسلسلات","Complete media center to play and organize movies and shows","#17B2E7",None,None,"XBMCFoundation.Kodi"),
 "CrystalDiskMark": ("قياس سرعة قراءة وكتابة الأقراص SSD وHDD","Benchmark read/write speeds of SSDs and HDDs","#4472C4",None,None,"CrystalDewWorld.CrystalDiskMark"),
 "HWMonitor": ("مراقبة حرارة المعالج والقطع وفولتيتها لحظيًا","Live monitoring of CPU and component temps and voltages","#7A8B99",None,None,"CPUID.HWMonitor"),
 "JDownloader": ("مدير تحميلات مفتوح المصدر يدعم مئات المواقع","Open-source download manager supporting hundreds of sites","#1E8FC3",None,None,None),
 "Bulk Crap Uninstaller": ("إزالة البرامج دفعة واحدة مع بقاياها","Batch-remove programs along with leftovers","#8E44AD",None,None,"Klocman.BulkCrapUninstaller"),
 "AnyBurn": ("حرق الأقراص وملفات ISO ببرنامج خفيف","Lightweight CD/DVD burning and ISO handling","#E67E22",None,None,None),
 "balenaEtcher": ("نسخ صور الأنظمة على الفلاشة بضغطة واحدة","Flash OS images to USB in one click","#2A506F",None,None,"Balena.Etcher"),
 "Files": ("مدير ملفات عصري بواجهة أنيقة لويندوز","Modern, elegant file manager for Windows","#F9B32F",None,None,"FilesCommunity.Files"),
 "Neat Download Manager": ("مدير تحميلات خفيف يسرّع التنزيل بتقسيم الملفات","Light download manager that accelerates via file segmentation","#16A085",None,None,None),
}

STR = {
 "title": ("البرامج الأساسية بعد الفورمات","Essential programs after a format"),
 "subtitle": ("مجموعة مختارة من البرامج المجانية بروابطها الرسمية فقط، مع أرقام الإصدارات وتاريخ آخر فحص. تتحدث هذه الصفحة تلقائيًا مع فحص التحديثات الساعي لمدونة عوض تك.",
              "A curated set of free programs with official links only, with version numbers and last-check dates. This page updates itself from the Awad Tech hourly update check."),
 "programs": ("برنامجًا","programs"),
 "upd30": ("تحديثًا خلال 30 يومًا","updates in 30 days"),
 "lastcheck": ("آخر فحص","last check"),
 "all": ("الكل","All"),
 "search": ("ابحث عن برنامج…","Search for a program…"),
 "installed": ("ثبّتَ","installed"),
 "of": ("من","of"),
 "reset": ("تصفير","Reset"),
 "dl": ("التحميل من الموقع الرسمي","Download from the official site"),
 "guide": ("الشرح في المدونة","Guide on the blog"),
 "ver": ("الإصدار","Version"),
 "checked": ("آخر فحص:","checked:"),
 "lic": ("الترخيص:","Licence:"),
 "new": ("جديد","NEW"),
 "wgTitle": ("تثبيت جماعي عبر winget","Batch install with winget"),
 "wgHint": ("علّم البرامج التي تريدها بعلامة ✓ ثم انسخ الأمر والصقه في الطرفية (Terminal/PowerShell):","Check the programs you want with ✓, then copy the command and paste it into Terminal/PowerShell:"),
 "wgEmpty": ("لم تختر أي برنامج بعد.","No programs selected yet."),
 "wgNoId": ("بدون أمر winget، ثبّته من زرّه الرسمي:","No winget command, install from its official button:"),
 "wgNote": ("يتطلب وجود winget على الجهاز (موجود افتراضيًا في ويندوز 11 الحديث).","Requires winget on the machine (built into current Windows 11)."),
 "copy": ("نسخ الأمر","Copy command"),
 "copied": ("تم النسخ ✓","Copied ✓"),
 "dlDirect": ("تحميل مباشر","Direct download"),
 "official": ("الموقع الرسمي","Official site"),
 "archAll": ("كل البنى","All archs"),
 "portable": ("محمول","Portable"),
 "generic": ("عام","Generic"),
 "wgNoArch": ("لا تتوفر هذه البنية، سيثبّت الافتراضي","no such arch, installs default"),
 "builds": ("اختر النسخة","Choose a build"),
 "foot": ("كل الروابط تقود إلى صفحات التحميل الرسمية للبرامج فقط، وتُراجع أرقام الإصدارات من مصادرها الرسمية بشكل دوري. زر «الشرح في المدونة» يفتح دليل التثبيت المصوّر لكل برنامج. علامة ✓ تُحفظ في متصفحك أنت فقط لتتابع ما ثبّته بعد الفورمات. وجدت رابطًا لا يعمل؟ اترك تعليقًا بالأسفل.",
          "Every link leads to the program's official download page only, and version numbers are checked against their official sources on a schedule. The guide button opens the illustrated install guide for each program. The ✓ mark is saved in your own browser only, so you can track what you installed after a format. Found a broken link? Leave a comment below."),
}

rows = json.load(open(SRC, encoding="utf-8"))
DL = json.load(open("download_urls.json", encoding="utf-8"))
ICONS = json.load(open("icons.json", encoding="utf-8"))
rows = [r for r in rows if r.get("check_method") != "OPEN"]
AR_RE = re.compile(r"[\u0600-\u06FF]")
LAT_RUN = re.compile(r"[A-Za-z0-9][A-Za-z0-9.+#/&()\-]*")
def bidi(s):
    """Isolate Latin runs inside Arabic text so RTL layout never scrambles them."""
    if not s or not AR_RE.search(s):
        return s
    return LAT_RUN.sub(lambda m: "\u2066" + m.group(0) + "\u2069", s)

for r in rows:
    dar, den, color, lar, len_, wg = E[r["name"]]
    r.update(desc_ar=bidi(dar), desc_en=den, color=color, lic_ar=bidi(lar) if lar else lar, lic_en=len_, winget=wg)
    r["id"] = re.sub(r"[^a-z0-9]+", "-", r["name"].lower()).strip("-")
    r["checked_ar"] = ar_date(r.get("last_checked", ""))
    m = re.match(r"(\d{4})-(\d{2})-(\d{2})", r.get("last_checked", "") or "")
    r["checked_en"] = m.group(0) if m else ""
    pub = re.match(r"(\d{4}-\d{2}-\d{2})", r.get("post_published", "") or "")
    upd = re.match(r"(\d{4}-\d{2}-\d{2})", r.get("post_updated", "") or "")
    r["is_new"] = bool(pub and (TODAY - datetime.date.fromisoformat(pub.group(1))).days <= 7)
    r["upd30"] = bool(upd and (TODAY - datetime.date.fromisoformat(upd.group(1))).days <= 30)
    mv = re.search(r"\d+(?:[\.\-][0-9A-Za-z]+)+", r.get("posted_version") or "")
    r["ver"] = mv.group(0) if mv else None
    mono = re.sub(r"[^A-Za-z0-9]", "", r["name"])[:2].upper()
    r["mono"] = mono

n_total = len(rows)
n_upd30 = sum(1 for r in rows if r["upd30"])
last_ar = ar_date("2026-11-30")
cats = {}
for r in rows:
    order, car, cen = CATMAP.get(r["category"], (99, r["category"], r["category"]))
    cats.setdefault((order, car, cen), []).append(r)
ordered = sorted(cats.items())

def esc(s): return H.escape(str(s or ""), quote=True)

desc_js = {p["id"]: {"ar": p["desc_ar"], "en": p["desc_en"]} for p in rows}
wg_js = {p["id"]: p["winget"] for p in rows}
name_js = {p["id"]: p["name"] for p in rows}
dl_js = {p["id"]: DL[p["name"]] for p in rows if p["name"] in DL}
cats_js = {str(k[0]): {"ar": k[1], "en": k[2]} for k, v in ordered}
str_js = {k: {"ar": v[0], "en": v[1]} for k, v in STR.items()}

PIN = {"Google Chrome": 0}
sections = []
for (order, car, cen), progs in ordered:
    progs.sort(key=lambda p: (PIN.get(p["name"], 1), p["name"].lower()))
    cards = []
    for p in progs:
        chips = []
        if p["ver"]:
            chips.append(f'<span class="ae-chip ae-ver"><i data-i18n="ver">{STR["ver"][0]}</i> {esc(p["ver"])}</span>')
        if p["checked_ar"]:
            chips.append(f'<span class="ae-chip"><i data-i18n="checked">{STR["checked"][0]}</i> <span data-date="{esc(p["checked_en"])}">{esc(p["checked_ar"])}</span></span>')
        if p["lic_ar"]:
            chips.append(f'<span class="ae-chip ae-lic"><i data-i18n="lic">{STR["lic"][0]}</i> <span data-lic="{esc(p["id"])}">{esc(p["lic_ar"])}</span></span>')
        if p["is_new"]:
            chips.append(f'<span class="ae-chip ae-new" data-i18n="new">{STR["new"][0]}</span>')
        dlbtn = ""
        if p["name"] in DL:
            dlbtn = f'<div class="ae-dlwrap"><button type="button" class="ae-btn ae-dl" data-dlbtn="{esc(p["id"])}" data-i18n="dlDirect">{STR["dlDirect"][0]}</button></div>'
        guide = ""
        if p.get("blog_post_url"):
            guide = f'<a class="ae-btn ae-guide" href="{esc(p["blog_post_url"])}" target="_blank" rel="noopener" data-i18n="guide">{STR["guide"][0]}</a>'
        ic = ICONS.get(p["name"])
        if ic and ic["kind"] == "svg":
            badge = f'<span class="ae-badge ae-ic">{ic["data"]}</span>'
        elif ic:
            badge = f'<span class="ae-badge ae-ic"><img src="{ic["data"]}" alt="" width="44" height="44"></span>'
        else:
            badge = f'<span class="ae-badge" style="background:{esc(p["color"])}">{esc(p["mono"])}</span>'
        cards.append(f'''
    <article class="ae-card" data-id="{esc(p["id"])}" data-cat="{order}" data-name="{esc(p["name"].lower())} {esc(p["desc_ar"])} {esc(p["desc_en"].lower())}">
     <div class="ae-top">
      {badge}
      <div class="ae-names">
       <h3 class="ae-name" dir="ltr">{esc(p["name"])}</h3>
       <p class="ae-desc" data-desc="{esc(p["id"])}">{esc(p["desc_ar"])}</p>
      </div>
      <label class="ae-check" title="✓"><input type="checkbox" data-check="{esc(p["id"])}"><span></span></label>
     </div>
     <div class="ae-chips">{''.join(chips)}</div>
     <div class="ae-actions">
      {dlbtn}
      <a class="ae-btn ae-off" href="{esc(p["official_download_url"])}" target="_blank" rel="noopener" data-i18n="official">{STR["official"][0]}</a>
      {guide}
     </div>
    </article>''')
    gclass = f' ae-g{len(progs)}' if len(progs) <= 3 else ''
    sections.append(f'''
   <section class="ae-cat" data-cat="{order}">
    <div class="ae-cath" role="heading" aria-level="2"><span class="ae-cath-t" data-catname="{order}">{esc(car)}</span><span class="ae-cath-n">{len(progs)}</span></div>
    <div class="ae-grid{gclass}">{''.join(cards)}
    </div>
   </section>''')

tabs = [f'<button class="ae-tab ae-on" data-tab="" data-i18n="all">{STR["all"][0]}</button>'] + [
    f'<button class="ae-tab" data-tab="{k[0]}" data-tabcat="{k[0]}">{esc(k[1])}</button>' for k, v in ordered]

DATA = json.dumps({"desc": desc_js, "names": name_js,
                   "cats": cats_js, "str": str_js,
                   "lics": {p["id"]: {"ar": p["lic_ar"], "en": p["lic_en"]} for p in rows if p["lic_ar"]},
                   "wg": "ENC1:" + codec_encode(json.dumps(wg_js, ensure_ascii=False, separators=(",", ":")), WG_KEY),
                   "dl": "ENC1:" + codec_encode(json.dumps(dl_js, ensure_ascii=False, separators=(",", ":")), WG_KEY)},
                  ensure_ascii=True)

DATA_SAFE = DATA.replace("</", "<\\/")
page = f'''<!-- AWAD TECH ESSENTIALS CATALOG v5 - generated {TODAY.isoformat()} - regenerate, do not hand-edit -->
<div id="awad-ess" dir="rtl" data-theme="light">
<link rel="stylesheet" href="https://fonts.googleapis.com/css2?family=Cairo:wght@400;600;700;800&display=swap">
<style>
/* full width, no sidebar (page-scoped) */
.wrap.page .layout{{grid-template-columns:1fr !important}}
#sidebar,aside.side{{display:none !important}}
#mc{{width:auto !important;max-width:none !important}}
#awad-ess{{--bg:#eef1f8;--card:#fff;--border:#e6eaf2;--text:#1a2233;--muted:#5a6b8c;--primary:#1d4ed8;--primary-h:#1740b8;--chipbg:#eef2f9;--chiptx:#43536f;--barbg:rgba(255,255,255,.94);--heroa:#0f2a5f;--herob:#3b82f6;--ok:#34a853;--shadow:rgba(15,42,95,.10);
font-family:'Cairo',Tahoma,system-ui,sans-serif;color:var(--text);line-height:1.7}}
#awad-ess[data-theme="dark"]{{--bg:#0e1526;--card:#16203a;--border:#263454;--text:#e6ecf7;--muted:#93a3c4;--primary:#5b8cff;--primary-h:#3f73f2;--chipbg:#1d2a4a;--chiptx:#aab9d9;--barbg:rgba(14,21,38,.92);--heroa:#0b1f4d;--herob:#1d4ed8;--ok:#3fbf66;--shadow:rgba(0,0,0,.4)}}
#awad-ess *{{box-sizing:border-box}}
#awad-ess .ae-hero{{background:linear-gradient(135deg,var(--heroa),#1d4ed8 55%,var(--herob));border-radius:18px;padding:34px 26px;color:#fff;text-align:center;margin-bottom:14px}}
#awad-ess .ae-hero h1{{margin:0 0 8px;font-size:30px;font-weight:800;color:#fff!important}}
#awad-ess .ae-hero p{{margin:0 auto 18px;max-width:640px;opacity:.92;font-size:16px;color:#fff!important}}
#awad-ess .ae-stats{{display:flex;gap:10px;justify-content:center;flex-wrap:wrap}}
#awad-ess .ae-stat{{background:rgba(255,255,255,.14);border:1px solid rgba(255,255,255,.25);border-radius:12px;padding:8px 16px;font-size:14px}}
#awad-ess .ae-stat b{{display:block;font-size:22px;font-weight:800}}
#awad-ess .ae-bar{{position:sticky;top:0;z-index:20;background:var(--barbg);backdrop-filter:blur(8px);border:1px solid var(--border);border-radius:14px;padding:10px;margin:10px 0 18px}}
#awad-ess .ae-tabs{{display:flex;gap:6px;overflow-x:auto;padding-bottom:6px;scrollbar-width:thin}}
#awad-ess .ae-tab{{white-space:nowrap;border:1px solid var(--border);background:var(--chipbg);color:var(--muted);border-radius:999px;padding:6px 14px;font-family:inherit;font-size:14px;cursor:pointer}}
#awad-ess .ae-tab.ae-on{{background:var(--primary);border-color:var(--primary);color:#fff;font-weight:700}}
#awad-ess .ae-row{{display:flex;gap:8px;align-items:center;margin-top:8px;flex-wrap:wrap}}
#awad-ess .ae-search{{flex:1;min-width:160px;border:1px solid var(--border);background:var(--card);color:var(--text);border-radius:10px;padding:9px 12px;font-family:inherit;font-size:14px}}
#awad-ess .ae-search::placeholder{{color:var(--muted)}}
#awad-ess .ae-prog{{font-size:13px;color:var(--muted)}}
#awad-ess .ae-prog b{{color:var(--primary)}}
#awad-ess .ae-reset{{border:0;background:none;color:#e05a4b;font-size:12px;cursor:pointer;font-family:inherit}}
#awad-ess .ae-ctl{{display:flex;gap:6px;margin-inline-start:auto}}
#awad-ess .ae-icobtn{{width:38px;height:38px;border-radius:10px;border:1px solid var(--border);background:var(--chipbg);color:var(--text);font-size:16px;cursor:pointer;display:grid;place-items:center;font-family:inherit}}
#awad-ess .ae-icobtn.ae-lang{{font-size:12.5px;font-weight:800}}
#awad-ess .ae-cath{{display:flex;align-items:center;gap:10px;margin:26px 0 12px;padding:8px 14px 8px 14px;border-right:4px solid #1d4ed8;border-inline-start:4px solid var(--primary);background:#eef2f9;background:var(--chipbg);border-radius:8px;color:#1a2233 !important;color:var(--text) !important;-webkit-text-fill-color:currentColor;font-size:21px;font-weight:800;line-height:1.5}}
#awad-ess .ae-cath-t{{color:inherit}}
#awad-ess .ae-cath-n{{font-size:13px;background:#1d4ed8;background:var(--primary);color:#fff !important;border-radius:999px;padding:2px 10px;font-weight:700}}
#awad-ess .ae-grid{{display:grid;grid-template-columns:repeat(auto-fill,minmax(250px,1fr));gap:12px}}
#awad-ess .ae-grid.ae-g1{{grid-template-columns:1fr}}
#awad-ess .ae-grid.ae-g2{{grid-template-columns:repeat(2,1fr)}}
#awad-ess .ae-grid.ae-g3{{grid-template-columns:repeat(3,1fr)}}
#awad-ess .ae-card{{background:var(--card);border:1px solid var(--border);border-radius:14px;padding:14px;display:flex;flex-direction:column;gap:10px;transition:box-shadow .15s,transform .15s;content-visibility:auto;contain-intrinsic-size:auto 260px}}
#awad-ess .ae-cat{{content-visibility:auto;contain-intrinsic-size:auto 500px}}
#awad-ess .ae-card:hover{{box-shadow:0 4px 18px var(--shadow);transform:translateY(-2px)}}
#awad-ess .ae-card.ae-done{{border-color:var(--ok)}}
#awad-ess .ae-top{{display:flex;gap:10px;align-items:flex-start}}
#awad-ess .ae-badge{{flex:none;width:44px;height:44px;border-radius:12px;color:#fff;font-weight:800;font-size:15px;display:grid;place-items:center;letter-spacing:.5px}}
#awad-ess .ae-badge.ae-ic{{background:#fff;border:1px solid var(--border);overflow:hidden;padding:5px}}
#awad-ess .ae-badge.ae-ic svg{{width:100%;height:100%}}
#awad-ess .ae-badge.ae-ic img{{width:100%;height:100%;object-fit:contain}}
#awad-ess .ae-name{{margin:0 !important;padding:0 !important;font-size:16px;font-weight:700;text-align:start;color:var(--text) !important;background:none !important;border:none !important;box-shadow:none !important;text-shadow:none !important;line-height:1.5}}
#awad-ess .ae-desc{{margin:2px 0 0;font-size:13px;color:var(--muted)}}
#awad-ess .ae-names{{flex:1;min-width:0}}
#awad-ess .ae-check{{flex:none;cursor:pointer;padding:4px}}
#awad-ess .ae-check input{{display:none}}
#awad-ess .ae-check span{{display:grid;place-items:center;width:30px;height:30px;border:2px solid var(--border);border-radius:9px;color:transparent;font-size:15px}}
#awad-ess .ae-check input:checked+span{{background:var(--ok);border-color:var(--ok);color:#fff}}
#awad-ess .ae-check span::before{{content:"\\2713 "}}
#awad-ess .ae-chips{{display:flex;flex-wrap:wrap;gap:6px}}
#awad-ess .ae-chip{{font-size:11.5px;background:var(--chipbg);color:var(--chiptx);border-radius:999px;padding:2px 10px}}
#awad-ess .ae-chip i{{font-style:normal}}
#awad-ess .ae-chip.ae-ver{{background:var(--chipbg);color:var(--primary);font-weight:700}}
#awad-ess .ae-chip.ae-lic{{background:#fff4e5;color:#9a5b00}}
#awad-ess[data-theme="dark"] .ae-chip.ae-lic{{background:#3a2c12;color:#f0b95e}}
#awad-ess .ae-chip.ae-new{{background:#e6f7e9;color:#1e7e34;font-weight:700}}
#awad-ess[data-theme="dark"] .ae-chip.ae-new{{background:#123a1e;color:#4ade80}}
#awad-ess .ae-actions{{display:flex;gap:8px;margin-top:auto}}
#awad-ess .ae-btn{{flex:1;text-align:center;text-decoration:none;border-radius:10px;padding:9px 10px;font-size:13.5px;font-weight:700}}
#awad-ess .ae-dl{{background:var(--primary);color:#fff!important}}
#awad-ess .ae-dl:hover{{background:var(--primary-h)}}
#awad-ess .ae-guide{{background:var(--chipbg);color:var(--primary)!important;border:1px solid var(--border)}}
#awad-ess .ae-winget{{border:1px solid var(--border);background:var(--card);border-radius:14px;padding:12px 14px;margin:0 0 6px}}
#awad-ess .ae-wg-toggle{{width:100%;border:0;background:none;color:var(--text);font-family:inherit;font-size:15px;font-weight:800;cursor:pointer;display:flex;justify-content:space-between;align-items:center;padding:2px}}
#awad-ess .ae-wg-toggle::after{{content:"\\25BE ";color:var(--muted)}}
#awad-ess .ae-wg-panel{{margin-top:10px}}
#awad-ess .ae-wg-hint{{font-size:13px;color:var(--muted);margin:0 0 8px}}
#awad-ess .ae-wg-cmd{{background:#0d1526;color:#d7e3ff;border-radius:10px;padding:12px;font-size:12.5px;overflow-x:auto;white-space:pre;margin:0 0 8px;font-family:Consolas,monospace;min-height:20px}}
#awad-ess .ae-wg-copy{{background:var(--primary);color:#fff;border:0;border-radius:10px;padding:8px 18px;font-family:inherit;font-size:13px;font-weight:700;cursor:pointer}}
#awad-ess .ae-wg-note{{font-size:12px;color:var(--muted);margin:8px 0 0}}
#awad-ess .ae-foot{{margin-top:26px;font-size:13px;color:var(--muted);background:var(--chipbg);border:1px solid var(--border);border-radius:12px;padding:12px 16px}}
#awad-ess .ae-hidden{{display:none!important}}
#awad-ess .ae-dlwrap{{position:relative;flex:1.4}}
#awad-ess .ae-dlwrap .ae-dl{{width:100%;border:0;cursor:pointer;font-family:inherit}}
#awad-ess .ae-off{{background:var(--chipbg);color:var(--muted)!important;border:1px solid var(--border)}}
#awad-ess .ae-pop{{position:fixed;min-width:230px;max-width:300px;background:var(--card);border:1px solid var(--border);border-radius:12px;box-shadow:0 8px 30px var(--shadow);z-index:9999;padding:6px;max-height:70vh;overflow-y:auto}}
#awad-ess .ae-pop a{{display:flex;justify-content:space-between;gap:10px;align-items:center;padding:9px 12px;border-radius:9px;text-decoration:none;color:var(--text)!important;font-size:13.5px;font-weight:700}}
#awad-ess .ae-pop a:hover{{background:var(--chipbg)}}
#awad-ess .ae-pop .ae-ptype{{font-size:11px;color:var(--muted);font-weight:400}}
#awad-ess .ae-pop .ae-poptitle{{font-size:11.5px;color:var(--muted);padding:4px 12px 2px}}
#awad-ess .ae-archsel{{border:1px solid var(--border);background:var(--chipbg);color:var(--text);border-radius:10px;padding:0 8px;height:38px;font-family:inherit;font-size:13px}}
#awad-ess.ae-list .ae-grid{{grid-template-columns:1fr;gap:8px}}
#awad-ess.ae-list .ae-card{{flex-direction:row;align-items:center;gap:10px;padding:10px 12px;flex-wrap:wrap}}
#awad-ess.ae-list .ae-top{{flex:1;min-width:180px;align-items:center}}
#awad-ess.ae-list .ae-badge{{width:34px;height:34px;font-size:12px;border-radius:9px}}
#awad-ess.ae-list .ae-chips{{flex:2;min-width:160px}}
#awad-ess.ae-list .ae-actions{{flex:1;min-width:220px;margin:0}}
#awad-ess.ae-list .ae-btn{{padding:7px 8px;font-size:12.5px}}
@media(max-width:640px){{#awad-ess .ae-hero h1{{font-size:23px}}#awad-ess .ae-grid,#awad-ess .ae-grid.ae-g2,#awad-ess .ae-grid.ae-g3{{grid-template-columns:1fr}}#awad-ess .ae-actions{{flex-direction:row}}#awad-ess.ae-list .ae-actions{{flex-direction:column;min-width:0}}#awad-ess.ae-list .ae-card{{flex-direction:column;align-items:stretch}}}}
</style>

<div class="ae-hero">
 <h1 data-i18n="title">{STR["title"][0]}</h1>
 <p data-i18n="subtitle">{STR["subtitle"][0]}</p>
 <div class="ae-stats">
  <div class="ae-stat"><b>{n_total}</b><span data-i18n="programs">{STR["programs"][0]}</span></div>
  <div class="ae-stat"><b>{n_upd30}</b><span data-i18n="upd30">{STR["upd30"][0]}</span></div>
  <div class="ae-stat"><b data-lastcheck>{esc(last_ar)}</b><span data-i18n="lastcheck">{STR["lastcheck"][0]}</span></div>
 </div>
</div>

<div class="ae-bar">
 <div class="ae-tabs">{''.join(tabs)}</div>
 <div class="ae-row">
  <input class="ae-search" type="search" placeholder="{STR["search"][0]}" aria-label="search">
  <span class="ae-prog"><i data-i18n="installed">{STR["installed"][0]}</i> <b class="ae-done-n">0</b> <i data-i18n="of">{STR["of"][0]}</i> <b class="ae-tot-n">{n_total}</b> <button class="ae-reset" type="button" data-i18n="reset">{STR["reset"][0]}</button></span>
  <span class="ae-ctl">
   <select class="ae-archsel" title="arch">
    <option value="" data-i18n="archAll">{STR["archAll"][0]}</option>
    <option value="x64">64-bit</option>
    <option value="x86">32-bit</option>
    <option value="arm64">ARM64</option>
   </select>
   <button class="ae-icobtn ae-view" type="button" title="view"></button>
   <button class="ae-icobtn ae-theme" type="button" title="theme"></button>
   <button class="ae-icobtn ae-lang" type="button" title="language">EN</button>
  </span>
 </div>
</div>

<div class="ae-winget">
 <button class="ae-wg-toggle" type="button" data-i18n="wgTitle">{STR["wgTitle"][0]}</button>
 <div class="ae-wg-panel ae-hidden">
  <p class="ae-wg-hint" data-i18n="wgHint">{STR["wgHint"][0]}</p>
  <pre class="ae-wg-cmd" dir="ltr"></pre>
  <button class="ae-wg-copy" type="button" data-i18n="copy">{STR["copy"][0]}</button>
  <p class="ae-wg-note" data-i18n="wgNote">{STR["wgNote"][0]}</p>
 </div>
</div>
{''.join(sections)}

<div class="ae-foot" data-i18n="foot">{STR["foot"][0]}</div>

<div class="ae-pop ae-hidden" id="aePop"></div>

<script id="ae-data" type="application/json">{DATA_SAFE}</script>
<script>(function(){{
var root=document.getElementById('awad-ess');if(!root)return;
var D=JSON.parse(document.getElementById('ae-data').textContent);
var _kc=[1578,1589,1605,1610,1605,32,1608,1578,1603,1608,1610,1583,32,1593,1608,1590,32,1575,1604,1587,1608,1583,1575,1606,1610];
function _h32(s){{var h=0,i;for(i=0;i<s.length;i++){{h=((h<<5)-h+s.charCodeAt(i))|0}}return h}}
function _kb(){{var s=String.fromCharCode.apply(null,_kc);var a=[],h1=_h32(s),h2=_h32(s.split('').reverse().join('')),i;for(i=0;i<32;i++){{a.push(((h1>>>((i%4)*8))^(h2>>>(((i+1)%4)*8))^(i*37))&255)}}return a}}
var _KB=null;
function _dec(s){{if(!_KB)_KB=_kb();var raw=atob(s.slice(5));var u='',i;for(i=0;i<raw.length;i++){{u+=String.fromCharCode(raw.charCodeAt(i)^_KB[i%32])}}return decodeURIComponent(escape(u))}}
function WG(){{if(typeof D.wg==='string')D.wg=JSON.parse(_dec(D.wg));return D.wg}}
function DL(){{if(typeof D.dl==='string')D.dl=JSON.parse(_dec(D.dl));return D.dl}}
var KEY='awad-ess-v2';
var st={{lang:'ar',theme:'',view:'',done:{{}}}};
try{{var s=JSON.parse(localStorage.getItem(KEY)||'{{}}');for(var k in s)st[k]=s[k];}}catch(e){{}}
if(!st.theme)st.theme=(window.matchMedia&&window.matchMedia('(prefers-color-scheme: dark)').matches)?'dark':'light';
if(!st.view)st.view=(window.innerWidth<520)?'list':'cards';
function save(){{try{{localStorage.setItem(KEY,JSON.stringify(st))}}catch(e){{}}}}
function T(k){{return (D.str[k]||{{}})[st.lang]||k}}
var cards=[].slice.call(root.querySelectorAll('.ae-card'));
function paintDone(){{
 var n=0;
 cards.forEach(function(c){{var on=!!st.done[c.getAttribute('data-id')];c.classList.toggle('ae-done',on);var i=c.querySelector('input[data-check]');if(i)i.checked=on;if(on)n++;}});
 root.querySelector('.ae-done-n').textContent=n;
}}
function paintLang(){{
 root.setAttribute('dir',st.lang==='ar'?'rtl':'ltr');
 root.querySelectorAll('[data-i18n]').forEach(function(el){{var t=T(el.getAttribute('data-i18n'));if(t)el.textContent=t;}});
 root.querySelectorAll('[data-desc]').forEach(function(el){{var d=D.desc[el.getAttribute('data-desc')];if(d)el.textContent=d[st.lang]||d.ar;}});
 root.querySelectorAll('[data-catname]').forEach(function(el){{var c=D.cats[el.getAttribute('data-catname')];if(c)el.textContent=c[st.lang]||c.ar;}});
 root.querySelectorAll('[data-tabcat]').forEach(function(el){{var c=D.cats[el.getAttribute('data-tabcat')];if(c)el.textContent=c[st.lang]||c.ar;}});
 root.querySelectorAll('[data-lic]').forEach(function(el){{var l=D.lics[el.getAttribute('data-lic')];if(l)el.textContent=l[st.lang]||l.ar;}});
 root.querySelectorAll('[data-date]').forEach(function(el){{el.textContent=st.lang==='ar'?el.getAttribute('data-ar'):el.getAttribute('data-date');}});
 var lc=root.querySelector('[data-lastcheck]');if(lc)lc.textContent=st.lang==='ar'?lc.getAttribute('data-ar'):'{TODAY.isoformat()}';
 root.querySelector('.ae-search').placeholder=T('search');
 root.querySelector('.ae-lang').textContent=st.lang==='ar'?'EN':'\\u0639';
 buildWinget();
}}
var ICO={{moon:'<svg viewBox="0 0 24 24" width="18" height="18" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round"><path d="M20 13.2A8.1 8.1 0 1 1 10.8 4 6.6 6.6 0 0 0 20 13.2z"/></svg>',sun:'<svg viewBox="0 0 24 24" width="18" height="18" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round"><circle cx="12" cy="12" r="4.2"/><path d="M12 2.5v2.4M12 19.1v2.4M2.5 12h2.4M19.1 12h2.4M4.9 4.9l1.7 1.7M17.4 17.4l1.7 1.7M19.1 4.9l-1.7 1.7M6.6 17.4l-1.7 1.7"/></svg>',grid:'<svg viewBox="0 0 24 24" width="18" height="18" fill="none" stroke="currentColor" stroke-width="2"><rect x="3.5" y="3.5" width="7" height="7" rx="1.5"/><rect x="13.5" y="3.5" width="7" height="7" rx="1.5"/><rect x="3.5" y="13.5" width="7" height="7" rx="1.5"/><rect x="13.5" y="13.5" width="7" height="7" rx="1.5"/></svg>',list:'<svg viewBox="0 0 24 24" width="18" height="18" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round"><path d="M9 5.5h11M9 12h11M9 18.5h11"/><circle cx="4.5" cy="5.5" r="1.3" fill="currentColor" stroke="none"/><circle cx="4.5" cy="12" r="1.3" fill="currentColor" stroke="none"/><circle cx="4.5" cy="18.5" r="1.3" fill="currentColor" stroke="none"/></svg>'}};
function paintTheme(){{root.setAttribute('data-theme',st.theme);root.querySelector('.ae-theme').innerHTML=st.theme==='dark'?ICO.sun:ICO.moon;}}
function paintView(){{root.classList.toggle('ae-list',st.view==='list');root.querySelector('.ae-view').innerHTML=st.view==='list'?ICO.grid:ICO.list;}}
root.querySelector('.ae-theme').addEventListener('click',function(){{st.theme=st.theme==='dark'?'light':'dark';save();paintTheme();}});
root.querySelector('.ae-lang').addEventListener('click',function(){{st.lang=st.lang==='ar'?'en':'ar';save();paintLang();}});
root.querySelector('.ae-view').addEventListener('click',function(){{st.view=st.view==='list'?'cards':'list';save();paintView();}});
root.addEventListener('change',function(ev){{var t=ev.target;if(t&&t.matches('input[data-check]')){{var id=t.getAttribute('data-check');if(t.checked)st.done[id]=1;else delete st.done[id];save();paintDone();buildWinget();}}}});
root.querySelector('.ae-reset').addEventListener('click',function(){{st.done={{}};save();paintDone();buildWinget();}});
var tabs=[].slice.call(root.querySelectorAll('.ae-tab'));
var secs=[].slice.call(root.querySelectorAll('.ae-cat'));
var search=root.querySelector('.ae-search');
function apply(){{
 var tab=(root.querySelector('.ae-tab.ae-on')||{{getAttribute:function(){{return ''}}}}).getAttribute('data-tab')||'';
 var q=(search.value||'').trim().toLowerCase();
 cards.forEach(function(c){{var okT=!tab||c.getAttribute('data-cat')===tab;var okQ=!q||c.getAttribute('data-name').indexOf(q)>-1;c.classList.toggle('ae-hidden',!(okT&&okQ));}});
 secs.forEach(function(s){{var any=[].some.call(s.querySelectorAll('.ae-card'),function(c){{return !c.classList.contains('ae-hidden')}});s.classList.toggle('ae-hidden',!any||(tab&&s.getAttribute('data-cat')!==tab));}});
}}
tabs.forEach(function(b){{b.addEventListener('click',function(){{tabs.forEach(function(x){{x.classList.remove('ae-on')}});b.classList.add('ae-on');apply();}})}});
search.addEventListener('input',apply);
function archLabel(a,t){{if(a==='x64')return '64-bit';if(a==='x86')return '32-bit';if(a==='arm64')return 'ARM64';return (t==='zip'||t==='portable')?T('portable'):T('generic')}}
var pop=root.querySelector('#aePop');
function closePops(){{if(pop){{pop.classList.add('ae-hidden');pop.removeAttribute('data-for');pop._btn=null;}}}}
function placePop(){{
 var b=pop._btn;if(!b||!b.isConnected){{closePops();return}}
 var br=b.getBoundingClientRect();
 if(br.bottom<-80||br.top>window.innerHeight+80){{closePops();return}}
 var pw=pop.offsetWidth,ph=pop.offsetHeight;
 var left=Math.min(Math.max(8,br.left+br.width/2-pw/2),Math.max(8,window.innerWidth-pw-8));
 var top=br.bottom+6;
 if(top+ph>window.innerHeight-8){{top=br.top-ph-6;if(top<8)top=Math.max(8,window.innerHeight-ph-8);}}
 pop.style.left=left+'px';pop.style.top=top+'px';pop.style.right='auto';pop.style.bottom='auto';
}}
document.addEventListener('click',function(ev){{if(!ev.target.closest||(!ev.target.closest('.ae-dlwrap')&&!ev.target.closest('#aePop')))closePops();}});
window.addEventListener('scroll',function(){{if(pop&&!pop.classList.contains('ae-hidden'))placePop();}},{{capture:true,passive:true}});
window.addEventListener('resize',closePops);
document.addEventListener('keydown',function(ev){{if(ev.key==='Escape')closePops();}});
root.addEventListener('click',function(ev){{
 var b=ev.target.closest?ev.target.closest('[data-dlbtn]'):null;if(!b)return;
 var id=b.getAttribute('data-dlbtn');var d=DL()[id];if(!d)return;
 var entries=Object.keys(d.arches).map(function(a){{return {{arch:a,url:d.arches[a].url,type:d.arches[a].type}}}});
 if(!entries.length)return;
 if(entries.length===1){{window.open(entries[0].url,'_blank','noopener');return}}
 var wasOpen=!pop.classList.contains('ae-hidden')&&pop.getAttribute('data-for')===id;
 closePops();
 if(wasOpen)return;
 var h='<div class="ae-poptitle">'+T('builds')+' - v'+d.version+'</div>';
 entries.forEach(function(e){{h+='<a href="'+e.url+'" target="_blank" rel="noopener"><span>'+archLabel(e.arch,e.type)+'</span><span class="ae-ptype" dir="ltr">'+(e.type||'exe')+'</span></a>'}});
 pop.innerHTML=h;pop.setAttribute('data-for',id);pop._btn=b;
 pop.style.visibility='hidden';pop.classList.remove('ae-hidden');
 placePop();
 pop.style.visibility='';
 ev.preventDefault();
}});
var archSel=root.querySelector('.ae-archsel');
if(st.arch)archSel.value=st.arch;
archSel.addEventListener('change',function(){{st.arch=archSel.value;save();buildWinget();}});
var wgPanel=root.querySelector('.ae-wg-panel');
root.querySelector('.ae-wg-toggle').addEventListener('click',function(){{wgPanel.classList.toggle('ae-hidden');}});
function buildWinget(){{
 var pre=root.querySelector('.ae-wg-cmd');var lines=[];var noid=[];
 Object.keys(st.done).forEach(function(id){{var w=WG()[id];if(!w){{noid.push(D.names[id]||id);return}}var line='winget install --id '+w+' -e';if(st.arch){{var d=DL()[id];if(d&&d.arches[st.arch])line+=' --architecture '+st.arch;else line+=' # '+(D.names[id]||id)+': '+T('wgNoArch')}}lines.push(line);}});
 var txt=lines.length?lines.join('\\n'):T('wgEmpty');
 if(noid.length)txt+='\\n# '+T('wgNoId')+' '+noid.join(', ');
 pre.textContent=txt;
}}
root.querySelector('.ae-wg-copy').addEventListener('click',function(){{var b=this;var txt=root.querySelector('.ae-wg-cmd').textContent;
 function ok(){{b.textContent=T('copied');setTimeout(function(){{b.textContent=T('copy')}},1600)}}
 if(navigator.clipboard&&navigator.clipboard.writeText){{navigator.clipboard.writeText(txt).then(ok,ok);}}else{{var ta=document.createElement('textarea');ta.value=txt;document.body.appendChild(ta);ta.select();try{{document.execCommand('copy')}}catch(e){{}}document.body.removeChild(ta);ok();}}
}});
/* store ar date variants for lang toggle */
root.querySelectorAll('[data-date]').forEach(function(el){{el.setAttribute('data-ar',el.textContent);}});
var lc0=root.querySelector('[data-lastcheck]');if(lc0)lc0.setAttribute('data-ar',lc0.textContent);
paintTheme();paintView();paintLang();paintDone();apply();
}})();</script>
</div>'''

import os
def enc_ncr(t):
    return "".join(c if ord(c) < 128 else "&#x%X;" % ord(c) for c in t)
parts = re.split(r"(<script.*?</script>)", page, flags=re.S)
page = "".join(p if p.startswith("<script") else enc_ncr(p) for p in parts)
os.makedirs("dist", exist_ok=True)
open(OUT, "w", encoding="utf-8").write(page)
print(f"wrote {OUT}: {len(page)} bytes, {n_total} programs, {len(ordered)} categories")
