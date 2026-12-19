"""Render a legible crop of the generated HTML report for Figure 2."""
import re
import subprocess
from pathlib import Path

from PIL import Image

HERE = Path(__file__).resolve().parent
SRC = HERE / "reports" / "NW-2026-014_report.html"
OUT = HERE / "figures" / "fig2_report.png"
EDGE = r"C:\Program Files (x86)\Microsoft\Edge\Application\msedge.exe"

html = SRC.read_text(encoding="utf-8")
# keep title + section 1 (hashes) + section 2 (metadata) only
cut = html.find("<h2>3.")
if cut > 0:
    html = html[:cut] + "</body></html>"
html = re.sub(r'<p class="muted">Full timestamp.*?</p>', "", html, flags=re.S)

style = """<style>
html,body{margin:0;background:#ffffff}
body{font:14.5px/1.45 "Times New Roman",serif;width:760px;padding:16px;color:#111}
h1{font-size:20px;margin:0 0 4px}
h2{font-size:15.5px;margin:14px 0 4px}
p{font-size:13px}
table{border-collapse:collapse;width:100%;margin:6px 0 10px;table-layout:fixed}
th,td{border:1px solid #999;padding:3px 5px;text-align:left;word-break:break-all;
      font-size:10.5px;line-height:1.3}
</style>"""
html = html.replace("</head>", style + "</head>")
tmp = HERE / "figures" / "_fig2.html"
tmp.write_text(html, encoding="utf-8")

OUT.unlink(missing_ok=True)
subprocess.run([EDGE, "--headless=old", "--disable-gpu", "--no-sandbox",
                "--hide-scrollbars", "--force-device-scale-factor=2",
                "--window-size=820,1400", f"--screenshot={OUT}",
                "file:///" + str(tmp).replace("\\", "/")],
               capture_output=True, timeout=90)

im = Image.open(OUT).convert("RGB")
w, h = im.size
bg = im.getpixel((2, 2))
bottom = h - 1
while bottom > 0:
    row = [im.getpixel((x, bottom)) for x in range(0, w, 40)]
    if any(sum(abs(a - b) for a, b in zip(p, bg)) > 12 for p in row):
        break
    bottom -= 1
im.crop((0, 0, w, bottom + 1)).save(OUT)
print("fig2_report", Image.open(OUT).size)
