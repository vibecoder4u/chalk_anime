"""Story-first scene compiler for procedural chalk animation.

Input is plain prose. The compiler extracts entities, relationships and action cues;
it never chooses from a fixed list of complete scene templates.
"""
import argparse, json, re
from pathlib import Path

STOP=set("""the and that this with from your have will into when then they their there about what which while because just like than you are for but not was were its our can one all how why who has had been being very more most some only over under out in on to of a an is it as at by or if we he she his her them i every evening night day little old quiet above across each together after before""".split())
LEXICON = {
 "person": {"maya","grandfather","neighbour","neighbours","cyclist","people","friend","child","man","woman","everyone","she","he","they"},
 "lamp": {"lamp","streetlamp","light","lights","lantern","bulb"},
 "bike": {"bike","bicycle","cyclist","cycle"},
 "rain": {"rain","rainy","storm","umbrella","umbrellas","puddle","wet"},
 "toolbox": {"toolbox","toolbox","tools","screwdriver","hammer","wrench"},
 "wire": {"wire","wires","cable","cables","electricity","tangled"},
 "switch": {"switch","button","lever"},
 "tree": {"tree","trees","branch","branches","leaf","leaves"},
 "park": {"park","garden","neighbourhood","neighborhood"},
 "path": {"path","road","street","turn","corner","walkway"},
 "house": {"house","home","window","door","building"},
 "sun": {"sun","sunrise","sunset","dawn","daylight"},
 "moon": {"moon","stars","star","dark","midnight"},
 "heart": {"heart","brave","kindness","love","hope"},
 "puzzle": {"puzzle","problem","question","idea","impossible"},
}
ACTION_GROUPS = {
 "walk": {"walk","walking","walking","wander","stroll","approach","follow","leave","return","gather","walking"},
 "run": {"run","ran","running","rush","raced","race","hurry","hurried","dash","nearly"},
 "ride": {"ride","rode","riding","cycle","cycled","pedal","pedalled"},
 "open": {"open","opened","unlock","unlocked"},
 "repair": {"fix","fixed","repair","repaired","test","tested","trace","traced","connect","connected"},
 "look": {"watch","watched","look","looked","see","saw","notice","noticed","find","found","discover","discovered"},
 "fall": {"fall","fell","drop","dropped","break","broke","flicker","flickered","dark"},
 "celebrate": {"cheer","cheered","smile","smiled","brighten","brightened","shine","shone"},
 "help": {"help","helped","show","showed","hold","held","together"},
}
def split_script(text):
    return [x.strip() for x in re.split(r'(?<=[.!?])\s+|\n+', text.strip()) if x.strip()] or [text.strip()]
def extract_entities(sentence):
    words=re.findall(r"[a-z']+", sentence.lower())
    found=[]
    for kind, terms in LEXICON.items():
        hits=[w for w in words if w in terms]
        if hits:
            found.append({"type":kind,"name":hits[0]})
    if not any(e["type"]=="person" for e in found):
        # A human protagonist is a useful visual anchor when prose implies an actor.
        actor=next((w for w in words if w in {"maya","grandfather","cyclist","neighbours","everyone"}),None)
        if actor: found.append({"type":"person","name":actor})
    if not found:
        candidates=[w for w in words if len(w)>4 and w not in STOP]
        found=[{"type":"symbol","name":candidates[0] if candidates else "story idea"}]
    return found
def extract_action(sentence):
    words=set(re.findall(r"[a-z']+",sentence.lower()))
    for action,verbs in ACTION_GROUPS.items():
        if words & verbs: return action
    return "talk" if "said" in words or "told" in words or "showed" in words else "gesture"
def plan_script(text):
    sentences=split_script(text)
    scenes=[]
    for i,sentence in enumerate(sentences):
        entities=extract_entities(sentence)
        action=extract_action(sentence)
        # Scene duration follows sentence complexity, bounded for readable action.
        duration=max(3.2,min(6.2,2.7+len(sentence.split())*.13+len(entities)*.16))
        scenes.append({
            "index":i,"text":sentence,"action":action,"entities":entities,
            "duration":round(duration,2),
            "composition":{"anchor":"left" if i%2==0 else "right","depth":"wide" if len(entities)>2 else "medium"},
            "beats":[{"at":0.0,"event":"chalk-in"},{"at":0.22,"event":"character-action"},{"at":0.68,"event":"hold"}]
        })
    return {"title":"CHALKBOARD STORY","scene_count":len(scenes),"scenes":scenes}
def main():
    ap=argparse.ArgumentParser(description="Compile a plain-text story into animated chalk scenes")
    ap.add_argument("script"); ap.add_argument("--out",default="output/video.mp4"); ap.add_argument("--fps",type=int,default=12)
    a=ap.parse_args()
    data=plan_script(Path(a.script).read_text(encoding="utf-8"))
    Path("output").mkdir(exist_ok=True)
    Path("output/plan.json").write_text(json.dumps(data,indent=2),encoding="utf-8")
    from render import render
    print(render(data,a.out,a.fps))
if __name__=="__main__": main()
