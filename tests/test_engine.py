import sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from chalk_engine import plan_script, extract_action
from render import build_html

def test_plain_text_becomes_individual_story_scenes():
    p = plan_script("Maya watched the streetlamp. A cyclist rode past the park.")
    assert len(p["scenes"]) == 2
    assert {e["type"] for e in p["scenes"][0]["entities"]} >= {"person", "lamp"}
    assert {e["type"] for e in p["scenes"][1]["entities"]} >= {"bike", "park"}

def test_action_is_derived_from_sentence():
    assert extract_action("Maya ran across the road.") == "run"
    assert extract_action("They repaired the broken lamp.") == "repair"
    assert extract_action("Everyone cheered and smiled.") == "celebrate"

def test_unrelated_scripts_produce_different_visual_entities():
    a = plan_script("A cyclist rode through the rainy park.")
    b = plan_script("A child opened the house door at sunrise.")
    assert a["scenes"][0]["entities"] != b["scenes"][0]["entities"]
    assert a["scenes"][0]["action"] == "ride"
    assert b["scenes"][0]["action"] == "open"

def test_renderer_composes_scene_from_entities_not_kind_template():
    html = build_html(plan_script("Maya repaired a lamp beside a toolbox.")["scenes"])
    # SVG is serialized inside the JavaScript scene-data JSON string, so
    # attribute quotes are escaped. Test the embedded entity markup tokens,
    # not an unescaped HTML fragment that is never present in the outer page.
    assert "entity lamp" in html
    assert "entity toolbox" in html
    assert "entity person" in html
    assert "window.renderAt" in html

def test_empty_script_is_safe():
    p = plan_script("")
    assert len(p["scenes"]) == 1
    assert p["scenes"][0]["text"] == ""
    assert p["scenes"][0]["entities"]
