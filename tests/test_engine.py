import sys
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parents[1]))
from chalk_engine import plan_script,classify
def test_plain_text_is_split_into_scenes():
    p=plan_script("A seed can grow. The journey takes time.")
    assert len(p["scenes"])==2
    assert p["scenes"][0]["kind"]=="growth"
def test_scene_choice_responds_to_content():
    assert classify("A difficult problem creates fear.")=="challenge"
    assert classify("People help each other on a journey.")=="connection"
def test_empty_script_is_safe():
    assert plan_script("")["scenes"][0]["text"]==""
