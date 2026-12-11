import sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from scene_director import sanitize_svg


def test_svg_art_is_kept_as_local_vector_geometry():
    svg = sanitize_svg('<g><path d="M0 0 L20 20"/><circle cx="30" cy="30" r="8"/></g>')
    assert '<path' in svg
    assert '<circle' in svg
    assert 'stroke="#eee9d7"' in svg


def test_svg_scripts_and_external_links_are_removed():
    svg = sanitize_svg('<g onclick="alert(1)"><script>alert(1)</script><a href="https://bad.example"><path d="M0 0L1 1" fill="url(http://bad)"/></a><path d="M2 2L3 3"/></g>')
    assert '<script' not in svg
    assert '<a ' not in svg
    assert 'onclick' not in svg
    assert 'https://' not in svg
    assert 'alert(1)' not in svg
    assert '<path' in svg


def test_svg_payload_size_is_bounded():
    try:
        sanitize_svg('<path d="' + ('M0 0 ' * 10000) + '"/>')
    except ValueError:
        pass
    else:
        raise AssertionError("oversized AI SVG must be rejected")


def test_ai_svg_replaces_fallback_art_and_chalk_reveal_is_faster():
    from types import SimpleNamespace
    from scene_director import install_svg_art
    source = (
        'const scenes=[{"drawing":"fallback"}];window.totalDuration=3;'
        'const stagger=j/Math.max(1,els.length)*.42;\n'
        '            const reveal=Math.max(0,Math.min(1,(u-stagger)/.58));'
    )
    module = SimpleNamespace(build_html=lambda scenes: source)
    install_svg_art(module)
    result = module.build_html([{"visual_svg": '<g><path d="M0 0L10 10"/></g>'}])
    assert 'M0 0L10 10' in result
    assert '* .18' not in result
    assert '(u-stagger)/.18' in result
    assert '(u-stagger)/.58' not in result
