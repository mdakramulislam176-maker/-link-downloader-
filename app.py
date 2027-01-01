# app.py  (pip install flask requests, and install ffmpeg)
import subprocess, tempfile, os
from urllib.parse import urlparse
import requests
from flask import Flask, request, send_file, render_template_string, abort

app = Flask(__name__)
BLOCKED = ("youtube.com", "youtu.be", "instagram.com", "facebook.com", "tiktok.com")

PAGE = """
<form method=get>
  <input name=url size=60 placeholder="Paste direct file link" value="{{url}}">
  <button>Check</button>
</form>
{% if kind %}
  <p>Type: {{kind}}</p>
  <a href="/get?url={{url}}&fmt=original">Download original</a> |
  <a href="/get?url={{url}}&fmt=mp3">MP3</a> |
  <a href="/get?url={{url}}&fmt=mp4">MP4</a>
{% endif %}{{msg}}
"""

def ok(url):
    p = urlparse(url)
    host = (p.hostname or "").lower()
    return p.scheme in ("http", "https") and not any(host.endswith(b) for b in BLOCKED)

@app.get("/")
def index():
    url = request.args.get("url", "")
    kind, msg = "", ""
    if url:
        if not ok(url):
            msg = "This site is not supported."
        else:
            h = requests.head(url, allow_redirects=True, timeout=10)
            kind = h.headers.get("Content-Type", "unknown")
    return render_template_string(PAGE, url=url, kind=kind, msg=msg)

@app.get("/get")
def get():
    url, fmt = request.args.get("url", ""), request.args.get("fmt", "original")
    if not ok(url):
        abort(400)
    tmp = tempfile.mkdtemp()
    src = os.path.join(tmp, "src")
    with requests.get(url, stream=True, timeout=30) as r, open(src, "wb") as f:
        for chunk in r.iter_content(1 << 20):
            f.write(chunk)
    if fmt == "original":
        return send_file(src, as_attachment=True, download_name=os.path.basename(urlparse(url).path) or "file")
    out = os.path.join(tmp, "out." + fmt)
    subprocess.run(["ffmpeg", "-y", "-i", src, out], check=True)
    return send_file(out, as_attachment=True)

if __name__ == "__main__":
    app.run(debug=True)
