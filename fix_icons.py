#!/usr/bin/env python3
"""Fix raster icons: fetch best available source per vendor, crop to content,
scale to fill ~80% of a 96px tile, save back into icons.json."""
import json, base64, io, os, sys, urllib.request, gzip

UA = {'User-Agent': 'Mozilla/5.0 (X11; Linux x86_64; rv:124.0) Gecko/20100101 Firefox/124.0',
      'Accept': 'image/avif,image/webp,image/png,image/*,*/*;q=0.8'}
from PIL import Image

DOMAINS = {
    "VeraCrypt": ["https://raw.githubusercontent.com/veracrypt/VeraCrypt/master/src/Resources/Icons/VeraCrypt-256x256.png",
                   "https://veracrypt.io/favicon.ico"],
    "Ventoy": ["https://raw.githubusercontent.com/ventoy/Ventoy/master/ICON/logo_512.png",
                "https://www.ventoy.net/apple-touch-icon.png", "https://www.ventoy.net/favicon.ico"],
    "WinDirStat": ["https://windirstat.net/images/logo_50px.png",
                   "https://windirstat.net/apple-touch-icon.png", "https://windirstat.net/favicon.ico"],
    "Rufus": ["https://rufus.ie/apple-touch-icon.png", "https://rufus.ie/favicon.ico"],
    "calibre": ["https://calibre-ebook.com/apple-touch-icon.png", "https://calibre-ebook.com/favicon.ico"],
    "SumatraPDF": ["https://www.sumatrapdfreader.org/apple-touch-icon.png", "https://www.sumatrapdfreader.org/favicon.ico"],
    "WinSCP": ["https://winscp.net/apple-touch-icon.png", "https://winscp.net/favicon.ico"],
    "Everything": ["https://www.voidtools.com/voidtools9.png",
                   "https://www.voidtools.com/apple-touch-icon.png", "https://www.voidtools.com/favicon.ico"],
    "Bulk Rename Utility": ["https://www.bulkrenameutility.co.uk/apple-touch-icon.png", "https://www.bulkrenameutility.co.uk/favicon.ico"],
    "CrystalDiskInfo": ["https://crystalmark.info/apple-touch-icon.png", "https://crystalmark.info/favicon.ico"],
    "PDF24 Creator": ["https://www.pdf24.org/apple-touch-icon.png", "https://www.pdf24.org/favicon.ico"],
    "WinRAR": ["https://www.win-rar.com/fileadmin/images/apple-touch-icon.png",
                "https://www.rarlab.com/apple-touch-icon.png", "https://www.rarlab.com/favicon.ico"],
    "Adobe Acrobat Reader": ["https://www.adobe.com/apple-touch-icon.png", "https://www.adobe.com/favicon.ico"],
    "HandBrake": ["https://handbrake.fr/apple-touch-icon.png", "https://handbrake.fr/favicon.ico"],
    "MPC-HC": ["https://raw.githubusercontent.com/clsid2/mpc-hc/develop/src/mpc-hc/res/icon.ico"],
    "Paint.NET": ["https://www.getpaint.net/apple-touch-icon.png", "https://www.getpaint.net/favicon.ico"],
    "BleachBit": ["https://www.bleachbit.org/apple-touch-icon.png", "https://www.bleachbit.org/favicon.ico"],
    "Visual Studio Code": ["https://code.visualstudio.com/apple-touch-icon.png", "https://code.visualstudio.com/favicon.ico"],
    "Microsoft PowerToys": ["https://learn.microsoft.com/apple-touch-icon.png", "https://learn.microsoft.com/favicon.ico"],
    "Process Explorer": ["https://learn.microsoft.com/apple-touch-icon.png", "https://learn.microsoft.com/favicon.ico"],
    "Microsoft Edge": ["https://www.microsoft.com/apple-touch-icon.png", "https://www.microsoft.com/favicon.ico"],
}

def fetch(url, timeout=20):
    req = urllib.request.Request(url, headers=UA)
    with urllib.request.urlopen(req, timeout=timeout) as r:
        data = r.read()
        enc = r.headers.get('Content-Encoding', '')
        if enc == 'gzip':
            data = gzip.decompress(data)
        return data

def best_ico_frame(raw):
    """Return PIL image of the largest frame of an ICO/cur file, or open normal image."""
    im = Image.open(io.BytesIO(raw))
    if getattr(im, 'ico', None) is not None:
        try:
            sizes = sorted(im.ico.sizes(), key=lambda s: s[0]*s[1], reverse=True)
            if sizes:
                return im.ico.getimage(sizes[0])
        except Exception:
            pass
    return im

def content_bbox(im):
    rgba = im.convert('RGBA')
    # bbox of pixels with alpha > 16
    a = rgba.getchannel('A').point(lambda v: 255 if v > 16 else 0)
    return rgba, a.getbbox()

def normalize(im, tile=96, fill=0.80):
    im0 = im.convert('RGBA')
    # ICO quirk: all-zero alpha but real RGB data -> flatten onto white
    if im0.getchannel('A').getextrema() == (0, 0):
        rgb = im0.convert('RGB')
        bg = Image.new('RGB', rgb.size, (255, 255, 255))
        from PIL import ImageChops
        if ImageChops.difference(rgb, bg).getbbox() is not None:
            im = rgb
    rgba, bbox = content_bbox(im)
    if bbox is None:
        return None, 0
    cropped = rgba.crop(bbox)
    cw, ch = cropped.size
    src_px = max(cw, ch)
    target = int(tile * fill)
    scale = target / src_px
    nw, nh = max(1, round(cw*scale)), max(1, round(ch*scale))
    resample = Image.LANCZOS
    resized = cropped.resize((nw, nh), resample)
    canvas = Image.new('RGBA', (tile, tile), (0, 0, 0, 0))
    canvas.paste(resized, ((tile-nw)//2, (tile-nh)//2), resized)
    return canvas, src_px

def to_data_uri(im):
    buf = io.BytesIO()
    im.save(buf, 'PNG', optimize=True)
    return 'data:image/png;base64,' + base64.b64encode(buf.getvalue()).decode()

def main():
    icons = json.load(open('icons.json'))
    only = set(sys.argv[1:])
    report = []
    for name, urls in DOMAINS.items():
        if only and name not in only:
            continue
        if name not in icons:
            report.append((name, 'MISSING FROM icons.json', 0, ''))
            continue
        best = None  # (src_px, data_uri, url)
        for url in urls:
            try:
                raw = fetch(url)
                im = best_ico_frame(raw)
                norm, src_px = normalize(im)
                if norm is None:
                    continue
                if best is None or src_px > best[0]:
                    best = (src_px, to_data_uri(norm), url)
                if src_px >= 96:
                    break  # sharp enough
            except Exception as ex:
                pass
        if best is None:
            report.append((name, 'ALL SOURCES FAILED', 0, ''))
            continue
        src_px, uri, url = best
        icons[name] = {'kind': 'img', 'data': uri}
        report.append((name, f'{len(uri)//1024}KB src_px={src_px}', src_px, url))
    json.dump(icons, open('icons.json', 'w'), ensure_ascii=False)
    for r in report:
        print(r)

if __name__ == '__main__':
    main()
