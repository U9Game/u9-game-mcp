"""Replay real inputs against a local web game. Requires Playwright with a Chromium browser.
Examples:
  python playtest_game.py --project game --width 390 --height 844 --touch --out qa/phone
  python playtest_game.py --project game --route path.json --out qa/play
A route is a JSON array of single-key steps, e.g.
[{"shot":"start"},{"click":[300,210]},{"key":"Space"},{"wait":400},{"shot":"result"}].
A screenshot is an observation, never an automatic gameplay pass. Use a fresh --out for retests.
"""
import argparse
import json
from pathlib import Path
import re
import shutil


def safe(root, name):
    path = (root / name).resolve()
    if not path.is_relative_to(root):
        raise ValueError("Use a path inside the game project")
    return path


def play(page, steps, out, touch):
    recorded = []
    for i, step in enumerate(steps):
        if not isinstance(step, dict) or len(step) != 1:
            raise ValueError("One action per step")
        [(action, value)] = step.items()
        if action == "shot":
            if not isinstance(value, str) or not re.fullmatch(r'[A-Za-z0-9_-]{1,64}', value):
                raise ValueError("Use a simple frame name")
            dest = out / f'{i:03}-{value}.png'
            page.screenshot(path=dest, timeout=12000)
            recorded.append(dest.name)
        elif action == "wait" and type(value) is int and 0 <= value <= 15000:
            page.wait_for_timeout(value)
        elif action == "click":
            x,y=value
            if not (0<=x<page.viewport_size["width"] and 0<=y<page.viewport_size["height"]):
                raise ValueError("Click outside the viewport")
            (page.touchscreen.tap if touch else page.mouse.click)(x,y)
        elif action == "key" and isinstance(value,str):
            page.keyboard.press(value)
        elif action in ("down","up"):
            getattr(page.keyboard,action)(value)
        elif action == "move":
            page.mouse.move(*value)
        elif action == "press":
            page.mouse.down()
        elif action == "release":
            page.mouse.up()
        elif action == "reload":
            page.reload(timeout=15000)
        else:
            raise ValueError("Unknown or out-of-range action at step "+str(i))
    return recorded


def main():
    ap=argparse.ArgumentParser(description=__doc__,formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--project",type=Path,required=True)
    ap.add_argument("--entry",default="index.html")
    ap.add_argument("--width",type=int,default=1280)
    ap.add_argument("--height",type=int,default=800)
    ap.add_argument("--touch",action="store_true")
    ap.add_argument("--route",type=Path)
    ap.add_argument("--out",required=True)
    a=ap.parse_args()
    from playwright.sync_api import sync_playwright, Error
    root=a.project.resolve(strict=True)
    entry=safe(root,a.entry)
    if not entry.is_file() or entry.suffix.lower() not in (".html",".htm"):
        raise ValueError("Need a local game HTML file")
    if not (240<=a.width<=4096 and 240<=a.height<=4096):
        raise ValueError("Viewport outside the supported range")
    steps=json.loads(a.route.read_text("utf-8-sig")) if a.route else [{"shot":"opening"}]
    if not isinstance(steps,list) or not 1<=len(steps)<=500:
        raise ValueError("Need 1–500 steps")
    out=safe(root,a.out)
    out.mkdir(parents=True,exist_ok=False)
    record=dict(viewport=[a.width,a.height],touch_simulated=a.touch,entry=a.entry,steps=steps,
                runtime_errors=0,console_errors=0,external_requests=0,completed=False,review="unverified")
    def count(k):
        record[k]+=1
    try:
        with sync_playwright() as pw:
            try:
                browser=pw.chromium.launch(headless=True)
            except Error:
                available=shutil.which("chromium") or shutil.which("google-chrome")
                if available:
                    browser=pw.chromium.launch(headless=True,executable_path=available)
                else:
                    browser=pw.chromium.launch(headless=True,channel="msedge")
            page=browser.new_page(offline=True,viewport=dict(width=a.width,height=a.height),
                                  is_mobile=a.touch,has_touch=a.touch)
            page.on("pageerror",lambda _:count("runtime_errors"))
            page.on("console",lambda m:count("console_errors") if m.type=="error" else None)
            page.on("request",lambda req:count("external_requests") if req.url.startswith(("http:", "https:")) else None)
            page.goto(entry.as_uri(),timeout=18000)
            page.wait_for_timeout(1200)
            record['frames']=play(page,steps,out,a.touch)
            record['overflow']=page.evaluate('document.documentElement.scrollWidth>innerWidth || document.documentElement.scrollHeight>innerHeight')
            record['engine']=browser.version
            record['completed']=True
            browser.close()
    finally:
        (out/'run.json').write_text(json.dumps(record,ensure_ascii=False,indent=2),'utf8')
    print('Captured',len(record['frames']),'frame(s). Inspect input consequences, art and layout before marking passed.')
    return int(bool(record['runtime_errors'] or record['console_errors'] or record['overflow'] or not record['frames']))


if __name__=="__main__":
    raise SystemExit(main())
