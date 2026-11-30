#!/usr/bin/env python3
"""Awad Tech h-page protection wrapper (deterrent-grade, free-only).

  python3 protect.py IN.html OUT.html [--domains a.com,b.com] \
      [--credit-text TEXT] [--credit-url URL] [--seed N]

Input markers:
  <!--AWAD:ENCODE name=DATA--> ...JSON literal... <!--/AWAD:ENCODE-->
      Encoded into an inert blob; the guard decodes it synchronously onto
      window[name] (JSON.parse when possible) BEFORE later scripts run.
  The page must carry its credit in an element with id="awad-credit"
  whose normalized text == --credit-text and href starts with --credit-url.

Layers (Sudan Net TV decision, option 3):
  L1 domain allowlist   - known foreign host -> page replaced with a notice
  L2 credit check       - #awad-credit missing/altered -> page replaced
                          (checked at DOMContentLoaded and every 5s after)
  L3 encoded payload    - marked blocks unreadable in source (xor+base64)
  L4 shortcut deterrent - F12, Ctrl+U, Ctrl+S, Ctrl+Shift+I/J/C blocked;
                          search (Ctrl+F) and zoom keep working
  L5 key weaving        - decode key derives from the credit text, which the
                          credit check enforces in the DOM
Fail-open: unexpected guard errors never block rendering.
No devtools detector (dropped in the TV decision).
"""
import sys, io, re, json, base64, random, argparse

sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding="utf-8")

# ------------------------------------------------- key derivation (both sides)
def _h32(s):
    h = 0
    for ch in s:  # BMP chars == JS UTF-16 units
        h = ((h << 5) - h + ord(ch)) & 0xFFFFFFFF
    return h  # unsigned; byte extraction below matches JS arithmetic-shift+&255

def key_bytes(s):
    h1, h2 = _h32(s), _h32(s[::-1])
    return [(((h1 >> ((i % 4) * 8)) ^ (h2 >> (((i + 1) % 4) * 8)) ^ (i * 37)) & 255)
            for i in range(32)]

def codec_encode(plain, key_text):
    data = plain.encode("utf-8")
    kb = key_bytes(key_text)
    return base64.b64encode(bytes(b ^ kb[i % 32] for i, b in enumerate(data))).decode("ascii")

# ------------------------------------------------------------- guard JS tpl
# String literals here get \uNNNN-escaped by build_guard; keep JS plain.
GUARD_TEMPLATE = r"""
(function(){
var CFG=__CONFIG__;
function H(s){var h=0,i;for(i=0;i<s.length;i++){h=((h<<5)-h+s.charCodeAt(i))|0}return h}
function KB(s){var a=[],h1=H(s),h2=H(s.split("").reverse().join("")),i;
for(i=0;i<32;i++){a.push(((h1>>>((i%4)*8))^(h2>>>(((i+1)%4)*8))^(i*37))&255)}return a}
function B64(t){var c="ABCDEFGHIJKLMNOPQRSTUVWXYZabcdefghijklmnopqrstuvwxyz0123456789+/=",o=[],i=0,a,b,d,e1,e2;
t=t.replace(/[^A-Za-z0-9+/=]/g,"");
while(i<t.length){a=c.indexOf(t.charAt(i++));b=c.indexOf(t.charAt(i++));e1=c.indexOf(t.charAt(i++));e2=c.indexOf(t.charAt(i++));
d=(a<<2)|(b>>4);o.push(d&255);
if(e1<64&&e1>-1){o.push((((b&15)<<4)|(e1>>2))&255);
if(e2<64&&e2>-1){o.push((((e1&3)<<6)|e2)&255)}}}return o}
function DEC(b64,key){var bs=B64(b64),kb=KB(key),i,u="";
for(i=0;i<bs.length;i++){u+=String.fromCharCode(bs[i]^kb[i%kb.length])}
try{return decodeURIComponent(escape(u))}catch(e){return u}}
function unlock(){var blobs=document.querySelectorAll("script[data-awb]"),i,s,n,v;
for(i=0;i<blobs.length;i++){s=blobs[i];n=s.getAttribute("data-awb");
try{v=DEC(s.textContent,CFG.c);try{window[n]=JSON.parse(v)}catch(_){window[n]=v}}catch(_){}}}
function host(){try{return (location.hostname||"").toLowerCase()}catch(e){return""}}
function allowed(){var h=host(),i,d;if(!h){return true}
for(i=0;i<CFG.d.length;i++){d=CFG.d[i];if(h===d||h.slice(-(d.length+1))==="."+d){return true}}
return false}
function creditOK(){var el,t,u;try{el=document.getElementById(CFG.ci)}catch(e){return true}
if(!el){return false}
t=(el.textContent||"").replace(/\s+/g," ").trim();
u=(el.getAttribute&&el.getAttribute("href"))||"";
return t===CFG.c&&u.indexOf(CFG.u)===0}
function wipe(){try{document.documentElement.innerHTML="<head><meta charset='utf-8'><title>"+CFG.t+"</title></head><body style='font-family:Tahoma;text-align:center;padding:60px 20px;direction:rtl'><h2>"+CFG.m1+"</h2><p><a href='"+CFG.u+"' style='color:#1B2FA0;font-weight:bold'>"+CFG.m2+"</a></p></body>"}catch(e){}}
function armShortcuts(){document.addEventListener("keydown",function(e){try{
var k=(e.key||"").toLowerCase();
if(e.key==="F12"||(e.ctrlKey&&!e.shiftKey&&(k==="u"||k==="s"))||(e.ctrlKey&&e.shiftKey&&(k==="i"||k==="j"||k==="c"))){
e.preventDefault();e.stopPropagation();return false}}catch(_){}},true)}
function checks(){try{
if(!allowed()){wipe();return}
if(!creditOK()){wipe();return}}catch(e){}}
try{unlock()}catch(e){}
function boot(){checks();armShortcuts();setInterval(function(){try{if(!creditOK()){wipe()}}catch(e){}},5000)}
if(document.readyState==="loading"){document.addEventListener("DOMContentLoaded",boot)}else{boot()}
})();
"""

