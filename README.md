# chalk_anime

A script-to-video chalkboard animation prototype. Give it a plain `.txt` script; it segments sentences, chooses a chalk illustration grammar, animates SVG chalk-stroke reveals, captions each beat, and renders MP4 with Chromium + FFmpeg.

## Run

```bash
pip install -r requirements.txt
python -m playwright install chromium
python chalk_engine.py examples/sample-script.txt --out output/sample.mp4
pytest -q
```

FFmpeg must be installed on PATH.

## First-version scope

The local planner uses deterministic keyword-based semantic rules and reusable visual grammars (idea, growth, journey, challenge, connection, time). No scene JSON is required. The renderer is deterministic and does not depend on an API.

This is an early foundation, not a finished AI director: arbitrary story understanding, new artwork invention, expressive character rigs, voice-over and lip-sync are not implemented yet. See `docs/ROADMAP.md`.