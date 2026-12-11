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