def uesc(s):
    out = []
    for ch in s:
        b = ch.encode("utf-16-be", "surrogatepass")
        for i in range(0, len(b), 2):
            out.append("\\u%04x" % ((b[i] << 8) | b[i + 1]))
    return "".join(out)

def build_guard(cfg, seed):
    rnd = random.Random(seed)
    src = GUARD_TEMPLATE.replace("__CONFIG__", json.dumps(cfg, ensure_ascii=False))
    names = ["CFG","host","allowed","creditOK","wipe","unlock","armShortcuts",
             "checks","boot","DEC","B64","KB","H","blobs"]
    for n in sorted(names, key=len, reverse=True):
        alias = "_" + "".join(rnd.choice("abcdefghijklmnopqrstuvwxyz") for _ in range(7)) + str(rnd.randint(10, 99))
        src = re.sub(r"\b%s\b" % n, alias, src)
    return escape_js_strings(src)

def escape_js_strings(src):
    """State-machine escaper: unicode-escape every string literal of len>=2
    that has no escapes already; copy regex literals through untouched."""
    out=[]; i=0; n=len(src); prev=''
    while i<n:
        c=src[i]
        if c in '"\'':
            j=i+1; buf=[]
            while j<n:
                if src[j]=='\\': buf.append(src[j:j+2]); j+=2; continue
                if src[j]==c: break
                buf.append(src[j]); j+=1
            inner=''.join(buf)
            if '\\' not in inner and len(inner)>=2:
                out.append(c+uesc(inner)+c)
            else:
                out.append(c+inner+c)
            i=j+1; prev='x'
        elif c=='/' and prev in '(,=:[!&|?{};' :
            j=i+1
            while j<n:
                if src[j]=='\\': j+=2; continue
                if src[j]=='/': break
                j+=1
            out.append(src[i:j+1]); i=j+1
            while i<n and src[i].isalpha(): out.append(src[i]); i+=1
            prev='x'
        else:
            out.append(c)
            if not c.isspace(): prev=c
            i+=1
    return ''.join(out)

def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("inp"); ap.add_argument("out")
    ap.add_argument("--domains", default="almoatn.yoo7.com,softara.yoo7.com,almoatn.blogspot.com,almoatn1.yoo7.com")
    ap.add_argument("--credit-text", default="تصميم وتكويد عوض السوداني")
    ap.add_argument("--credit-url", default="https://almoatn.blogspot.com")
    ap.add_argument("--credit-id", default="awad-credit")
    ap.add_argument("--seed", type=int, default=7)
    a = ap.parse_args()

    html = open(a.inp, encoding="utf-8").read()
    cfg = {
        "d": [d.strip().lower() for d in a.domains.split(",") if d.strip()],
        "c": " ".join(a.credit_text.split()),
        "u": a.credit_url,
        "ci": a.credit_id,
        "t": "الصفحة الأصلية",
        "m1": "هذه النسخة غير أصلية أو ناقصة الحقوق",
        "m2": "زوروا الصفحة الأصلية من هنا",
    }

    blobs = []
    def grab(m):
        blobs.append((m.group(1), codec_encode(m.group(2).strip(), cfg["c"])))
        return ""
    html2, _ = re.subn(
        r"<!--AWAD:ENCODE name=([A-Za-z0-9_]+)-->(.*?)<!--/AWAD:ENCODE-->",
        grab, html, flags=re.S)

    # Blobs FIRST, then the guard: the guard calls unlock() synchronously at
    # parse time, so the data-awb elements must already exist in the DOM when
    # it runs. (Bug found by the h17 worker: guard-first order never decodes
    # in a real browser.)
    inject = "%s<script>%s</script>" % (
        "".join('<script type="text/plain" data-awb="%s">%s</script>' % (n, b) for n, b in blobs),
        build_guard(cfg, a.seed))

    pos = html2.find("<script>")
    if pos == -1:
        pos = html2.lower().rfind("</body>")
    html2 = html2[:pos] + inject + html2[pos:]

    open(a.out, "w", encoding="utf-8").write(html2)
    print("encoded vars: %s" % (", ".join(n for n, _ in blobs) or "NONE"))
    print("in=%d out=%d chars" % (len(html), len(html2)))

if __name__ == "__main__":
    main()
