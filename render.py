"""Layered procedural chalk animation renderer.

Visuals are assembled from story-extracted entities, not precomposed scene cards.
Characters are articulated line rigs; props are independently animated SVG groups.
"""
import json, math, subprocess, tempfile
from pathlib import Path
from playwright.sync_api import sync_playwright

W,H=1280,720
CHALK="#eee9d7"; ACCENT="#e5ce75"; BLUE="#9fc8c4"
def path(d,w=5,color=CHALK):
    return f'<path d="{d}" fill="none" stroke="{color}" stroke-width="{w}" stroke-linecap="round" stroke-linejoin="round"/>'
def group(kind, body, x, y, scale=1):
    return f'<g class="entity {kind}" transform="translate({x} {y}) scale({scale})">{body}</g>'
def draw_entity(e,x,y,scale=1):
    k=e["type"]
    if k=="person":
        body=path("M0 -72 C-25 -72 -28 -35 0 -35 C28 -35 25 -72 0 -72 M0 -35 L0 38 M0 -18 L-38 8 M0 -18 L38 4 M0 38 L-27 82 M0 38 L28 82",6)
        body+=path("M-12 -57 Q0 -50 12 -57 M-8 -43 L-4 -43 M7 -43 L11 -43",2,ACCENT)
        return group(k,body,x,y,scale)
    if k=="lamp":
        b=path("M0 100 L0 -95 M-24 100 L24 100 M0 -85 Q0 -112 28 -112 L75 -112 L75 -78 M55 -78 L95 -78 M55 -78 L55 -58 M95 -78 L95 -58 M45 -58 Q75 -42 105 -58",7)
        b+=path("M50 -50 Q75 -28 100 -50 M52 -40 L98 -40",3,ACCENT)
        b+=path("M62 -24 L52 -5 M80 -22 L80 0 M98 -24 L108 -5",3,ACCENT)
        return group(k,b,x,y,scale)
    if k=="bike":
        b=path("M-72 48 A38 38 0 1 0 4 48 A38 38 0 1 0 -72 48 M60 48 A38 38 0 1 0 136 48 A38 38 0 1 0 60 48 M-34 48 L0 -12 L32 48 L-34 48 M0 -12 L60 48 M-8 -12 L18 -12 M-2 -12 L-15 -30 M48 48 L68 -12 L92 -12",5)
        return group(k,b,x,y,scale)
    if k=="rain":
        b="".join(path(f"M{x} {y} l-13 27",3,BLUE) for x,y in [(-80,-65),(-30,-90),(25,-55),(75,-100),(115,-50),(-110,5),(50,15)])
        b+=path("M-120 60 Q-60 45 0 60 T120 60",3,BLUE)
        return group(k,b,x,y,scale)
    if k=="toolbox":
        b=path("M-65 -15 L65 -15 L65 55 L-65 55 Z M-25 -15 L-25 -38 L25 -38 L25 -15 M-65 5 L65 5 M-8 18 L8 18",5)
        return group(k,b,x,y,scale)
    if k=="wire":
        b=path("M-110 0 C-80 -75 -25 75 10 0 S85 -75 115 0 M-110 28 C-75 -42 -25 92 10 28 S85 -42 115 28",4,ACCENT)
        return group(k,b,x,y,scale)
    if k=="switch":
        b=path("M-55 -35 L55 -35 L55 45 L-55 45 Z M-28 5 L25 -20 M-28 5 L-28 20",5)
        return group(k,b,x,y,scale)
    if k=="tree":
        b=path("M0 80 L0 -20 M0 20 L-42 -20 M0 5 L42 -35 M0 -20 C-65 -20 -60 -90 -12 -82 C-8 -132 60 -105 48 -58 C95 -32 55 12 0 -20",6)
        return group(k,b,x,y,scale)
    if k=="park":
        b=path("M-130 70 Q-65 48 0 70 T130 70 M-90 68 L-90 10 M-90 10 L-65 10 M65 68 L65 0 M65 0 L95 0",4)
        return group(k,b,x,y,scale)
    if k=="path":
        b=path("M-110 90 Q-55 25 -40 -55 M110 90 Q55 25 40 -55 M-110 90 Q0 65 110 90",5,ACCENT)
        return group(k,b,x,y,scale)
    if k=="house":
        b=path("M-75 0 L0 -70 L75 0 L75 75 L-75 75 Z M-22 75 L-22 20 L22 20 L22 75 M-52 12 L-25 12 L-25 38 L-52 38 Z M32 12 L58 12 L58 38 L32 38 Z",5)
        return group(k,b,x,y,scale)
    if k in ("sun","moon"):
        b=path("M0 -65 C38 -65 65 -38 65 0 C65 38 38 65 0 65 C-38 65 -65 38 -65 0 C-65 -38 -38 -65 0 -65",5,ACCENT)
        if k=="sun": b+=path("M0 -95 L0 -78 M0 78 L0 95 M-95 0 L-78 0 M78 0 L95 0 M-68 -68 L-56 -56 M68 68 L56 56 M68 -68 L56 -56 M-68 68 L-56 56",4,ACCENT)
        else: b=path("M25 -65 C-30 -10 0 65 65 45 C35 90 -45 75 -60 10 C-70 -45 -15 -90 25 -65",6,ACCENT)
        return group(k,b,x,y,scale)
    if k=="heart":
        b=path("M0 58 C-35 30 -80 -5 -65 -40 C-50 -75 -8 -68 0 -38 C15 -72 55 -72 70 -40 C88 -2 35 35 0 58",6,ACCENT)
        return group(k,b,x,y,scale)
    if k=="puzzle":
        b=path("M-65 -65 L-15 -65 C-25 -35 5 -25 15 -45 C18 -52 15 -60 12 -65 L65 -65 L65 -15 C35 -25 25 5 45 15 C52 18 60 15 65 12 L65 65 L15 65 C25 35 -5 25 -15 45 C-18 52 -15 60 -12 65 L-65 65 L-65 15 C-35 25 -25 -5 -45 -15 C-52 -18 -60 -15 -65 -12 Z",4)
        return group(k,b,x,y,scale)
    # Unknown story nouns become a distinct hand-drawn label glyph, not a stock scene.
    label=(e.get("name") or "idea").replace("&","and")[:16].upper()
    b=path("M-65 -30 L65 -30 L65 30 L-65 30 Z",4,ACCENT)
    b+=f'<text x="0" y="8" text-anchor="middle" fill="{CHALK}" font-size="14" font-family="monospace">{label}</text>'
    return group("symbol",b,x,y,scale)

