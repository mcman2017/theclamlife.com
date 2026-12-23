#!/usr/bin/env python3
"""Draw assets/og.png, the card shown when a link to the site is shared.

Run by hand when a figure on the card changes:  python3 tools/og.py
It needs Google Chrome, which CI does not have, so the PNG is committed.
The words come from facts.py, the same as every page.
"""
import os
import subprocess
import sys
import tempfile

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, ROOT)
import facts  # noqa: E402

CHROME = "/Applications/Google Chrome.app/Contents/MacOS/Google Chrome"


def racks(n):
    unit = '<i class="u"></i>' * 4
    return "".join('<span class="rack">{}</span>'.format(unit) for _ in range(n))


HTML = """<!doctype html><meta charset="utf-8">
<style>
*{{box-sizing:border-box}}
html,body{{margin:0;width:1200px;height:630px;background:#faf9f7;color:#16181d;overflow:hidden}}
body{{font:28px/1.45 system-ui,-apple-system,"Helvetica Neue",Arial,sans-serif;padding:64px 72px;-webkit-font-smoothing:antialiased}}
.k{{font:600 19px ui-monospace,SFMono-Regular,Menlo,monospace;letter-spacing:.12em;color:#5b6270}}
h1{{font:600 74px/1.04 "Iowan Old Style",Palatino,Georgia,serif;letter-spacing:-.018em;margin:22px 0 0}}
p{{margin:30px 0 0;max-width:620px;color:#16181d}}
.hook{{border-left:5px solid #1f6fd6;padding-left:22px;font-weight:650}}
.foot{{position:absolute;left:72px;bottom:54px;font:600 24px ui-monospace,SFMono-Regular,Menlo,monospace;color:#5b6270}}
.fig{{position:absolute;right:72px;bottom:64px;display:flex;align-items:center;gap:0}}
.onprem{{border:2px solid rgba(20,24,32,.28);border-radius:14px;padding:34px 16px 16px;position:relative;display:flex;gap:10px}}
.onprem b,.cloud b{{font:600 12px ui-monospace,Menlo,monospace;letter-spacing:.12em;color:#5b6270}}
.onprem b{{position:absolute;top:10px;left:16px}}
.rack{{display:grid;gap:6px;padding:7px;border:2px solid #a3a9b6;border-radius:8px;background:#f1efeb}}
.u{{display:block;width:30px;height:13px;border-radius:3px;background:#1f6fd6;opacity:.82}}
.wires{{display:grid;gap:40px;margin:0 2px}}
.wires i{{display:block;width:56px;border-top:3px dashed #0b9e7e}}
.clouds{{display:grid;gap:10px}}
.cloud{{border:2px dashed rgba(20,24,32,.34);border-radius:11px;padding:9px 14px;display:flex;align-items:center;gap:12px;min-width:186px}}
.cloud i{{display:block;width:20px;height:20px;border:3px solid #0b9e7e;border-radius:6px;background:rgba(11,158,126,.12)}}
</style>
<div class="k">{name_upper} &middot; NEW YORK CITY</div>
<h1>{identity}.</h1>
<p class="hook">{total} years running large enterprise distributed systems: Wall Street trading platforms, then hybrid cloud at IBM and Kyndryl across on&#8209;prem, AWS, Azure and Google Cloud.</p>
<div class="foot">{host}</div>
<div class="fig"><div class="onprem"><b>ON-PREM</b>{racks}</div><div class="wires"><i></i><i></i><i></i></div><div class="clouds"><div class="cloud"><i></i><b>AWS</b></div><div class="cloud"><i></i><b>AZURE</b></div><div class="cloud"><i></i><b>GOOGLE CLOUD</b></div></div></div>
"""


def main():
    origin = facts.TEXT["origin"]
    html = HTML.format(
        name_upper=facts.TEXT["name"].upper(),
        identity=facts.TEXT["identity"],
        total=facts.FACTS["years_total"][0],
        host=origin.split("//", 1)[1],
        racks=racks(3),
    )
    out = os.path.join(ROOT, "assets", "og.png")
    with tempfile.TemporaryDirectory() as tmp:
        page = os.path.join(tmp, "og.html")
        with open(page, "w", encoding="utf-8") as f:
            f.write(html)
        subprocess.run([CHROME, "--headless=new", "--disable-gpu", "--hide-scrollbars",
                        "--force-device-scale-factor=1", "--window-size=1200,630",
                        "--screenshot=" + out, "file://" + page],
                       check=True, capture_output=True)
    print("wrote {} ({:.1f} KB)".format(out, os.path.getsize(out) / 1024.0))


if __name__ == "__main__":
    main()
