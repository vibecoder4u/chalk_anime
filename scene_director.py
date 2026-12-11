"""Optional AI art director for story-specific chalkboard scenes.

Uses a Groq-compatible OpenAI chat-completions endpoint when GROQ_API_KEY is set.
The engine remains runnable without credentials; in that case the procedural plan
is retained and the run clearly reports that AI direction was skipped.
"""
import json
import os
import re
import urllib.error
import urllib.request
import xml.etree.ElementTree as ET

ALLOWED_TAGS = {"g", "path", "circle", "ellipse", "line", "polyline", "polygon", "rect", "text", "tspan"}
ALLOWED_ATTRS = {
    "class", "transform", "d", "points", "x", "y", "x1", "y1", "x2", "y2",
    "cx", "cy", "r", "rx", "ry", "width", "height", "fill", "stroke",
    "stroke-width", "stroke-linecap", "stroke-linejoin", "opacity",
    "fill-opacity", "stroke-opacity", "font-size", "font-family",
    "text-anchor", "dominant-baseline"
}
CHALK = "#eee9d7"


def sanitize_svg(fragment):
    """Allow only inert, local SVG geometry; discard scripts, links and unsafe attrs."""
    if not isinstance(fragment, str) or len(fragment) > 45000:
        raise ValueError("SVG fragment missing or too large")
    wrapped = ET.fromstring("<root>" + fragment + "</root>")

    def clean(node):
        tag = node.tag.split("}")[-1] if isinstance(node.tag, str) else ""
        if tag not in ALLOWED_TAGS:
            return None
        out = ET.Element(tag)
        for key, value in node.attrib.items():
            key = key.split("}")[-1]
            value = value.strip()
            if key not in ALLOWED_ATTRS or key.lower().startswith("on"):
                continue
            if "url(" in value.lower() or "javascript:" in value.lower() or "http:" in value.lower() or "https:" in value.lower():
                continue
            out.set(key, value[:4000])
        if tag in {"path", "circle", "ellipse", "line", "polyline", "polygon", "rect"}:
            out.attrib.setdefault("fill", "none")
            out.attrib.setdefault("stroke", CHALK)
            out.attrib.setdefault("stroke-width", "4")
            out.attrib.setdefault("stroke-linecap", "round")
            out.attrib.setdefault("stroke-linejoin", "round")
        out.text = (node.text or "")[:500]
        for child in list(node):
            safe = clean(child)
            if safe is not None:
                out.append(safe)
        return out

    pieces = []
    for child in list(wrapped):
        safe = clean(child)
        if safe is not None:
            pieces.append(ET.tostring(safe, encoding="unicode"))
    if not pieces:
        raise ValueError("AI returned no safe SVG geometry")
    return '<g class="ai-art-root">' + "".join(pieces) + "</g>"