def build_html(scenes):
    compiled=[]
    for s in scenes:
        entities=s.get("entities",[])
        # Human anchor gets a stage position; remaining props are arranged around it.
        positions=[(355,445,.88),(800,410,.92),(1010,490,.62),(620,250,.68),(190,245,.58)]
        parts=[]
        for j,e in enumerate(entities[:5]):
            x,y,z=positions[j]
            if e["type"]=="person": x=355 if j==0 else 780; y=455; z=1.0
            parts.append(draw_entity(e,x,y,z))
        # A character is always present when the sentence describes an agent or action.
        if not any(e["type"]=="person" for e in entities) and s.get("action") not in ("gesture",):
            parts.insert(0,draw_entity({"type":"person","name":"storyteller"},350,455,1))
        compiled.append({"text":s["text"],"duration":s["duration"],"action":s.get("action","gesture"),
                         "drawing":"".join(parts),"index":s.get("index",0)})
    data=json.dumps(compiled,ensure_ascii=False)
    return f"""<!doctype html><meta charset="utf-8"><style>
    *{{box-sizing:border-box}}html,body{{margin:0;background:#101713}}
    #board{{width:{W}px;height:{H}px;position:relative;overflow:hidden;background:radial-gradient(ellipse at 50% 42%,#26332b 0%,#1b2720 58%,#101713 100%);font-family:Georgia,serif}}
    #board:before{{content:"";position:absolute;inset:0;opacity:.15;background:repeating-linear-gradient(0deg,transparent 0 3px,rgba(230,235,220,.10) 4px,transparent 5px),radial-gradient(ellipse at 30% 25%,rgba(255,255,255,.08),transparent 45%);pointer-events:none}}
    #board:after{{content:"";position:absolute;inset:14px;border:2px solid rgba(220,225,205,.13);border-radius:4px;pointer-events:none}}
    #depth{{position:absolute;inset:0;opacity:.25;background:linear-gradient(180deg,transparent 60%,rgba(0,0,0,.3))}}
    svg{{position:absolute;inset:0;width:100%;height:100%;overflow:visible;filter:drop-shadow(0 0 2px rgba(245,240,220,.35))}}
    .entity{{transform-box:fill-box;transform-origin:center;}}
    .person{{animation:breathe 3s ease-in-out infinite alternate}}
    .lamp{{animation:sway 4s ease-in-out infinite alternate}}
    #caption{{position:absolute;bottom:45px;left:110px;right:110px;text-align:center;color:{CHALK};font-size:24px;line-height:1.35;opacity:0;text-shadow:0 0 8px rgba(255,255,255,.2)}}
    #counter{{position:absolute;right:48px;top:34px;color:#a8b2a2;font:13px monospace;letter-spacing:3px}}
    #brand{{position:absolute;left:48px;top:34px;color:#a8b2a2;font:12px monospace;letter-spacing:4px}}
    #chalkdust{{position:absolute;inset:0;pointer-events:none;opacity:.16;background-image:radial-gradient(rgba(245,240,220,.7) .7px,transparent 1px);background-size:37px 31px;mix-blend-mode:screen}}
    @keyframes breathe{{from{{translate:0 0}}to{{translate:0 -5px}}}}
    @keyframes sway{{from{{rotate:-1deg}}to{{rotate:1deg}}}}
    </style><div id="board"><div id="depth"></div><div id="brand">CHALK / STORY ENGINE</div><div id="counter"></div><svg id="art" viewBox="0 0 {W} {H}"></svg><div id="caption"></div><div id="chalkdust"></div></div>
    <script>const scenes={data};window.totalDuration=scenes.reduce((a,s)=>a+s.duration,0);
    window.renderAt=function(t){{
      let start=0;
      for(let i=0;i<scenes.length;i++){{
        const s=scenes[i],end=start+s.duration;
        if(t<end||i===scenes.length-1){{
          const u=Math.max(0,Math.min(1,(t-start)/s.duration));
          const svg=document.getElementById('art');
          if(svg.dataset.scene!==String(i)){{svg.innerHTML=s.drawing;svg.dataset.scene=String(i);}}
          const els=[...svg.querySelectorAll('path')];
          els.forEach((el,j)=>{{
            const n=el.getTotalLength();
            el.style.strokeDasharray=n+' '+n;
            const stagger=j/Math.max(1,els.length)*.42;
            const reveal=Math.max(0,Math.min(1,(u-stagger)/.58));
            el.style.strokeDashoffset=n*(1-reveal);
            el.style.opacity=reveal>.03?1:0;
          }});
          const movers=[...svg.querySelectorAll('.entity')];
          movers.forEach((el,j)=>{{
            const base=el.dataset.base||el.getAttribute('transform');
            if(!el.dataset.base)el.dataset.base=base;
            let dx=0,dy=0,rot=0;
            const phase=Math.max(0,Math.min(1,(u-.2)/.65));
            if(s.action==='walk'||s.action==='run'){{dx=(s.action==='run'?52:26)*phase*(j===0?1:0);dy=Math.sin(phase*Math.PI*4)*8*(j===0?1:0);}}
            if(s.action==='repair'||s.action==='help'||s.action==='talk'){{dy=Math.sin(phase*Math.PI*3)*7*(j===0?1:0);}}
            if(s.action==='fall'){{rot=phase*9*(j===0?1:0);}}
            if(s.action==='celebrate'){{dy=-24*Math.sin(phase*Math.PI*3)*(j===0?1:0);}}
            el.setAttribute('transform',base+' translate('+dx+' '+dy+') rotate('+rot+')');
          }});
          document.getElementById('caption').textContent=s.text;
          document.getElementById('caption').style.opacity=u>.66?Math.min(1,(u-.66)*5):0;
          document.getElementById('counter').textContent=String(i+1).padStart(2,'0')+' / '+String(scenes.length).padStart(2,'0');
          document.getElementById('depth').style.transform='translateX('+(-12*Math.sin(u*Math.PI))+'px) scale(1.025)';
          return;
        }}
        start=end;
      }}
    }};
    window.renderAt(0);</script>"""

