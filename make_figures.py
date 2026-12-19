"""Render the real DFtool console output as two legible figures, plus the HTML report."""
import subprocess
from pathlib import Path

from PIL import Image

HERE = Path(__file__).resolve().parent
OUT = HERE / "figures"
OUT.mkdir(exist_ok=True)
EDGE = r"C:\Program Files (x86)\Microsoft\Edge\Application\msedge.exe"

HEAD = """<!doctype html><html><head><meta charset="utf-8"><style>
html,body{margin:0;background:#ffffff}
.win{width:820px;background:#0b0f14;border:1px solid #30363d;font-family:Consolas,monospace;
     color:#d6dee8;margin:14px}
.bar{display:flex;align-items:center;gap:9px;background:#161b22;padding:12px 16px;
     border-bottom:1px solid #30363d}
.dot{width:13px;height:13px;border-radius:50%}
.t{margin-left:10px;color:#8b949e;font-size:19px}
.cmd{color:#7ee787;font-size:18px;padding:12px 18px 3px}
pre{margin:0;padding:3px 18px 13px;font-size:15.5px;line-height:1.45;white-space:pre}
</style></head><body><div class="win"><div class="bar">
<span class="dot" style="background:#ff5f57"></span>
<span class="dot" style="background:#febc2e"></span>
<span class="dot" style="background:#28c840"></span>
<span class="t">DFtool 0.2 &mdash; demo exhibit</span></div>"""


def block(cmd, fname):
    text = (HERE / fname).read_text(encoding="utf-8", errors="replace").rstrip()
    text = text.replace("&", "&amp;").replace("<", "&lt;")
    return f'<div class="cmd">C:\\DF&gt; {cmd}</div><pre>{text}</pre>'


def capture(html, name, height):
    hp = OUT / f"{name}.html"
    hp.write_text(html + "</div></body></html>", encoding="utf-8")
    png = OUT / f"{name}.png"
    if png.exists():
        png.unlink()
    subprocess.run([EDGE, "--headless=old", "--disable-gpu", "--no-sandbox",
                    "--hide-scrollbars", "--force-device-scale-factor=2",
                    f"--window-size=880,{height}", f"--screenshot={png}",
                    "file:///" + str(hp).replace("\\", "/")],
                   capture_output=True, timeout=90)
    im = Image.open(png).convert("RGB")
    w, h = im.size
    bg = im.getpixel((2, 2))
    bottom = h - 1
    while bottom > 0:
        row = [im.getpixel((x, bottom)) for x in range(0, w, 40)]
        if any(sum(abs(a - b) for a, b in zip(p, bg)) > 12 for p in row):
            break
        bottom -= 1
    im.crop((0, 0, w, bottom + 1)).save(png)
    print(name, Image.open(png).size)


def main():
    fig_a = (HEAD
             + block("python dftool.py hash demo", "run_hash.txt")
             + block("python dftool.py search demo", "run_search.txt")
             + block("python dftool.py timeline demo", "run_timeline.txt"))
    capture(fig_a, "fig1_console", 1900)

    fig_b = (HEAD
             + block("python dftool.py meta demo", "run_meta.txt")
             + block("python dftool.py report demo --case NW-2026-014", "run_report.txt"))
    capture(fig_b, "fig2_console", 1900)

    src = HERE / "reports" / "NW-2026-014_report.html"
    png = OUT / "fig3_report.png"
    if png.exists():
        png.unlink()
    subprocess.run([EDGE, "--headless=old", "--disable-gpu", "--no-sandbox",
                    "--hide-scrollbars", "--force-device-scale-factor=2",
                    "--window-size=1100,1400", f"--screenshot={png}",
                    "file:///" + str(src).replace("\\", "/")],
                   capture_output=True, timeout=90)
    print("fig3_report", Image.open(png).size)


if __name__ == "__main__":
    main()