def direct_plan(plan):
    """Ask the model to art-direct every sentence as an original SVG scene."""
    key = os.getenv("GROQ_API_KEY")
    if not key:
        print("AI art director: skipped (GROQ_API_KEY is not configured); using procedural plan.")
        return plan

    model = os.getenv("GROQ_MODEL", "openai/gpt-oss-120b")
    endpoint = os.getenv("OPENAI_BASE_URL", "https://api.groq.com/openai/v1").rstrip("/") + "/chat/completions"
    brief = {
        "story": " ".join(s["text"] for s in plan["scenes"]),
        "scenes": [{"index": s["index"], "sentence": s["text"], "action_hint": s["action"],
                    "entities_hint": s["entities"]} for s in plan["scenes"]]
    }
    system = """You are a senior 2D animation art director and storyboard artist. Turn each supplied story sentence into a distinct, richly staged chalk-anime illustration that can be animated. Return ONLY valid JSON: { "scenes": [ { "index": integer, "visual_svg": "SVG fragment", "camera": "short direction", "motion": "short choreography direction" } ] }.
For every scene, draw original detailed SVG geometry in a 1280x720 coordinate space. Do NOT use a reusable scene template. Interpret the sentence's actual meaning and show the action, not just symbolic icons. Include a coherent environment with foreground, midground and background; expressive full-body characters with readable faces, clothing and poses when people are present; props being physically used; and meaningful spatial relationships. Use 8-25 SVG elements per scene where appropriate, varied scale and perspective, cinematic framing, and clear focal hierarchy. Make successive scenes visually evolve while preserving character identity. Chalkboard look: dark-board negative space, hand-drawn off-white chalk strokes, restrained warm yellow and muted teal accents. Keep all artwork inside the viewBox. Use only g, path, circle, ellipse, line, polyline, polygon, rect, text, tspan. Use class='entity actor' on independently moving character groups and class='entity prop' on props. SVG fragment only (no svg root), no CSS, no scripts, no images, no external links. Keep each SVG under 45k characters. Output one visual_svg per input scene, same order and index. Never output captions or scene text as giant typography."""
    payload = {
        "model": model,
        "temperature": 0.65,
        "max_tokens": 12000,
        "response_format": {"type": "json_object"},
        "messages": [{"role": "system", "content": system},
                     {"role": "user", "content": json.dumps(brief, ensure_ascii=False)}]
    }
    request = urllib.request.Request(
        endpoint,
        data=json.dumps(payload).encode("utf-8"),
        headers={"Authorization": "Bearer " + key, "Content-Type": "application/json"},
        method="POST"
    )
    try:
        with urllib.request.urlopen(request, timeout=90) as response:
            body = json.loads(response.read().decode("utf-8"))
        raw = body["choices"][0]["message"]["content"]
        result = json.loads(raw)
        proposed = result.get("scenes", [])
        by_index = {int(item["index"]): item for item in proposed if isinstance(item, dict) and "index" in item}
        accepted = 0
        for scene in plan["scenes"]:
            item = by_index.get(scene["index"])
            if not item:
                continue
            try:
                scene["visual_svg"] = sanitize_svg(item.get("visual_svg", ""))
                scene["camera"] = str(item.get("camera", ""))[:180]
                scene["motion"] = str(item.get("motion", ""))[:240]
                accepted += 1
            except (ValueError, ET.ParseError, TypeError):
                continue
        if accepted != len(plan["scenes"]):
            raise RuntimeError(f"AI art director supplied {accepted}/{len(plan['scenes'])} valid scenes")
        plan["director"] = {"provider": "openai-compatible", "model": model, "mode": "ai-svg"}
        print(f"AI art director: created {accepted} original SVG scenes with {model}.")
        return plan
    except (urllib.error.URLError, urllib.error.HTTPError, TimeoutError, KeyError, ValueError, TypeError, RuntimeError) as exc:
        raise RuntimeError("AI art direction failed; refusing to silently present procedural output as AI-directed: " + str(exc)) from exc


def install_svg_art(render_module):
    """Replace procedural fallback drawings with validated AI SVG in the render payload."""
    original = render_module.build_html

    def build_html_with_ai_art(scenes):
        html = original(scenes)
        # Reveal chalk artwork briskly; motion should carry the scene, not slow path tracing.
        html = html.replace(
            "const stagger=j/Math.max(1,els.length)*.42;\\n            const reveal=Math.max(0,Math.min(1,(u-stagger)/.58));",
            "const stagger=j/Math.max(1,els.length)*.10;\\n            const reveal=Math.max(0,Math.min(1,(u-stagger)/.18));"
        )
        match = re.search(r"const scenes=(.*?);window\.totalDuration=", html, re.S)
        if not match:
            return html
        compiled = json.loads(match.group(1))
        changed = False
        for rendered, source in zip(compiled, scenes):
            if source.get("visual_svg"):
                rendered["drawing"] = source["visual_svg"]
                changed = True
        if not changed:
            return html
        replacement = "const scenes=" + json.dumps(compiled, ensure_ascii=False, separators=(",", ":")) + ";window.totalDuration="
        return html[:match.start()] + replacement + html[match.end():]

    render_module.build_html = build_html_with_ai_art
