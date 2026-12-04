"""Deterministic SVG chalk renderer. Requires Playwright Chromium and FFmpeg."""
import math, subprocess, tempfile
from pathlib import Path
from playwright.sync_api import sync_playwright
W,H=1280,720; C="#f5f0dc"; Y="#e9d36b"
def p(d,w=6): return f'<path d="{d}" fill="none" stroke="{C}" stroke-width="{w}" stroke-linecap="round" stroke-linejoin="round"/>'
def art(kind):
    drawings={
    "growth":p("M640 560 Q635 490 640 420 M640 470 Q560 430 520 370 M640 450 Q710 400 755 340 M640 420 Q640 360 640 310",7)+p("M520 370 Q475 360 465 325 Q510 320 520 370 M755 340 Q790 300 830 315 Q820 355 755 340 M640 310 Q600 270 640 230 Q680 270 640 310",6)+p("M470 565 Q640 545 810 565",5),
    "journey":p("M270 570 Q390 520 470 550 T660 490 T850 420 T1080 300",8)+p("M340 500 L340 350 L470 350 L470 500 M340 350 L405 285 L470 350",5)+p("M880 410 Q930 330 980 410 M930 340 L930 265",5),
    "challenge":p("M250 570 L430 330 L520 450 L650 240 L780 440 L900 300 L1080 570 Z",6)+p("M580 565 Q640 500 700 565 M640 500 L640 430 M600 435 L640 395 L680 435",5),
    "connection":p("M420 390 C330 300 250 430 420 550 C590 430 510 300 420 390",7)+p("M860 390 C770 300 690 430 860 550 C1030 430 950 300 860 390",7)+p("M510 450 Q640 350 770 450 M750 430 L770 450 L745 465",5),
    "time":'<circle cx="640" cy="420" r="170" fill="none" stroke="'+C+'" stroke-width="7"/>'+p("M640 420 L640 300 M640 420 L730 465",8)+p("M640 235 L640 260 M825 420 L800 420 M640 605 L640 580 M455 420 L480 420",5),
    "idea":p("M600 520 Q570 480 580 420 Q590 350 650 350 Q720 350 720 425 Q720 470 685 500 L685 535 L615 535 Z",6)+p("M615 550 L685 550 M620 570 L680 570 M635 585 L665 585 M640 320 Q610 280 640 245 Q670 280 640 320 M560 340 L525 315 M720 340 L755 315",5)}
    labels={"growth":"GROWTH STARTS SMALL","journey":"ONE STEP AT A TIME","challenge":"THROUGH THE OBSTACLE","connection":"STRONGER TOGETHER","time":"TIME IS A GIFT","idea":"A NEW WAY TO SEE IT"}
    return drawings.get(kind,drawings["idea"]),labels.get(kind,labels["idea"])
