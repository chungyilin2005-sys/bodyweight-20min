r"""把徒手健身頁做成單一檔案版：audio\ 裡的 52 個 MP3 以 Base64 內嵌進 index.html。
用法：python build_single.py [來源.html] [輸出.html]
  來源預設為同資料夾的 index.html，輸出預設覆蓋來源。
  來源可以是從 artifact 匯出、還在 fetch('audio/…') 的版本，也可以是已經內嵌過的版本
  （會先拿掉舊的對照表再重建，所以重錄語音後重跑即可）。
"""
import base64, json, os, re, sys

HERE = os.path.dirname(os.path.abspath(__file__))
SRC = sys.argv[1] if len(sys.argv) > 1 else os.path.join(HERE, "index.html")
DST = sys.argv[2] if len(sys.argv) > 2 else SRC
AUDIO_DIR = os.path.join(HERE, "audio")

OLD_FETCH = "fetch('audio/'+k+'.mp3').then(r=>{if(!r.ok)throw 0;return r.arrayBuffer()})"
NEW_FETCH = ("Promise.resolve(k).then(k=>{const s=AUDIO[k];if(!s)throw 0;"
             "const b=atob(s.slice(s.indexOf(',')+1)),u=new Uint8Array(b.length);"
             "for(let i=0;i<b.length;i++)u[i]=b.charCodeAt(i);return u.buffer})")
TABLE_RE = re.compile(r"^const AUDIO=\{.*\};\n", re.M)

html = open(SRC, encoding="utf-8").read()
html = TABLE_RE.sub("", html)
if OLD_FETCH in html:
    html = html.replace(OLD_FETCH, NEW_FETCH)
elif NEW_FETCH not in html:
    sys.exit("找不到載入音檔的程式碼，沒有改動。")

m = re.search(r"^const VOICE=(\{.*?\});$", html, re.M)
keys = list(json.loads(m.group(1)).keys())
table = {}
for k in keys:
    p = os.path.join(AUDIO_DIR, k + ".mp3")
    with open(p, "rb") as f:
        table[k] = "data:audio/mpeg;base64," + base64.b64encode(f.read()).decode("ascii")
extra = sorted(f[:-4] for f in os.listdir(AUDIO_DIR) if f.endswith(".mp3") and f[:-4] not in table)
if extra:
    print("注意：audio\\ 有網頁沒用到的檔案：", extra)

line = "const AUDIO=" + json.dumps(table, separators=(",", ":")) + ";\n"
html = html[:m.start()] + line + html[m.start():]
if re.search(r"(?<!data:)audio/", html):
    sys.exit("輸出裡仍有 audio/ 路徑，請檢查。")
with open(DST, "w", encoding="utf-8", newline="\n") as f:
    f.write(html)
print(f"內嵌 {len(table)} 個音檔 → {DST}（{os.path.getsize(DST):,} bytes）")
