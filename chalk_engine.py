"""Plain-text script planner for chalkboard animation."""
import argparse, json, re
from pathlib import Path

STOP={"the","and","that","this","with","from","your","have","will","into","when","then","they","their","there","about","what","which","while","because","just","like","than","you","are","for","but","not","was","were","its","our","can","one","all","how","why","who","has","had","been","being","very","more","most","some","only","over","under","out","in","on","to","of","a","an","is","it","as","at","by","or","if","we","he","she","his","her","them","i"}
def split_script(text):
    chunks=[x.strip() for x in re.split(r'(?<=[.!?])\\s+|\\n+',text.strip()) if x.strip()]
    return chunks or [text.strip()]
def classify(sentence):
    s=sentence.lower()
    groups=[
      ("growth",["grow","seed","plant","learn","practice","habit","improve","change","develop"]),
      ("challenge",["fear","problem","difficult","obstacle","fail","risk","struggle","stress","pressure"]),
      ("connection",["friend","together","team","help","trust","people","community","connect","love"]),
      ("journey",["journey","path","road","step","goal","future","move","travel","forward"]),
      ("idea",["idea","think","imagine","create","solve","question","discover","brain","plan"]),
      ("time",["time","wait","today","tomorrow","moment","minute","day","year","clock"])]
    for kind,words in groups:
        if any(w in s for w in words): return kind
    return "idea"
def plan_script(text):
    scenes=[]
    for i,sentence in enumerate(split_script(text)):
        words=[w for w in re.findall(r"[A-Za-z']+",sentence) if w.lower() not in STOP and len(w)>2]
        scenes.append({"index":i,"text":sentence,"kind":classify(sentence),"title":" ".join(words[:5]).upper() or f"SCENE {i+1}","duration":max(3.5,min(6.5,2.8+len(sentence.split())*.18))})
    return {"title":"CHALKBOARD STORY","scenes":scenes}
def main():
    ap=argparse.ArgumentParser(description="Render a plain-text script as chalkboard animation")
    ap.add_argument("script"); ap.add_argument("--out",default="output/video.mp4"); ap.add_argument("--fps",type=int,default=6)
    a=ap.parse_args(); data=plan_script(Path(a.script).read_text(encoding="utf-8"))
    Path("output").mkdir(exist_ok=True); Path("output/plan.json").write_text(json.dumps(data,indent=2),encoding="utf-8")
    from render import render
    print(render(data,a.out,a.fps))
if __name__=="__main__": main()
