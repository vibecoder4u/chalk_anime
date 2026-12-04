# Roadmap

## Current prototype
- Raw text input; sentence-level beats; local scene grammar selection.
- Six reusable chalk illustration families.
- Deterministic SVG stroke reveal and caption timing.
- Chromium frame capture and FFmpeg MP4 output.

## Next quality milestones
1. Expand semantic planning beyond keywords: entities, actions, cause/effect, emotional tone and visual metaphors.
2. Add a chalk line-art asset grammar with layered objects, hands, people and scene-specific compositions.
3. Add character rigs with joint-based movement, expressions, walk cycles and object interaction.
4. Add deterministic camera moves, chalk erase/rewrite transitions, depth and sound design.
5. Optional LLM planning with bounded retries and a fully local fallback; rendering must never require API availability.
6. Add visual QA: compare consecutive frames, detect blank/partial scenes, text clipping and repeated visual composition.

The user should continue to supply only the script. No manually authored scene JSON or drawing instructions should be required.