def render(plan,out_path,fps=12):
    out=Path(out_path);out.parent.mkdir(parents=True,exist_ok=True)
    html=build_html(plan["scenes"]);total=sum(s["duration"] for s in plan["scenes"]);count=math.ceil(total*fps)
    with tempfile.TemporaryDirectory() as td:
        frames=Path(td)/"frames";frames.mkdir()
        with sync_playwright() as p:
            browser=p.chromium.launch(headless=True,executable_path="/usr/bin/chromium",args=["--no-sandbox","--disable-dev-shm-usage"])
            page=browser.new_page(viewport={"width":W,"height":H},device_scale_factor=1)
            errors=[];page.on("pageerror",lambda e:errors.append(str(e)))
            before,tail=html.rsplit("<script>",1);script,after=tail.split("</script>",1)
            page.set_content(before+after,wait_until="load");page.add_script_tag(content=script)
            page.wait_for_function("typeof window.renderAt==='function'",timeout=10000)
            for i in range(count):
                page.evaluate("(t)=>window.renderAt(t)",i/fps)
                page.screenshot(path=str(frames/f"{i:06d}.png"))
            browser.close()
            if errors: raise RuntimeError("Browser animation errors: "+"; ".join(errors))
        subprocess.run(["ffmpeg","-y","-loglevel","error","-framerate",str(fps),"-i",str(frames/"%06d.png"),"-c:v","libx264","-pix_fmt","yuv420p","-movflags","+faststart",str(out)],check=True)
    return {"frames":count,"duration_seconds":round(total,2),"file":str(out)}