def build_html(scenes):
    rows=[]
    for s in scenes:
        d,label=art(s["kind"]); rows.append({"text":s["text"],"duration":s["duration"],"drawing":d,"label":label})
    import json
    data=json.dumps(rows,ensure_ascii=False)
    return f"""<!doctype html><meta charset="utf-8"><style>
    *{{box-sizing:border-box}}body{{margin:0;background:#101514;font-family:Trebuchet MS,Arial}}
    #board{{width:{W}px;height:{H}px;position:relative;overflow:hidden;background:radial-gradient(ellipse at 50% 45%,#25302a,#17201c 68%,#101613)}}
    #board:before{{content:"";position:absolute;inset:0;opacity:.16;background-image:repeating-linear-gradient(0deg,transparent 0 5px,rgba(255,255,255,.07) 6px,transparent 7px)}}
    svg{{position:absolute;inset:0;width:100%;height:100%;filter:drop-shadow(0 0 1px #ddd)}}
    #label{{position:absolute;top:145px;width:100%;text-align:center;color:{Y};font-size:27px;font-weight:bold;letter-spacing:2px}}
    #caption{{position:absolute;bottom:54px;left:100px;right:100px;text-align:center;color:{C};font-size:25px;line-height:1.4;opacity:0}}
    #counter{{position:absolute;right:42px;top:34px;color:#9fa99c;font-size:15px;letter-spacing:3px}}
    #brand{{position:absolute;left:44px;top:34px;color:#9fa99c;font-size:13px;letter-spacing:4px}}
    </style><div id="board"><div id="brand">CHALK / STORY</div><div id="counter"></div><div id="label"></div><svg id="art" viewBox="0 0 {W} {H}"></svg><div id="caption"></div></div>
    <script>const scenes={data};window.totalDuration=scenes.reduce((a,s)=>a+s.duration,0);
    window.renderAt=function(t){{let start=0;for(let i=0;i<scenes.length;i++){{let s=scenes[i];if(t<start+s.duration||i===scenes.length-1){{let u=Math.max(0,Math.min(1,(t-start)/s.duration));let svg=document.getElementById('art');svg.innerHTML='<g>'+s.drawing+'</g>';let paths=[...svg.querySelectorAll('path,circle')];paths.forEach((el,j)=>{{let n=1600;try{{n=el.getTotalLength()}}catch(e){{}}el.style.strokeDasharray=n;el.style.strokeDashoffset=n*(1-Math.max(0,Math.min(1,u*1.45-j*.055)));}});document.getElementById('label').textContent=s.label;let c=document.getElementById('caption');c.textContent=s.text;c.style.opacity=u>.48?Math.min(1,(u-.48)*5):0;document.getElementById('counter').textContent=String(i+1).padStart(2,'0')+' / '+String(scenes.length).padStart(2,'0');return;}}start+=scenes[i].duration;}};window.renderAt(0);</script>"""
def render(plan,out_path,fps=6):
    out=Path(out_path);out.parent.mkdir(parents=True,exist_ok=True);html=build_html(plan["scenes"])
    total=sum(s["duration"] for s in plan["scenes"]);count=math.ceil(total*fps)
    with tempfile.TemporaryDirectory() as td:
        frames=Path(td)/"frames";frames.mkdir()
        with sync_playwright() as p:
            browser=p.chromium.launch(headless=True,executable_path="/usr/bin/chromium",args=["--no-sandbox","--disable-dev-shm-usage"])
            page=browser.new_page(viewport={"width":W,"height":H})
            page_errors=[]
            page.on("pageerror", lambda exc: page_errors.append(str(exc)))
            page.on("console", lambda msg: print(f"BROWSER CONSOLE [{msg.type}]: {msg.text}") if msg.type == "error" else None)
            # Inject the animation script separately so JavaScript parse/runtime errors
            # are visible in the Actions log instead of silently leaving renderAt undefined.
            marker="<script>"
            if marker not in html or "</script>" not in html:
                raise RuntimeError("Generated HTML is missing its animation script")
            before, tail = html.rsplit(marker, 1)
            script, after = tail.split("</script>", 1)
            page.set_content(before + after, wait_until="load")
            page.add_script_tag(content=script)
            try:
                page.wait_for_function("typeof window.renderAt === 'function'", timeout=10000)
            except Exception as exc:
                raise RuntimeError(
                    "Animation function did not initialise. "
                    f"Browser errors: {page_errors}; script prefix: {script[:500]!r}"
                ) from exc
            for i in range(count):
                page.evaluate("(t)=>window.renderAt(t)",i/fps)
                page.screenshot(path=str(frames/f"{i:06d}.png"))
            browser.close()
        subprocess.run(["ffmpeg","-y","-loglevel","error","-framerate",str(fps),"-i",str(frames/"%06d.png"),"-c:v","libx264","-pix_fmt","yuv420p","-movflags","+faststart",str(out)],check=True)
    return {"frames":count,"duration_seconds":round(total,2),"file":str(out)}
